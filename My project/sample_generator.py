#!/usr/bin/env python3
"""
sample_generator.py
-------------------
Generates sample MED_DATA CSV files.
"""

from pathlib import Path
import csv
import random

HEADER = ["batch_id", "timestamp"] + [f"reading{i}" for i in range(1, 11)]


def write_rows(file_path: Path, rows):
    """Write rows to a CSV file."""
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def random_reading():
    """Generate a random reading between 0.000 and 9.999."""
    return f"{random.uniform(0, 9.999):.3f}"


def build_valid_file(file_path: Path, rows: int = 10):
    """Create a valid MED_DATA CSV file."""

    data = [HEADER]

    for i in range(rows):
        batch_id = str(1000 + i)
        timestamp = "14:01:04"
        readings = [random_reading() for _ in range(10)]
        data.append([batch_id, timestamp] + readings)

    write_rows(file_path, data)


def generate_empty_file(file_path: Path):
    """Create a zero-byte CSV."""

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w"):
        pass


def generate_duplicate_ids(file_path: Path):
    """Create a CSV containing duplicate batch IDs."""

    data = [HEADER]

    duplicate = "5000"

    data.append(
        [duplicate, "14:01:04"] +
        [random_reading() for _ in range(10)]
    )

    data.append(
        [duplicate, "14:01:05"] +
        [random_reading() for _ in range(10)]
    )

    write_rows(file_path, data)


def generate_invalid_name(directory: Path):
    """Generate a correctly formatted CSV with an invalid filename."""

    bad_file = directory / "BADNAME.csv"

    build_valid_file(bad_file)

    return bad_file


if __name__ == "__main__":
    sample_dir = Path("sample_data")
    sample_dir.mkdir(exist_ok=True)

    build_valid_file(sample_dir / "MED_DATA_20230603140104.csv")
    generate_empty_file(sample_dir / "MED_DATA_20230603140105.csv")
    generate_duplicate_ids(sample_dir / "MED_DATA_20230603140106.csv")

    print("Sample files generated successfully.")