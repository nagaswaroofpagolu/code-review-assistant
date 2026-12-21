# CodeLens — AI-Assisted Python Code Review and Debugging

An original local-first Python review workspace. It combines deterministic Python AST checks with an offline TF-IDF similarity recommender trained on 26 curated code examples. Optional localhost Ollama adds generated explanations and test suggestions. **No submitted code is executed. No paid API key is required.**

## Run

Python 3.10–3.12 recommended. Windows: double-click `run-windows.bat` (requires Python on PATH). Or:
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8001
```
Open http://127.0.0.1:8001. API reference: http://127.0.0.1:8001/docs.

## What works offline after dependency installation

- Paste/upload a Python file, parse it, detect common issues (mutable defaults, dynamic execution, broad exception suppression, possible embedded secrets, resource lifetime, interpolated SQL, None comparison).
- Inspect severity and source line, branch score, function counts; filter findings.
- Retrieve similar curated code examples with character n-gram TF-IDF/cosine similarity. Examples are suggestions; similarity is not a probability that the source has a bug.
- Generate syntactically valid unittest skeletons for top-level functions. They are explicitly skipped placeholders, not magically verified tests.
- Export JSON report. Optionally store report metadata in a locally generated SQLite reviews database; raw source and generative response are not stored in history. Identifiers may appear in findings and labels; don't save confidential code reports.
- View and delete saved reports.

### Optional genuine generative AI
Install Ollama from its official website. Download a free local model once:
```bash
ollama pull qwen2.5-coder:1.5b
ollama serve
```
Skip serve if it is already running. Enable Include Ollama review in the app. Source is sent only to the loopback Ollama endpoint. Actual inference requires installing the app/model and was not available in the build environment; HTTP request handling and graceful unavailability were integration-tested with a controlled response. No cloud billing. Model download uses internet, disk and local compute. Never upload secrets or proprietary source.

## Architecture
Browser HTML/CSS/JS → typed FastAPI POST /api/review → AST rule engine + TF-IDF feature vector search → optional localhost Ollama → response → browser DOM rendered with textContent. Opt-in SQLite history via parameterized queries.

## Verification
```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
Includes valid/invalid syntax, AST rules, ML similarity, generated test syntax, HTTP validation, history privacy/deletion, static assets and local-model protocol mock.

## API
GET /api/health; POST /api/review; GET /api/history; DELETE /api/history/{id}. POST body: code, use_ai (bool), model, save_report (bool), label.

## Scope
Python only, educational static rules and small curated retrieval corpus. No full data/control flow or sandboxed source execution. The branch score is a heuristic, not formal per-function cyclomatic complexity. False positives/negatives are possible. No claim that curated similarity fixes bugs. Local single-user application, not multi-tenant deployment.

## Quick demo
After starting CodeLens, run the sample review and inspect severity-filtered findings, similar ML examples, JSON export and opt-in report history. If you have Ollama installed, use the included `setup-local-ai-windows.bat`; it asks before downloading the small coding model and runs a genuine loopback-model verification script. `python verify_ollama.py` may also be run directly with Ollama and CodeLens already running.

## Verification status

Core unit and API integration suites passed in the development environment. Run the documented tests and verify the UI on your own machine before presenting the project. The portfolio was developed with AI assistance; this repository documents the implemented scope rather than claiming production certification.

## Version 3 — Review Studio
Import up to 15 Python files (150,000 characters total), run a project scan, navigate line-specific findings, and inspect detected local imports. The project scan is offline. Review individual files to use opt-in history or optional local Ollama. Preview and explicitly apply basic identity-comparison patches in the editor; the preview does not execute code or guarantee semantic equivalence. Project JSON and source exports are local.
