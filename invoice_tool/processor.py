"""CSV invoice validation and customer-wise aggregation."""
from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = ["invoice_id", "date", "customer_code", "quantity", "unit_price", "tax_rate"]

class InvoiceDataError(ValueError):
    """Raised when invoice input does not meet the documented data contract."""

def process_csv(input_path: str | Path, output_path: str | Path) -> dict:
    source = Path(input_path)
    if not source.is_file():
        raise InvoiceDataError(f"Input file not found: {source}")
    try:
        frame = pd.read_csv(source, dtype={"invoice_id": str, "customer_code": str})
    except Exception as exc:
        raise InvoiceDataError(f"Could not read input CSV: {exc}") from exc
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise InvoiceDataError(f"Missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise InvoiceDataError("Input CSV contains no invoice records.")
    if frame[REQUIRED_COLUMNS].isnull().any().any():
        raise InvoiceDataError("Input contains blank or missing required values.")
    if frame["invoice_id"].astype(str).str.strip().eq("").any():
        raise InvoiceDataError("invoice_id must not be blank.")
    if frame["customer_code"].astype(str).str.strip().eq("").any():
        raise InvoiceDataError("customer_code must not be blank.")
    if frame["invoice_id"].duplicated().any():
        raise InvoiceDataError("Duplicate invoice_id values are not allowed.")
    try:
        frame["date"] = pd.to_datetime(frame["date"], errors="raise")
        frame["quantity"] = pd.to_numeric(frame["quantity"], errors="raise")
        frame["unit_price"] = pd.to_numeric(frame["unit_price"], errors="raise")
        frame["tax_rate"] = pd.to_numeric(frame["tax_rate"], errors="raise")
    except Exception as exc:
        raise InvoiceDataError(f"Invalid date or numeric value: {exc}") from exc
    if (frame["quantity"] <= 0).any() or (frame["quantity"] % 1 != 0).any():
        raise InvoiceDataError("quantity must be a positive whole number.")
    if (frame["unit_price"] < 0).any():
        raise InvoiceDataError("unit_price must be zero or greater.")
    if ((frame["tax_rate"] < 0) | (frame["tax_rate"] > 100)).any():
        raise InvoiceDataError("tax_rate must be between 0 and 100.")
    frame["subtotal"] = frame["quantity"] * frame["unit_price"]
    frame["tax_amount"] = frame["subtotal"] * frame["tax_rate"] / 100
    frame["total_amount"] = frame["subtotal"] + frame["tax_amount"]
    summary = frame.groupby("customer_code", as_index=False).agg(
        invoice_count=("invoice_id", "count"), total_quantity=("quantity", "sum"),
        subtotal=("subtotal", "sum"), tax_amount=("tax_amount", "sum"),
        total_amount=("total_amount", "sum"))
    for col in ["subtotal", "tax_amount", "total_amount"]:
        summary[col] = summary[col].round(2)
    summary = summary.sort_values("customer_code")
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(destination, index=False)
    return {"input_records": int(len(frame)), "customer_count": int(len(summary)),
            "output_path": str(destination), "summary": summary.to_dict(orient="records")}
