# Automated PDF Invoice & Receipt Processor

**Status:** working prototype. CI runs the test suite and the processor on every push.

## Problem
Accounts teams retype invoice totals by hand, and duplicate invoices and unusually large approvals are easy to miss.

## Solution
Extract line items and totals from PDF or text invoices in `dropzone/`, check that `subtotal + tax == total`, flag duplicate invoice numbers and approvals of $1,000 or more, and export CSV and JSON.

## Stack
Python 3.12, pytest, GitHub Actions. An LLM is used for extraction, via an OpenRouter-compatible endpoint.

## Setup
```bash
pip install -e ".[dev]"
pytest -v
invoice-process --input-dir dropzone --dry-run
```
Set `LLM_API_KEY`, `LLM_BASE_URL` and `LLM_MODEL` as environment variables. Never commit them.

## Demo
1. Place the sample invoices in `dropzone/`. Use fake data only, with one duplicate invoice number and one invoice of $1,000 or more.
2. Run `invoice-process --input-dir dropzone`.
3. Open `output/invoices.csv` and `output/invoices.json`. Check that the duplicate and high-value flags appear.

*Video or screenshots: to be added.*

## Testing
| Check | Result |
|---|---|
| `pytest -v` (GitHub Actions, Python 3.12) | ✅ 2 passed in 0.24s |
| Tests covered | Math mismatch and duplicate flagging; clean low-value invoice approved |
| CI processor run | ✅ Processed 1 invoice, wrote `output/invoices.csv` |

Only two tests exist, both on the reconciliation logic. Extraction is not covered by automated tests.

## CI
GitHub Actions runs on each push: install, `pytest -v`, then the processor. Last run: all steps green, 11 seconds.

## Limitations
- Only two unit tests, covering the reconciliation logic. Extraction accuracy is not measured against a labelled invoice set.
- Accuracy depends on the LLM. Extraction is not verified against a human-checked dataset.
- Works best on text-based PDFs and clean layouts. Scanned images, handwriting and unusual formats may fail or extract incorrectly.
- Duplicate detection relies on invoice numbers being present and unique.
- The $1,000 threshold is fixed in code.
- Not for real financial decisions without human review. Use test data only.
- Node.js 20 actions in the workflow are deprecated and will need updating.

## Next
Add extraction tests on sample PDFs, make the threshold a setting, and add an error handler.
