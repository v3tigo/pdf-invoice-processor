"""LLM-powered invoice field extraction with dry-run fallback."""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any

import requests
from pydantic import ValidationError

from invoice_proc.schemas import ExtractedInvoice

SYSTEM_PROMPT = """You are a finance operations invoice extraction assistant.
Extract structured fields from the invoice text and return ONLY valid JSON:
- "vendor_name": string
- "invoice_number": string
- "invoice_date": string (YYYY-MM-DD if known)
- "due_date": string (YYYY-MM-DD if known)
- "currency": 3-letter ISO code (default "USD")
- "subtotal": number >= 0
- "tax": number >= 0
- "total": number >= 0
- "line_items": [{"description": str, "quantity": float, "unit_price": float, "amount": float}]
- "confidence": float 0.0-1.0
"""


def _extract_json(raw: str) -> dict[str, Any]:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


class InvoiceExtractor:
    def __init__(
        self,
        api_key: str = "",
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4o-mini",
        dry_run: bool = False,
    ) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.strip().rstrip("/")
        self.model = model.strip()
        self.dry_run = dry_run or not bool(self.api_key)
        self.session = requests.Session()

    @classmethod
    def from_env(cls, force_dry_run: bool = False) -> InvoiceExtractor:
        return cls(
            api_key=os.getenv("LLM_API_KEY", ""),
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"),
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            dry_run=force_dry_run,
        )

    def extract(self, text: str) -> tuple[ExtractedInvoice, str]:
        if self.dry_run:
            num_match = re.search(r"INV-[A-Z0-9-]+", text)
            total_match = re.search(r"Total[^0-9]*([0-9,]+\.[0-9]{2})", text, re.IGNORECASE)
            total = float(total_match.group(1).replace(",", "")) if total_match else 450.0
            return (
                ExtractedInvoice(
                    vendor_name="Sample Cloud Vendor",
                    invoice_number=num_match.group(0) if num_match else "INV-2026-100",
                    invoice_date="2026-12-20",
                    due_date="2027-01-19",
                    currency="USD",
                    subtotal=round(total * 0.9, 2),
                    tax=round(total * 0.1, 2),
                    total=total,
                    line_items=[],
                    confidence=0.90,
                ),
                "dry_run",
            )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text[:6000]},
        ]
        last_err: Exception | None = None
        for attempt in range(1, 4):
            try:
                resp = self.session.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "response_format": {"type": "json_object"},
                        "temperature": 0.0,
                        "messages": messages,
                    },
                    timeout=30,
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                return ExtractedInvoice.model_validate(_extract_json(content)), "live"
            except (json.JSONDecodeError, ValidationError, requests.RequestException) as err:
                last_err = err
                if attempt < 3:
                    time.sleep(attempt)
        raise RuntimeError(f"Invoice extraction failed: {last_err}")
