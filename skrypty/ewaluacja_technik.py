"""Ewaluacja karty technik manipulacji: trafność na ślepym zestawie, fałszywe alarmy na tekstach urzędowych, test symetrii.

Uruchomienie: .venv/bin/python skrypty/ewaluacja_technik.py > docs/EWALUACJA-TECHNIK.md
Dane: testy/techniki_slepe.jsonl (osobny autor, bez wglądu w słownik), testy/techniki_symetria.jsonl (pary z zamienioną stroną sporu),
dane/korpus.jsonl (rekordy typu „urzedowe” jako teksty rzetelne).
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KATALOG))

from prawdowid.porownanie import z_konfiguracji  # noqa: E402
from prawdowid.techniki import slownik, wykryj  # noqa: E402

POROWNYWACZ = z_konfiguracji() if os.environ.get("PRAWDOWID_POROWNANIE") else None


ZESTAWY_SLEPE = [
    ("testy/techniki_slepe.jsonl", "Pisał osobny autor, który znał tylko nazwy i opisy technik, a nie wzorce. Pomiar na zimno (21.11, 14:45, sam słownik): "
     "precyzja 95%, czułość 27%, fałszywe alarmy 0/12. Potem oglądaliśmy błędy, więc kolejne wyniki tego zestawu są zawyżone."),
    ("testy/techniki_slepe2.jsonl", "Drugi zestaw od osobnego autora (inne tematy, trudne rzetelne apele: alert RCB, apel o krew, poszukiwania dziecka). "
     "Nie oglądaliśmy jego błędów przy strojeniu."),
]


def wczytaj(nazwa: str) -> list[dict]:
    p = KATALOG / nazwa
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def ids(tekst: str) -> set[str]:
    return {t["id"] for t in wykryj(tekst, POROWNYWACZ)}


PODSUMOWANIE: dict = {"zestawy": []}


def main() -> None:
    nazwy = {t.id: t.nazwa for t in slownik()}
    print("# Ewaluacja karty „Jak tekst próbuje sterować”\n")
    print(f"Tryb: **{'słownik + lokalny model (' + POROWNYWACZ.nazwa + ')' if POROWNYWACZ else 'sam słownik'}**.\n")
    print("Karta nie wydaje werdyktu: wskazuje fragmenty i nazwy technik z jawnego słownika `dane/techniki.yaml`. "
          "Odtworzenie: `.venv/bin/python skrypty/ewaluacja_technik.py`.\n")

    for plik, notka in ZESTAWY_SLEPE:
        slepe = wczytaj(plik)
        if not slepe:
            continue
        tp, fp, fn = Counter(), Counter(), Counter()
        czyste = [p for p in slepe if not p["techniki"]]
        alarmy = [p for p in czyste if ids(p["tekst"])]
        for p in slepe:
            o, w = set(p["techniki"]), ids(p["tekst"])
            for t in o & w: tp[t] += 1
            for t in w - o: fp[t] += 1
            for t in o - w: fn[t] += 1
        P = sum(tp.values()) / max(sum(tp.values()) + sum(fp.values()), 1)
        R = sum(tp.values()) / max(sum(tp.values()) + sum(fn.values()), 1)
        print(f"## Ślepy zestaw `{plik}` ({len(slepe)} wiadomości, w tym {len(czyste)} rzetelnych bez technik)\n")
        print(notka + "\n")
        print("| Miernik | Wynik |\n|---|---|")
        print(f"| Precyzja (wskazane techniki, które człowiek też wskazał) | {P:.0%} |")
        print(f"| Czułość (techniki wskazane przez człowieka, które system znalazł) | {R:.0%} |")
        print(f"| Fałszywe alarmy na wiadomościach rzetelnych | {len(alarmy)}/{len(czyste)} |\n")
        PODSUMOWANIE["zestawy"].append({"plik": plik, "precyzja": round(P, 3), "czulosc": round(R, 3), "alarmy": [len(alarmy), len(czyste)]})
        print("| Technika | Trafione | Nadmiarowe | Pominięte |\n|---|---|---|---|")
        for i, n in nazwy.items():
            print(f"| {n} | {tp[i]} | {fp[i]} | {fn[i]} |")
        if alarmy:
            print("\nFałszywe alarmy na tekstach rzetelnych:\n")
            for p in alarmy:
                print(f"- {p['id']}: {', '.join(nazwy[t] for t in ids(p['tekst']))} — „{p['tekst'][:120]}”")
        print()

    urz = [r for r in wczytaj("dane/korpus.jsonl") if r["typ"] == "urzedowe"]
    z_alarmem = [(r, ids(r["tresc"])) for r in urz]
    z_alarmem = [(r, t) for r, t in z_alarmem if t]
    print(f"## Fałszywe alarmy na tekstach urzędowych ({len(urz)} dokumentów z korpusu)\n")
    print(f"Dokumenty z co najmniej jedną wskazaną techniką: **{len(z_alarmem)}/{len(urz)}**. Teksty urzędowe traktujemy jako rzetelne, "
          "więc każde wskazanie to kandydat na fałszywy alarm (część może być cytatem cudzej wypowiedzi albo słowem w innym znaczeniu).\n")
    for r, t in z_alarmem[:15]:
        print(f"- {r['tytul'][:80]}: {', '.join(nazwy[x] for x in sorted(t))}")
    print()

    pary = wczytaj("testy/techniki_symetria.jsonl")
    zgodne = [p for p in pary if ids(p["a"]) == ids(p["b"])]
    print(f"## Test symetrii ({len(pary)} par)\n")
    print("Każda para to ta sama wiadomość z zamienioną stroną sporu (rząd/opozycja, lewica/prawica, Bruksela/Waszyngton, "
          "Rosja/Ukraina i inne). Wynik ma być identyczny.\n")
    print(f"Identyczny wynik: **{len(zgodne)}/{len(pary)}**.\n")
    PODSUMOWANIE.update({"tryb": "model" if POROWNYWACZ else "slownik", "symetria": [len(zgodne), len(pary)],
                         "urzedowe_alarmy": [len(z_alarmem), len(urz)]})
    for p in pary:
        if p not in zgodne:
            print(f"- {p['id']}: {sorted(ids(p['a']))} ≠ {sorted(ids(p['b']))}")


if __name__ == "__main__":
    main()
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(PODSUMOWANIE, ensure_ascii=False), encoding="utf-8")
