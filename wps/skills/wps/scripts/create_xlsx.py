"""
Create a simple Excel workbook with specified data.

Usage:
    python create_xlsx.py --output path/to/output.xlsx --data "A1,B1,C1|A2,B2,C2"
"""

import argparse
import sys
from pathlib import Path

try:
    import win32com.client
except ImportError:
    print("Error: pywin32 not installed. Run: pip install pywin32")
    sys.exit(1)


def create_workbook(output_path: str, data: list = None, formulas: dict = None) -> bool:
    """Create an Excel workbook with data and optional formulas."""
    try:
        app = win32com.client.Dispatch("Ket.Application")
        app.Visible = False

        wb = app.Workbooks.Add()
        sheet = wb.ActiveSheet

        # Add data if provided
        if data:
            for i, row in enumerate(data):
                for j, value in enumerate(row):
                    sheet.Cells(i + 1, j + 1).Value = value

        # Add formulas if provided
        if formulas:
            for cell, formula in formulas.items():
                sheet.Range(cell).Formula = formula

        # Save workbook
        wb.SaveAs(output_path)
        wb.Close()
        app.Quit()

        print(f"Workbook created: {output_path}")
        return True

    except Exception as e:
        print(f"Error creating workbook: {e}")
        return False


def parse_data_string(data_str: str) -> list:
    """Parse data string into 2D array."""
    rows = data_str.split("|")
    return [row.split(",") for row in rows]


def main():
    parser = argparse.ArgumentParser(description="Create Excel workbook")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--data", default="", help="Data in format 'row1|row2|row3'")
    parser.add_argument("--formula", action="append", help="Formula in format 'cell=formula'")

    args = parser.parse_args()

    data = parse_data_string(args.data) if args.data else None

    formulas = {}
    if args.formula:
        for f in args.formula:
            cell, formula = f.split("=", 1)
            formulas[cell] = formula

    success = create_workbook(args.output, data, formulas)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()