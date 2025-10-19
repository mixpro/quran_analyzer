"""Tests for quran_model.py domain classes."""

import pytest

from quran_model import (
    Quran,
    QuranAyah,
    QuranLetter,
    QuranLetters,
    QuranSura,
    QuranWord,
    QuranWords,
)


class TestQuranLetter:
    def test_single_char(self) -> None:
        q = QuranLetter("ب")
        assert q.char == "ب"
        assert q.code_point == ord("ب")

    def test_rejects_multi_char(self) -> None:
        with pytest.raises(ValueError, match="exactly one"):
            QuranLetter("با")

    def test_rejects_non_str(self) -> None:
        with pytest.raises(TypeError):
            QuranLetter(1)  # type: ignore[arg-type]

    def test_eq_hash(self) -> None:
        a = QuranLetter("ا")
        b = QuranLetter("ا")
        c = QuranLetter("ب")
        assert a == b
        assert a != c
        assert hash(a) == hash(b)
        assert {a, b, c} == {a, c}


class TestQuranLetters:
    def test_from_text_preserves_order_and_spaces(self) -> None:
        s = QuranLetters.from_text("a ب")
        assert len(s) == 3
        assert s.to_text() == "a ب"

    def test_slice_returns_quran_letters(self) -> None:
        s = QuranLetters.from_text("بسم")
        sub = s[1:3]
        assert isinstance(sub, QuranLetters)
        assert sub.to_text() == "سم"

    def test_eq_hash(self) -> None:
        a = QuranLetters.from_text("بس")
        b = QuranLetters.from_text("بس")
        assert a == b
        assert hash(a) == hash(b)

    def test_rejects_bad_items(self) -> None:
        with pytest.raises(TypeError):
            QuranLetters(["x"])  # type: ignore[arg-type]


class TestQuranWord:
    def test_letters_structure(self) -> None:
        w = QuranWord("بسم")
        assert w.text == "بسم"
        assert isinstance(w.letters, QuranLetters)
        assert len(w.letters) == 3

    def test_empty_rejected(self) -> None:
        with pytest.raises(ValueError):
            QuranWord("")


class TestQuranWords:
    def test_from_text_split(self) -> None:
        w = QuranWords.from_text("بِسْمِ اللَّهِ")
        assert len(w) == 2
        assert w[0].text == "بِسْمِ"
        assert w.to_text() == "بِسْمِ اللَّهِ"

    def test_slice(self) -> None:
        w = QuranWords.from_text("a b c")
        sub = w[0:2]
        assert isinstance(sub, QuranWords)
        assert len(sub) == 2


class TestQuranAyah:
    def test_from_text(self) -> None:
        a = QuranAyah.from_text(1, 1, "بِسْمِ اللَّهِ")
        assert a.surah == 1
        assert a.ayah == 1
        assert "بِسْمِ" in a.text

    def test_invalid_surah(self) -> None:
        with pytest.raises(ValueError):
            QuranAyah.from_text(0, 1, "x")


class TestQuranSura:
    def test_builds(self) -> None:
        ay1 = QuranAyah.from_text(2, 1, "ألف لام ميم")
        ay2 = QuranAyah.from_text(2, 2, "ذٰلِكَ الكِتٰبُ")
        s = QuranSura(2, [ay1, ay2])
        assert s.surah == 2
        assert len(s) == 2
        assert "ألف" in s.text()

    def test_wrong_surah_rejected(self) -> None:
        ay = QuranAyah.from_text(1, 1, "text")
        with pytest.raises(ValueError, match="same surah"):
            QuranSura(2, [ay])


class TestQuran:
    def test_duplicate_sura_rejected(self) -> None:
        s1 = QuranSura(1, [QuranAyah.from_text(1, 1, "x")])
        s1_dup = QuranSura(1, [QuranAyah.from_text(1, 2, "y")])
        with pytest.raises(ValueError, match="duplicate"):
            Quran([s1, s1_dup])

    def test_sorted_by_surah(self) -> None:
        s2 = QuranSura(2, [QuranAyah.from_text(2, 1, "b")])
        s1 = QuranSura(1, [QuranAyah.from_text(1, 1, "a")])
        q = Quran([s2, s1])
        assert [s.surah for s in q.suras] == [1, 2]
        assert q.get_sura(1) is s1
        assert q.get_sura(99) is None
