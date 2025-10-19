"""Tests for FastAPI routes in api.py."""

import pytest
from fastapi.testclient import TestClient

from api import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


class TestHealth:
    def test_health(self, client: TestClient) -> None:
        r = client.get("/v1/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


class TestSurahs:
    def test_list_surahs(self, client: TestClient) -> None:
        r = client.get("/v1/surahs")
        assert r.status_code == 200
        data = r.json()
        assert data["count"] == 114
        assert len(data["surahs"]) == 114
        assert data["surahs"][0] == 1
        assert data["surahs"][-1] == 114


class TestSurahAyahs:
    def test_surah_1(self, client: TestClient) -> None:
        r = client.get("/v1/surah/1/ayahs")
        assert r.status_code == 200
        data = r.json()
        assert data["surah"] == 1
        assert data["count"] == 7
        assert data["ayahs"][0]["ayah"] == 1
        assert "بِسمِ" in data["ayahs"][0]["text"] or "بِسْمِ" in data["ayahs"][0]["text"]

    def test_surah_not_found(self, client: TestClient) -> None:
        r = client.get("/v1/surah/999/ayahs")
        assert r.status_code == 404


class TestStatsUnicode:
    def test_full_corpus(self, client: TestClient) -> None:
        r = client.get("/v1/stats/unicode")
        assert r.status_code == 200
        data = r.json()
        assert data["scope"] == {"surah": None}
        assert data["unique"] >= 1
        assert len(data["items"]) == data["unique"]
        first = data["items"][0]
        assert "codepoint" in first and "char" in first and "count" in first

    def test_scoped_surah(self, client: TestClient) -> None:
        r = client.get("/v1/stats/unicode", params={"surah": 1})
        assert r.status_code == 200
        data = r.json()
        assert data["scope"] == {"surah": 1}
        assert data["unique"] >= 1

    def test_surah_not_found(self, client: TestClient) -> None:
        r = client.get("/v1/stats/unicode", params={"surah": 999})
        assert r.status_code == 404
