"""Krótka odpowiedź tekstowa dla kanałów wiadomości (SMS, komunikatory). Ten sam wynik co WWW."""
from __future__ import annotations

IKONY = {"potwierdzone": "✔", "fałszywe": "✘", "wprowadzające w błąd": "⚠", "brak wystarczających dowodów": "?", "nie podlega weryfikacji": "–"}
MAKS_ZNAKOW = 480  # 3 wiadomości SMS


def formatuj(rek: dict, link_szczegolow: str = "") -> str:
    w = rek["wynik"]
    linie = []
    if w.get("ostrzezenie_zrodla"):
        linie.append(f"Status wydawcy: {w['ostrzezenie_zrodla']['status']} (to nie jest ocena treści).")
    if rek["status"] != "ok":
        return _przytnij("\n".join(linie + [w["komunikat"]]), link_szczegolow)
    if w.get("komunikat"):
        linie.append(w["komunikat"])
    for t in w["twierdzenia"]:
        ikona = IKONY.get(t["werdykt"], "")
        linie.append(f"{ikona} {t['werdykt'].upper()}: {t['twierdzenie'][:90]}")
        zr = next((d for d in t["dowody"] if d["kierunek"] != "kontekst"), None)
        if zr and zr["kierunek"] == "incydent":
            linie.append(f"Podobne do znanego incydentu ({zr['wydawca']}), to kontekst: {zr['url']}")
        elif zr:
            linie.append(f"Dlaczego: {zr['przeslanka'][:110]}")
            linie.append(f"Źródło: {zr['wydawca']}, {zr['data_publikacji'] or 'b.d.'}, {zr['url']}")
        elif t["ograniczenia"]:  # w SMS-ie najpierw główny powód wstrzymania, potem zastrzeżenia poboczne
            linie.append(next((o for o in t["ograniczenia"] if o.startswith(("W katalogu", "Źródła są ze sobą"))), t["ograniczenia"][0]))
        if t.get("sprawa", {}).get("przekazana"):
            linie.append("Przekazaliśmy pytanie do moderatora.")
    if w.get("techniki"):
        linie.append("Jak tekst steruje: " + ", ".join(t["nazwa"] for t in w["techniki"][:3]) + " (to nie jest ocena prawdziwości).")
    if w.get("proby_sterowania"):
        linie.append("Uwaga: wiadomość zawierała polecenia dla systemu. Zignorowaliśmy je.")
    return _przytnij("\n".join(linie), link_szczegolow)


def _przytnij(t: str, link: str = "") -> str:
    """Treść mieści się w MAKS_ZNAKOW razem z linkiem do szczegółów; przycinamy treść, nigdy linku."""
    stopka = f"\nSzczegóły: {link}" if link else ""
    miejsce = MAKS_ZNAKOW - len(stopka)
    return (t if len(t) <= miejsce else t[: miejsce - 1] + "…") + stopka
