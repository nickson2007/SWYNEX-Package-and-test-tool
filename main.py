from datetime import date
from pathlib import Path
from typing import List, Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, ValidationError, field_validator

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = BASE_DIR / "practice-data.csv"

app = FastAPI(
    title="Invoice Processing Reporting API",
    version="1.0.0",
    description="Customer-wise reporting for a fictional invoice-processing practice dataset."
)

class Invoice(BaseModel):
    invoice_id: str = Field(min_length=1)
    date: date
    customer_code: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)
    tax_rate: float = Field(ge=0, le=100)

def validate_invoices(records: list[dict]) -> list[Invoice]:
    if not isinstance(records, list) or len(records) == 0:
        raise HTTPException(status_code=400, detail="Invoice input must be a non-empty JSON array.")
    validated = []
    seen_ids = set()
    for index, record in enumerate(records):
        try:
            invoice = Invoice.model_validate(record)
        except (ValidationError, TypeError) as exc:
            raise HTTPException(
                status_code=422,
                detail={"row": index + 1, "message": "Invalid invoice record.", "errors": str(exc)}
            )
        if invoice.invoice_id in seen_ids:
            raise HTTPException(status_code=422, detail=f"Duplicate invoice_id: {invoice.invoice_id}")
        seen_ids.add(invoice.invoice_id)
        validated.append(invoice)
    return validated

def summarize(records: list[Invoice]) -> list[dict]:
    rows = []
    for inv in records:
        subtotal = inv.quantity * inv.unit_price
        tax_amount = subtotal * inv.tax_rate / 100
        rows.append({
            "customer_code": inv.customer_code,
            "invoice_id": inv.invoice_id,
            "quantity": inv.quantity,
            "subtotal": subtotal,
            "tax_amount": tax_amount,
            "total_amount": subtotal + tax_amount
        })
    frame = pd.DataFrame(rows)
    grouped = frame.groupby("customer_code", as_index=False).agg(
        invoice_count=("invoice_id", "count"),
        total_quantity=("quantity", "sum"),
        subtotal=("subtotal", "sum"),
        tax_amount=("tax_amount", "sum"),
        total_amount=("total_amount", "sum")
    )
    money_cols = ["subtotal", "tax_amount", "total_amount"]
    for col in money_cols:
        grouped[col] = grouped[col].round(2)
    return grouped.sort_values("customer_code").to_dict(orient="records")

def load_default_records() -> list[dict]:
    if not DEFAULT_CSV.exists():
        raise HTTPException(status_code=500, detail="Default practice-data.csv file was not found.")
    return pd.read_csv(DEFAULT_CSV, dtype={"invoice_id": str, "customer_code": str}).to_dict(orient="records")

@app.get("/")
def root():
    return {"message": "Invoice Processing Reporting API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/reports/customers")
def customer_report(customer_code: Optional[str] = Query(default=None)):
    records = validate_invoices(load_default_records())
    report = summarize(records)
    if customer_code:
        report = [item for item in report if item["customer_code"] == customer_code]
    return {"source": "practice-data.csv", "customer_count": len(report), "reports": report}

@app.post("/reports/customers")
def customer_report_from_input(records: List[dict]):
    validated = validate_invoices(records)
    report = summarize(validated)
    return {"source": "request_body", "invoice_count": len(validated),
            "customer_count": len(report), "reports": report}
