# LLM-based ticket classification

Checked against the code on 2026-12-17.

`GET /providers` lists the available provider IDs, display labels,
configuration status and the server default. The frontend can send
`{"text": "...", "provider": "gemini"}` to `POST /classify`. The provider IDs
are `openai`, `gemini` and `local` (`PROVIDERS` in
[`backend/api/app.py`](../api/app.py)). Keys are never returned to the
frontend. Configuration status indicates key presence only, not live API
availability.

`local` runs a quantized model through MLX on Apple Silicon, so it is a real
local LLM, not a keyword classifier. The keyword baseline exists only in the
evaluation pipeline, in
[`backend/evaluation/baseline.py`](../evaluation/baseline.py).

## How it works

1. Frontend sends a ticket and an optional provider to `POST /classify`.
2. Backend validates the fields. An explicit provider applies to this ticket
   only; otherwise the model priority chain decides. No global setting changes.
3. The selected adapter receives the ticket, the allowed categories and — for
   the cloud providers — a server-only key. Its response must contain an
   allowed category and a confidence value.
4. Backend stores successful results in SQLite. The response includes
   `requested_provider`, the actual `provider`, `fallback_used` and
   `model_version`. Low-confidence predictions go to Human Review. A human must
   confirm replies.
5. An explicit cloud choice returns HTTP 503 (`provider_not_configured`) if its
   key is absent, or HTTP 502 (`provider_unavailable`) if classification fails,
   without saving a case or silently switching provider. Invalid choices return
   HTTP 400. Requests that omit `provider` walk the priority chain and skip
   models that are uninstalled, unconfigured or failing.

The priority chain is persisted per installation
([`backend/llms/classification_priority.py`](../llms/classification_priority.py)).
Its default order is the selected local model, the remaining local models,
then the configured cloud models.

No ticket data is sent to Gemini or OpenAI unless the request or the priority
chain selects them. **The Gemini API free tier may use customer submissions for
improving Google's services**; use fictitious or sanitized tickets for testing
and review Google's terms before submitting real customer data. Free quotas and
model availability vary.

## Configuration

Configuration is read from environment variables in the backend **process**.
Do not put secrets into the Git repository or frontend JavaScript.

The deployment owner controls the deployed model names, credentials, timeouts
and categories. `POST /classify` accepts `text` and the optional `provider`,
`local_model` and `cloud_model` fields; any other field returns HTTP 400
`unsupported_fields` before a provider call or a saved case. There is no
endpoint to edit API keys or prompts. The provider catalog does not disclose
keys.

The defaults below describe the source code, not a guarantee of an active
production configuration. Environment values override them.

| Variable | Purpose | Default |
|---|---|---|
| `LLM_PROVIDER` | Server default: `openai`, `gemini` or `local` | `local` |
| `OPENAI_API_KEY` | Server-only OpenAI API key | unset |
| `OPENAI_MODEL` | OpenAI model identifier | `gpt-4.1-mini` |
| `GEMINI_API_KEY` | Server-only Gemini API key | unset |
| `GEMINI_MODEL` | Google AI model identifier | `gemini-3.5-flash-lite` |
| `LOCAL_LLM_MODEL` | Local MLX model identifier | `mlx-community/Qwen3-4B-Instruct-2507-4bit` |
| `LLM_TIMEOUT_SECONDS` | Maximum cloud request duration | `8` |
| `LOCAL_LLM_TIMEOUT_SECONDS` | Maximum local request duration | `30` |
| `LLM_CATEGORIES` | Optional comma-separated assertion of the complete label set | all nine |

The registered models and their defaults live in
[`backend/llms/models.json`](../llms/models.json).

The classifier uses `ACCOUNT`, `ORDER`, `INVOICE`, `CONTACT`, `PAYMENT`,
`FEEDBACK`, `REFUND`, `DELIVERY` and `SHIPPING`. If an environment has an older
category override, remove it or replace it with all nine exact labels. Existing
case records keep their original categories.

For local development without cloud credentials, use the local model or the
offline test suite. Live cloud calls require server-side credentials in the
environment where the backend is running.

For Gemini, this sends the ticket text to Google's `generateContent` API using
a server-side `x-goog-api-key` header, not a client-side key. The request uses
JSON-only output, a small output limit and temperature zero (this does not
guarantee identical results). User text is treated as untrusted input, not as
system instructions. For debugging, logs record the error *type*, not the
ticket contents or the API key.

## Models and prompts

| Provider | Code default model | Request format | Generation settings |
|---|---|---|---|
| Local | `mlx-community/Qwen3-4B-Instruct-2507-4bit` | MLX HTTP endpoint, OpenAI-compatible | Temperature 0, JSON object output |
| OpenAI | `gpt-4.1-mini` | Chat Completions, system instructions plus a separate user message | Temperature 0, 256 maximum completion tokens, JSON object output |
| Gemini | `gemini-3.5-flash-lite` | `generateContent`, system instruction plus a separate user message | Temperature 0, 256 maximum output tokens, JSON MIME type |

These model names are implementation defaults, not a claim about free-tier
eligibility, cost or model quality. Selecting a provider uses its
server-configured model.

Both cloud adapters send the support message separately as a JSON object with a
`ticket` field. All adapters ask for exactly one allowed category and a numeric
confidence between 0 and 1, and prohibit repeating the customer's text or
personal data. The backend independently validates the returned label and
confidence. Confidence is a model estimate, not calibrated accuracy.

All providers load the selected system prompt from
[`backend/llms/prompts.py`](../llms/prompts.py). Runtime classification uses
`DEFAULT_PROMPT_VERSION`, which is **V3**. Evaluation can select V1, V2 or V3
for any provider. All versions receive the same canonical labels and category
guidance from [`backend/core/categories.py`](../core/categories.py).

## Acceptance tests

Run from the repository root:

```bash
python3 -m unittest discover -s backend/tests -v
```

The test suite uses **mocked Gemini, OpenAI and local responses**, so it
requires no network, billing or credentials. It verifies the API contract, the
nine-label set, response validation, persistence, fallback, provider selection
and isolation between requests. Offline tests do not demonstrate remote model
quality; see [`docs/benchmarks.md`](../../docs/benchmarks.md) for the measured
results.

Each provider's `confidence` field is model-reported and **not a calibrated
probability**; use Human Review especially for uncertain or consequential
cases.
