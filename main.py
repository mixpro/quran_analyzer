#!/usr/bin/env python3
from pathlib import Path

import csv

from quran_model import QuranLetters

QURAN_PATH = Path(__file__).resolve().parent / "data" / "quran.csv"


def main() -> None:
    rows: list[str] = []
    with QURAN_PATH.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rows.append(f"{row['surah']}|{row['ayah']}|{row['text']}")
    text = "\n".join(rows)
    letters = QuranLetters.from_text(text)
    print(f"Loaded QuranLetters: {len(letters)} characters from {QURAN_PATH.name}")
    # test only
    print(letters.to_text())


if __name__ == "__main__":
    main()
