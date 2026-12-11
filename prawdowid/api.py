"""Serwer HTTP: kanał WWW (JSON + strona) i adapter demonstracyjny SMS na tym samym rdzeniu."""
from __future__ import annotations

import hashlib
import json
import os
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import Depends, FastAPI, Form, Header, HTTPException, Request
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .dziennik import Dziennik
from .kanaly.tekstowy import formatuj
from .korpus import Indeks, wczytaj
from .modele import z_konfiguracji
from .porownanie import z_konfiguracji as porownanie_z_konfiguracji
from .silnik import Silnik
from .techniki import slownik as slownik_technik

KATALOG = Path(__file__).resolve().parent.parent
KORPUS = Path(os.environ.get("PRAWDOWID_KORPUS", KATALOG / "dane" / "korpus.jsonl"))
DZIENNIK = Path(os.environ.get("PRAWDOWID_DZIENNIK", KATALOG / "dane" / "dziennik.db"))
LIMIT_NA_MINUTE = int(os.environ.get("PRAWDOWID_LIMIT", "30"))
LIMIT_GLOBALNY = int(os.environ.get("PRAWDOWID_LIMIT_GLOBALNY", "600"))  # wszystkie kanały razem, na minutę
MAKS_KLUCZY = 10_000
# Token moderatora: gdy ustawiony, kolejka spraw wymaga nagłówka X-Token-Moderatora (w pilotażu zamiast tego logowanie).
TOKEN_MODERATORA = os.environ.get("PRAWDOWID_TOKEN_MODERATORA", "")
# Sól do skrótu numeru SMS: bez niej skrót znanego numeru dałoby się policzyć i usunąć cudzą sesję.
SOL = os.environ.get("PRAWDOWID_SOL") or os.urandom(16).hex()

silnik = Silnik(Indeks(wczytaj(KORPUS)), Dziennik(DZIENNIK), z_konfiguracji(), porownanie_z_konfiguracji())
app = FastAPI(title="PRAWDOWID", description="Weryfikacja doniesień na jawnym katalogu źródeł", version="0.1.0")
_okna: dict[str, deque] = defaultdict(deque)


def _okno(klucz: str, limit: int, teraz: float) -> None:
    okno = _okna[klucz]
    while okno and teraz - okno[0] > 60:
        okno.popleft()
    if len(okno) >= limit:
        raise HTTPException(429, "Za dużo zapytań. Odczekaj minutę.")
    okno.append(teraz)


def _limit(klient: str) -> None:
    """Limit na klienta i globalny (pole From w SMS jest pod kontrolą nadawcy, więc sam limit na klienta nie wystarcza)."""
    teraz = time.monotonic()
    if len(_okna) > MAKS_KLUCZY:  # puste i stare okna nie rosną bez końca
        for k in [k for k, o in _okna.items() if not o or teraz - o[-1] > 60]:
            del _okna[k]
    _okno("*", LIMIT_GLOBALNY, teraz)
    _okno(klient, LIMIT_NA_MINUTE, teraz)


def _moderator(x_token_moderatora: str = Header("")) -> None:
    if TOKEN_MODERATORA and x_token_moderatora != TOKEN_MODERATORA:
        raise HTTPException(403, "Kolejka moderatora wymaga tokenu.")


class Zapytanie(BaseModel):
    tekst: str = Field(..., max_length=6000)
    sesja: str | None = Field(None, max_length=40)


@app.post("/api/sprawdz")
def sprawdz(z: Zapytanie, request: Request) -> dict:
    _limit(request.client.host if request.client else "?")
    return silnik.sprawdz(z.tekst, kanal="www", sesja=z.sesja)


@app.get("/api/sprawdzenie/{id_}")
def sprawdzenie(id_: str) -> dict:
    rek = silnik.dziennik.pobierz(id_)
    if not rek:
        raise HTTPException(404, "Nie ma takiego sprawdzenia (mogło zostać usunięte po okresie retencji).")
    return {k: v for k, v in rek.items() if k != "sesja"}  # identyfikator sesji nie wychodzi poza właściciela


@app.delete("/api/sesja/{sesja}")
def usun_sesje(sesja: str) -> dict:
    return {"usunieto": silnik.dziennik.usun_sesje(sesja)}


@app.get("/api/statystyki")
def statystyki() -> dict:
    return {**silnik.dziennik.statystyki(), "dokumentow": len(silnik.indeks.dokumenty),
            "domen": len({d.domena for d in silnik.indeks.dokumenty})}


@app.get("/api/zrodla")
def zrodla() -> dict:
    """Lista źródeł do audytu: każdy dokument korpusu z wydawcą, typem, datami i licencją."""
    docs = silnik.indeks.dokumenty
    return {"dokumentow": len(docs), "domen": len({d.domena for d in docs}),
            "dokumenty": [{"id": d.id, "tytul": d.tytul, "wydawca": d.wydawca, "domena": d.domena, "url": d.url, "typ": d.typ,
                           "data_publikacji": d.data_publikacji, "data_pobrania": d.data_pobrania, "licencja": d.licencja} for d in docs]}


@app.post("/kanal/sms", response_class=PlainTextResponse)
def sms(request: Request, From: str = Form("", max_length=32), Body: str = Form("", max_length=6000)) -> str:
    """Adapter demonstracyjny: webhook w formacie typowej bramki SMS (pola From, Body). Odpowiedź: treść SMS."""
    _limit("sms:" + From)
    sesja = "sms-" + hashlib.sha256((SOL + From).encode()).hexdigest()[:12]  # numeru nie zapisujemy, tylko skrót z solą
    rek = silnik.sprawdz(Body, kanal="sms", sesja=sesja)
    return formatuj(rek, link_szczegolow=f"/s/{rek['id']}")


@app.get("/api/sprawy", dependencies=[Depends(_moderator)])
def sprawy() -> list[dict]:
    """Kolejka moderatora (w pilotażu za logowaniem; w demo otwarta, bez danych osobowych)."""
    return silnik.dziennik.sprawy.lista()


@app.post("/api/sprawy/{id_}/zamknij", dependencies=[Depends(_moderator)])
def zamknij_sprawe(id_: str) -> dict:
    return {"zamknieta": silnik.dziennik.sprawy.zamknij(id_)}


WEB = KATALOG / "web"
app.mount("/static", StaticFiles(directory=WEB), name="static")


@app.get("/")
def strona() -> FileResponse:
    return FileResponse(WEB / "index.html")


@app.get("/telefon")
def telefon() -> FileResponse:
    return FileResponse(WEB / "telefon.html")


@app.get("/moderator")
def moderator() -> FileResponse:
    return FileResponse(WEB / "moderator.html")


@app.get("/api/techniki")
def api_techniki() -> list[dict]:
    """Jawny słownik technik manipulacji: nazwa, jak działa, źródło taksonomii, wzorce."""
    return [{"id": t.id, "nazwa": t.nazwa, "jak_dziala": t.jak_dziala, "zrodlo": t.zrodlo,
             "wzorce": [w.pattern for w in t.wzorce]} for t in slownik_technik()]


@app.get("/jakosc")
def jakosc() -> FileResponse:
    return FileResponse(WEB / "jakosc.html")


@app.get("/api/jakosc")
def api_jakosc() -> dict:
    """Wyniki ewaluacji (generuje `make eval`): wszystkie zestawy, oba tryby, z oznaczeniem, które są ślepe."""
    plik = KATALOG / "dane" / "jakosc.json"
    if not plik.exists():
        raise HTTPException(404, "Brak raportu jakości. Uruchom: make eval.")
    return json.loads(plik.read_text(encoding="utf-8"))


@app.get("/s/{id_}")
def strona_sprawdzenia(id_: str) -> FileResponse:
    return FileResponse(WEB / "index.html")
