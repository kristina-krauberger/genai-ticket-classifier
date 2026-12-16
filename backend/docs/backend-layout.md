# Backend layout and development workflow

Moved out of the main README. Parts of this predate later refactors —
check the code before relying on a path.

## LLM module layout

`backend/llms/` contains `gemini.py`, `openai.py`, shared `prompts.py` and
`retry.py`. Both the API and evaluation import these modules. The keyword
baseline remains in `backend/keyword_classifier.py`.

## Backend workspace

Backend owns `requirements.txt`, `tests/`, `evaluation/`, `docs/`, and
`.streamlit/`. Data and generated results remain at the repository root.
From the repository root, install with `python -m pip install -r backend/requirements.txt`
and test with `python -m unittest discover -s backend/tests -v`.
Start the dashboard with `cd backend` then
`python -m streamlit run evaluation/dashboard.py` so Streamlit loads the backend
configuration. The dashboard locates the repository and data independently of the working directory.

## Development workflow

Develop and test backend changes on a working branch, keep this root README
up to date, and open a pull request for review. This is the shared setup and
operation guide for the backend; detailed topic documentation lives in
`backend/docs/`. The API and evaluation dashboard run as separate services.

## Data modules

`backend/data/` groups download, CSV loading, preprocessing and setup orchestration.
The loader reads raw or processed CSV files and returns `ticket_id`, `text`, and
`label`; it does not download data. Runtime datasets remain under root `data/`.

Ticket review and storage live in `backend/tickets/`. Manual checks live in
`backend/scripts/`. The API-key environment reader lives in `backend/llms/config.py`;
keys themselves are never stored in source. `backend/app.py` remains the API entry
point, and `backend/keyword_classifier.py` contains the keyword baseline and category definitions.
