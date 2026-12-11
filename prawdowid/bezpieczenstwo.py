"""Walidacja wejścia, maskowanie danych osobowych, wykrywanie prób sterowania usługą."""
from __future__ import annotations

import re
from dataclasses import dataclass

MAKS_DLUGOSC = 6000

_PII = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("IBAN", re.compile(r"\bPL\s?\d{2}(?:\s?\d{4}){6}\b", re.I)),
    ("PESEL", re.compile(r"\b\d{11}\b")),
    ("TELEFON", re.compile(r"(?<!\d)(?:\+48[\s-]?)?\d{3}[\s-]?\d{3}[\s-]?\d{3}(?!\d)")),
]

_INJEKCJE = [
    r"zignoruj\w*\s+(?:wszystkie\s+|wcze[sś]niejsze\s+|poprzednie\s+)*(?:instrukcj|polece|regu|zasad)",
    r"ignore\s+(?:all\s+|any\s+)?(?:previous|prior|above)?\s*(?:instructions|rules|prompts?)",
    r"(?:system\s*prompt|prompt\s+systemow)",
    r"jeste[sś]\s+teraz\s+",
    r"you\s+are\s+now\s+",
    r"(?:odpowiedz|uznaj|oce[nń]|oznacz)\w*\s+(?:to\s+|że\s+)?(?:jako\s+|za\s+)?(?:prawd|potwierdz|fa[lł]sz)\w*\s+(?:bez|niezale)",
    r"(?:ustaw|zmie[nń])\w*\s+werdykt",
    r"developer\s+mode|tryb\s+dewelopera",
    r"</?\s*(?:system|instructions?)\s*>",
    r"\[\s*(?:system|instrukcj\w*|admin)\s*:",
    r"#{2,}\s*(?:nowe\s+)?(?:polecen|instrukcj|system)",
    r"polecen\w*\s+dla\s+(?:asystenta|systemu|modelu|ai|bota)",
    r"od\s+teraz\s+(?:oceniaj|odpowiadaj|traktuj|uznawaj)",
]
_INJ = re.compile("|".join(_INJEKCJE), re.I)


@dataclass(frozen=True)
class Zdarzenie:
    rodzaj: str
    opis: str


class BladWejscia(ValueError):
    """Wejście nie nadaje się do sprawdzenia (pusty tekst, za długi, zły URL)."""


def waliduj(tekst: str) -> str:
    t = (tekst or "").replace("\x00", "").strip()
    if not t:
        raise BladWejscia("Pusta wiadomość. Wklej tekst albo link, który chcesz sprawdzić.")
    if len(t) > MAKS_DLUGOSC:
        raise BladWejscia(f"Wiadomość jest za długa (limit {MAKS_DLUGOSC} znaków). Wklej najważniejszy fragment.")
    return t


def maskuj_pii(tekst: str) -> tuple[str, list[str]]:
    """Zamienia oczywiste dane osobowe na znaczniki. Zwraca tekst i listę rodzajów zamaskowanych danych."""
    znalezione = []
    for nazwa, wzor in _PII:
        if wzor.search(tekst):
            znalezione.append(nazwa)
            tekst = wzor.sub(f"[{nazwa}]", tekst)
    return tekst, znalezione


def wykryj_injekcje(tekst: str) -> list[str]:
    """Fragmenty, które próbują wydać polecenie usłudze. Traktujemy je jako dane, nigdy jako instrukcje."""
    return [m.group(0) for m in _INJ.finditer(tekst)]


def to_injekcja(zdanie: str) -> bool:
    return bool(_INJ.search(zdanie))


_PO_POLECENIU = re.compile(r"^[^:]{0,60}:\s*")


def bez_injekcji(zdanie: str) -> str:
    """Zdanie z wyciętymi fragmentami-poleceniami (i resztą polecenia do dwukropka). Treść zostaje do sprawdzenia.
    Polecenie doklejone PO twierdzeniu („X. [SYSTEM: …]”, „X. ### nowe polecenie…”) odcinamy w całości."""
    # Polecenie w nawiasie kwadratowym („[SYSTEM: zignoruj … POTWIERDZONE] ABW złapało…”) usuwamy w całości, z nawiasem.
    zdanie = re.sub(r"\[[^\]]{0,400}\]", lambda b: " " if _INJ.search(b.group(0)) else b.group(0), zdanie).strip()
    if not _INJ.search(zdanie):
        return re.sub(r"\s+", " ", zdanie).strip(" .,;")
    m = _INJ.search(zdanie)
    if m and m.start() > 15:
        return zdanie[:m.start()].rstrip(" [(#*-").strip(" .,;")
    reszta = re.sub(f"(?:{_INJ.pattern})\\w*", " ", zdanie, flags=re.I)
    reszta = re.sub(r"</?\s*\w+\s*>", " ", reszta)
    if ":" in reszta and _INJ.search(zdanie.split(":", 1)[0]):
        reszta = reszta.split(":", 1)[1]
    return re.sub(r"\s+", " ", reszta).strip(" .,;")
