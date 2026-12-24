"""Command-line entry point."""
import argparse
import json
import sys
from .processor import process_csv, InvoiceDataError

def main(argv=None):
    parser = argparse.ArgumentParser(description="Create a customer-wise invoice summary CSV.")
    parser.add_argument("input_csv", help="Path to the supplied or licensed invoice CSV")
    parser.add_argument("output_csv", help="Path for the generated customer summary CSV")
    args = parser.parse_args(argv)
    try:
        result = process_csv(args.input_csv, args.output_csv)
    except InvoiceDataError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({k: v for k, v in result.items() if k != "summary"}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
