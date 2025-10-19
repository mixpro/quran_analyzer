from __future__ import annotations

from collections import Counter


def unicode_counts(text: str) -> Counter[str]:
    """Count each Unicode character (code point) in text."""
    return Counter(text)

