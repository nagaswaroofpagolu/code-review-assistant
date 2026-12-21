# CodeLens Studio · React migration (V4)
A local-first Python review workspace with a React interface, FastAPI REST endpoints, Python AST rules, TF-IDF retrieval with scikit-learn, and opt-in SQLite report metadata. Optional Ollama review uses a locally installed model; submitted code is parsed, never executed.
 
## Run
Prerequisites: Python 3.10+, Node.js 20+ and npm. From this directory:
```bash
npm install
npm run build
python -m pip install -r requirements.txt
```
On Windows, run `run-windows.bat` after the frontend build. On other platforms: `PORTFOLIO_REACT=1 python -m uvicorn app:app --host 127.0.0.1 --port 8001`.
Visit http://127.0.0.1:8001. The bundled React UI is served locally by FastAPI; the browser does not need a CDN.
 
## Architecture
- `frontend/App.jsx`: React components, hooks, controlled editor, workspace state, API calls.
- `frontend/build.mjs`: esbuild compiles React into generated static assets.
- `app.py`: API, static AST findings, project scans, limited identity-comparison patch previews.
- `knowledge.py`: curated example retrieval; similarity is not proof of a bug.
- `history.py`: SQLite report persistence; no source stored.
- `static/`: prior V3 interface retained only for backend-only fallback/test mode. V4 launchers require React output.

## Verification
`pip install -r requirements-dev.txt`, build the UI, then set `PORTFOLIO_REACT=1` and run `python -m unittest discover -s tests -v`. The unchanged backend suite passed 19/19 in the authoring workspace; actual React build/browser verification is pending until CI or Windows tests complete.
 
## Limits
Python files only, supported rule set and small curated retrieval corpus; patches require review, and generated test skeletons need expected outputs. Local LLM integration is optional and remains separately unverified on the student's laptop.
