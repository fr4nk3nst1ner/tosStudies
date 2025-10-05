#!/usr/bin/env python3
"""
Convert a MarketSurge watchlist CSV to Thinkorswim import format.

Usage:
  python ms_to_tos.py --input marketsurge.csv --output tos_watchlist.txt

Outputs:
  - The specified output file (one symbol per line for TOS)
  - Also creates a CSV variant (Symbol,Description) next to it
"""

import csv
import argparse
from pathlib import Path

def find_column(headers, candidates):
    """Return the first header name that matches any candidate (case-insensitive)."""
    lower = {h.lower(): h for h in headers}
    for c in candidates:
        if c.lower() in lower:
            return lower[c.lower()]
    return None

def main():
    parser = argparse.ArgumentParser(
        description="Convert MarketSurge watchlist CSV to Thinkorswim import format."
    )
    parser.add_argument("--input", "-i", required=True, help="Path to MarketSurge CSV export.")
    parser.add_argument("--output", "-o", required=True, help="Path for Thinkorswim TXT output.")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)

    if not in_path.exists():
        parser.error(f"Input file not found: {in_path}")

    with in_path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("Error: CSV appears to have no header row.")

        # Find relevant columns
        symbol_col = find_column(reader.fieldnames, ["Symbol", "Ticker"])
        name_col = find_column(reader.fieldnames, ["Name", "Company", "Description"])
        if not symbol_col:
            raise ValueError(f"Couldn't find a 'Symbol' column in headers: {reader.fieldnames}")

        symbols = []
        seen = set()
        names_by_symbol = {}

        for row in reader:
            raw = (row.get(symbol_col) or "").strip().upper()
            if not raw:
                continue
            sym = raw.replace('"', '').replace("’", "'")
            if sym and sym not in seen:
                seen.add(sym)
                symbols.append(sym)
                if name_col:
                    nm = (row.get(name_col) or "").strip()
                    if nm:
                        names_by_symbol[sym] = nm

    # Write TOS plain text output
    out_path.write_text("\n".join(symbols) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(symbols)} symbols)")

    # Also write CSV version for optional import
    csv_out = out_path.with_suffix(".csv")
    with csv_out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Symbol", "Description"])
        for s in symbols:
            writer.writerow([s, names_by_symbol.get(s, "")])
    print(f"Wrote {csv_out}")

    print("\n✅ Done.\nHow to import in Thinkorswim:")
    print("  • Open the output TXT file, copy all symbols, and paste them into a new TOS watchlist.")
    print("  • Or import the CSV using the 'Import from file' option.")

if __name__ == "__main__":
    main()

