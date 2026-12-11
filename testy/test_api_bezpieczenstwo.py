"""Zabezpieczenia API: brak identyfikatora sesji w publicznym zapisie, token moderatora, adres URL bez danych w dzienniku, retencja."""
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ.setdefault("PRAWDOWID_DZIENNIK", str(Path(tempfile.mkdtemp()) / "api.db"))

from fastapi.testclient import TestClient  # noqa: E402

from prawdowid import api  # noqa: E402
from prawdowid.dziennik import Dziennik  # noqa: E402

klient = TestClient(api.app)


def test_zapis_sprawdzenia_bez_sesji():
    r = klient.post("/api/sprawdz", json={"tekst": "Konstytucja RP weszła w życie 17 października 1997 roku.", "sesja": "tajna-sesja"})
    zapis = klient.get(f"/api/sprawdzenie/{r.json()['id']}").json()
    assert "sesja" not in zapis


def test_token_moderatora(monkeypatch):
    monkeypatch.setattr(api, "TOKEN_MODERATORA", "sekret")
    assert klient.get("/api/sprawy").status_code == 403
    assert klient.get("/api/sprawy", headers={"X-Token-Moderatora": "sekret"}).status_code == 200


def test_url_w_dzienniku_bez_parametrow_i_pii():
    r = klient.post("/api/sprawdz", json={"tekst": "http://127.0.0.1:8012/x?pesel=44051401458&mail=jan@example.com"}).json()
    assert r["status"] == "nie_mozna_sprawdzic"
    zapis = klient.get(f"/api/sprawdzenie/{r['id']}").json()
    tekst = str(zapis)
    assert "44051401458" not in tekst and "jan@example.com" not in tekst


def test_retencja_usuwa_stare_wpisy(tmp_path):
    d = Dziennik(tmp_path / "r.db")
    stary = (datetime.now(timezone.utc) - timedelta(days=8)).isoformat()
    d.zapisz({"id": "s1", "sesja": "x", "kanal": "www", "czas": stary, "pytanie": "p", "wynik": {}, "czas_ms": 1,
              "model": "m", "koszt_usd": 0, "status": "ok", "zdarzenia": []})
    d.sprzataj()
    assert d.pobierz("s1") is None
