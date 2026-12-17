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

## Contents

| Project Overview | Technical Reference |
|---|---|
| [Project context](#project-context) | [Getting started](#getting-started) |
| [How It Works](#how-it-works) | [API Reference](#api-reference) |
| [Models Compared](#models-compared) | [Dataset & Data Preparation](#dataset--data-preparation) |
| [Evaluation](#evaluation) | [Tech Stack](#tech-stack) |
| [Tests](#tests) | [Core Project Structure](#core-project-structure) |
| [Observability & Monitoring](#observability--monitoring) | [Roadmap](#roadmap) |
| | [License](#license) |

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

![Nine cards, one per support category, each with an icon and an example customer request: ACCOUNT — How can I reset my password? CONTACT — Can I speak to an agent? DELIVERY — How long will delivery take? FEEDBACK — Where can I leave a review? INVOICE — Can I get a copy of my invoice? ORDER — Where is my order? PAYMENT — Why was my payment declined? REFUND — When will I get my money back? SHIPPING — Can I change my delivery address? The DELIVERY, ORDER and SHIPPING cards are framed to mark them as the overlapping group](docs/images/support-categories.png)

*The nine support categories with example customer requests. Delivery, Order
and Shipping are highlighted because their semantic overlap required
particularly precise category definitions.*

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

```bash
./start.sh
```

Starts all three services, prints their URLs and stops them all again on
Ctrl+C. macOS and Linux. It installs nothing and never writes to your `.env`.

Or start them manually, each in its own terminal:

| Service | Command | URL |
|---|---|---|
| Backend API | `python backend/app.py` | `127.0.0.1:8001` |
| Shoply frontend | `cd frontend && python3 -m http.server 8000` | `127.0.0.1:8000` |
| Streamlit dashboards | `python -m streamlit run backend/ui/app.py` | `127.0.0.1:8501` |

The frontend serves both the customer chat and the support dashboard — see
[frontend notes](backend/docs/frontend.md) for the deployed setup. The
backend accepts frontend ports 8000, 5173 and 8015 by default; override with
`FRONTEND_ORIGINS`, the API port with `BACKEND_PORT`. The Streamlit app has
three pages: Evaluation, Observation and LLM Configuration.

That is enough to classify tickets. The dataset is only needed to run the
evaluation — see [Dataset](#dataset--data-preparation). Running the model locally and the UMAP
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

Case timestamps, the database migration and the `GET /cases` filters are
described in [case storage](backend/docs/api-cases.md).

---

## Dataset & Data Preparation

Based on the [Bitext customer support
dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset)
from Hugging Face.

**Preprocessing:**

- Removal of irrelevant categories (CANCEL and SUBSCRIPTION)
- Removal of template placeholders and duplicate messages
- Preservation of original wording and linguistic variations
- Separation into independent data splits

| Dataset | Samples |
|---|---:|
| Training split | 18,291 |
| Validation split | 1,800 |
| Test split | 1,800 |
| **Total** | **21,891** |

The validation and test sets contain 200 samples per category. No model
fine-tuning was performed.

**Prepare the dataset before running an evaluation:**

```bash
python backend/data/prepare_data.py
```

The download is SHA-256-verified against a pinned source, and `data/` stays
outside Git. See
[dataset preparation details](backend/docs/dataset_comparison.md).

**Licensing.** The dataset is published by Bitext under
[CDLA-Sharing-1.0](LICENSES/CDLA-Sharing-1.0.txt). The raw dataset is not part
of this repository; it is downloaded at setup. The evaluation results under
`results/evaluation/` do contain modified ticket text, so they are published
under that same licence — see their
[data notice](results/evaluation/README.md). The application code in this
repository is not covered by that licence; see [License](#license).

---

## Evaluation

A reusable pipeline that measures the classifier against the dataset labels as
ground truth. It imports the backend directly — no API, database or frontend —
and never modifies backend files or the dataset.

Three modes, each drawing a fixed sample with seed 42, so every run on every
machine measures the same tickets:

| Mode | Source | Sample | Purpose |
|---|---|---|---|
| `smoke` | `validation.csv` | 45 (5 per label) | does the measurement run at all? |
| `validation` | `validation.csv` | 180 (20 per label) | compare prompt versions |
| `final` | `test.csv` | 1,800 (200 per label) | independent acceptance test |

```bash
python -m backend.evaluation.evaluate --mode smoke
python -m backend.evaluation.evaluate --provider gemini-v2 --mode validation
python -m backend.evaluation.evaluate --provider gemini-v3 --mode final
```

`--provider` is `baseline` for the rule baseline, or a model with its prompt
version: `gemini-v1` … `v3`, `openai-gpt41-v1` … `v3`, `local-qwen3-v1` … `v3`.
The matching `GEMINI_API_KEY` or `OPENAI_API_KEY` has to be set. A `final` run
makes 1,800 requests to the selected provider.

**The results of the runs below are part of this repository**, so the
Evaluation dashboard has data to show right after cloning — no new API calls
needed. They are in `results/evaluation/`, under the dataset licence; see the
[data notice](results/evaluation/README.md). Databases, review feedback and
observation logs stay out of Git, and new runs overwrite nothing you need.

### Prompt versions

Accuracy per model on the 180-ticket validation set:

| | V1 | V2 | V3 |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | 94.44 % | 99.44 % | 99.44 % |
| GPT-4.1 | 88.33 % | 99.44 % | 98.89 % |
| Qwen3-4B | 82.78 % | 90.56 % | 88.89 % |

- **V1** — task, the nine labels and the JSON output format, with the shared
  category descriptions.
- **V2** — same instructions, but category definitions written against the
  actual wording of the dataset.
- **V3** — same definitions, restructured into sections and extended with
  explicit confidence bands.

**The sharper category definitions produced the entire gain**: V2 improves every
model by 5 to 11 percentage points, with instruction text identical to V1. V3
does not improve validation accuracy further — it was chosen for the acceptance
test because its confidence bands line up with the human review threshold.

![Two charts. Left: accuracy and macro-F1 of Gemini, GPT-4.1 and Qwen3-4B across prompt versions V1, V2 and V3 on 180 validation tickets, with every model rising sharply from V1 to V2. Right: accuracy and macro-F1 per model on the 1,800-ticket acceptance test against the target lines of 0.90 accuracy and 0.85 macro-F1, all three models above both targets](docs/images/evaluation-results.png)

*Prompt optimization across three LLMs (180 validation tickets) and final
classification performance against defined quality targets (1,800 independent
test tickets).*

See [evaluation details](backend/docs/evaluation.md) for the method and metrics.

---

## Tests

242 automated tests covering API endpoints, input and output validation, human
review, model fallback and the evaluation pipeline.

```bash
python -m unittest discover -s backend/tests -v
```

Seven tests require additional setup and do not pass on a fresh checkout. See
the [test documentation](docs/tests.md) for details.

---

## Observability & Monitoring

A dedicated Streamlit dashboard provides visibility into the performance and
operating costs of the AI system.

- **Performance monitoring:** request volume, errors and per-request response times.
- **Cost tracking:** estimated API costs based on measured token usage and
  model-specific pricing.
- **Request tracing:** provider, model, input, output and run ID.
- **LLM configuration:** model settings, request limits and load projections.

All observation data is stored locally and excluded from version control.

![Observation dashboard listing live classification requests in a table with timestamp, duration, model name and estimated cost per request, one row expanded to show its run ID and cost breakdown](docs/images/observability-dashboard.png)

*Live request monitoring with model information, response times and estimated
API costs.*

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Python 3.12, Flask |
| Classification | Gemini 3.5 Flash-Lite, GPT-4.1, Qwen3-4B via Apple MLX |
| Storage | SQLite |
| Frontend | HTML, CSS and JavaScript — no framework |
| Dashboards | Streamlit, Altair, Plotly |
| Data and evaluation | pandas, NumPy |
| Tests | unittest |

---

## Core Project Structure

```text
backend/
  api/            Flask routes
  core/           categories, validation, classification rules
  llms/           provider adapters, prompts, retry, local MLX runtime
  services/       classification with the model priority chain
  storage/        SQLite case store
  evaluation/     evaluation pipeline and the IHK figure
  observation/    request recording and the price list
  ui/             Streamlit pages
  data/           download, preprocessing, split preparation
  docs/           technical documentation
  tests/          automated unit tests
frontend/         Shoply: customer chat and support dashboard
docs/             benchmarks, optional setup, test notes, images
results/          evaluation CSVs (published) and runtime data (private)
LICENSES/         dataset licence
start.sh          starts all three services
```

See [backend layout](backend/docs/backend-layout.md) for the module-level
detail.

---

## Roadmap

- **Confidence calibration:** validate model confidence against actual
  classification accuracy and improve human review decisions.
- **RAG-powered customer support:** extend ticket classification with
  knowledge-based automated responses.
- **Business analytics:** identify recurring customer issues and category
  trends.
- **Extended benchmarking:** evaluate latency, scalability and operating costs
  with larger test samples.
- **Deployment optimization:** serve the frontend and API from a single origin.


---

## License

**Code:** All rights reserved. No permission is granted to modify,
redistribute or commercially use the source code without prior written consent
from the respective copyright holders.

**Evaluation data** under `results/evaluation/` —
[CDLA-Sharing-1.0](LICENSES/CDLA-Sharing-1.0.txt), derived from the Bitext
dataset; see the [data notice](results/evaluation/README.md).
