#!/usr/bin/env python3
"""List unique Unicode characters in quran.csv with counts."""

import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

from quran.loader import load_quran_model
from quran_model import Quran, QuranAyah

QURAN_PATH = Path(__file__).resolve().parent / "data" / "quran.csv"
QURAN_LETTER_UNICODES_PATH = (
    Path(__file__).resolve().parent / "data" / "quran_letter_unicodes.csv"
)
QURAN_LETTER_UNICODES_HEAD_LINES = 36
UPLUS_RE = re.compile(r"^U\+([0-9A-Fa-f]+)\s*$")


def parse_allowed_chars(path: Path, head_lines: int) -> frozenset[str]:
    values: list[str] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cp = row.get("codepoint", "").strip()
            if cp:
                values.append(cp)
    values = values[:head_lines]
    chars = {chr(int(m.group(1), 16)) for v in values if (m := UPLUS_RE.match(v))}
    if not chars:
        raise ValueError(f"No valid U+XXXX lines found in first {head_lines} lines of {path}")
    return frozenset(chars)


def get_basmala(quran: Quran) -> str:
    s1 = quran.get_sura(1)
    if not s1:
        return ""
    for ayah in s1.ayahs:
        if ayah.ayah == 1:
            return ayah.text
    return ""


def normalize_ayah_text(ayah: QuranAyah, *, basmala: str, first_only: bool) -> str:
    """Match previous pipe-row behavior: optional strip of repeated basmala on non-1 surahs."""
    text = ayah.text
    if first_only:
        return text
    if ayah.surah != 1 and ayah.ayah == 1 and basmala and text.startswith(basmala):
        return text[len(basmala) :].lstrip()
    return text


def iter_ayahs_in_order(quran: Quran):
    """Ayahs in surah order, then CSV order within each sura (loader order)."""
    for sura in quran.suras:
        yield from sura.ayahs


def filter_counts(counter: Counter[str], allowed: frozenset[str] | None) -> Counter[str]:
    if allowed is None:
        return counter
    return Counter({ch: n for ch, n in counter.items() if ch in allowed})


def print_block(counter: Counter[str], *, header: str | None, show_total: bool, blank: bool) -> None:
    if header:
        print(header)
    for ch in sorted(counter):
        print(f"U+{ord(ch):04X}\t{ch!r}\t{counter[ch]}")
    print(f"# unique code points: {len(counter)}")
    if show_total:
        print(f"# total occurrences: {sum(counter.values())}")
    if blank:
        print()


def sorted_section_keys(keys: list[str]) -> list[str]:
    numeric = sorted((k for k in keys if k.isdigit()), key=int)
    non_numeric = sorted(k for k in keys if not k.isdigit())
    return numeric + non_numeric


def run_all(
    quran: Quran,
    *,
    allowed: frozenset[str] | None,
    show_total: bool,
    first_only: bool,
) -> None:
    basmala = get_basmala(quran)
    parts: list[str] = []
    for ayah in iter_ayahs_in_order(quran):
        norm = normalize_ayah_text(ayah, basmala=basmala, first_only=first_only)
        parts.append(norm)
    counts = Counter("\n".join(parts))
    counts = filter_counts(counts, allowed)
    print_block(counts, header=None, show_total=show_total, blank=False)


def run_by_leading(
    quran: Quran,
    *,
    allowed: frozenset[str] | None,
    show_total: bool,
    sum_all_sections: bool,
    first_only: bool,
) -> None:
    basmala = get_basmala(quran)
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    line_counts: dict[str, int] = defaultdict(int)

    for ayah in iter_ayahs_in_order(quran):
        norm = normalize_ayah_text(ayah, basmala=basmala, first_only=first_only)
        if not norm:
            continue
        key = str(ayah.surah)
        groups[key].update(norm)
        line_counts[key] += 1

    grand = 0
    for key in sorted_section_keys(list(groups.keys())):
        block = filter_counts(groups[key], allowed)
        if sum_all_sections:
            grand += sum(block.values())
        print_block(
            block,
            header=f"=== leading number {key!r} ({line_counts[key]} lines) ===",
            show_total=show_total,
            blank=True,
        )

    if sum_all_sections:
        print(f"# total occurrences (all sections): {grand}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="List unique Unicode code points in quran.csv with counts.",
    )
    parser.add_argument(
        "mode",
        nargs="?",
        choices=("all", "by-leading"),
        default="all",
        help=(
            "all: entire file as one counter; "
            "by-leading: separate block per surah number (default: %(default)s)"
        ),
    )
    parser.add_argument(
        "--chars",
        choices=("selected", "all"),
        default="selected",
        help=(
            f"selected: only code points from the first {QURAN_LETTER_UNICODES_HEAD_LINES} lines of "
            "data/quran_letter_unicodes.csv; all: include every character (default: %(default)s)"
        ),
    )
    parser.add_argument(
        "--show-total",
        action="store_true",
        help="After each block, print sum of all occurrence counts (for filtered chars, counts reflect only those)",
    )
    parser.add_argument(
        "--sum-all-sections",
        action="store_true",
        help="by-leading only: after the last block, print sum of occurrences across all sections (same --chars filter)",
    )
    parser.add_argument(
        "--count-first-basmala",
        action="store_true",
        help="Count basmala text only in section 1: remove repeated basmala from non-first sections before counting",
    )
    args = parser.parse_args()
    quran = load_quran_model(QURAN_PATH)

    allowed: frozenset[str] | None = None
    if args.chars == "selected":
        allowed = parse_allowed_chars(
            QURAN_LETTER_UNICODES_PATH,
            QURAN_LETTER_UNICODES_HEAD_LINES,
        )

    if args.mode == "all":
        run_all(quran, allowed=allowed, show_total=args.show_total, first_only=args.count_first_basmala)
        return

    run_by_leading(
        quran,
        allowed=allowed,
        show_total=args.show_total,
        sum_all_sections=args.sum_all_sections,
        first_only=args.count_first_basmala,
    )


if __name__ == "__main__":
    main()
