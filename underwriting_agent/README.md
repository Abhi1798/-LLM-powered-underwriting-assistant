# AI Underwriting Agent

An agentic AI system that automates insurance underwriting decisions for **travel** and **motor** applications using GPT-4o, LangChain, and RAG (Retrieval-Augmented Generation).

Upload a PDF application → get an instant **Accept / Refer / Decline** decision with a risk score, flags, and a plain-English letter to the applicant.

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
[FastAPI]
  api/main.py        → Serves the result as JSON
    │
    ▼
[Frontend]
  frontend/index.html → Displays decision, score, flags, letter

```
----

## Prerequisites

- Python 3.11+
- An OpenAI API key (GPT-4o access) — get one at https://platform.openai.com

---

## Running locally

### 1. Clone the repo

```bash
git clone https://github.com/username/underwriting-agent.git
cd underwriting-agent/underwriting_agent
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Mac / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

You should see (venv) in your terminal prompt.

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install langchain-text-splitters
```

### 4. Add your OpenAI API key

```bash
cp .env.example .env
nano .env
```

Replace the placeholder with your real key:

```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxx
```

Save with Ctrl+O → Enter → Ctrl+X.

Then export it for the current session:

```bash
export OPENAI_API_KEY="sk-proj-xxxxxxxxxxxxxxxx"
```

### 5. Build the vector store (one-time only)

This indexes the underwriting guidelines into ChromaDB:

```bash
PYTHONPATH=. python -c "from rules.vector_store import build_vector_store; build_vector_store()"
```

You should see: Vector store built: X rule chunks indexed.

### 6. Start the API

```bash
PYTHONPATH=. uvicorn api.main:app --reload --port 8000
```

API is now running at http://localhost:8000
Interactive docs at http://localhost:8000/docs

### 7. Open the frontend

Open frontend/index.html directly in your browser — no server needed.

Make sure the API URL field at the top shows http://localhost:8000.

Upload any PDF from data/sample_pdfs/ and click Run Underwriting Assessment.

---

## Test PDFs

Four sample applications are included in data/sample_pdfs/:

| File | Applicant | Key risk factors | Expected result |
|---|---|---|---|
| travel_accept.pdf | Emma Müller, 34 | Japan, 14 days, no conditions | ACCEPT |
| travel_decline.pdf | Robert Bauer, 80 | Sudan, active cancer, surgery planned | DECLINE |
| motor_accept.pdf | Sophie Wagner, 36 | VW Golf, 9yr NCD, garaged | ACCEPT |
| motor_refer.pdf | Lukas Hoffmann, 22 | BMW, 1 claim, SP30 conviction | REFER |

---

## Project structure

```
underwriting_agent/
├── api/
│   └── main.py                   # FastAPI backend
├── frontend/
│   └── index.html                # Static frontend (works on GitHub Pages)
├── ingestion/
│   ├── pdf_parser.py             # PDF text extraction + type detection
│   └── text_cleaner.py           # Text normalisation
├── rules/
│   ├── vector_store.py           # ChromaDB build + retrieval
│   ├── travel/
│   │   └── travel_guidelines.txt # Travel underwriting rules
│   └── motor/
│       └── motor_guidelines.txt  # Motor underwriting rules
├── agent/
│   ├── extractor.py              # LLM risk field extraction
│   ├── scorer.py                 # LLM risk scoring
│   ├── decision.py               # LLM decision + letter generation
│   └── underwriting_agent.py    # Main pipeline orchestrator
├── data/
│   └── sample_pdfs/             # Test PDFs
├── requirements.txt
├── .env.example
└── .gitignore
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
| Backend | FastAPI + Uvicorn |
| Frontend | Vanilla HTML/CSS/JS |

---
