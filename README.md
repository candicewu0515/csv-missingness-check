# CSV Missingness Check

A tiny offline Python 3 tool that shows how many rows are missing a value in
each column. It reads, never edits, the input. No dependencies or network needed.

    python3 csv_audit.py sample.csv --missing NA
    python3 -m unittest -v

By default only empty or whitespace-only fields are missing. Add repeated
--missing TOKEN arguments for exact spellings used by your data. Use --delimiter
to handle non-comma CSV dialects. Completely blank lines are ignored. Short rows
remain in the denominator, with absent trailing fields counted as missing;
extra fields are flagged without being assigned to invented columns.
The included CSV is fictional and contains no personal information.

The initial application was generated with GitHub Copilot; the final code was
reviewed and tested with the accompanying test suite.
