# Optional components

Neither of these is in `backend/requirements.txt`. Both are large installs, and
the application runs without them.

## Local Qwen3-4B model

Lets the classifier run entirely on the machine, with no request to a cloud
provider. **Apple Silicon only** — it uses Apple's MLX framework.

```bash
python -m pip install mlx-lm
python -m backend.llms.local.runtime        # 127.0.0.1:18642
```

The port can be changed with `LOCAL_LLM_PORT`, the model with
`LOCAL_LLM_MODEL` and the endpoint with `LOCAL_LLM_ENDPOINT`; see
`backend/.env.example`. The server entry point is
`backend/llms/local/runtime.py`.

Without it, `local` is unavailable as a provider and the cloud models handle
everything. For how the local model compares, see
[Models Compared](../README.md#models-compared) and
[benchmark details](benchmarks.md).

## UMAP projection

Affects one chart on the LLM Configuration page.

```bash
python -m pip install umap-learn
```

Without it the chart falls back to PCA, which is a working projection — the
fallback is built in and never fails the page
(`backend/llm_usage_comparison/phase_projection.py`).
