from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Ayah:
    surah: int
    ayah: int
    text: str

