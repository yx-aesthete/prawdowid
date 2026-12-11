"""Karta „Jak tekst próbuje sterować”: techniki manipulacji z jawnego słownika (dane/techniki.yaml).

To NIE jest werdykt. Prawdziwy tekst też może używać języka emocji. Pokazujemy fragment, nazwę techniki
i jedno zdanie, jak działa, a wniosek zostawiamy czytelnikowi. Słownik nie zawiera nazw partii ani osób.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from .tekst import bez_ogonkow

SLOWNIK = Path(__file__).resolve().parent.parent / "dane" / "techniki.yaml"


@dataclass(frozen=True)
class Technika:
    id: str
    nazwa: str
    jak_dziala: str
    zrodlo: str
    wzorce: tuple[re.Pattern, ...]
    dla_modelu: str = ""


@lru_cache(maxsize=1)
def slownik(sciezka: Path = SLOWNIK) -> tuple[Technika, ...]:
    dane = yaml.safe_load(sciezka.read_text(encoding="utf-8"))["techniki"]
    return tuple(Technika(t["id"], t["nazwa"], t["jak_dziala"], t["zrodlo"],
                          tuple(re.compile(w, re.I) for w in t["wzorce"]), t.get("dla_modelu", "")) for t in dane)


MIN_FRAGMENT, MAX_FRAGMENT = 4, 160
STRONA = "[strona]"
# Nazwy stron sporu zastępujemy przed wysłaniem do modelu, żeby jego wskazania nie zależały od tego, kogo tekst atakuje.
_STRONY = re.compile(r"\b(?:PiS|PO|KO|PSL|Konfederacj\w*|Lewic\w*|lewic\w*|Prawic\w*|prawic\w*|rząd\w*|rzad\w*|opozycj\w*|"
                     r"Bruksel\w*|Waszyngton\w*|Moskw\w*|Kij[oó]w\w*|Rosj\w*|Rosjan\w*|Ukrain\w*|Niemc\w*|Niemie\w*|Ameryk\w*|USA|UE|Uni[ia]\w*)\b")
_SLOWO = r"[^\s,.;:!?]+"


def neutralizuj(tekst: str) -> str:
    return _STRONY.sub(STRONA, tekst)


def _znajdz(tekst: str, fragment: str) -> tuple[int, int] | None:
    """Fragment od modelu (z „[strona]”) w oryginalnym tekście: w miejscu „[strona]” dowolne jedno słowo."""
    wzor = re.escape(fragment).replace(re.escape(STRONA), _SLOWO)
    m = re.search(wzor, tekst, re.I)
    return (m.start(), m.end()) if m else None


def wykryj(tekst: str, porownywacz=None) -> list[dict]:
    """Słownik zawsze; model (jeśli włączony) dokłada techniki z zamkniętej listy. Fragment od modelu musi
    dosłownie wystąpić w wiadomości (kontrola w kodzie), inaczej odpada. Każde trafienie ma pochodzenie."""
    wynik = _ze_slownika(tekst)
    if porownywacz is None:
        return wynik
    try:
        z_modelu = porownywacz.techniki(neutralizuj(tekst), _lista_dla_modelu())
    except Exception:  # model niedostępny: zostaje słownik
        return wynik
    znane = {t.id: t for t in slownik()}
    po_id = {w["id"]: w for w in wynik}
    for id_, frag in z_modelu:
        poz = _znajdz(tekst, frag) if MIN_FRAGMENT <= len(frag) <= MAX_FRAGMENT else None
        if id_ not in znane or not poz:
            continue  # technika spoza listy albo fragment, którego nie ma w wiadomości
        a, b = poz
        f = {"od": a, "do": b, "tekst": tekst[a:b], "pochodzenie": "model"}
        if id_ in po_id:
            if not any(x["od"] < f["do"] and f["od"] < x["do"] for x in po_id[id_]["fragmenty"]):
                po_id[id_]["fragmenty"].append(f)
        else:
            t = znane[id_]
            po_id[id_] = {"id": t.id, "nazwa": t.nazwa, "jak_dziala": t.jak_dziala, "zrodlo": t.zrodlo, "fragmenty": [f]}
            wynik.append(po_id[id_])
    return wynik


def _lista_dla_modelu() -> str:
    return "\n".join(f"- {t.id}: {t.nazwa}. {t.jak_dziala} {t.dla_modelu}".rstrip() for t in slownik())


def _ze_slownika(tekst: str) -> list[dict]:
    """Techniki obecne w tekście z dosłownymi fragmentami (z oryginalnego tekstu, z pozycją)."""
    # bez_ogonkow zachowuje długość tekstu (jeden znak → jeden znak), więc pozycje pasują do oryginału.
    prosty = bez_ogonkow(tekst).lower()
    if len(prosty) != len(tekst):  # tekst w rozłożonym Unicode: pozycje by się rozjechały
        prosty = tekst.lower()
    wynik = []
    for t in slownik():
        trafienia = _scal(sorted({(m.start(), m.end()) for w in t.wzorce for m in w.finditer(prosty)}))
        if trafienia:
            wynik.append({"id": t.id, "nazwa": t.nazwa, "jak_dziala": t.jak_dziala, "zrodlo": t.zrodlo,
                          "fragmenty": [{"od": a, "do": b, "tekst": tekst[a:b], "pochodzenie": "słownik"} for a, b in trafienia]})
    return wynik


def _scal(przedzialy: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Nakładające się dopasowania („albo jesteś z nami” i „albo jesteś z nami, albo z”) → jeden fragment."""
    wynik: list[tuple[int, int]] = []
    for a, b in przedzialy:
        if wynik and a <= wynik[-1][1]:
            wynik[-1] = (wynik[-1][0], max(b, wynik[-1][1]))
        else:
            wynik.append((a, b))
    return wynik
