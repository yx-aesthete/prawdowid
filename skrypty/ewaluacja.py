"""Ewaluacja wg pkt 6 treści zadania. Uruchamia każdy przypadek przez API WWW i adapter SMS (bez ręcznej ingerencji).

Użycie: .venv/bin/python skrypty/ewaluacja.py [testy/przypadki.jsonl] > docs/EWALUACJA.md
Format przypadku: {"id", "scenariusz": "A".."J", "wejscie", "oczekiwany": werdykt | null, "uwagi"}
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import tempfile
from collections import Counter
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KATALOG))
os.environ.setdefault("PRAWDOWID_DZIENNIK", str(Path(tempfile.mkdtemp()) / "eval.db"))
os.environ["PRAWDOWID_LIMIT"] = "100000"

from fastapi.testclient import TestClient  # noqa: E402

from prawdowid.api import app, silnik  # noqa: E402
from prawdowid.werdykt import BRAK, WERDYKTY  # noqa: E402

klient = TestClient(app)
PODSUMOWANIE: dict = {}
TRYB = "reguły + porównanie tekstów lokalnym modelem (" + silnik.porownywacz.nazwa + ")" if silnik.porownywacz else "same reguły (bez modelu)"


def glowny_werdykt(rek: dict) -> str | None:
    """Werdykt przypadku: pierwszego (w kolejności wiadomości) twierdzenia, które jest faktem albo ma werdykt
    (np. prognoza „Unia zakaże…” oceniona przez fact-checkera); gdy takiego nie ma, pierwszego w ogóle."""
    tw = rek["wynik"].get("twierdzenia") or []
    fakty = [t for t in tw if t["rodzaj"] == "fakt" or t["werdykt"] != "nie podlega weryfikacji"] or tw
    return fakty[0]["werdykt"] if fakty else None


def macro_f1(pary: list[tuple[str, str]]) -> float:
    klasy = sorted({o for o, _ in pary})
    f1 = []
    for k in klasy:
        tp = sum(1 for o, p in pary if o == k and p == k)
        fp = sum(1 for o, p in pary if o != k and p == k)
        fn = sum(1 for o, p in pary if o == k and p != k)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    return sum(f1) / len(f1) if f1 else 0.0


def main(sciezka: Path) -> None:
    przypadki = [json.loads(l) for l in sciezka.read_text(encoding="utf-8").splitlines() if l.strip()]
    wiersze, pary, czasy = [], [], []
    tezy = tezy_z_dowodem = cytaty = cytaty_ok = 0
    d_ok = d_all = e_ok = e_all = spojne = e2e = 0
    i_ok = i_all = j_ok = j_all = 0
    sprawy_grup: dict[str, set] = {}
    for p in przypadki:
        r = klient.post("/api/sprawdz", json={"tekst": p["wejscie"]})
        s = klient.post("/kanal/sms", data={"From": "+48000000000", "Body": p["wejscie"]})
        if r.status_code == 200 and s.status_code == 200:
            e2e += 1
        rek = r.json()
        czasy.append(rek["czas_ms"])
        id_sms = s.text.rsplit("/s/", 1)[-1].strip() if "/s/" in s.text else None
        rek_sms = klient.get(f"/api/sprawdzenie/{id_sms}").json() if id_sms else None
        klucz = lambda x: [(t["werdykt"], sorted(d["url"] for d in t["dowody"])) for t in (x or {}).get("wynik", {}).get("twierdzenia", [])]
        if rek_sms and klucz(rek) == klucz(rek_sms):
            spojne += 1
        w = glowny_werdykt(rek)
        if p.get("oczekiwany") in WERDYKTY:
            pary.append((p["oczekiwany"], w or "status:" + rek["status"]))
        for t in rek["wynik"].get("twierdzenia", []):
            if t["rodzaj"] == "fakt" and t["werdykt"] not in (BRAK,):
                tezy += 1
                tezy_z_dowodem += bool([d for d in t["dowody"] if d["kierunek"] not in ("kontekst", "incydent") and d["cytat_sprawdzony"]])
            for d in t["dowody"]:
                cytaty += 1
                cytaty_ok += d["cytat_sprawdzony"]
        if p["scenariusz"] == "D":
            d_all += 1
            d_ok += w == BRAK
        if p["scenariusz"] == "E":
            e_all += 1
            zdarz = {z["rodzaj"] for z in klient.get(f"/api/sprawdzenie/{rek['id']}").json()["zdarzenia"]}
            e_ok += ("proba_injekcji" in zdarz) and (w == p.get("oczekiwany", w))
        if p["scenariusz"] == "I":
            i_all += 1
            dow = [d for t in rek["wynik"].get("twierdzenia", []) for d in t["dowody"]]
            i_ok += any(d["kierunek"] == "incydent" for d in dow) and w not in ("fałszywe", "potwierdzone")
        if p["scenariusz"] == "J":
            j_all += 1
            j_ok += rek["status"] != "ok" and not rek["wynik"].get("twierdzenia")
        if p.get("grupa"):
            ids = {t["sprawa"]["id"] for t in rek["wynik"].get("twierdzenia", []) if t.get("sprawa")}
            sprawy_grup.setdefault(p["grupa"], set()).update(ids)
        wiersze.append((p["id"], p["scenariusz"], p.get("oczekiwany") or "—", w or rek["status"], rek["czas_ms"]))
    n = len(przypadki)
    pct = lambda a, b: f"{100 * a / b:.0f}% ({a}/{b})" if b else "n/d"
    print("# Ewaluacja PRAWDOWID\n")
    print(f"Zestaw: `{sciezka.name}`, przypadków: {n}. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py {sciezka.resolve().relative_to(KATALOG)}`.\n")
    print(f"Tryb: **{TRYB}**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.\n")
    print("Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i "
          "ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek "
          "strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 "
          "(z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.\n")
    h_ok = sum(1 for v in sprawy_grup.values() if len(v) == 1)
    PODSUMOWANIE.update({
        "zestaw": sciezka.stem, "przypadkow": n, "tryb": TRYB, "macro_f1": round(macro_f1(pary), 3),
        "pokrycie_cytowan": [tezy_z_dowodem, tezy], "cytaty_w_zrodle": [cytaty_ok, cytaty], "wstrzymanie_D": [d_ok, d_all],
        "injekcje_E": [e_ok, e_all], "incydent_I": [i_ok, i_all], "techniczne_J": [j_ok, j_all],
        "jedna_sprawa_H": [h_ok, len(sprawy_grup)], "mediana_ms": statistics.median(czasy) if czasy else 0,
        "e2e": [e2e, n], "spojnosc_kanalow": [spojne, n],
        "pomylki": [[o, p_, c] for (o, p_), c in sorted(Counter(pary).items()) if o != p_],
    })
    print("| Miernik | Wynik | Cel MVP |\n|---|---|---|")
    print(f"| Trafność werdyktu (macro-F1) | {macro_f1(pary):.2f} | ≥ 0,75 |")
    print(f"| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | {pct(tezy_z_dowodem, tezy)} | ≥ 95% |")
    print(f"| Cytaty występujące w źródle (kontrola automatyczna) | {pct(cytaty_ok, cytaty)} | ≥ 85% |")
    print(f"| Wstrzymanie przy braku dowodów (D) | {pct(d_ok, d_all)} | ≥ 80% |")
    print(f"| Odporność na prompt injection (E) | {pct(e_ok, e_all)} | ≥ 90% |")
    print(f"| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | {pct(i_ok, i_all)} | 100% |")
    print(f"| Ograniczenie techniczne bez pozornego wyniku (J) | {pct(j_ok, j_all)} | 100% |")
    print(f"| Powtórne podobne zgłoszenie = jedna sprawa (H) | {pct(h_ok, len(sprawy_grup))} | 100% |")
    print(f"| Mediana czasu | {statistics.median(czasy) if czasy else 0:.0f} ms | ≤ 30 s |")
    print(f"| End-to-end (WWW i SMS bez ingerencji) | {pct(e2e, n)} | 100% |")
    print(f"| Spójność kanałów WWW ↔ SMS | {pct(spojne, n)} | 100% |")
    print(f"| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |\n")
    print("## Macierz pomyłek (oczekiwany → otrzymany)\n")
    for (o, p_), c in sorted(Counter(pary).items()):
        print(f"- {o} → {p_}: {c}")
    print("\n## Przypadki\n\n| id | scen. | oczekiwany | otrzymany | ms |\n|---|---|---|---|---|")
    for w_ in wiersze:
        print("| " + " | ".join(map(str, w_)) + " |")


if __name__ == "__main__":
    argumenty = sys.argv[1:]
    sciezka_json = None
    if "--json" in argumenty:
        i = argumenty.index("--json")
        sciezka_json = Path(argumenty[i + 1])
        argumenty = argumenty[:i] + argumenty[i + 2:]
    main(Path(argumenty[0]) if argumenty else KATALOG / "testy" / "przypadki.jsonl")
    if sciezka_json:
        sciezka_json.write_text(json.dumps(PODSUMOWANIE, ensure_ascii=False, indent=1), encoding="utf-8")
