import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import io
from dotenv import load_dotenv

from agent.underwriting_agent import run_underwriting_agent

load_dotenv()

app = FastAPI(
    title="AI Underwriting Agent API",
    description="LLM-powered underwriting assessment for travel and motor insurance",
    version="1.0.0"
)

# Allow GitHub Pages frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "name": "AI Underwriting Agent",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "assess": "POST /assess — upload a PDF and get an underwriting decision",
            "health": "GET /health — check API status",
            "docs": "GET /docs — interactive API docs"
        }
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assess")
async def assess(
    file: UploadFile = File(...),
    insurance_type: str = None
):
    """
    Upload a travel or motor insurance application PDF.
    Returns a full underwriting decision with risk score,
    red/green flags, conditions, and a letter to the applicant.
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    # Validate insurance_type if provided
    if insurance_type and insurance_type not in ("travel", "motor"):
        raise HTTPException(status_code=400, detail="insurance_type must be 'travel' or 'motor'.")

    try:
        contents = await file.read()
        pdf_file = io.BytesIO(contents)

        result = run_underwriting_agent(
            pdf_file,
            insurance_type_override=insurance_type
        )

        return JSONResponse(content={
            "status": "success",
            "filename": file.filename,
            "insurance_type": result.insurance_type,
            "decision": result.decision,
            "risk_score": result.risk_score,
            "risk_fields": result.risk_fields,
            "scoring": {
                "green_flags": result.scoring_result.get("green_flags", []),
                "red_flags": result.scoring_result.get("red_flags", []),
                "recommended_loadings": result.scoring_result.get("recommended_loadings", []),
                "confidence": result.scoring_result.get("confidence", ""),
                "missing_information": result.scoring_result.get("missing_information", []),
            },
            "decision_detail": {
                "rationale": result.decision_result.get("decision_rationale", ""),
                "conditions": result.decision_result.get("conditions", []),
                "recommended_loadings": result.decision_result.get("recommended_loadings", []),
                "referral_reason": result.decision_result.get("referral_reason", None),
            },
            "letter_to_applicant": result.letter,
        })

    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
