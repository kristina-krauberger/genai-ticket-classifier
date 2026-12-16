# Benchmark details

Supporting detail for the *Models Compared* table in the main
[README](../README.md). Two separate measurements are reported there; this file
records how each was produced and where they disagree.

## Models

| Model | Provider | Model ID |
|---|---|---|
| Gemini 3.5 Flash-Lite | Google | `gemini-3.5-flash-lite` |
| GPT-4.1 | OpenAI | `gpt-4.1` |
| Qwen3-4B Instruct | local, MLX | `mlx-community/Qwen3-4B-Instruct-2507-4bit` |

## Measurement 1 — classification quality

1,800 tickets from the held-out Bitext test split, prompt version V3, batch
evaluation (roughly 20 tickets per request). Produces accuracy and macro-F1.
Reproduce with `python -m backend.evaluation.evaluate --mode final`.

## Measurement 2 — operational performance

A load test on 27 November 2026: six requests per model, at concurrency levels
1, 2 and 3, **one ticket per request** — the way the application calls the
model in production. Produces single-request latency, parallel success rate and
the monthly cost estimate.

Six requests per model is an orientation, not a benchmark. The raw load-test
data is not part of this repository; the figures come from the project
documentation. The code that runs this test is
`backend/llm_usage_comparison/concurrency_benchmark.py`.

Reported cost per month at 3,000 tickets:

| Model | Estimate | Composition |
|---|---|---|
| Gemini 3.5 Flash-Lite | €0.98 | API |
| GPT-4.1 | €5.14 | API |
| Qwen3-4B Instruct | €10.40 | €0.40 electricity + €10 hardware share |

The electricity figure rests on a configurable 30 W device assumption, not on
telemetry — see `backend/ui/README.md`. There is no hardware price in the
repository either; the €10 share comes from the project documentation.

## Reconciling the estimates against recorded requests

The application records every live request in
`results/llm_configuration_results/history.sqlite3`. Eleven Gemini requests
recorded during later testing allow a partial cross-check. There are no
recorded requests for GPT-4.1 or Qwen3-4B, so only Gemini can be checked.

### Latency

| | Value |
|---|---|
| Load test, 27 Nov 2026 | 0.59 s |
| Recorded requests, median (n = 11) | 0.85 s |
| Recorded requests, mean (n = 11) | 2.59 s |
| Recorded requests, range | 0.48 s – 8.00 s |

The median agrees with the load test. The mean does not, because three of the
eleven responses took between 5 and 8 seconds. Latency against a cloud API
depends on network and provider load; the median is the representative figure
and the spread is real. The README quotes the load-test value.

### Cost

The same eleven requests measured **536 input and 15 output tokens per
ticket**. At the prices stored in `backend/observation/config.json` — Gemini
3.5 Flash-Lite, $0.30 per million input tokens and $2.50 per million output
tokens, checked 17 November 2026:

```
536 × $0.30 / 1,000,000  =  $0.0001608   input
 15 × $2.50 / 1,000,000  =  $0.0000375   output
                            -----------
                            $0.000199    per ticket
```

That is **$0.60 per month** at 3,000 tickets, or **$7.16 per year** at 36,000
classifications.

### The discrepancy

| Source | Per month, 3,000 tickets | Per year |
|---|---|---|
| Project estimate (README) | €0.98 | €11.76 |
| Recomputed from measured tokens | $0.60 | $7.16 |

**This discrepancy is unresolved.** The two figures differ by roughly a factor
of 1.8 and are not reconciled here. The project estimate is marked as an
estimate in its source and its token assumptions are not documented; the
recomputed figure follows from measured token usage and the stored price list,
but rests on eleven requests.

The two are left in their original currencies rather than converted, because
the price lists are published in USD and the project estimate was made in EUR.
At any plausible exchange rate the gap remains.

Both figures are **API cost only**. Infrastructure, human review effort and
maintenance are not included in either.
