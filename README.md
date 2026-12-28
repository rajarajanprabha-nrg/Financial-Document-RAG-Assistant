# Financial Document RAG Assistant

**Project:** GENAI-AGENT-005 · **Student:** Rajarajan Prabhakaran (DAS018394)

A Python/Streamlit retrieval-augmented question answering prototype for a fictional
financial document corpus. Questions return exact supporting metric/period values
with PDF filename and page citations, or `I_DONT_KNOW` when evidence is missing.

## Quick start
Python 3.11+ recommended. From this directory, in PowerShell or a terminal:

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python evaluate.py
python -m streamlit run app.py
```

Open the local Streamlit URL printed in the terminal. Choose **Offline evidence**.
Try "What was Q3 2025 revenue?" and "What was FY 2030 revenue?". Inspect the
citations, PDF browser, search analytics and evaluation tabs.
The bundled offline index is rebuilt automatically when corpus fingerprints change.
To regenerate the fictional PDFs, fact index and query CSV, run
`python generate_data.py` before evaluation.

## Optional OpenAI mode
Copy `.env.example` to `.env` and supply your own authorized OPENAI_API_KEY.
Select OpenAI mode in the sidebar. The app uses text-embedding-3-small and an
OpenAI chat model (default gpt-4o-mini); it validates against retrieved evidence.
External requests may incur charges. Never commit the actual .env file.
The optional API path was **not** live-tested; the submitted results are from the
fully local TF-IDF/ChromaDB/MMR evidence-only mode. Role selection is a demonstration,
not production authentication.

## Dataset and results
- `sample_data/`: 4 fictional PDFs (16 pages), manifest with hashes, 32 labelled
  facts, 50 evaluation queries (30 in scope, 10 out of scope, 10 adversarial).
- `Financial_RAG_Dataset.xlsx`: documentary inventory, facts and test queries.
- `Financial_RAG_Results.xlsx`: executed evaluation, test checks, classifier
  diagnostic tables. Excel workbooks are fixed snapshots of the submitted run.
- `output/evaluation_results.csv`, `output/metrics.json`, `output/test_results.csv`:
  machine-readable outputs. Eight figures and six UI screenshots are included.
- `logs/`: actual audit and GenAI logs (evaluation plus demonstration activity).
- `chroma_db/`: offline persistent index; source documents remain canonical.

The submitted run achieved 30/30 exact grounded answers with correct citations,
20/20 correct refusals, zero unsupported figures on these 50 queries, and 10/10
functional checks. Mean executed retrieval latency was 9.67 ms on the test host.
These are synthetic controlled-corpus results, not proof of general accuracy or
investment suitability. Training/validation loss, ROC and feature importance
are for a separate auxiliary answerability diagnostic, not LLM training.

## Code
- generate_data.py — create fictional documents and test inventory
- rag.py — PDF extraction, 1000/200 chunker, embeddings, persistent retrieval,
  MMR, evidence matching, refusal, conversational state and logging
- evaluate.py — execute the test suite and create actual metrics and plots
- app.py — Streamlit assistant, browsing, analytics and evaluation
- capture_screens.py — capture actual UI (install browser via
  `python -m playwright install chromium`, then run
  `python -m streamlit run app.py --server.port 8515` in another terminal)
- build_report.py — regenerate the PDF report from current outputs and screenshots
  (Liberation Serif is the metrically compatible fallback when Times New Roman
  is unavailable; fonts are detected from common local paths)

All clearly marked sample company records are generated for education; they are
not authentic securities filings. The assistant is not a financial adviser.
