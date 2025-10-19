from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

from quran.loader import load_quran_model
from quran.stats import unicode_counts

QURAN_CSV_PATH = Path(__file__).resolve().parent / "data" / "quran.csv"

app = FastAPI(title="Quran Parser API", version="1.0.0")


QURAN = load_quran_model(QURAN_CSV_PATH)


@app.get("/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/v1/surahs")
def list_surahs() -> dict[str, object]:
    surahs = [s.surah for s in QURAN.suras]
    return {"surahs": surahs, "count": len(surahs)}


@app.get("/v1/surah/{surah}/ayahs")
def surah_ayahs(surah: int) -> dict[str, object]:
    sura = QURAN.get_sura(surah)
    if not sura:
        raise HTTPException(status_code=404, detail="Surah not found")
    return {
        "surah": surah,
        "ayahs": [{"ayah": a.ayah, "text": a.text} for a in sura.ayahs],
        "count": len(sura.ayahs),
    }


@app.get("/v1/stats/unicode")
def stats_unicode(
    surah: int | None = Query(default=None, description="Optional surah number to scope counting"),
) -> dict[str, object]:
    if surah is None:
        text = "\n".join(
            f"{a.surah}|{a.ayah}|{a.text}"
            for sura in QURAN.suras
            for a in sura.ayahs
        )
    else:
        sura = QURAN.get_sura(surah)
        if not sura:
            raise HTTPException(status_code=404, detail="Surah not found")
        text = "\n".join(f"{a.surah}|{a.ayah}|{a.text}" for a in sura.ayahs)

    counts = unicode_counts(text)
    items = [
        {"codepoint": f"U+{ord(ch):04X}", "char": ch, "count": n}
        for ch, n in sorted(counts.items(), key=lambda kv: ord(kv[0]))
    ]
    return {"scope": {"surah": surah}, "unique": len(counts), "items": items}
