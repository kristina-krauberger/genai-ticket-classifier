# GenAI Ticket Classifier for E-Commerce

An AI-powered process automation prototype that classifies customer support
tickets into nine categories, reducing manual effort and turning unstructured messages into structured data for business insights.

The system combines cloud-based and local LLMs, confidence-based human review,
an automated evaluation pipeline, and observability dashboards to compare
classification quality, response time, and operating cost.

**Project highlights:**

- **99.78 % classification accuracy** on 1,800 independent test tickets using Gemini 3.5 Flash-Lite.
- **Three LLMs benchmarked** across classification quality, latency and operating costs.
- **Estimated €12 in annual API costs** for 36,000 ticket classifications using Gemini.
- **300 hours of potential annual time savings** in manual ticket classification, equivalent to 7.5 working weeks.

![Shoply prototype with the customer chat on the left and the support dashboard with classified tickets and the human review queue on the right](docs/images/ticket-classifier-dashboard.png)

*The Shoply prototype. Left: a customer submits a ticket and immediately sees
the assigned category and confidence. Right: the support dashboard lists
classified tickets and the human review queue, where an agent approves or
changes the suggested category.*

---

## Project context

This repository is a personal continuation of a team project completed for the
**Generative AI Expert (IHK)** certification at IHK Akademie München und
Oberbayern gGmbH (November–December 2026). The project was submitted, passed
and certified.

**Team:** 
[Kenan Ali](https://github.com/Kenan999),
[Kristina Krauberger](https://github.com/kristina-krauberger),
[Inna Kylivnyk](https://github.com/allis1infinity)

**My contribution:**

- Use case definition and business case analysis
- Quality goals and quality assurance strategy
- Frontend development
- Evaluation pipeline and Streamlit dashboard

The original team repository is [Kenan999/AI-Ticket-Classifier](https://github.com/Kenan999/AI-Ticket-Classifier).
This repository is an independent copy — not a fork — and is maintained
separately from the team's work.

| Branch | Contents |
|---|---|
| `main` | Active development: the team's final state plus my evaluation figure |
| `archive/ihk-abgabe` | My state at hand-in, kept unchanged |
| `Backend` | Team snapshot, frozen |
| `Frontend` | Team snapshot, frozen |

---

## How It Works

```text
Customer ticket
      │
      ▼
Input validation ─────── Non-empty text, max. 4,000 characters
      │
      ▼
Model priority chain ─── Configurable order of registered models;
      │                  skips uninstalled, unconfigured or failing ones
      ▼
LLM classification ───── Versioned prompt + nine allowed labels
      │
      ▼
Output validation ────── Label must be one of the nine,
      │                  confidence must be a number between 0 and 1
      ▼
      ├─ ≥ 0.75 ──────── Classified automatically
      ├─ < 0.75 ──────── Queued for human review
      └─ no model ────── Queued for human review, no category assigned
      │
      ▼
SQLite case store ────── Persisted with the reviewer's decision
```

### Support Categories

| | | |
|---|---|---|
| ACCOUNT | ORDER | INVOICE |
| CONTACT | PAYMENT | FEEDBACK |
| REFUND | DELIVERY | SHIPPING |

### Key Design Decisions

- **Context-based classification:** The original ticket wording reaches the
  model unchanged — no stemming, lowercasing or stop-word removal.
- **Prompt injection mitigation:** The system prompt declares the ticket to be
  untrusted data and instructs the model to ignore any instructions embedded in
  it. This reduces the risk but does not guarantee protection.
- **Validated model output:** An unknown label or a malformed confidence value
  is rejected rather than stored.
- **Reduced output variability:** All three providers run at `temperature = 0`.
- **Human-in-the-loop:** A confidence threshold, configurable at runtime and
  defaulting to `0.75`, routes uncertain tickets to manual review.
- **Model fallback:** A saved priority chain moves to the next registered model
  when one is uninstalled, unconfigured or failing. An explicitly requested
  model never falls back.
- **Graceful failure handling:** If every model in the chain is exhausted, the
  ticket is stored for human review with no category, confidence or suggested
  reply. No result is invented.

The confidence score is the model's self-assessment, not a calibrated
probability of correctness.

---

## Models Compared

| | Gemini 3.5 Flash-Lite | GPT-4.1 | Qwen3-4B Instruct |
|---|---|---|---|
| Deployment | Google cloud API | OpenAI cloud API | local (MLX, Apple Silicon) |
| **Accuracy** | **99.78 %** | 95.61 % | 94.33 % |
| **Macro-F1** | **0.9978** | 0.9543 | 0.9434 |
| Latency, single request | **0.59 s** | 1.62 s | 6.42 s |
| Success at 3 parallel requests | **3 / 3** | 3 / 3 | 2 / 3 |
| Est. cost per month, 3,000 tickets | **€0.98** API | €5.14 API | €10.40 local |

- Accuracy and macro-F1 come from the 1,800-ticket acceptance test with prompt
  version V3.
- Latency, parallel success and cost come from a separate load test with six
  single-ticket requests per model — preliminary results based on a limited sample size.
- The local model has no API bill, but its €10.40 is €0.40 of electricity plus
  a €10 share of the hardware. All cost figures are estimates.
- Model IDs, the cost derivation and a cross-check against recorded live
  requests are in [docs/benchmarks.md](docs/benchmarks.md).

### Takeaway

Gemini 3.5 Flash-Lite offers the best overall balance of accuracy, latency and estimated operating costs, making it the default model.

Qwen3-4B provides a privacy-focused local alternative without external API costs, at the expense of higher latency, lower accuracy and hardware costs.

---

## Getting started

**Prerequisites:** Python 3.11 or newer, and an API key for Gemini or OpenAI.

**1 — Install**

```bash
git clone https://github.com/kristina-krauberger/genai-ticket-classifier.git
cd genai-ticket-classifier
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r backend/requirements.txt
```

**2 — Add API keys**

```bash
cp backend/.env.example backend/.env
```

Fill in `GEMINI_API_KEY`, `OPENAI_API_KEY`, or both. `backend/.env` is
Git-ignored — never commit it.

**3 — Start the services**

Each in its own terminal, with the virtual environment activated:

| Service | Command | URL |
|---|---|---|
| Backend API | `python backend/app.py` | `127.0.0.1:8001` |
| Shoply frontend | `cd frontend && python3 -m http.server 8000` | `127.0.0.1:8000` |
| Streamlit dashboards | `python -m streamlit run backend/ui/app.py` | `127.0.0.1:8501` |

The backend accepts frontend ports 8000, 5173 and 8015 by default; override
with `FRONTEND_ORIGINS`, the API port with `BACKEND_PORT`. The Streamlit app
has three pages: Evaluation, Observation and LLM Configuration.

That is enough to classify tickets. The dataset is only needed to run the
evaluation — see [Dataset](#dataset). Running the model locally and the UMAP
chart are optional extras, documented in
[docs/optional-setup.md](docs/optional-setup.md).

---

## API Reference

Base URL `http://127.0.0.1:8001`.

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/providers` | Provider IDs, labels, configuration status and the default; never returns keys |
| `POST` | `/classify` | `{"text": "..."}` plus optional `"provider"` — `gemini`, `openai` or `local`; classifies and stores the ticket |
| `GET` | `/cases` | All saved tickets, newest first; an empty database returns `[]` |
| `GET` | `/case/<ticket_id>` | One saved ticket |
| `POST` | `/review` | Records a human decision; writes review feedback to CSV and the ticket to SQLite |

---

## Dataset

Built from the Bitext customer support dataset. Prepare it once before running
an evaluation:

```bash
python backend/data/prepare_data.py
```

Downloads and SHA-256-verifies the pinned source CSV, then writes
`data/processed/`. Repeated runs verify the source and skip unchanged output.
`data/` stays outside Git, and this is a setup step — not something the API
does per request.

Preparation excludes CANCEL and SUBSCRIPTION, removes template placeholders and
deduplicates messages before splitting. Nine labels remain: 18,291 training,
1,800 validation and 1,800 test messages, 200 per label in each evaluation
split. All providers use the same nine labels. See
[dataset preparation details](backend/docs/dataset_comparison.md).

---

## Evaluation

`backend/evaluation/` measures the classifier against the prepared Bitext splits. It
imports the backend directly — no API, database or frontend — and never
modifies backend files or the dataset. Run `python backend/data/prepare_data.py`
first; the evaluation reads `data/processed/` and nothing else.

The **dataset labels are the ground truth**. Predictions use the exact
Bitext labels. Existing cases keep their saved categories, and legacy labels
without an exact match have no dataset label. Correct a legacy case to one
of the nine labels when submitting a new human review.

Three modes, each drawing a fixed sample with `random_state=42`, so every run
and every machine measures exactly the same tickets:

| Mode | Source | Sample | Purpose |
|---|---|---|---|
| `smoke` | `validation.csv` | 5 per label | does the measurement run? |
| `validation` | `validation.csv` | 20 per label | compare prompts |
| `final` | `test.csv` | all (200 per label) | independent acceptance |

```bash
python -m backend.evaluation.evaluate                     # smoke, rule baseline
python -m backend.evaluation.evaluate --mode validation
python -m backend.evaluation.evaluate --mode final
python -m backend.evaluation.evaluate --provider gemini-v1 --mode validation
python -m backend.evaluation.evaluate --provider openai-v1 --mode validation
(cd backend && python -m streamlit run evaluation/dashboard.py)   # 127.0.0.1:8501
```

Gemini and OpenAI reuse their backend adapters and the shared system prompts
in `backend/llms/prompts.py`. V1 uses identical instructions for Gemini and OpenAI.
V2 and V3 are empty placeholders for future prompts; selecting either raises a
not-configured error before any provider call. The dashboard shows a prompt-entry
message and disables execution for those empty versions.
V1 and local rules can still use Smoke, Validation, and Final. Select a version with
`--provider gemini-v1` through `gemini-v3`, or `openai-v1` through `openai-v3`.
Set the matching `GEMINI_API_KEY` or `OPENAI_API_KEY` in the process environment
or `backend/.env`. A final run makes 1,800 requests to the selected provider.

Each combination of mode, provider, and prompt version writes its own CSV,
including the version used. The rules still write `results/evaluation/01_smoke_v0.csv`. Those are runtime artefacts, are
git-ignored and must not be committed, so run the evaluation once yourself
before opening the dashboard. A provider call that fails is recorded as an error
and counted as wrong; it does **not** fall back to the rule baseline, because a
mixed result would not be measurable.

Generate new results after switching to the nine-label classifier so
comparisons use the same taxonomy. See [evaluation details](backend/docs/evaluation.md)
for the method and metrics.

### Running an evaluation

```bash
# Evaluation: 45 tickets, no provider call, just checks the setup
python -m backend.evaluation.evaluate --mode smoke

# Compare prompt versions on 180 validation tickets
python -m backend.evaluation.evaluate --provider gemini-v2 --mode validation

# Acceptance test on 1,800 test tickets — 1,800 provider requests
python -m backend.evaluation.evaluate --provider gemini-v3 --mode final
```

`--mode` is `smoke`, `validation` or `final`. `--provider` is `baseline` for
the rule baseline, or a model with its prompt version: `gemini-v1` … `v3`,
`openai-gpt41-v1` … `v3`, `local-qwen3-v1` … `v3`. Results land in `results/`,
which is Git-ignored — run an evaluation once before opening the Evaluation
page, otherwise it has nothing to show.

### Prompt versions

Each model was measured against three prompt versions on the 180-ticket
validation set. Accuracy:

| | V1 | V2 | V3 |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | 94.44 % | 99.44 % | 99.44 % |
| GPT-4.1 | 88.33 % | 99.44 % | 98.89 % |
| Qwen3-4B | 82.78 % | 90.56 % | 88.89 % |

- **V1** states the task, the nine labels and the JSON output format, with the
  shared category descriptions.
- **V2** keeps the same instruction text but replaces the category descriptions
  with definitions written against the wording of the dataset.
- **V3** restructures the instructions into sections — labels, rules, output,
  confidence — and defines explicit confidence bands. It uses the same category
  definitions as V2.

**V2 delivers the largest improvement for all three models**, between 5 and 11
percentage points. The gain comes entirely from the sharper label definitions,
since V1 and V2 share the same instruction text.

V3 introduces a more structured prompt and an explicit confidence scale, but
does not improve validation accuracy over V2. It was still chosen for the
acceptance test because the confidence bands match the human review threshold.

## Tests

Run isolated tests with `python3 -m unittest discover -s backend/tests -v`.
Cases are stored in `results/cases.sqlite` and review feedback in
`results/reviews.csv` by default; these runtime files must not be committed.
By default classification uses the keyword baseline. Set `LLM_PROVIDER=gemini`
or `LLM_PROVIDER=openai` in the backend process environment to use a cloud
provider. Gemini reads `GEMINI_API_KEY` and `GEMINI_MODEL` (default
`gemini-3.1-flash-lite`); OpenAI reads `OPENAI_API_KEY` and `OPENAI_MODEL`
(default `gpt-4.1-mini`). Deployment supplies these settings at runtime;
keep real keys out of source control and the frontend. OpenAI's key is read
only from the process environment. See
[optional LLM integration](backend/docs/llm_integration.md) for additional Gemini settings.
When `provider` is omitted, the deployment default and existing local fallback
behavior are retained. An explicit provider applies only to that request: it
never changes other users' selections or the server environment. Explicit cloud
selection returns HTTP 503 (`provider_not_configured`) when the key is missing,
or HTTP 502 (`provider_unavailable`) if the call fails; no case is saved and no
other provider is substituted. Invalid selections return HTTP 400.
Successful cases include `requested_provider`, actual `provider`, `fallback_used`
and `model_version`; these fields are persisted. Older stored cases may lack the
new fields. `baseline` means local keyword rules, not a local LLM.

For a future frontend selector, fetch `GET /providers`, display the labels, and
send the selected ID in each `POST /classify`. `configured` only indicates that
a key is present, not that it is valid or the service is reachable. Keep API keys
and model settings on the server. Only `text` and optional `provider` are
accepted in classification requests; other fields return HTTP 400
(`unsupported_fields`). The deployment owner controls model names, credentials,
timeout and categories through the server environment. There is no API to change
these settings or prompts. See the [model and prompt reference](backend/docs/llm_integration.md).
This contract is implemented only in the
backend development copy: frontend controls and deployment gateway routing for
`/providers` still need separate integration before public use.
The automated tests simulate cloud responses and do not validate live API access.
The `Backend` branch is for development; push, open a PR, test/review and merge
into `main` for the existing deployment workflow. This checkout is not live.

The evaluation dashboard shows the rule baseline and explicit Gemini/OpenAI
V1–V3 entries. The duplicate Gemini Standard option is omitted.

## Shoply frontend

Main serves its frontend from `frontend/` and routes live requests through
`/api`. Local previews can set `apiBaseUrl` in their runtime configuration.
The Human Review correction menu sends the exact nine Bitext labels.

**AI Operations** next to **Reload** opens the evaluation dashboard in a new tab.
On `localhost` or `127.0.0.1`, it automatically uses `http://127.0.0.1:8501`;
on the deployed site, it uses the same site’s `/evaluation/` route. No config
edit is needed when switching between those environments. Start the local
evaluation service separately with `python -m streamlit run evaluation/dashboard.py`.
Optional `evaluationUrl` runtime configuration overrides the default for custom
setups; an empty string hides the link.

## Downloaded development starter

When using the shared backend during frontend development, keep the downloaded
`developer_client.py` in the project root. Git ignores that local file; do not
force-add it or commit access tokens. Follow the team setup guide for the local
connection workflow. Updating this ignore rule does not change the backend or
deploy the frontend.

## Use the deployed backend while developing the frontend

Use the ticket system's **Project Links → Set up local testing** guide.
Download the latest `developer_client.py` into your frontend checkout's root
and create your own one-hour access token. With the updated frontend runtime
configuration in place, run:

```sh
python3 developer_client.py --frontend public --port 8015
```

For a checkout whose website folder is named `frontend`, use `--frontend frontend`.
Paste the token at the hidden prompt, then open the printed local URL. The
starter supplies the API address automatically through `runtime-config.js`;
there is no manual edit to `app.js`. This requires a frontend checkout that includes `runtime-config.js`;
update your frontend branch before using this workflow.

The usual startup remains unchanged. This separate testing command connects
the local frontend to the deployed backend; you do not start a local backend.
API keys stay on the server and the token stays in the starter process. Requests
use shared live cases, including review changes. Use fictional messages.
Stop with Control-C. If the token expires, create another and restart.
If the port is busy, choose another with `--port`; the API address follows it.
Do not commit the downloaded starter or access tokens.

## Case timestamps, database metadata and filters

The development backend adds `created_at`, `updated_at`, `category`, `status`
and `confidence` columns to the existing SQLite `cases` table. On startup,
the migration runs transactionally and can be repeated. Existing JSON payloads
and ticket IDs are preserved; category/status/confidence are extracted from them.
Invalid legacy JSON aborts and rolls back the migration rather than deleting data.
Before deploying this migration, take a consistent SQLite backup. No deployment
or production migration is performed by this source change.

New cases receive UTC ISO-8601 timestamps. Reviews preserve `created_at`, update
`updated_at` and synchronize category/status columns with the JSON payload.
Legacy cases have unknown timestamps (`null` in API responses); reviewing one
sets only its update time. Historical creation dates are never invented.

`GET /cases` still returns a JSON array, now ordered by creation time descending.
Legacy cases with unknown dates come last, ordered by their existing row IDs.
Equal creation times use row IDs as a stable tie-breaker. Review updates no longer
replace database rows or reorder them by creation time.

Optional exact-match filters can be combined:

```text
GET /cases?status=reviewed&category=CONTACT
```

Statuses are `classified`, `human_review` or `reviewed`. Categories match exactly;
unmatched categories return an empty list. Empty categories, repeated parameters
and unsupported parameters return 400. Filters use SQL parameters; category,
status and creation time have indexes. Detail, list and classify responses expose
both timestamps. The review response keeps its existing contract; reload the case
to obtain its updated timestamps.

These filters are implemented in the development API only. The deployed gateway
and downloaded local-testing proxy currently reject query parameters and have not
been changed. No frontend controls or production changes are included here.


### Evaluation selection

Choose the test and dataset, then the prompt version and classification method:

- Smoke: 45 tickets sampled from validation.csv.
- Prompt validation: 180 tickets sampled from validation.csv.
- Final acceptance: all 1,800 held-out tickets from test.csv.

The sidebar shows the source filename and actual ticket count before execution.
Each test can use V1, V2 or V3 with Gemini or OpenAI. Empty prompts show a reminder,
disable execution and display no results. Local rules skip prompt selection.
Test selection keeps the established dataset sizes and result filenames, so existing
results remain available without mixing test datasets. Changing controls does not run
an evaluation; only the run button starts it.


### Evaluation rate-limit handling

The application and evaluations share the same provider retry helper (at most two
retries). App requests retain their short request-timeout budget. Evaluations use
`EVALUATION_RETRY_BUDGET_SECONDS=120` as the total per-ticket budget, while each
network attempt still uses `LLM_TIMEOUT_SECONDS`. Evaluations wait six seconds
between cloud tickets by default (`EVALUATION_REQUEST_INTERVAL_SECONDS=6`). These
evaluation settings can be set in the process environment or private backend .env.
Rules are not delayed. Provider Retry-After instructions are respected when they
fit the budget; exhausted quotas still fail immediately. Failures remain explicit
in each result's error field, never replaced with local-rule predictions. Pacing
is per evaluation process, not an account-wide quota guarantee. Avoid concurrent
runs using the same provider key. Existing result files are not changed by this.


### Evaluation batching

Dashboard and CLI now send cloud evaluation tickets in batches. The dashboard
checkbox switches between batch runs/results and the existing single-ticket runs.
The application API continues to classify one ticket per request.

Shared settings: `backend/evaluation/config.py`, with separate Gemini and OpenAI model
profiles. No fixed ticket-count cap by default; a conservative 16,000 input
budget, 128 output tokens per ticket plus envelope overhead, and a context reserve.
Packing uses UTF-8 bytes plus overhead as a conservative sizing estimate, **not an
exact token count**. It does not attempt to fill the model's entire context window.
Unknown models require an explicit profile. Provider rate limits depend on the
account and are separate from context limits; batching does not remove quotas.

Only ticket text and generated IDs are sent; expected labels remain local.
Responses are matched by ID, and missing/duplicate/invalid or truncated responses
mark the entire affected batch as failed. No silent baseline fallback occurs.
Oversized tickets fail preflight before requests. Six-second pacing and the
existing retry budget apply between batches rather than between tickets.

Batch CSV names end in `_batch_v1.csv`; existing single-ticket result files remain
intact. Repeating the same batch/provider/prompt/test combination overwrites its
batch file. Batch context can affect predictions, so compare results separately.
V2/V3 remain blocked until prompts exist. Live smoke verification used three requests per provider: OpenAI completed all
45 tickets; Gemini was rate-limited. Generated results are not committed.

Model-limit sources: [OpenAI GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini)
and [Gemini 3.1 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite).

The batch dashboard reports processed-ticket percentage, planned batches, actual
HTTP attempts (including retries), and failed-ticket count. 100% processed does
not mean 100% correct or successful. The latest run summary persists in the
browser session; it is separate from Accuracy and Macro-F1.

Evaluation retry timing is centralized in backend/evaluation/config.py: the default total
retry budget is now 300 seconds per request/batch, with six seconds between
requests/batches. Environment overrides still take precedence. Interactive app
timeouts are unchanged. Provider-directed waits are honored within that budget;
longer waits report their duration and budget. This does not increase provider
quotas and still permits at most two retries.


Provider observations: Gemini model metadata is queried once per evaluation and
can reduce the configured input/output ceilings. If unavailable, the UI explicitly
labels the configured fallback. OpenAI's model metadata did not expose context
limits in our probe, so its documented profile remains necessary. Successful and
failed generation responses supply rate-limit headers when available; the next
batch waits for an advertised request/token reset if remaining capacity is too
small. Waits exceeding the evaluation budget are reported without sending that
batch. Headers are snapshots, not reservations, and concurrent clients can consume
the same quota. Missing headers are treated as unknown, never unlimited.

Batch count is now determined by text size and output reserve, without a fixed
20-ticket ceiling. UTF-8 sizing remains conservative and is not exact token
counting; Gemini countTokens is supported but not invoked by this implementation.
Metadata requests are counted separately from generation requests and retries.
Only metadata lookups were made while verifying this update, not new model runs.

Batch generation has a separate 60-second network timeout (override with
EVALUATION_BATCH_TIMEOUT_SECONDS); the normal app timeout stays unchanged.
Connection, timeout and invalid-response failures are reported separately.
Runs with only failed requests show unavailable quality metrics rather than
zero Accuracy/F1, and remain inspectable in the error table. Existing CSVs are
not changed. Provider quotas still apply and cannot be increased by this code.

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
