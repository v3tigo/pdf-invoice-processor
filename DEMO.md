# Demo — PDF Invoice & Receipt Processor

Back to the [README](README.md) for architecture, stack and limitations.

**Status:** working prototype on sample invoices. Extraction uses an LLM
(OpenRouter-compatible endpoint); the reconciliation checks are deterministic.
Not for real financial decisions without human review.

## Run it in 60 seconds

```bash
git clone https://github.com/v3tigo/pdf-invoice-processor
cd pdf-invoice-processor
pip install -e ".[dev]"
pytest -v
invoice-process --input-dir dropzone --dry-run
```

Live extraction additionally needs `LLM_API_KEY` (and optionally `LLM_BASE_URL`
/ `LLM_MODEL`) in your environment — never commit them. Without a key, use
`--dry-run` and the test suite to see the reconciliation logic work.

## Sample input (already in `dropzone/`)

Two fake invoices that deliberately share an invoice number:

- `dropzone/sample_invoice.txt` — `INV-2026-001`, Acme Cloud Services,
  subtotal $1,200.00 + tax $90.00 = **$1,290.00** (over the $1,000 approval
  threshold).
- `dropzone/duplicate_invoice.txt` — same `INV-2026-001`, subtotal $150.00 +
  tax $12.00 = $162.00.

## Expected output

The processor exports `output/invoices.csv` and `output/invoices.json`. For
the sample pair you should see flags equivalent to:

| Invoice | Total | Flags to look for |
|---|---|---|
| INV-2026-001 (sample) | $1,290.00 | high-value approval (≥ $1,000) |
| INV-2026-001 (duplicate) | $162.00 | duplicate invoice number |

The math check (`subtotal + tax == total`) passes on both samples; edit a
total in one file and re-run to watch the mismatch flag fire instead.

> Output above is the expected result for the committed samples, described
> from the flagging rules and tests — exact column order follows the exporter.
> CI also runs the processor on every push (see README → CI).

## What to look at

1. **Duplicate + high-value flags** — the two failure modes accounts teams
   miss when retyping totals by hand.
2. **Math reconciliation** — deterministic check, independent of the LLM.
3. **Tests** (`pytest -v`, 2 tests) — cover math mismatch, duplicate flagging
   and clean low-value approval. Extraction accuracy is not yet measured
   against a labelled set; see the open roadmap issues.
