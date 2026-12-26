"""Pydantic schemas for extracted invoices, line items, and anomaly flags."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str
    quantity: float = Field(default=1.0, ge=0)
    unit_price: float = Field(default=0.0, ge=0)
    amount: float = Field(default=0.0, ge=0)


class ExtractedInvoice(BaseModel):
    vendor_name: str
    invoice_number: str
    invoice_date: str = ""
    due_date: str = ""
    currency: str = "USD"
    subtotal: float = Field(default=0.0, ge=0)
    tax: float = Field(default=0.0, ge=0)
    total: float = Field(..., ge=0)
    line_items: list[LineItem] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0)


class ProcessedInvoiceRecord(BaseModel):
    source_file: str
    vendor_name: str
    invoice_number: str
    invoice_date: str
    due_date: str
    currency: str
    subtotal: float
    tax: float
    total: float
    confidence: float
    status: Literal["approved", "needs_review"]
    anomalies: list[str] = Field(default_factory=list)
    mode: Literal["live", "dry_run"]
