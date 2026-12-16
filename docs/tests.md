# Tests

```bash
python -m unittest discover -s backend/tests -v
```

242 tests in `backend/tests/`, 36 files. Last run: **235 pass, 7 fail.**

## What is covered

- Input and output validation: empty text, the 4,000-character limit, unknown
  labels, malformed confidence values, unsupported request fields
- The classification API and its error codes — 400, 502, 503
- Case storage, the human review flow and review feedback
- The model priority chain and fallback behaviour
- Prompt rendering per version, and parity between models
- The evaluation pipeline: sampling, batching, rate-limit handling, retries
- Streamlit page smoke tests

## Mocked providers

35 of the 36 test files mock the provider call. They verify how the backend
handles a reply — a valid one, a malformed one, a timeout, a rate limit — not
that a live API call works. A green suite says nothing about whether your
`GEMINI_API_KEY` is valid or the service is reachable. Use `GET /health` and
`GET /providers` for that.

## The seven that fail on a fresh checkout

They are not broken. They assume the fully configured environment of the
original team project.

**Four in `test_classification_priority.py`** — the fallback chain has eight
entries and every one reports `local model not installed` or
`<provider> not configured`, so the chain finds nothing to fall back to:

- `test_primary_success_does_not_request_other_models`
- `test_connected_cloud_model_is_allowed_in_priority`
- `test_one_local_primary_then_a_second_local_fallback`
- `test_three_provider_lanes_overlap_but_models_in_each_lane_are_serial`

To run them: install the local model (see
[optional setup](optional-setup.md)) and export `GEMINI_API_KEY` and
`OPENAI_API_KEY` into the test process.

**Three about the LLM Configuration evidence** — they expect V3 acceptance-test
CSVs for all eight models the original project measured, and verify each
baseline figure against its CSV:

- `test_llm_configuration_has_native_sidebar_and_eight_model_charts`
- `test_all_eight_v3_accuracy_counts_are_real_and_match_snapshot`
- `test_only_two_existing_charts_with_evidence_in_same_plots`

This repository ships results for three models, so one of the eight verifies
against a CSV (`gemini-3.5-flash-lite`) and seven fall back to the stored
snapshot. Running the missing five would mean five more acceptance tests at
1,800 paid requests each.
