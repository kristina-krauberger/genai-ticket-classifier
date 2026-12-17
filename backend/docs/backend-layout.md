# Backend layout and development workflow

Moved out of the main README and checked against the code on
2026-12-17.

## LLM module layout

`backend/llms/` holds one package per provider — `gemini/`, `openai/` and
`local/` — plus the shared `prompts.py`, `retry.py`, `registry.py` and the
priority chain in `classification_priority.py`. Both the API and the
evaluation import these modules. The keyword baseline lives in
`backend/evaluation/baseline.py` (`MODEL_VERSION = "keyword-baseline-v2-nine-labels"`);
the nine category definitions live in `backend/core/categories.py`.

## Backend workspace

The backend owns `requirements.txt`, `tests/`, `evaluation/`, `docs/` and
`.streamlit/`. Data and generated results stay at the repository root.
From the repository root:

| Task | Command |
|---|---|
| Install | `python -m pip install -r backend/requirements.txt` |
| Tests | `python -m unittest discover -s backend/tests -v` |
| Streamlit | `python -m streamlit run backend/ui/app.py` |
| All services | `./start.sh` |

`backend/evaluation/dashboard.py` and `backend/app.py` are compatibility
shims that forward to `backend.ui.evaluation` and `backend.api.app`.

## Development workflow

Develop and test on a working branch, keep the root README up to date, and
open a pull request for review. Detailed topic documentation lives in
`backend/docs/`. The API, the static frontend and the Streamlit dashboard
run as three separate services.

## Data modules

`backend/data/` groups download, CSV loading, preprocessing and setup
orchestration. The loader reads raw or processed CSV files and returns
`ticket_id`, `text` and `label`; it does not download data. Runtime datasets
stay under the root `data/`.

Ticket review and storage live in `backend/tickets/` and `backend/storage/`.
Manual checks live in `backend/scripts/`. API keys are read from the
environment in `backend/environment_config.py` and in each provider's
`config.py`; keys themselves are never stored in source.
