import json
from pathlib import Path

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
DATA = json.loads((Path(__file__).parent / "mock-input.json").read_text(encoding="utf-8"))

def test_normal_input_returns_customer_summary():
    response = client.post("/reports/customers", json=DATA)
    assert response.status_code == 200
    body = response.json()
    assert body["invoice_count"] == 160
    assert body["customer_count"] == 5
    assert sum(row["invoice_count"] for row in body["reports"]) == 160

def test_empty_input_returns_clear_error():
    response = client.post("/reports/customers", json=[])
    assert response.status_code == 400
    assert "non-empty" in response.json()["detail"]

def test_invalid_tax_rate_returns_validation_error():
    invalid = [dict(DATA[0], tax_rate=125)]
    response = client.post("/reports/customers", json=invalid)
    assert response.status_code == 422
    assert "Invalid invoice record" in response.json()["detail"]["message"]

def test_get_endpoint_reads_supplied_csv():
    response = client.get("/reports/customers")
    assert response.status_code == 200
    assert response.json()["customer_count"] == 5
