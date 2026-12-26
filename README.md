# Automated PDF Invoice & Receipt Processor

**Status:** working prototype. CI runs the processor on sample invoices on every push.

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

## CI
GitHub Actions job "Process Invoices" runs on each push. Last successful run: 11 seconds, all steps green.

## Testing
- Automated tests: run `pytest -v`. *Result to be added after the local run.*
- CI: the processor ran end to end and wrote `output/invoices.csv`.

## Limitations
- Accuracy depends on the LLM. Extraction is not verified against a human-checked dataset.
- Works best on text-based PDFs and clean layouts. Scanned images, handwriting and unusual formats may fail or extract incorrectly.
- Duplicate detection relies on invoice numbers being present and unique.
- The $1,000 threshold is fixed in code.
- Not for real financial decisions without human review. Use test data only.
- Node.js 20 actions in the workflow are deprecated and will need updating.

## Next
Replace the threshold with a setting, add a scanned-PDF test case and an error handler.
