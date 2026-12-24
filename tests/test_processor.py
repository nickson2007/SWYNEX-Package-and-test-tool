from pathlib import Path
import pandas as pd
import pytest
from invoice_tool.processor import process_csv, InvoiceDataError

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "practice-data.csv"

def test_supplied_dataset_creates_five_customer_summaries(tmp_path):
    output = tmp_path / "summary.csv"
    result = process_csv(DATA, output)
    assert result["input_records"] == 160
    assert result["customer_count"] == 5
    assert output.exists()
    assert int(pd.read_csv(output)["invoice_count"].sum()) == 160

def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(InvoiceDataError, match="not found"):
        process_csv(tmp_path / "missing.csv", tmp_path / "out.csv")

def test_missing_column_is_rejected(tmp_path):
    bad = tmp_path / "bad.csv"
    pd.DataFrame([{"invoice_id":"A1", "date":"2026-01-01"}]).to_csv(bad, index=False)
    with pytest.raises(InvoiceDataError, match="Missing required columns"):
        process_csv(bad, tmp_path / "out.csv")

def test_invalid_tax_is_rejected(tmp_path):
    data = pd.read_csv(DATA).head(1)
    data.loc[0, "tax_rate"] = 125
    bad = tmp_path / "bad-tax.csv"
    data.to_csv(bad, index=False)
    with pytest.raises(InvoiceDataError, match="tax_rate"):
        process_csv(bad, tmp_path / "out.csv")

def test_duplicate_invoice_id_is_rejected(tmp_path):
    data = pd.read_csv(DATA).head(2)
    data.loc[1, "invoice_id"] = data.loc[0, "invoice_id"]
    bad = tmp_path / "duplicates.csv"
    data.to_csv(bad, index=False)
    with pytest.raises(InvoiceDataError, match="Duplicate"):
        process_csv(bad, tmp_path / "out.csv")
