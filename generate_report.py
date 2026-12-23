"""Standalone PDF report generator. Run separately from the Streamlit app."""
import argparse
from pathlib import Path

import pandas as pd

from utils.reports import build_pdf_report


def read_dataset(path, sheet_name=None):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        try:
            return pd.read_csv(path, low_memory=False)
        except UnicodeDecodeError:
            return pd.read_csv(path, encoding="latin-1", low_memory=False)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet_name or 0)
    raise ValueError("Input must be a CSV, XLSX, or XLS file.")


def main():
    parser = argparse.ArgumentParser(description="Generate a standalone PDF analysis report.")
    parser.add_argument("input", help="Path to a CSV or Excel dataset")
    parser.add_argument("-o", "--output", default="data_analysis_report.pdf", help="Output PDF path")
    parser.add_argument("--sheet", help="Excel worksheet name (optional)")
    args = parser.parse_args()

    df = read_dataset(args.input, args.sheet)
    pdf = build_pdf_report(df, Path(args.input).name)
    Path(args.output).write_bytes(pdf)
    print(f"Report saved to: {args.output}")


if __name__ == "__main__":
    main()
