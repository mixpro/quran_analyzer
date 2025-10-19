"""Quranic text as a sequence of single-character QuranLetter values (order preserved)."""

from collections.abc import Iterable, Iterator


class QuranLetter:
    __slots__ = ("_char",)

    def __init__(self, char: str) -> None:
        if not isinstance(char, str):
            raise TypeError("char must be str")
        if len(char) != 1:
            raise ValueError("QuranLetter holds exactly one character")
        self._char = char

    @property
    def char(self) -> str:
        return self._char

    @property
    def code_point(self) -> int:
        return ord(self._char)

    def __str__(self) -> str:
        return self._char

    def __repr__(self) -> str:
        return f"QuranLetter({self._char!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, QuranLetter):
            return NotImplemented
        return self._char == other._char

    def __hash__(self) -> int:
        return hash(self._char)


class QuranLetters:
    """Ordered sequence of QuranLetter; one entry per character in source text (repeats kept, spaces kept)."""

    __slots__ = ("_letters",)

    def __init__(self, letters: Iterable[QuranLetter]) -> None:
        self._letters = tuple(letters)
        for item in self._letters:
            if not isinstance(item, QuranLetter):
                raise TypeError("every item must be QuranLetter")

    @classmethod
    def from_text(cls, text: str) -> "QuranLetters":
        if not isinstance(text, str):
            raise TypeError("text must be str")
        return cls(QuranLetter(c) for c in text)

    def __len__(self) -> int:
        return len(self._letters)

    def __iter__(self) -> Iterator[QuranLetter]:
        return iter(self._letters)

    def __getitem__(self, index: int | slice) -> "QuranLetter | QuranLetters":
        result = self._letters[index]
        if isinstance(index, slice):
            return QuranLetters(result)
        return result

    def to_text(self) -> str:
        return "".join(letter.char for letter in self._letters)

    def __str__(self) -> str:
        return self.to_text()

    def __repr__(self) -> str:
        return f"QuranLetters({len(self)} chars)"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, QuranLetters):
            return NotImplemented
        return self._letters == other._letters

    def __hash__(self) -> int:
        return hash(self._letters)


class QuranWord:
    __slots__ = ("_letters",)

    def __init__(self, text: str) -> None:
        if not isinstance(text, str):
            raise TypeError("text must be str")
        if not text:
            raise ValueError("QuranWord cannot be empty")
        self._letters = QuranLetters.from_text(text)

    @property
    def text(self) -> str:
        return self._letters.to_text()

    @property
    def letters(self) -> QuranLetters:
        return self._letters

    def __str__(self) -> str:
        return self.text

    def __repr__(self) -> str:
        return f"QuranWord({self.text!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, QuranWord):
            return NotImplemented
        return self._letters == other._letters

    def __hash__(self) -> int:
        return hash(self._letters.to_text())


class QuranWords:
    """Ordered sequence of QuranWord; keeps repetitions and source order."""

    __slots__ = ("_words",)

    def __init__(self, words: Iterable[QuranWord]) -> None:
        self._words = tuple(words)
        for item in self._words:
            if not isinstance(item, QuranWord):
                raise TypeError("every item must be QuranWord")

    @classmethod
    def from_text(cls, text: str) -> "QuranWords":
        if not isinstance(text, str):
            raise TypeError("text must be str")
        return cls(QuranWord(w) for w in text.split())

    def __len__(self) -> int:
        return len(self._words)

    def __iter__(self) -> Iterator[QuranWord]:
        return iter(self._words)

    def __getitem__(self, index: int | slice) -> "QuranWord | QuranWords":
        result = self._words[index]
        if isinstance(index, slice):
            return QuranWords(result)
        return result

    def to_text(self, sep: str = " ") -> str:
        return sep.join(word.text for word in self._words)

    def __str__(self) -> str:
        return self.to_text()

    def __repr__(self) -> str:
        return f"QuranWords({len(self)} words)"


class QuranAyah:
    """A single ayah represented by its ordered QuranWords."""

    __slots__ = ("_surah", "_ayah", "_words")

    def __init__(self, surah: int, ayah: int, words: QuranWords) -> None:
        if not isinstance(surah, int) or surah <= 0:
            raise ValueError("surah must be a positive int")
        if not isinstance(ayah, int) or ayah <= 0:
            raise ValueError("ayah must be a positive int")
        if not isinstance(words, QuranWords):
            raise TypeError("words must be QuranWords")
        self._surah = surah
        self._ayah = ayah
        self._words = words

    @classmethod
    def from_text(cls, surah: int, ayah: int, text: str) -> "QuranAyah":
        return cls(surah, ayah, QuranWords.from_text(text))

    @property
    def surah(self) -> int:
        return self._surah

    @property
    def ayah(self) -> int:
        return self._ayah

    @property
    def words(self) -> QuranWords:
        return self._words

    @property
    def text(self) -> str:
        return self._words.to_text()

    def __repr__(self) -> str:
        return f"QuranAyah(surah={self._surah}, ayah={self._ayah}, words={len(self._words)})"


class QuranSura:
    """A single sura represented by its ordered ayahs."""

    __slots__ = ("_surah", "_ayahs")

    def __init__(self, surah: int, ayahs: Iterable[QuranAyah]) -> None:
        if not isinstance(surah, int) or surah <= 0:
            raise ValueError("surah must be a positive int")
        ayah_tuple = tuple(ayahs)
        for a in ayah_tuple:
            if not isinstance(a, QuranAyah):
                raise TypeError("every item must be QuranAyah")
            if a.surah != surah:
                raise ValueError("all ayahs must belong to the same surah")
        self._surah = surah
        self._ayahs = ayah_tuple

    @property
    def surah(self) -> int:
        return self._surah

    @property
    def ayahs(self) -> tuple[QuranAyah, ...]:
        return self._ayahs

    def __len__(self) -> int:
        return len(self._ayahs)

    def __iter__(self) -> Iterator[QuranAyah]:
        return iter(self._ayahs)

    def __getitem__(self, index: int | slice) -> "QuranAyah | tuple[QuranAyah, ...]":
        return self._ayahs[index]

    def text(self, sep: str = "\n") -> str:
        return sep.join(ayah.text for ayah in self._ayahs)

    def __repr__(self) -> str:
        return f"QuranSura(surah={self._surah}, ayahs={len(self._ayahs)})"


class Quran:
    """Whole Quran as ordered QuranSura objects."""

    __slots__ = ("_suras", "_by_surah")

    def __init__(self, suras: Iterable[QuranSura]) -> None:
        sura_tuple = tuple(suras)
        for s in sura_tuple:
            if not isinstance(s, QuranSura):
                raise TypeError("every item must be QuranSura")

        by_surah: dict[int, QuranSura] = {}
        for s in sura_tuple:
            if s.surah in by_surah:
                raise ValueError(f"duplicate surah: {s.surah}")
            by_surah[s.surah] = s

        self._suras = tuple(sorted(sura_tuple, key=lambda s: s.surah))
        self._by_surah = by_surah

    @property
    def suras(self) -> tuple[QuranSura, ...]:
        return self._suras

    def __len__(self) -> int:
        return len(self._suras)

    def __iter__(self) -> Iterator[QuranSura]:
        return iter(self._suras)

    def __getitem__(self, index: int | slice) -> "QuranSura | tuple[QuranSura, ...]":
        return self._suras[index]

    def get_sura(self, surah: int) -> QuranSura | None:
        return self._by_surah.get(surah)

    def text(self, sura_sep: str = "\n\n", ayah_sep: str = "\n") -> str:
        return sura_sep.join(s.text(sep=ayah_sep) for s in self._suras)

    def __repr__(self) -> str:
        return f"Quran(suras={len(self._suras)})"
