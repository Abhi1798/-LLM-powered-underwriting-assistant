"""Same-origin React app and private, synthetic-only assessment API."""
import io
import logging
import os
import secrets
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'frontend' / 'dist'
MAX_BYTES = 5 * 1024 * 1024
app = FastAPI(title='Underwriting Copilot API', version='2.0.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://underwriting-agent-steel.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Permit only known frontend origins; add others via FRONTEND_URL.
allowed_origins = [
    "http://localhost:5173",
    "https://underwriting-agent-steel.vercel.app",
    "https://underwriting-agent-nl7wqgo8r.vercel.app",
]
allowed_origins.extend(
    origin.strip().rstrip("/")
    for origin in os.getenv("FRONTEND_URL", "").split(",")
    if origin.strip()
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys(allowed_origins)),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Demo-Token"],
)


def live_enabled():
    return (os.getenv('ENABLE_LIVE_ASSESSMENT', '').lower() == 'true'
            and bool(os.getenv('OPENAI_API_KEY'))
            and len(os.getenv('DEMO_ACCESS_TOKEN', '')) >= 24)


@app.get('/health')
def health():
    return {'status': 'ok', 'live_enabled': live_enabled()}


@app.get('/')
def root():
    if (DIST / 'index.html').is_file():
        return FileResponse(DIST / 'index.html')
    return {'name': 'Underwriting Copilot', 'status': 'running', 'docs': '/docs',
            'frontend': 'Run npm run dev in frontend, or build frontend/dist.'}


@app.post('/assess')
async def assess(file: UploadFile = File(...),
                 insurance_type: str | None = Query(default=None),
                 x_demo_token: str | None = Header(default=None)):
    # No public paid model endpoint by default. Only enable for private testing.
    try:
        if not live_enabled():
            raise HTTPException(503, 'Live assessment disabled; use the sample demo.')
        if not secrets.compare_digest((x_demo_token or '').encode(), os.environ['DEMO_ACCESS_TOKEN'].encode()):
            raise HTTPException(401, 'Invalid private demo access token.')
        if insurance_type not in (None, 'travel', 'motor'):
            raise HTTPException(400, 'Insurance type must be travel or motor.')
        if not (file.filename or '').lower().endswith('.pdf'):
            raise HTTPException(400, 'Only PDF files are accepted.')
        contents = await file.read(MAX_BYTES + 1)
        if len(contents) > MAX_BYTES:
            raise HTTPException(413, 'PDF exceeds the 5 MB limit.')
        if not contents.startswith(b'%PDF-'):
            raise HTTPException(400, 'File does not have a valid PDF header.')
        # Lazy imports let public demo mode run without model credentials or loading Chroma.
        from agent.underwriting_agent import run_underwriting_agent
        result = await run_in_threadpool(run_underwriting_agent, io.BytesIO(contents), insurance_type_override=insurance_type)
        scoring = result.scoring_result
        decision = result.decision_result
        return {'status': 'success', 'filename': Path(file.filename).name,
                'insurance_type': result.insurance_type, 'decision': result.decision,
                'risk_score': result.risk_score, 'risk_fields': result.risk_fields,
                'scoring': {k: scoring.get(k, [] if k != 'confidence' else '') for k in ('green_flags','red_flags','recommended_loadings','confidence','missing_information')},
                'decision_detail': {'rationale': decision.get('decision_rationale',''), 'conditions': decision.get('conditions',[]), 'recommended_loadings': decision.get('recommended_loadings',[]), 'referral_reason': decision.get('referral_reason')},
                'retrieved_rules': result.relevant_rules,
                'letter_to_applicant': result.letter}
    except HTTPException:
        raise
    except ValueError:
        raise HTTPException(422, 'Unable to process this PDF. Check that it contains selectable application text.')
    except Exception:
        log.error('Assessment failed; check model configuration and service availability.')
        raise HTTPException(500, 'Assessment failed. Check backend configuration or try again.')
    finally:
        await file.close()


# Vite's built assets are served by FastAPI in a single Docker deployment.
if (DIST / 'assets').is_dir():
    app.mount('/assets', StaticFiles(directory=DIST / 'assets'), name='assets')
