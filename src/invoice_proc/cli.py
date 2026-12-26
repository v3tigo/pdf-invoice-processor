"""CLI for batch processing PDF/text invoices in dropzone/."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from invoice_proc.extractor import InvoiceExtractor
from invoice_proc.processor import extract_document_text, reconcile_invoice
from invoice_proc.schemas import ProcessedInvoiceRecord


def write_csv(records: list[ProcessedInvoiceRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(ProcessedInvoiceRecord.model_fields.keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            row = rec.model_dump()
            row["anomalies"] = "; ".join(rec.anomalies)
            writer.writerow(row)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Process PDF/text invoices into CSV/JSON.")
    parser.add_argument("--input-dir", default="dropzone")
    parser.add_argument("--output-csv", default="output/invoices.csv")
    parser.add_argument("--output-json", default="output/invoices.json")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    input_dir = Path(args.input_dir)
    files = sorted(
        p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in {".pdf", ".txt"}
    )
    extractor = InvoiceExtractor.from_env(force_dry_run=args.dry_run)
    seen_numbers: set[str] = set()
    records: list[ProcessedInvoiceRecord] = []

    for path in files:
        text = extract_document_text(path)
        extracted, mode = extractor.extract(text)
        records.append(reconcile_invoice(path.name, extracted, seen_numbers, mode))

    write_csv(records, Path(args.output_csv))
    json_path = Path(args.output_json)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps([r.model_dump() for r in records], indent=2),
        encoding="utf-8",
    )
    print(f"Processed {len(records)} invoices -> {args.output_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
