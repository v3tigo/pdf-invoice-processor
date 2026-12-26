from __future__ import annotations

from pathlib import Path

from invoice_proc.processor import reconcile_invoice
from invoice_proc.schemas import ExtractedInvoice


def test_reconcile_flags_math_mismatch_and_duplicates(tmp_path: Path) -> None:
    seen: set[str] = set()
    bad_inv = ExtractedInvoice(
        vendor_name="Vendor A",
        invoice_number="INV-99",
        subtotal=100.0,
        tax=10.0,
        total=150.0,
        confidence=0.95,
    )
    rec1 = reconcile_invoice("a.pdf", bad_inv, seen, "dry_run")
    assert rec1.status == "needs_review"
    assert any("math_mismatch" in a for a in rec1.anomalies)

    rec2 = reconcile_invoice("b.pdf", bad_inv, seen, "dry_run")
    assert any("duplicate_invoice_number" in a for a in rec2.anomalies)


def test_reconcile_approves_clean_low_value_invoice() -> None:
    seen: set[str] = set()
    good_inv = ExtractedInvoice(
        vendor_name="Vendor B",
        invoice_number="INV-100",
        subtotal=200.0,
        tax=20.0,
        total=220.0,
        confidence=0.92,
    )
    rec = reconcile_invoice("c.pdf", good_inv, seen, "live")
    assert rec.status == "approved"
    assert rec.anomalies == []
