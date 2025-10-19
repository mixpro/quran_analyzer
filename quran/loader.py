from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from quran_model import Quran, QuranAyah, QuranSura

from .models import Ayah


def load_quran_csv(path: Path) -> list[Ayah]:
    """Load `quran.csv` rows in the form `surah,ayah,text`."""
    out: list[Ayah] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        expected = {"surah", "ayah", "text"}
        if not reader.fieldnames or set(reader.fieldnames) != expected:
            raise ValueError("Invalid CSV header, expected: surah,ayah,text")
        for row in reader:
            out.append(Ayah(surah=int(row["surah"]), ayah=int(row["ayah"]), text=row["text"]))
    return out


def group_by_surah(ayahs: list[Ayah]) -> dict[int, list[Ayah]]:
    grouped: dict[int, list[Ayah]] = defaultdict(list)
    for ayah in ayahs:
        grouped[ayah.surah].append(ayah)
    return dict(grouped)


def load_quran_model(path: Path) -> Quran:
    """Load `quran.csv` into the hierarchical Quran domain model."""
    by_surah: dict[int, list[QuranAyah]] = {}
    for ayah in load_quran_csv(path):
        by_surah.setdefault(ayah.surah, []).append(
            QuranAyah.from_text(ayah.surah, ayah.ayah, ayah.text)
        )

    suras = [QuranSura(surah, ayahs) for surah, ayahs in by_surah.items()]
    return Quran(suras)

