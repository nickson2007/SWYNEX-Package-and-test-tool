# Demonstration result

Command executed:

```bash
invoice-tool practice-data.csv customer-summary.csv
```

Observed summary:

- Input records processed: **160**
- Customer groups produced: **5**
- Output file: `customer-summary.csv`
- Output invoice counts sum to **160**, confirming every supplied record is represented in the grouped summary.

Automated validation: **9 tests passed** (5 package/CLI processor tests and 4 retained API tests).

The source CSV remains unchanged. The generated customer summary is a separate output file.
