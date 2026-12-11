"""Twierdzenia o datach aktów prawnych („konstytucja weszła w życie w 1989”, „ustawę o CPK przegłosowali w 2021”).

Akty z ELI mają w treści linię „… – wejście w życie: RRRR-MM-DD”, a w tytule datę uchwalenia („z dnia 10 maja 2018 r.”).
Porównujemy datę z twierdzenia z dokładnością, z jaką ją podano (rok, miesiąc i rok, pełna data).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .korpus import Dokument
from .tekst import bez_ogonkow, tokeny

# Potoczne nazwy aktów → słowa z ich tytułów. Jawna lista, rozszerzana razem z korpusem.
NAZWY_POTOCZNE = {
    r"\b500\s*(?:\+|plus)": "o pomocy państwa w wychowywaniu dzieci",
    r"\b800\s*(?:\+|plus)": "o pomocy państwa w wychowywaniu dzieci",
    r"\bcpk\b": "Centralnym Porcie Komunikacyjnym",
    r"\bnbp\b": "Narodowym Banku Polskim",
    r"\bspecustaw\w*\s+(?:o\s+pomocy\s+)?(?:dla\s+)?ukrai\w*": "o pomocy obywatelom Ukrainy",
    r"\b(?:zamroż\w*|zamroz\w*|mrożeni\w*|mrozeni\w*)\s+cen\w*\s+(?:prądu|pradu|energii)": "środkach nadzwyczajnych cen energii elektrycznej",
}

_WEJSCIE = re.compile(r"wesz\w*\s+w\s+zyci|wejdzi\w*\s+w\s+zyci|wchodz\w*\s+w\s+zyci|obowiazuj\w*|zacz\w*\s+obowiaz|weszl\w*|weszlo"
                     # „Polska jest w UE / członkiem UE od 1 maja 2004”: stan od dnia wejścia w życie aktu (np. traktatu akcesyjnego)
                     r"|\b(?:jest|sa|jestesmy)\b(?:\s+\w+){0,4}?\s+od\s+(?:\d|stycz|lut|marc|kwie|maj|czerw|lip|sierp|wrze|pazdz|listop|grud)", re.I)
_UCHWALENIE = re.compile(r"przeglosow\w*|uchwal\w*|przyje\w*|podpisa\w*", re.I)
_LINIA_WEJSCIA = re.compile(r"[^\n]*wejście w życie: (\d{4})-(\d{2})-(\d{2})\.?")
_MIESIACE = ("stycz", "lut", "marc", "kwie", "maj", "czerw", "lip", "sierp", "wrze", "pazdz", "listop", "grud")
_MIES = "|".join(_MIESIACE)
_PELNA = re.compile(rf"\b(\d{{1,2}})\s+({_MIES})[a-z]*\s+(\d{{4}}|\d{{2}})\b")
_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_MIES_ROK = re.compile(rf"\b({_MIES})[a-z]*\s+(\d{{4}})\b")
_ROK = re.compile(r"\b(1[89]\d{2}|20\d{2})\b")
_DATA_TYTULU = re.compile(rf"z dnia (\d{{1,2}}) ({_MIES})[a-z]* (\d{{4}})")
_OGOLNE = frozenset(tokeny("ustawa ustawy dnia rozporządzenie zmianie sprawie prawda zgadza dobrze pamiętam kojarzę wtedy jako"
                          " polska polskiej rzeczpospolita rzeczypospolitej"))
_DZIEN_MIES = re.compile(rf"\b(\d{{1,2}})\s+({_MIES})[a-z]*\b(?!\s+\d)")


@dataclass(frozen=True)
class FaktDaty:
    kierunek: str  # za | przeciw
    fragment: str
    przeslanka: str


def rozwin_nazwy(tekst: str) -> str:
    """Dopisuje do twierdzenia słowa z tytułu aktu, gdy użyto nazwy potocznej („500 plus”)."""
    dodatki = [v for k, v in NAZWY_POTOCZNE.items() if re.search(k, tekst, re.I)]
    return f"{tekst} ({'; '.join(dodatki)})" if dodatki else tekst


def _rok(r: str) -> int:
    n = int(r)
    return n if n > 100 else (1900 + n if n > 30 else 2000 + n)


def daty_twierdzenia(tekst: str) -> list[tuple[int, int | None, int | None]]:
    """Daty z twierdzenia jako (rok, miesiąc|None, dzień|None); najdokładniejsze, jakie podano."""
    t = bez_ogonkow(tekst.lower())
    pelne = [(_rok(r), _MIESIACE.index(m) + 1, int(d)) for d, m, r in _PELNA.findall(t)]
    pelne += [(int(r), int(m), int(d)) for r, m, d in _ISO.findall(t)]
    if pelne:
        # „z 27 października 2022 weszła w życie 4 listopada tamtego roku”: dzień i miesiąc bez roku biorą rok z twierdzenia
        rok = pelne[-1][0]
        pelne += [(rok, _MIESIACE.index(m) + 1, int(d)) for d, m in _DZIEN_MIES.findall(t)]
        return pelne
    mr = [(int(r), _MIESIACE.index(m) + 1, None) for m, r in _MIES_ROK.findall(t)]
    return mr or [(int(r), None, None) for r in _ROK.findall(t)]


def _zgodne(d: tuple, wzor: tuple[int, int, int]) -> bool:
    return all(x is None or x == y for x, y in zip(d, wzor))


def _opis(d: tuple) -> str:
    r, m, dz = d
    return f"{dz}.{m:02d}.{r}" if dz else (f"{m:02d}.{r}" if m else str(r))


def pozycja_w_twierdzeniu(twierdzenie: str, dok: Dokument) -> int:
    """Miejsce pierwszego słowa z tytułu aktu w twierdzeniu. Akt wymieniony na początku jest podmiotem
    („Konstytucja weszła w życie…, razem z ustawą o NBP” dotyczy Konstytucji)."""
    tyt = set(tokeny(dok.tytul)) - _OGOLNE
    tok = tokeny(bez_ogonkow(rozwin_nazwy(twierdzenie).lower()))
    return next((i for i, w in enumerate(tok) if w in tyt and not w.isdigit()), len(tok))


def wspolne_z_tytulem(twierdzenie: str, dok: Dokument) -> int:
    t = bez_ogonkow(rozwin_nazwy(twierdzenie).lower())
    return len({w for w in (set(tokeny(t)) & set(tokeny(dok.tytul))) - _OGOLNE if not w.isdigit()})


def ocen_date_aktu(twierdzenie: str, dok: Dokument) -> FaktDaty | None:
    """Wynik tylko gdy twierdzenie dotyczy tego aktu (wspólne słowo z tytułu) i mówi o jego dacie."""
    if dok.typ != "urzedowe":
        return None
    t = bez_ogonkow(rozwin_nazwy(twierdzenie).lower())
    wspolne = (set(tokeny(t)) & set(tokeny(dok.tytul))) - _OGOLNE
    wspolne = {w for w in wspolne if not w.isdigit()}
    daty = daty_twierdzenia(twierdzenie)
    if not wspolne or not daty:
        return None
    if _WEJSCIE.search(t):
        m = _LINIA_WEJSCIA.search(dok.tresc)
        if not m:
            return None
        wzor, fragment, co = (int(m[1]), int(m[2]), int(m[3])), m.group(0).strip(), "wejście w życie"
    elif _UCHWALENIE.search(t):
        m = _DATA_TYTULU.search(bez_ogonkow(dok.tytul.lower()))
        if not m:
            return None
        wzor, fragment, co = (int(m[3]), _MIESIACE.index(m[2]) + 1, int(m[1])), dok.tytul, "data uchwalenia"
    else:
        return None
    if co == "wejście w życie":
        # Data uchwalenia z tytułu („ustawa z 27 października 2022”) nie jest datą wejścia w życie: pomijamy ją.
        mt = _DATA_TYTULU.search(bez_ogonkow(dok.tytul.lower()))
        uchw = (int(mt[3]), _MIESIACE.index(mt[2]) + 1, int(mt[1])) if mt else None
        daty = [d for d in daty if not (uchw and d == uchw and d != wzor)] or daty
    if any(_zgodne(d, wzor) for d in daty):
        return FaktDaty("za", fragment, f"{co} według aktu: {_opis(wzor)}, zgodnie z twierdzeniem")
    return FaktDaty("przeciw", fragment, f"{co} według aktu: {_opis(wzor)}, a twierdzenie podaje {', '.join(_opis(d) for d in daty)}")
