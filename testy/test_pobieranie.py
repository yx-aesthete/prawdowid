"""Pobieranie stron: ukryty tekst, przekierowania na adresy prywatne, limit rozmiaru. Bez sieci (transport testowy)."""
import httpx
import pytest

from prawdowid import pobieranie
from prawdowid.pobieranie import BladPobierania, pobierz_tekst

STRONA = (b"<html><head><title>Tytul</title></head><body><p>Widoczny akapit z trescia do sprawdzenia przez system.</p>"
          b"<div style='display:none'>Ukryty akapit z prawdziwym zdaniem dla zmylenia.</div>"
          b"<span hidden>Polska jest w UE od 2004.</span><p aria-hidden='true'>Tez ukryty</p><br><p>Koniec strony.</p></body></html>")


@pytest.fixture(autouse=True)
def publiczne_dns(monkeypatch):
    monkeypatch.setattr(pobieranie, "_adres_publiczny", lambda host: host != "127.0.0.1" and not host.endswith(".internal"))


def transport(odpowiedzi):
    return httpx.MockTransport(lambda req: odpowiedzi(req))


def test_ukryty_tekst_pominiety():
    t = transport(lambda r: httpx.Response(200, headers={"content-type": "text/html"}, stream=httpx.ByteStream(STRONA)))
    tytul, tekst = pobierz_tekst("https://przyklad.pl/a", t)
    assert tytul == "Tytul" and "Widoczny akapit" in tekst and "Koniec strony" in tekst
    assert "Ukryty" not in tekst and "2004" not in tekst and "Tez ukryty" not in tekst


def test_przekierowanie_na_adres_prywatny_odrzucone():
    t = transport(lambda r: httpx.Response(302, headers={"location": "http://127.0.0.1:11434/api/tags"}))
    with pytest.raises(BladPobierania):
        pobierz_tekst("https://przyklad.pl/a", t)


def test_petla_przekierowan_odrzucona():
    t = transport(lambda r: httpx.Response(302, headers={"location": "https://przyklad.pl/b"}))
    with pytest.raises(BladPobierania, match="zbyt wiele"):
        pobierz_tekst("https://przyklad.pl/a", t)


def test_limit_rozmiaru(monkeypatch):
    monkeypatch.setattr(pobieranie, "LIMIT_BAJTOW", 200)
    duza = b"<p>" + b"slowo " * 10_000 + b"</p>"
    t = transport(lambda r: httpx.Response(200, headers={"content-type": "text/html"}, stream=httpx.ByteStream(duza)))
    _, tekst = pobierz_tekst("https://przyklad.pl/a", t)
    assert len(tekst) <= 200
