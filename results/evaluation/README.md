# Evaluation results — data notice

**These CSV files contain modified data from the Bitext customer support
dataset and are published under the Community Data License Agreement –
Sharing, Version 1.0 (CDLA-Sharing-1.0).**

- Original dataset: [bitext/Bitext-customer-support-llm-chatbot-training-dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset)
- Data provider: Bitext Innovations
- Licence text: [`LICENSES/CDLA-Sharing-1.0.txt`](../../LICENSES/CDLA-Sharing-1.0.txt),
  also at <https://cdla.dev/sharing-1-0/>

This notice satisfies § 3.1(b) and § 3.1(c) of that agreement. The licence
covers **these data files only** — the application code in this repository is
licensed separately, see the repository root.

## How the files were changed

Produced by `backend/data/prepare_data.py` and
`backend/evaluation/evaluate.py` from the raw Bitext CSV.

**Rows removed**

- The categories CANCEL and SUBSCRIPTION
- Repeated messages, compared by a simplified text key
- Everything outside the drawn sample — 45, 180 or 1,800 tickets, drawn with
  seed 42

**Text changed**

- `{{placeholders}}` such as `{{Order Number}}` were cut out of the message
  text. Original wording, typos and phrasing are otherwise unchanged.

**Columns renamed and added**

| Column | Origin |
|---|---|
| `text` | the raw `instruction` column, placeholders removed |
| `expected` | the raw `category` column |
| `ticket_nr` | added: position within the evaluation run |
| `ticket_id` | added: row number in the raw file, e.g. `BT-00001` |
| `predicted` | added: the category the model returned |
| `confidence` | added: the model's own confidence score |
| `model_version`, `prompt_version` | added: which model and prompt produced the row |
| `correct` | added: whether `predicted` equals `expected` |
| `error` | added: the error, if the provider call failed |

## File names

`<mode>_<model>_<prompt version>_batch_v1.csv` — for example
`03_final_gemini_v3_batch_v1.csv` is the acceptance test with Gemini 3.5
Flash-Lite and prompt version V3.
