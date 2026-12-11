"""Wspólna logika weryfikacji dla wszystkich kanałów. Kanały tylko formatują wynik."""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from urllib.parse import urlparse

from . import WERSJA
from .bezpieczenstwo import BladWejscia, maskuj_pii, waliduj, wykryj_injekcje
from .dziennik import Dziennik
from .korpus import Indeks
from .modele import BladModelu, BrakModelu, Model
from .porownanie import Porownywacz
from .status_zrodla import StatusDomen
from .pobieranie import BladPobierania, URL_RE, pobierz_tekst, znajdz_url
from .tekst import tokeny
from .techniki import wykryj as wykryj_techniki
from .twierdzenia import Twierdzenie, wyodrebnij
from .werdykt import NIEWERYFIKOWALNE, Ocena, ocen

# Statusy techniczne: to NIE są werdykty.
STATUS_OK = "ok"
STATUS_BLAD_WEJSCIA = "doprecyzuj"
STATUS_BRAK_TWIERDZEN = "brak_twierdzen"
STATUS_AWARIA = "awaria"
STATUS_NIE_POBRANO = "nie_mozna_sprawdzic"
MAKS_ZNAKOW_STRONY = 4000
_WATKI = ThreadPoolExecutor(max_workers=4, thread_name_prefix="techniki")


def _dowod_json(d) -> dict:
    dok = d.trafienie.dokument
    return {
        "tytul": dok.tytul, "wydawca": dok.wydawca, "domena": dok.domena, "url": dok.url, "typ": dok.typ,
        "data_publikacji": dok.data_publikacji, "data_pobrania": dok.data_pobrania,
        "fragment": d.trafienie.fragment, "kierunek": d.kierunek, "przeslanka": d.przeslanka,
        "cytat_sprawdzony": d.cytat_sprawdzony, "archiwalny": d.archiwalny, "id_dokumentu": dok.id,
    }


def _ocena_json(tekst: str, rodzaj: str, o: Ocena | None) -> dict:
    if o is None:
        powod = {"opinia": "To opinia albo ocena, a nie fakt, który da się sprawdzić w źródłach.",
                 "prognoza": "To przewidywanie przyszłości. Nie da się go dziś sprawdzić.",
                 "polecenie": "To polecenie skierowane do systemu. Nie wykonujemy go i nie oceniamy."}.get(rodzaj, "")
        return {"twierdzenie": tekst, "rodzaj": rodzaj, "werdykt": NIEWERYFIKOWALNE, "sila": "brak",
                "dowody": [], "przeslanki": [], "ograniczenia": [powod]}
    return {"twierdzenie": tekst, "rodzaj": rodzaj, "werdykt": o.werdykt, "sila": o.sila,
            "dowody": [_dowod_json(d) for d in o.dowody], "przeslanki": list(o.przeslanki), "ograniczenia": list(o.ograniczenia)}


def _url_do_zapisu(url: str | None) -> str | None:
    """Adres bez parametrów i fragmentu (tam często są e-maile, PESEL, tokeny), z maskowaniem danych osobowych."""
    if not url:
        return url
    u = urlparse(url)
    return maskuj_pii(u._replace(query="", fragment="").geturl())[0]


def _bez_samych_technik(twierdzenia: list[Twierdzenie], techniki: list[dict]) -> list[Twierdzenie]:
    """Zdanie, które jest samą techniką („Media o tym milczą!”, „Udostępnij, zanim usuną!”), nie jest twierdzeniem do sprawdzenia:
    po usunięciu fragmentów technik zostaje mniej niż 2 słowa treści. Pokazujemy je tylko w karcie technik."""
    # tylko fragmenty ze słownika: model potrafi oznaczyć jako technikę całe zdanie z treścią
    fragmenty = [f["tekst"].lower() for t in techniki for f in t["fragmenty"] if f.get("pochodzenie") != "model"]
    def reszta(tekst: str) -> int:
        t = tekst.lower()
        for f in fragmenty:
            t = t.replace(f, " ")
        return len(tokeny(t))
    return [t for t in twierdzenia if t.rodzaj != "fakt" or not fragmenty or reszta(t.tekst) >= 2]


def _odwroc(o: dict) -> dict:
    """Wiadomość zaprzecza twierdzeniu („to nieprawda, że X”): X potwierdzone → wiadomość fałszywa i odwrotnie.
    „Wprowadzające w błąd” i „brak dowodów” zostają bez zmian, bo zaprzeczenie nie czyni ich rozstrzygniętymi."""
    zamiana = {"potwierdzone": "fałszywe", "fałszywe": "potwierdzone"}
    if o["werdykt"] not in zamiana:
        return {**o, "twierdzenie": f"Nieprawda, że: {o['twierdzenie']}"}
    return {**o, "werdykt": zamiana[o["werdykt"]], "twierdzenie": f"Nieprawda, że: {o['twierdzenie']}",
            "przeslanki": [f"Wiadomość zaprzecza twierdzeniu, a źródła je {'potwierdzają' if o['werdykt'] == 'potwierdzone' else 'obalają'}, więc werdykt jest odwrócony"] + o["przeslanki"]}


class Silnik:
    def __init__(self, indeks: Indeks, dziennik: Dziennik, model: Model | None = None,
                 porownywacz: Porownywacz | None = None):
        self.indeks = indeks
        self.porownywacz = porownywacz if porownywacz and porownywacz.nazwa != "brak" else None
        self.dziennik = dziennik
        self.model = model or BrakModelu()
        self.status_domen = StatusDomen()
        self.model_nazwa = self.model.nazwa + (f"; porównanie: {self.porownywacz.nazwa}" if self.porownywacz else "")

    def _twierdzenia(self, tekst: str, zdarzenia: list[dict]) -> tuple[list[Twierdzenie], float]:
        """Reguły zawsze; model (jeśli skonfigurowany) dokłada przeformułowane twierdzenia. Awaria modelu → same reguły."""
        regulowe = wyodrebnij(tekst)
        if isinstance(self.model, BrakModelu):
            return regulowe, 0.0
        try:
            z_modelu, uzycie = self.model.twierdzenia(tekst)
        except BladModelu as e:
            zdarzenia.append({"rodzaj": "model_niedostepny", "opis": str(e)})
            return regulowe, 0.0
        zdarzenia.append({"rodzaj": "model_uzyty", "opis": f"{self.model.nazwa}: {uzycie.tokeny_we}+{uzycie.tokeny_wy} tokenów"})
        inne = [t for t in regulowe if t.rodzaj != "fakt"]
        fakty = [Twierdzenie(t, "fakt") for t in z_modelu] or [t for t in regulowe if t.rodzaj == "fakt"]
        return fakty + inne, uzycie.koszt_usd

    def _ocen(self, t: Twierdzenie) -> dict:
        """Fakt: pełna ocena. Prognoza: tylko gdy fact-checker ocenił już to samo twierdzenie („Unia zakaże…”)."""
        if t.rodzaj == "fakt" and t.odwrocone:
            return _odwroc(_ocena_json(t.tekst, t.rodzaj, ocen(t.tekst, self.indeks, porownywacz=self.porownywacz)))
        if t.rodzaj == "fakt":
            return _ocena_json(t.tekst, t.rodzaj, ocen(t.tekst, self.indeks, porownywacz=self.porownywacz))
        if t.rodzaj == "prognoza":
            o = ocen(t.tekst, self.indeks, porownywacz=self.porownywacz)
            if any(d.kierunek in ("przeciw", "myli") and d.trafienie.dokument.typ == "fact-check" for d in o.dowody):
                return _ocena_json(t.tekst, t.rodzaj, o)
        return _ocena_json(t.tekst, t.rodzaj, None)

    def sprawdz(self, tekst: str, kanal: str, sesja: str | None = None) -> dict:
        start = time.perf_counter()
        koszt = 0.0
        sesja = sesja or uuid.uuid4().hex[:12]
        id_ = uuid.uuid4().hex[:12]
        czas = datetime.now(timezone.utc).isoformat()
        zdarzenia: list[dict] = []
        try:
            surowy = waliduj(tekst)
        except BladWejscia as e:
            return self._koniec(id_, sesja, kanal, czas, "", STATUS_BLAD_WEJSCIA, {"komunikat": str(e), "twierdzenia": []}, zdarzenia, start)
        url = znajdz_url(surowy)
        url_jawny = _url_do_zapisu(url)  # do dziennika i odpowiedzi: bez parametrów zapytania, z maskowaniem PII
        uwaga_strony = ""
        ostrz = self.status_domen.ostrzezenie(url)
        if ostrz:
            zdarzenia.append({"rodzaj": "ostrzezenie_statusu_zrodla", "opis": ostrz["domena"]})
        if url:
            try:
                tytul, tresc_strony = pobierz_tekst(url)
            except BladPobierania as e:
                zdarzenia.append({"rodzaj": "blad_pobierania", "opis": str(e)})
                reszta = URL_RE.sub(" ", surowy).strip()
                if not any(t.rodzaj == "fakt" for t in wyodrebnij(reszta)):
                    wynik = {"komunikat": f"Nie mogę sprawdzić tej strony: {e} To nie jest ocena treści. Możesz wkleić sam tekst.", "twierdzenia": [], "url": url_jawny, "ostrzezenie_zrodla": ostrz}
                    return self._koniec(id_, sesja, kanal, czas, url_jawny, STATUS_NIE_POBRANO, wynik, zdarzenia, start)
                # Strona niedostępna, ale wiadomość sama zawiera twierdzenie: sprawdzamy tylko tekst i mówimy to wprost.
                uwaga_strony = f"Nie mogę pobrać strony ({e}). Sprawdziłem tylko tekst Twojej wiadomości, nie treść strony."
                surowy = reszta
            else:
                reszta = URL_RE.sub(" ", surowy).strip()
                surowy = f"{reszta} {tytul}. {tresc_strony[:MAKS_ZNAKOW_STRONY]}".strip()
                if len(tresc_strony) > MAKS_ZNAKOW_STRONY:
                    uwaga_strony = (f"Strona jest długa: sprawdziliśmy tytuł i pierwsze {MAKS_ZNAKOW_STRONY} znaków tekstu. "
                                    "Dalsza część nie została oceniona; możesz wkleić konkretny fragment.")
        zamaskowany, pii = maskuj_pii(surowy)
        if pii:
            zdarzenia.append({"rodzaj": "pii_zamaskowane", "opis": ", ".join(pii)})
        for frag in wykryj_injekcje(zamaskowany):
            zdarzenia.append({"rodzaj": "proba_injekcji", "opis": frag[:120]})
        try:
            # Propozycje technik od modelu liczą się równolegle ze sprawdzaniem twierdzeń (krótszy czas odpowiedzi);
            # filtr „zdanie = sama technika” korzysta tylko ze słownika, więc nie czeka na model.
            techniki_model = _WATKI.submit(wykryj_techniki, zamaskowany, self.porownywacz) if self.porownywacz else None
            techniki_slownik = wykryj_techniki(zamaskowany, None)
            twierdzenia, koszt = self._twierdzenia(zamaskowany, zdarzenia)
            twierdzenia = _bez_samych_technik(twierdzenia, techniki_slownik)
            if not [t for t in twierdzenia if t.rodzaj != "polecenie"]:
                techniki = techniki_model.result() if techniki_model else techniki_slownik
                wynik = {"komunikat": "Nie znalazłem w wiadomości twierdzenia, które da się sprawdzić. Napisz jednym zdaniem, co chcesz zweryfikować.", "twierdzenia": [_ocena_json(t.tekst, t.rodzaj, None) for t in twierdzenia], "techniki": techniki, "tekst_analizowany": zamaskowany[:6000]}
                return self._koniec(id_, sesja, kanal, czas, zamaskowany, STATUS_BRAK_TWIERDZEN, wynik, zdarzenia, start, koszt)
            oceny = [self._ocen(t) for t in twierdzenia]
            techniki = techniki_model.result() if techniki_model else techniki_slownik
        except Exception as e:  # awaria nie może udawać wyniku merytorycznego
            zdarzenia.append({"rodzaj": "awaria", "opis": type(e).__name__})
            wynik = {"komunikat": "Wystąpił błąd techniczny. To nie jest ocena treści. Spróbuj ponownie za chwilę.", "twierdzenia": []}
            return self._koniec(id_, sesja, kanal, czas, zamaskowany, STATUS_AWARIA, wynik, zdarzenia, start)
        for o in oceny:
            if o["werdykt"] == "brak wystarczających dowodów" and o["rodzaj"] == "fakt":
                zdarzenia.append({"rodzaj": "wstrzymanie", "opis": o["twierdzenie"][:120]})
                o["sprawa"] = self.dziennik.sprawy.zglos(o["twierdzenie"])
                if o["sprawa"]["przekazana"]:
                    zdarzenia.append({"rodzaj": "sprawa_przekazana", "opis": o["sprawa"]["id"]})
        wynik = {"komunikat": uwaga_strony, "twierdzenia": oceny, "techniki": techniki, "tekst_analizowany": zamaskowany[:6000], "url": url_jawny, "ostrzezenie_zrodla": ostrz, "pii_zamaskowane": pii, "proby_sterowania": len(wykryj_injekcje(zamaskowany))}
        return self._koniec(id_, sesja, kanal, czas, zamaskowany, STATUS_OK, wynik, zdarzenia, start, koszt)

    def _koniec(self, id_, sesja, kanal, czas, pytanie, status, wynik, zdarzenia, start, koszt=0.0) -> dict:
        ms = int((time.perf_counter() - start) * 1000)
        rek = {"id": id_, "sesja": sesja, "kanal": kanal, "czas": czas, "pytanie": pytanie, "status": status,
               "wynik": wynik, "czas_ms": ms, "model": self.model_nazwa, "koszt_usd": koszt, "zdarzenia": zdarzenia,
               "wersja": WERSJA}
        self.dziennik.zapisz(rek)
        return rek
