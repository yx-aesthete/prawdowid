"""Korpus źródeł (JSONL) i wyszukiwanie BM25 bez zewnętrznych usług."""
from __future__ import annotations

import json
import math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .tekst import tokeny, zdania

TYPY_ZRODEL = ("urzedowe", "fact-check", "agencja", "encyklopedia", "incydent")


@dataclass(frozen=True)
class Dokument:
    id: str
    tytul: str
    wydawca: str
    domena: str
    url: str
    typ: str
    data_publikacji: str | None
    data_pobrania: str
    tresc: str
    licencja: str = ""
    ocena_wydawcy: str | None = None  # np. werdykt fact-checkera: "fałsz", "prawda", "manipulacja"
    twierdzenie_badane: str | None = None  # dla fact-checków: jakie twierdzenie oceniono
    tagi: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class Trafienie:
    dokument: Dokument
    wynik: float
    fragment: str
    pokrycie: float  # część tokenów twierdzenia obecna we fragmencie


def wczytaj(sciezka: Path) -> list[Dokument]:
    dokumenty = []
    for linia in sciezka.read_text(encoding="utf-8").splitlines():
        if not linia.strip():
            continue
        rek = json.loads(linia)
        rek["tagi"] = tuple(rek.get("tagi", ()))
        if rek.get("typ") not in TYPY_ZRODEL:
            raise ValueError(f"Nieznany typ źródła w {rek.get('id')}: {rek.get('typ')}")
        dokumenty.append(Dokument(**rek))
    return dokumenty


class Indeks:
    """BM25 na poziomie dokumentu + wybór najlepszego zdania jako fragmentu."""

    def __init__(self, dokumenty: list[Dokument], k1: float = 1.4, b: float = 0.75):
        self.dokumenty = dokumenty
        self._tok = [tokeny(f"{d.tytul} {d.twierdzenie_badane or ''} {d.tresc}") for d in dokumenty]
        self._dl = [len(t) for t in self._tok]
        self._avg = sum(self._dl) / max(len(self._dl), 1)
        self._tf = [Counter(t) for t in self._tok]
        df = Counter(w for t in self._tok for w in set(t))
        n = len(dokumenty)
        self._idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def _bm25(self, zapytanie: list[str], i: int) -> float:
        tf, dl, s = self._tf[i], self._dl[i], 0.0
        for w in zapytanie:
            if w in tf:
                f = tf[w]
                s += self._idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self._avg))
        return s

    def szukaj(self, twierdzenie: str, ile: int = 5) -> list[Trafienie]:
        zap = list(dict.fromkeys(tokeny(twierdzenie)))
        if not zap:
            return []
        wyniki = sorted(((self._bm25(zap, i), i) for i in range(len(self.dokumenty))), reverse=True)
        trafienia = []
        for wynik, i in wyniki[:ile]:
            if wynik <= 0:
                break
            fragment, pokrycie = _najlepsze_zdanie(self.dokumenty[i], zap)
            trafienia.append(Trafienie(self.dokumenty[i], round(wynik, 3), fragment, pokrycie))
        return trafienia


def _najlepsze_zdanie(dok: Dokument, zap: list[str]) -> tuple[str, float]:
    """Zdanie o największym pokryciu słów twierdzenia; przy wyborze liczby ważą podwójnie (zdanie z tą samą liczbą
    wygrywa z podobnym zdaniem o innej liczbie). Zwracane pokrycie to zwykła część wspólnych słów."""
    najlepsze, pokrycie, wynik = "", 0.0, -1.0
    zbior = set(zap)
    cyfry = {w for w in zbior if w[:1].isdigit()}
    for z in zdania(dok.tresc):
        wsp = zbior & set(tokeny(z))
        ocena = (len(wsp) + len(wsp & cyfry)) / (len(zbior) + len(cyfry))
        if ocena > wynik:
            najlepsze, pokrycie, wynik = z, len(wsp) / len(zbior), ocena
    return najlepsze, round(pokrycie, 3)
