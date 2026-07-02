#!/usr/bin/env python3
"""
data_validator.py
-----------------
Validates MED_DATA CSV files.
"""

from pathlib import Path
import csv
import re

HEADER = ["batch_id", "timestamp"] + [f"reading{i}" for i in range(1, 11)]

NAME_PATTERN = re.compile(r"^MED_DATA_\d{14}\.csv$")
VALUE_PATTERN = re.compile(r"^\d+(\.\d{1,3})?$")


def validate_name(name: str):
    """Validate filename."""

    if NAME_PATTERN.match(name):
        return None

    return f"Invalid filename: {name}"


def handle_file(file_path: Path):
    """Validate an entire CSV file."""

    errors = []

    if not file_path.exists():
        return ["File not found"]

    if file_path.stat().st_size == 0:
        return ["Zero-byte file"]

    try:
        with file_path.open("r", newline="", encoding="utf-8") as f:

            reader = csv.reader(f)

            header = next(reader, None)

            if header != HEADER:
                return ["Invalid header row"]

            seen_ids = set()

            for line_no, row in enumerate(reader, start=2):

                if len(row) != len(HEADER):
                    errors.append(
                        f"Line {line_no}: Incorrect number of columns"
                    )
                    continue

                batch_id = row[0]

                if batch_id in seen_ids:
                    errors.append(
                        f"Line {line_no}: Duplicate batch_id '{batch_id}'"
                    )
                else:
                    seen_ids.add(batch_id)

                for index in range(2, 12):

                    value = row[index]
                    field = HEADER[index]

                    try:
                        number = float(value)
                    except ValueError:
                        errors.append(
                            f"Line {line_no}: {field} is not numeric"
                        )
                        continue

                    if number >= 10:
                        errors.append(
                            f"Line {line_no}: {field} must be below 10.0"
                        )

                    if not VALUE_PATTERN.match(value):
                        errors.append(
                            f"Line {line_no}: {field} has invalid format"
                        )

    except Exception as e:
        errors.append(str(e))

    return errors


if __name__ == "__main__":

    sample_dir = Path("sample_data")

    for file in sample_dir.glob("*.csv"):

        print(f"\nChecking {file.name}")

        filename_error = validate_name(file.name)

        if filename_error:
            print(filename_error)

        issues = handle_file(file)

        if issues:
            for issue in issues:
                print("-", issue)
        else:
            print("File is valid.")