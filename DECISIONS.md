# Task 4 – Assumptions, decisions and limitations

## Scope
Package the existing simulated invoice-processing workflow as a reusable Python package with a CLI, while preserving the Task 3 FastAPI reporting interface.

## Input provenance
The working input is the supplied `practice-data.csv` (160 fictional practice records). The supplied `mock-input.json` and `data-dictionary.csv` are retained as supporting inputs. No web-sourced datasets, real customer records, credentials or production services are used.

## Decisions
1. Use a `src`-independent lightweight Python package layout (`invoice_tool/`) to keep installation straightforward.
2. Expose the processing operation through both an installable CLI entry point and a Python function.
3. Keep the original API available in `main.py` for continuity with Task 3.
4. Fail fast on missing files/columns, blank required values, duplicate invoice IDs, invalid dates, non-positive/non-integer quantity, negative unit price, or tax outside 0–100.
5. Never mutate the supplied input; write summaries to a separate output path.
6. Keep currency unspecified because the dataset dictionary does not define it.

## Validation
Automated tests cover normal supplied data and representative invalid-input boundaries. Results are recorded in `evidence/validation-results.csv` and `evidence/test-results.txt`.

## Limitations
The dataset is synthetic and limited to the fields supplied. The tool is not a production invoice/accounting product; no persistence, identity/access controls, payment handling, jurisdiction-specific tax rules, external verification or deployment is included.
