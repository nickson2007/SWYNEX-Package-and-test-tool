# SWYNEX – Task 4: Package and Test Tool

A reusable Python invoice-processing tool and FastAPI reporting service for a **simulated** invoice-processing project. It packages the customer-summary logic as an installable Python project, provides a command-line interface (CLI), and retains the Task 3 reporting API.

## What is included
- `invoice_tool/processor.py` – validates invoice CSV input and generates customer-wise summaries.
- `invoice_tool/cli.py` – command-line interface (`invoice-tool`).
- `main.py` – Task 3 FastAPI reporting API.
- `tests/` and `test_api.py` – automated package and API tests.
- `practice-data.csv`, `mock-input.json`, `data-dictionary.csv` – supplied fictional practice inputs and field guide.
- `evidence/` – test log, validation matrix and sample generated result.

## Install
Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Windows PowerShell / CMD
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[test]"
```

## Run the packaged tool

```bash
invoice-tool practice-data.csv customer-summary.csv
```

If running without installation, use:

```bash
python -m invoice_tool.cli practice-data.csv customer-summary.csv
```

The tool prints the number of processed records and customers. The output CSV contains invoice count, total quantity, subtotal, tax amount and total amount for each customer.

## Run the API

```bash
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs`. The API retains `GET /reports/customers`, `POST /reports/customers` and `GET /health` from Task 3.

## Run tests

```bash
python -m pytest -q
```

The test suite covers the supplied 160-row dataset, missing file, missing columns, invalid tax rate, duplicate invoice IDs, API normal input, empty input, invalid tax and CSV-backed GET reporting. See `evidence/test-results.txt` and `evidence/validation-results.csv`.

## Assumptions and decisions
- Only the supplied fictional practice CSV/JSON and field dictionary are used. No external, live, customer, or production data is accessed.
- Required fields remain `invoice_id`, `date`, `customer_code`, `quantity`, `unit_price`, and `tax_rate`.
- `invoice_id` must be unique; customer code and invoice ID must not be blank.
- `date` must parse as a date; quantity must be a positive whole number; unit price must be non-negative; tax rate must be from 0 to 100 inclusive.
- `subtotal = quantity × unit_price`; `tax_amount = subtotal × tax_rate / 100`; `total_amount = subtotal + tax_amount`.
- Monetary calculations are rounded to two decimal places in grouped output. The source does not specify a currency, so no currency symbol is added.
- Original input files are retained unchanged; output is written to a separate CSV.
- Invalid input stops processing with a clear error; records are not silently dropped or repaired.

## Limitations
This is a local demonstration package, not a production accounting system. It has no database, authentication, authorization, payment processing, tax-law engine, GUI, cloud deployment or integration with accounting platforms. Tax is a simple percentage calculation for the exercise and is not tax advice. Currency and jurisdiction are unspecified by the supplied data.
