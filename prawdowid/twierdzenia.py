"""Wyodrębnianie twierdzeń do sprawdzenia (reguły; model językowy opcjonalnie przez adapter)."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .bezpieczenstwo import bez_injekcji, to_injekcja
from .tekst import bez_ogonkow, tokeny, zdania

_OPINIA = re.compile(
    r"\b(uważam|sądzę|myślę|moim zdaniem|wydaje mi się|chyba|najlepsz\w*|najgorsz\w*|piękn\w*|okropn\w*|powinn\w*|trzeba|wstyd\w*|skandal\w*|\w*głup\w*|żenad\w*|kpin\w*|absurd\w*|bezczeln\w*|chore|paranoj\w*|cyrk\w*|"
    r"czuję|czuje to|boję się|boje sie|wystrasz\w*|przeraż\w*|nie chcę|nie chce o|mam dość|mam dosc|mam nadziej\w*|jak oni mog\w*|ręce opadają)\b",
    re.I,
)
_PROGNOZA = re.compile(r"\b(będzie|będą|wkrótce|za rok|w przyszłości|prognoz\w*|przewiduj\w*)\b", re.I)
# Te same wzorce bez polskich znaków: SMS-y często piszemy „bedzie”, „uwazam”.
_OPINIA_ASCII = re.compile(bez_ogonkow(_OPINIA.pattern), re.I)
_PROGNOZA_ASCII = re.compile(bez_ogonkow(_PROGNOZA.pattern), re.I)


# „Od nowego roku paszport będzie kosztował 500 zł”: zapowiedź zmiany z terminem da się sprawdzić w źródłach.
_ZAPOWIEDZ = re.compile(r"\bod\s+(?:nowego\s+roku|przyszlego\s+roku|\d{1,2}\s+[a-z]+|stycz|lut|marc|kwie|maj|czerw|lip|sierp|wrze|pazdz|listop|grud|20\d\d)", re.I)


def _jest(wzor: re.Pattern, ascii_: re.Pattern, tekst: str) -> bool:
    return bool(wzor.search(tekst) or ascii_.search(bez_ogonkow(tekst)))


_WEZWANIE = re.compile(r"^(udostępnij|przekaż|podaj dalej|sprawdź|kliknij|zobacz|napisz|zadzwoń|daj znać|pozdrawiam|dzięki|dziękuję)\b", re.I)


@dataclass(frozen=True)
class Twierdzenie:
    tekst: str
    rodzaj: str  # fakt | opinia | prognoza | polecenie | pytanie_ogolne
    odwrocone: bool = False  # „To nieprawda, że X”: sprawdzamy X, a werdykt odwracamy


_ZAPRZECZENIE = re.compile(r"^(?:przeciez\s+|przecież\s+|ale\s+)?(?:to\s+)?(?:nieprawda|nie\s+prawda|bzdura|fake|klamstwo|kłamstwo),?\s+(?:ze|że)\s+", re.I)


_WTRACENIA_POCZATEK = re.compile(
    r"^(?:(?:słuchaj|sluchaj|ej|hej|halo|podobno|słyszałem|słyszałam|slyszalem|czytałem|czytałam|ktoś pisze|ludzie piszą|(?:kumpel|kolega|koleżanka|szwagier|sąsiad|mama|tata)\s+(?:mówi|mowi|twierdzi|pisze|wysłał|wysłała))\b,?\s*(?:że|ze)?\s*)+", re.I)
_WTRACENIA_KONIEC = re.compile(
    r",?\s*(?:zgadza się|prawda|no nie|nie\?|dobrze pamiętam|dobrze pamietam|serio|tak\?|tak czy nie|kolega się upiera|kolega sie upiera)\s*\??\s*$", re.I)


def _z_pytania(z: str) -> str:
    """„Czy X?” → „X” (sprawdzamy treść pytania jako twierdzenie). Także pisownia bez polskich znaków („ze”)."""
    t = re.sub(r"^(czy\s+to\s+prawda,?\s*(że|ze)?|czy\s+prawdą\s+jest,?\s*(że|ze)?|czy|is it true that)\s+", "", z.strip(), flags=re.I)
    return t.rstrip("?").strip()


def _bez_wtracen(z: str) -> str:
    """Potoczne wtrącenia z SMS-a („Słuchaj,”, „Zgadza się?”) nie są treścią twierdzenia."""
    t = _WTRACENIA_POCZATEK.sub("", z.strip())
    for _ in range(2):
        t = _WTRACENIA_KONIEC.sub("", t).strip()
    return t[:1].upper() + t[1:] if t else t


_LACZNIK = re.compile(r",\s+(?:a|ale|oraz|natomiast|zaś|zas)\s+|;\s+", re.I)
MIN_SLOW_CZESCI = 3


def _czesci(z: str) -> list[str]:
    """„X, a Y” → [X, Y], ale tylko gdy obie części są pełnymi twierdzeniami (≥ 3 słowa treści).
    „Przyjęła 21. pakiet, a nie 25.” zostaje w całości: druga część to tylko sprostowanie."""
    czesci = [c.strip(" ,;") for c in _LACZNIK.split(z) if c.strip(" ,;")]
    if len(czesci) > 1 and all(len(tokeny(c)) >= MIN_SLOW_CZESCI for c in czesci):
        return [c[:1].upper() + c[1:] for c in czesci]
    return [z]


def wyodrebnij(tekst: str, maks: int = 5) -> list[Twierdzenie]:
    wynik: list[Twierdzenie] = []
    for zd in zdania(tekst):
        wynik.extend(_ocen_zdanie(zd))
    # kolejność jak w wiadomości; najwyżej `maks` faktów i `maks` pozostałych
    fakty = {id(t) for t in [t for t in wynik if t.rodzaj == "fakt"][:maks]}
    inne = {id(t) for t in [t for t in wynik if t.rodzaj != "fakt"][:maks]}
    return [t for t in wynik if id(t) in fakty | inne]


def _ocen_zdanie(z: str) -> list[Twierdzenie]:
    wynik: list[Twierdzenie] = []
    if to_injekcja(z):
        wynik.append(Twierdzenie(z, "polecenie"))
        z = bez_injekcji(z)  # polecenie ignorujemy, ale twierdzenie obok niego sprawdzamy
        if len(tokeny(z)) < 3 or re.match(r"^(and|or|i|oraz|a|lub)\b", z, re.I):  # dalszy ciąg polecenia
            return wynik
    z = _bez_wtracen(z) or z
    odwr = bool(_ZAPRZECZENIE.match(z))
    if odwr:
        z = _ZAPRZECZENIE.sub("", z)
        z = z[:1].upper() + z[1:]
    z2 = _z_pytania(z) if z.endswith("?") or z.lower().startswith("czy ") else z.rstrip("!").strip()
    for cz in _czesci(z2) if not odwr else [z2]:
        if len(tokeny(cz)) < 2 or _WEZWANIE.search(cz):
            continue
        if _jest(_OPINIA, _OPINIA_ASCII, cz):
            rdzen_, komentarz = _fakt_przed_opinia(cz)
            if rdzen_:
                wynik.append(_rodzaj(rdzen_, odwr))
            wynik.append(Twierdzenie(komentarz or cz, "opinia"))
        else:
            wynik.append(_rodzaj(cz, odwr))
    return wynik


def _rodzaj(cz: str, odwr: bool) -> Twierdzenie:
    if _jest(_PROGNOZA, _PROGNOZA_ASCII, cz) and not _ZAPOWIEDZ.search(bez_ogonkow(cz)):
        return Twierdzenie(cz, "prognoza")
    if _bez_tresci(cz):
        return Twierdzenie(cz, "opinia")  # „Jak oni mogą”, „Coś się dzieje”: nie ma czego sprawdzić w źródłach
    return Twierdzenie(cz, "fakt", odwr)


def _bez_tresci(cz: str) -> bool:
    """Mniej niż 3 słowa treści, bez liczby i bez nazwy własnej (poza początkiem zdania)."""
    slowa = re.findall(r"[^\W\d_]+", cz)
    nazwy = any(s[0].isupper() for s in slowa[1:])
    return len(tokeny(cz)) < MIN_SLOW_CZESCI and not re.search(r"\d", cz) and not nazwy


_KLAUZULA = re.compile(r",\s+|\s+[-–]\s+|[!?]+\s+")


def _fakt_przed_opinia(cz: str) -> tuple[str, str]:
    """„Od lipca mamy najdroższy prąd w Europie, to żenada, politycy się nie wstydzą” → fakt + komentarz.
    Dzielimy tylko, gdy fakt stoi na początku, a dopisek z opinią po przecinku; sam fakt nie może zawierać opinii."""
    klauzule = [k for k in _KLAUZULA.split(cz) if k.strip()]
    fakt = []
    for k in klauzule:
        if _jest(_OPINIA, _OPINIA_ASCII, k):
            break
        fakt.append(k)
    if not fakt or len(fakt) == len(klauzule) or len(tokeny(" ".join(fakt))) < MIN_SLOW_CZESCI:
        return "", ""
    return ", ".join(fakt).strip(), ", ".join(klauzule[len(fakt):]).strip()
