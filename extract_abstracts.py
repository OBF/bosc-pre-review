#!/usr/bin/env python3
"""
Extract text from all BOSC abstract PDFs (2022-2025) and combine with
the accepted-abstracts metadata TSV to produce a full-text corpus.

Usage:
    python3 extract_abstracts.py

Reads:
    data/bosc-abstracts-accepted.tsv      (Year / Abstract # / Title / Authors / Decision)
    data/abstracts/ISMB_*/*.pdf           (long-abstract PDFs)

Writes:
    data/bosc-abstracts-full-text.tsv     (Year / # / Title / Authors / Decision / FullText)

The FullText column contains the extracted PDF text with newlines replaced by spaces.
PDFs that fail to extract get an empty FullText with a warning to stderr.
"""
from __future__ import annotations

import csv
import os
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
ACCEPTED_TSV = DATA_DIR / "bosc-abstracts-accepted.tsv"
ABSTRACTS_DIR = DATA_DIR / "abstracts"
OUTPUT_TSV = DATA_DIR / "bosc-abstracts-full-text.tsv"

# Map year → PDF subdirectory prefix
YEAR_DIR_MAP = {
    "2022": "ISMB_2022_Abstracts_submissions_6-776",
    "2023": "ISMB_ECCB_2023_Abstracts_submissions_15-1422",
    "2024": "ISMB_2024_submissions_355-1570",
    "2025": "ISMB_ECCB_2025_submissions_518-2111",
}


def find_pdf_dir(year: str) -> Path | None:
    """Find the directory for a given year's abstracts."""
    for d in ABSTRACTS_DIR.iterdir():
        if d.is_dir() and d.name.startswith(YEAR_DIR_MAP.get(year, "NOMATCH")):
            return d
    return None


def find_pdf(pdf_dir: Path, abstract_num: str) -> Path | None:
    """Find a PDF matching an abstract number in the year directory."""
    # Strip year prefix if present (e.g., "2022-151" → "151")
    num = abstract_num.split("-", 1)[-1] if "-" in abstract_num else abstract_num
    # Common naming patterns
    for pattern in [f"*_{num}.pdf", f"*_{num}_*.pdf", f"*{num}*.pdf"]:
        matches = list(pdf_dir.glob(pattern))
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            # Pick the shortest filename (most likely the right one)
            return min(matches, key=lambda p: len(p.name))
    return None


def extract_text(pdf_path: Path) -> str:
    """Extract text from a PDF using pypdf."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return " ".join(pages)
    except Exception as e:
        print(f"WARN: failed to extract {pdf_path.name}: {e}", file=sys.stderr)
        return ""


def clean_text(text: str) -> str:
    """Normalize extracted text for TSV storage."""
    # Replace newlines and tabs with spaces
    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    # Collapse multiple spaces
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def main():
    if not ACCEPTED_TSV.exists():
        sys.exit(f"ERROR: {ACCEPTED_TSV} not found")
    if not ABSTRACTS_DIR.exists():
        sys.exit(f"ERROR: {ABSTRACTS_DIR} not found — download and extract the PDF archive first")

    # Read the accepted-abstracts metadata
    with ACCEPTED_TSV.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        rows = list(reader)

    print(f"INFO: {len(rows)} rows in {ACCEPTED_TSV.name}", file=sys.stderr)

    found = 0
    extracted = 0
    output_rows = []

    for row in rows:
        if len(row) < 4:
            continue
        year = row[0].strip()
        abstract_num = row[1].strip()
        title = row[2].strip()
        authors = row[3].strip() if len(row) > 3 else ""
        decision = row[4].strip() if len(row) > 4 else ""

        full_text = ""
        pdf_dir = find_pdf_dir(year)
        if pdf_dir:
            pdf_path = find_pdf(pdf_dir, abstract_num)
            if pdf_path:
                found += 1
                raw_text = extract_text(pdf_path)
                if raw_text:
                    full_text = clean_text(raw_text)
                    extracted += 1
                else:
                    print(f"WARN: empty extraction for {year}-{abstract_num}", file=sys.stderr)
            else:
                # Not all accepted abstracts have PDFs (some may be missing)
                pass

        output_rows.append([year, abstract_num, title, authors, decision, full_text])

    # Write output
    with OUTPUT_TSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        writer.writerow(["Year", "#", "Title", "Authors", "Decision", "FullText"])
        for row in output_rows:
            writer.writerow(row)

    print(f"INFO: {found} PDFs found, {extracted} extracted successfully", file=sys.stderr)
    print(f"INFO: wrote {len(output_rows)} rows to {OUTPUT_TSV}", file=sys.stderr)


if __name__ == "__main__":
    main()
