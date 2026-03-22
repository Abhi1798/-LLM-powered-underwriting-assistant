# AI Underwriting Agent

An agentic AI system that automates the underwriting assessment process for **travel** and **motor** insurance applications using GPT-4o, LangChain, and Retrieval-Augmented Generation (RAG).

Built as a portfolio project demonstrating the use of LLMs in insurance underwriting — directly relevant to the Allianz Partners data science working student role.

---

## What it does

1. **Ingests** a PDF insurance application form
2. **Extracts** structured risk fields using GPT-4o (age, destination, claims history, convictions, etc.)
3. **Retrieves** relevant underwriting guidelines from a vector database (ChromaDB) using RAG
4. **Scores** the risk on a 1–10 scale with a breakdown of red and green flags
5. **Decides** Accept / Refer / Decline based on the score and hard rule triggers
6. **Generates** a plain-English decision rationale and a letter to the applicant

---

## Architecture

```
PDF Upload
    │
    ▼
[Ingestion Layer]
  pdf_parser.py      → Extract raw text from PDF
  text_cleaner.py    → Normalise and truncate text
    │
    ▼
[LLM Extraction]
  agent/extractor.py → GPT-4o extracts structured JSON risk fields
    │
    ▼
[RAG Rules Retrieval]
  rules/vector_store.py → ChromaDB retrieves relevant guideline chunks
    │
    ▼
[Risk Scoring]
  agent/scorer.py    → GPT-4o reasons over fields + rules → score 1-10
    │
    ▼
[Decision]
  agent/decision.py  → GPT-4o produces Accept/Refer/Decline + letter
    │
    ▼
[Streamlit UI]
  app/streamlit_app.py → Interactive web interface
```

---

## Tech stack

| Component | Technology |
|---|---|
| LLM | GPT-4o (OpenAI) |
| Orchestration | LangChain |
| Vector database | ChromaDB |
| Embeddings | OpenAI text-embedding-3-small |
| PDF parsing | pdfplumber + PyPDF2 |
| Frontend | Streamlit |
| Language | Python 3.11+ |

---

## Project structure

```
underwriting_agent/
├── ingestion/
│   ├── pdf_parser.py         # PDF text extraction + type detection
│   └── text_cleaner.py       # Text normalisation
├── rules/
│   ├── vector_store.py       # ChromaDB build + retrieval
│   ├── travel/
│   │   └── travel_guidelines.txt
│   └── motor/
│       └── motor_guidelines.txt
├── agent/
│   ├── extractor.py          # LLM risk field extraction
│   ├── scorer.py             # LLM risk scoring
│   ├── decision.py           # LLM decision + letter generation
│   └── underwriting_agent.py # Main pipeline orchestrator
├── app/
│   └── streamlit_app.py      # Streamlit UI
├── tests/
│   ├── test_extractor.py
│   └── test_scorer.py
├── requirements.txt
└── .env.example
```

---

## Setup

### 1. Clone and install

```bash
git clone https://github.com/yourusername/underwriting-agent.git
cd underwriting-agent
pip install -r requirements.txt
```

### 2. Set your API key

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3. Build the vector store (first time only)

```bash
python -c "from rules.vector_store import build_vector_store; build_vector_store()"
```

### 4. Run the app

```bash
streamlit run app/streamlit_app.py
```

---

## Example output

Given a travel insurance application for a 72-year-old travelling to Thailand for 45 days with diabetes:

```
Decision: REFER
Risk Score: 6/10

Red flags:
- Age 72 falls in 66-75 senior band (25% loading applies, senior UW review required)
- Pre-existing condition: diabetes (20% medical loading, GP sign-off required)
- Trip duration 45 days exceeds 30-day standard threshold (10% loading)

Green flags:
- Destination Thailand is Tier 2 (medium risk), not a conflict zone
- Trip purpose is leisure (standard terms)

Recommended loadings: +25% senior, +20% medical, +10% duration
Referral reason: Applicant age 72 requires senior underwriter sign-off per Section 1
```

---

## Key concepts demonstrated

- **Agentic AI**: Multi-step reasoning pipeline with distinct agent roles
- **RAG**: Underwriting rules stored in a vector DB, retrieved per application
- **Structured output**: GPT-4o returns validated JSON at each step
- **Explainability**: Every decision traces back to a specific guideline
- **Human-in-the-loop**: REFER decisions escalate to a human underwriter

---

## Extensions (future work)

- Add a telematics risk layer for motor insurance (real-time driving data)
- Fine-tune an embedding model on insurance-specific documents
- Add a second "adversarial" agent to challenge the first agent's decision
- Integrate with a real policy admin system via API
- Add a feedback loop where human decisions improve the model over time

---

## FastAPI + GitHub Pages setup

### Run the API locally

```bash
pip install -r requirements.txt

# Build vector store (first time only)
PYTHONPATH=. python -c "from rules.vector_store import build_vector_store; build_vector_store()"

# Start the API
PYTHONPATH=. uvicorn api.main:app --reload --port 8000
```

API will be live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

### Host the frontend on GitHub Pages

1. Push the repo to GitHub
2. Go to Settings → Pages → Source: `main` branch → `/frontend` folder
3. GitHub gives you a URL like `https://yourusername.github.io/underwriting-agent`
4. Open `frontend/index.html`, set the API URL to your running backend
5. Done — share the GitHub Pages link on your CV

### Project structure (updated)

```
underwriting_agent/
├── api/
│   └── main.py               # FastAPI app
├── frontend/
│   └── index.html            # Static frontend (GitHub Pages)
├── ingestion/                # PDF parsing
├── rules/                    # Vector store + guidelines
├── agent/                    # LLM pipeline
├── data/sample_pdfs/         # Test PDFs
└── requirements.txt
```
