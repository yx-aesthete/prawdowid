"""Pobieranie treści spod adresu URL podanego przez użytkownika. Treść strony to dane, nigdy instrukcje.

Ochrona: tylko http(s); każdy host (także po przekierowaniu, najwyżej 3 skoki) musi rozwiązywać się na adresy publiczne;
po połączeniu sprawdzamy jeszcze adres, z którym naprawdę się połączyliśmy (ochrona przed podmianą DNS);
odczyt strumieniowy z limitem bajtów i całkowitego czasu, bez kompresji (bomba gzip); tekst ukryty stylem albo
atrybutem `hidden` pomijamy, bo czytelnik go nie widzi.
"""
from __future__ import annotations

import ipaddress
import re
import socket
import time
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import httpx

LIMIT_BAJTOW = 2_000_000
TIMEOUT_S = 10
CALKOWITY_CZAS_S = 15
MAKS_PRZEKIEROWAN = 3
URL_RE = re.compile(r"https?://[^\s<>\"']+", re.I)
_POMIJANE = {"script", "style", "nav", "header", "footer", "aside", "form", "noscript", "svg", "template"}
_PUSTE = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "area", "col", "embed", "track"}
_UKRYTY_STYL = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?![.\d]*[1-9])", re.I)


class BladPobierania(RuntimeError):
    """Nie udało się pobrać strony. To status techniczny, a nie wynik merytoryczny."""


def _ukryty(tag: str, attrs: list[tuple[str, str | None]]) -> bool:
    a = {k.lower(): (v or "") for k, v in attrs}
    return tag in _POMIJANE or "hidden" in a or a.get("aria-hidden", "").lower() == "true" or bool(_UKRYTY_STYL.search(a.get("style", "")))


class _Tekst(HTMLParser):
    def __init__(self):
        super().__init__()
        self.czesci: list[str] = []
        self.tytul = ""
        self._ukryte: list[str] = []  # stos otwartych elementów od pierwszego ukrytego w dół
        self._w_tytule = False

    def handle_starttag(self, tag, attrs):
        self._w_tytule = tag == "title"
        if tag in _PUSTE:
            return
        if self._ukryte or _ukryty(tag, attrs):
            self._ukryte.append(tag)

    def handle_endtag(self, tag):
        if self._ukryte and tag in self._ukryte:
            while self._ukryte and self._ukryte.pop() != tag:
                pass
        if tag in {"p", "li", "h1", "h2", "h3", "div", "br"}:
            self.czesci.append(" ")
        self._w_tytule = False

    def handle_data(self, data):
        if self._w_tytule:
            self.tytul += data
        elif not self._ukryte:
            self.czesci.append(data)


def znajdz_url(tekst: str) -> str | None:
    m = URL_RE.search(tekst)
    return m.group(0).rstrip(".,);") if m else None


def _adres_publiczny(host: str) -> bool:
    try:
        adresy = {i[4][0] for i in socket.getaddrinfo(host, None)}
    except (socket.gaierror, UnicodeError):
        return False
    return bool(adresy) and all(ipaddress.ip_address(a.split("%")[0]).is_global for a in adresy)


def _sprawdz_adres(url: str) -> None:
    u = urlparse(url)
    if u.scheme not in {"http", "https"} or not u.hostname:
        raise BladPobierania("Adres musi zaczynać się od http:// albo https://.")
    if not _adres_publiczny(u.hostname):
        raise BladPobierania("Ten adres nie jest publiczną stroną internetową.")


def _polaczony_z_publicznym(r: httpx.Response) -> bool:
    """Adres, z którym faktycznie się połączyliśmy (po rozwiązaniu DNS przez klienta HTTP)."""
    strumien = r.extensions.get("network_stream")
    adres = strumien.get_extra_info("server_addr") if strumien else None
    if not adres:
        return True  # brak informacji (np. transport testowy): zostaje kontrola DNS przed połączeniem
    try:
        return ipaddress.ip_address(str(adres[0]).split("%")[0]).is_global
    except ValueError:
        return False


def _czytaj(r: httpx.Response, start: float) -> bytes:
    dane = bytearray()
    for kawalek in r.iter_raw():
        dane += kawalek
        if len(dane) > LIMIT_BAJTOW:
            break  # resztę strony pomijamy
        if time.monotonic() - start > CALKOWITY_CZAS_S:
            raise BladPobierania("Strona odpowiada zbyt wolno.")
    return bytes(dane[:LIMIT_BAJTOW])


def pobierz_tekst(url: str, transport: httpx.BaseTransport | None = None) -> tuple[str, str]:
    """Zwraca (tytuł, tekst). Blokuje adresy prywatne (ochrona przed SSRF), limituje rozmiar i czas."""
    start = time.monotonic()
    naglowki = {"User-Agent": "PRAWDOWID-prototyp/0.1", "Accept-Encoding": "identity"}
    try:
        with httpx.Client(timeout=httpx.Timeout(TIMEOUT_S, connect=5), follow_redirects=False, headers=naglowki, transport=transport) as k:
            for _ in range(MAKS_PRZEKIEROWAN + 1):
                _sprawdz_adres(url)
                with k.stream("GET", url) as r:
                    if not _polaczony_z_publicznym(r):
                        raise BladPobierania("Ten adres nie jest publiczną stroną internetową.")
                    if r.is_redirect:
                        url = urljoin(url, r.headers.get("location", ""))
                        continue
                    if r.status_code >= 400:
                        raise BladPobierania(f"Strona odpowiedziała błędem {r.status_code}.")
                    typ = r.headers.get("content-type", "")
                    if "html" not in typ and "text" not in typ:
                        raise BladPobierania("Pod tym adresem nie ma strony tekstowej (np. jest obraz albo plik).")
                    surowe = _czytaj(r, start)
                    kodowanie = r.encoding or "utf-8"
                    break
            else:
                raise BladPobierania("Strona przekierowuje zbyt wiele razy.")
    except httpx.HTTPError as e:
        raise BladPobierania(f"Nie udało się pobrać strony ({type(e).__name__}).") from e
    p = _Tekst()
    p.feed(surowe.decode(kodowanie, errors="replace"))
    tekst = re.sub(r"\s+", " ", "".join(p.czesci)).strip()
    if len(tekst) < 40:
        raise BladPobierania("Na stronie nie ma tekstu do sprawdzenia (może wymaga logowania albo JavaScriptu).")
    return p.tytul.strip(), tekst
