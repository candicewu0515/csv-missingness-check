#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


def delimiter_value(value):
    if len(value) != 1 or value in "\r\n":
        raise argparse.ArgumentTypeError("delimiter must be one non-newline character")
    return value


def main():
    parser = argparse.ArgumentParser(description="Check a CSV file for missing values.")
    parser.add_argument("file", type=Path, help="CSV file to inspect")
    parser.add_argument("--delimiter", type=delimiter_value, default=",")
    parser.add_argument(
        "--missing", action="append", default=[], metavar="TOKEN",
        help="additional exact value to treat as missing (repeatable)",
    )
    args = parser.parse_args()
    missing = set(args.missing)

    try:
        with args.file.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter=args.delimiter, strict=True)
            header = None
            counts = []
            rows = 0
            mismatches = []

            for record in reader:
                if not record:  # Skip fully blank physical lines.
                    continue
                if header is None:
                    names = [name.strip() for name in record]
                    if not all(names):
                        raise ValueError("header contains a missing column name")
                    if len(set(names)) != len(names):
                        raise ValueError("header contains duplicate column names")
                    header = names
                    counts = [0] * len(header)
                    continue

                rows += 1
                if len(record) != len(header):
                    mismatches.append((rows, len(record)))
                for index in range(len(header)):
                    value = record[index] if index < len(record) else ""
                    if not value.strip() or value in missing:
                        counts[index] += 1

            if header is None:
                raise ValueError("file is empty or has no header")

    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        parser.error(f"{args.file}: {error}")

    print(f"Data rows: {rows}")
    print("Missing values by column:")
    for name, count in zip(header, counts):
        percent = count * 100 / rows if rows else 0.0
        print(f"  {name}: {count} ({percent:.1f}%)")
    if mismatches:
        print("Inconsistent row widths:")
        for row_number, width in mismatches:
            print(f"  data row {row_number}: expected {len(header)} fields, got {width}")


if __name__ == "__main__":
    main()
