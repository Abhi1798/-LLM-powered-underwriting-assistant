# Underwriting Copilot — React + FastAPI

A portfolio research prototype for travel and motor insurance document analysis. The original Python pipeline uses GPT-4o for structured extraction, retrieves guidelines from ChromaDB and produces an illustrative risk assessment and draft communication. React replaces the vanilla frontend.

**Synthetic cases only.** Not an insurance product, production decision engine, validated scoring system or automatic decision maker. Do not upload real applicant data or use the output to make or communicate decisions about people. The public demo uses four fixed illustrative responses; it does not run an LLM or analyse a document. The optional private mode calls the original pipeline and sends document-derived text to OpenAI. All outputs require human review. The confidence label is model-reported, not calibrated.

## Architecture

```text
React + Vite
   |  GET /health (availability)
   |  POST /assess?insurance_type=motor (multipart PDF, private token)
FastAPI + Uvicorn
   |  PDF extraction -> GPT-4o structured extraction
   |  ChromaDB guideline retrieval + OpenAI embeddings
   |  GPT-4o risk scoring -> GPT-4o recommendation + draft
   +  structured JSON (risk fields, flags, missing information, retrieved rules)
```

Sample mode runs entirely in React, with no paid API calls. A single Docker container serves the React build and FastAPI on the same origin, avoiding CORS configuration. No API keys are included in the source or client bundle.

## Quick start (macOS / Linux)

Prerequisites: Node.js 22, npm, Python 3.11 recommended. Run from the extracted `Underwriting-Agent` directory.

Terminal 1 — optional demo backend:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
python -m uvicorn api.main:app --reload --port 8000
```

Terminal 2 — frontend:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL Vite prints (usually http://localhost:5173). Choose a sample case and click **View sample assessment**. You can use sample mode even with no backend running. For Windows, activate the environment using `.venv\Scripts\activate` in cmd or the appropriate PowerShell activation command.

## Private live API testing (optional)

Use **fictional documents only**. The included legacy sample PDFs contain realistic-looking contact information; verify that all fields are fictional or replace them with clearly anonymized samples before using or publishing them. Do not publish real applicant data. They are not included in the deployed Docker image.

Stop the demo backend, activate the Python environment and run:

```bash
pip install -r requirements.txt
cp .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Edit `.env` locally (never commit it):

```dotenv
ENABLE_LIVE_ASSESSMENT=true
OPENAI_API_KEY=your-real-server-side-key
DEMO_ACCESS_TOKEN=your-random-token-at-least-24-characters
```

Then start the backend:

```bash
python -m uvicorn api.main:app --reload --port 8000
```

The rule index is created on first retrieval. Optionally build it before the first request:

```bash
python -c 'from rules.vector_store import build_vector_store; build_vector_store()'
```

Refresh React. The Live API tab should now be enabled. Enter your private demo access token (not your OpenAI key), upload a synthetic PDF, select Auto detect / Motor / Travel, then run the assessment. The server receives `insurance_type` as a query parameter, not a multipart field. Each live run may incur multiple model and embedding charges. Configure project budgets and usage controls with OpenAI. The stop-waiting button only cancels browser waiting; it does not guarantee cancellation of backend processing or charges.

## Deploy to Render (recommended portfolio demo)

The included `render.yaml` and `Dockerfile` deploy the public, key-free demo by default. The lightweight image installs only demo dependencies. No API key is needed. To avoid publishing the original realistic-looking sample PDFs, review/anonymize them first or remove `data/sample_pdfs/` from the published repository; the React demo does not need them.

1. Create a GitHub repo or update your existing Underwriting-Agent repo with these files. Do not overwrite its `.git` directory. Delete the old `frontend/index.html` content by replacing it with this project. Review the diff before pushing. Ensure `.env` and `node_modules` are not tracked.
2. Push the changes to GitHub.
3. Sign in to https://dashboard.render.com/ and connect GitHub.
4. Choose **New > Blueprint**, select your repo and deploy the included `render.yaml`. Alternatively select **New > Web Service**, connect the repo, select Docker, set Dockerfile path to `./Dockerfile`, free plan, health check path `/health` and `ENABLE_LIVE_ASSESSMENT=false`.
5. Open the URL Render assigns, typically `https://<service-name>.onrender.com`. Verify `/health` reports `live_enabled: false`; open the main page and try all four sample cases. Share this URL on your GitHub README or CV only after verifying it works.

Render free web services may sleep when idle; the first visit can take about a minute. The free plan is for demos, not production. See https://render.com/docs/free and https://render.com/docs/docker.

### Alternative: static frontend hosting

For a public sample-only site with no backend or cold start, use Render Static Site (or another static host): root directory `frontend`, build command `npm install && npm run build`, publish directory `dist`. The health indicator will say Standalone demo. Live mode stays disabled. The public samples are fixtures, not a live AI demo.

### Docker on your own computer

```bash
docker build -t underwriting-copilot .
docker run --rm -p 8000:8000 underwriting-copilot
```

Visit http://localhost:8000. For private local live mode, build with `--build-arg INSTALL_LIVE=true` and run using `--env-file .env`, binding only to localhost (`-p 127.0.0.1:8000:8000`). The default public Render image deliberately omits live dependencies. Do not simply turn on live mode on that image. A publicly accessible live service needs real authentication, upstream body-size/rate limits, privacy review, usage controls, validated rules and a larger compute plan; this prototype does not implement those production guarantees.

## API

- `GET /health`: status and whether private live mode is configured.
- `POST /assess?insurance_type=travel` (optional `insurance_type`): multipart `file`, header `X-Demo-Token`. Validates PDF header and 5 MB limit, returns structured assessment JSON. Disabled by default.
- `GET /docs`: interactive API contract.

React renders extracted text as text rather than inserting arbitrary HTML. API internals and exceptions are not exposed to the browser. The backend's file-size check occurs after multipart parsing; it is not an upstream request-body limit. The app does not persist assessment results, but processing infrastructure and the model provider may retain data under their own policies. Do not use real personal data.

## Tests / build status

```bash
cd frontend
npm test                 # Node built-in tests; no external npm dependencies required
npm install
npm run build            # Production bundle
cd ..
python -m pip install pytest httpx
python -m pytest -q tests # Mocked backend contract tests; no OpenAI calls
```

At packaging, 4 JS tests and 2 API tests passed; Python compilation also passed. The sandbox cannot access npm to install dependencies, so the production Vite build, browser rendering, Docker image build and real OpenAI calls have not been verified. No npm lockfile is included; run `npm install` and commit the resulting `package-lock.json` after successful local validation. The supplied dependency ranges are intended for Python 3.11 and should be locked after an integration test. No cloud deployment has been performed.

## Project structure

```text
api/main.py              FastAPI, private upload endpoint, static build serving
frontend/src/main.jsx   React components and assessment workspace
frontend/src/api.js     API integration, file validation and JSON export
frontend/src/demo.js    Four clearly labelled fixed sample scenarios
frontend/src/styles.css Responsive layout
frontend/src/api.test.js Node unit tests
agent/                   Original GPT-4o extraction, scoring and recommendation
rules/                   Original retrieval logic and guideline examples
ingestion/               Original PDF processing
tests/test_api.py        API contract tests with mocked model pipeline
Dockerfile               Multi-stage React + Python container
render.yaml              Render public-demo deployment blueprint
```
