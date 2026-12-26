# Automated PDF Invoice & Receipt Processor

Extracts structured line items and totals from PDF/text invoices in `dropzone/`, verifies `subtotal + tax == total`, flags duplicate invoice numbers and high-value approvals (`>= $1,000`), and exports accounting-ready CSV & JSON artifacts.

```bash
pip install -e ".[dev]"
pytest -v
invoice-process --input-dir dropzone --dry-run
```
