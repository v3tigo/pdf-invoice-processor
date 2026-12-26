"""PDF and text invoice reader + deterministic math & duplicate anomaly checker."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from invoice_proc.schemas import ExtractedInvoice, ProcessedInvoiceRecord


def extract_document_text(path: Path) -> str:
    """Extract text from .pdf or .txt/.md files."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    return path.read_text(encoding="utf-8").strip()


def reconcile_invoice(
    source_file: str,
    inv: ExtractedInvoice,
    seen_numbers: set[str],
    mode: str,
    high_value_threshold: float = 1000.0,
    confidence_threshold: float = 0.75,
) -> ProcessedInvoiceRecord:
    """Run deterministic accounting checks on extracted invoice data."""
    anomalies: list[str] = []

    if inv.confidence < confidence_threshold:
        anomalies.append(f"low_confidence:{inv.confidence:.2f}")

    if inv.subtotal > 0 and abs((inv.subtotal + inv.tax) - inv.total) > 0.02:
        anomalies.append(
            f"math_mismatch:subtotal({inv.subtotal:.2f})+tax({inv.tax:.2f})!=total({inv.total:.2f})"
        )

    if inv.total >= high_value_threshold:
        anomalies.append(f"high_value:>={high_value_threshold:.2f}")

    norm_num = inv.invoice_number.strip().upper()
    if norm_num and norm_num in seen_numbers:
        anomalies.append(f"duplicate_invoice_number:{norm_num}")
    elif norm_num:
        seen_numbers.add(norm_num)

    status = "needs_review" if anomalies else "approved"
    return ProcessedInvoiceRecord(
        source_file=source_file,
        vendor_name=inv.vendor_name,
        invoice_number=inv.invoice_number,
        invoice_date=inv.invoice_date,
        due_date=inv.due_date,
        currency=inv.currency,
        subtotal=inv.subtotal,
        tax=inv.tax,
        total=inv.total,
        confidence=inv.confidence,
        status=status,
        anomalies=anomalies,
        mode="live" if mode == "live" else "dry_run",
    )
