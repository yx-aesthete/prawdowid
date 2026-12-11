"""Odświeża wszystkie raporty ewaluacji (docs/EWALUACJA-*.md) i plik dashboardu jakości (dane/jakosc.json).

Uruchomienie: .venv/bin/python skrypty/raporty.py   (albo: make eval)
Tryb z porównaniem liczy się tylko, gdy lokalna Ollama odpowiada; inaczej raportujemy same reguły.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import httpx

KATALOG = Path(__file__).resolve().parent.parent
ZESTAWY = [  # (plik, raport, kto pisał, czy ślepy, pomiar na zimno: reguły, z porównaniem)
    ("przypadki", "EWALUACJA", "my, razem z kodem (wynik zawyżony)", False, None, None),
    ("przypadki_kontrolne", "EWALUACJA-KONTROLNA", "my: parafrazy i pułapki", False, None, None),
    ("przypadki_kontrolne2", "EWALUACJA-KONTROLNA2", "my: drugi zestaw kontrolny", False, None, None),
    ("przypadki_slepe", "EWALUACJA-SLEPA", "osobny autor bez wglądu w kod", True, 0.39, None),
    ("przypadki_slepe2", "EWALUACJA-SLEPA2", "osobny autor bez wglądu w kod", True, 0.50, None),
    ("przypadki_slepe3", "EWALUACJA-SLEPA3", "osobny autor bez wglądu w kod", True, 0.63, None),
    ("przypadki_slepe4", "EWALUACJA-SLEPA4", "osobny autor bez wglądu w kod", True, 0.64, 0.75),
    ("przypadki_slepe5", "EWALUACJA-SLEPA5", "osobny autor bez wglądu w kod: pułapki na fałszywą pewność", True, 0.65, 0.81),
    ("przypadki_slepe6", "EWALUACJA-SLEPA6", "osobny autor bez wglądu w kod: realistyczne łańcuszki, 1–2 twierdzenia w szumie", True, 0.51, 0.55),
    ("przypadki_slepe7", "EWALUACJA-SLEPA7", "osobny autor bez wglądu w kod: łańcuszki po poprawkach zestawu 6, mniej typowe rekordy", True, 0.41, 0.56),
]


def ollama_dziala() -> bool:
    url = os.environ.get("PRAWDOWID_OLLAMA_URL", "http://127.0.0.1:11434")
    try:
        return httpx.get(f"{url}/api/tags", timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


def uruchom(plik: str, raport: str, z_modelem: bool, tmp: Path) -> dict:
    env = {**os.environ, "PRAWDOWID_POROWNANIE": "ollama" if z_modelem else ""}
    wyj = tmp / f"{plik}-{int(z_modelem)}.json"
    md = subprocess.run([sys.executable, "-W", "ignore", str(KATALOG / "skrypty" / "ewaluacja.py"),
                         str(KATALOG / "testy" / f"{plik}.jsonl"), "--json", str(wyj)],
                        env=env, capture_output=True, text=True, check=True).stdout
    (KATALOG / "docs" / f"{raport}{'-MODEL' if z_modelem else ''}.md").write_text(md, encoding="utf-8")
    return json.loads(wyj.read_text(encoding="utf-8"))


def main() -> int:
    z_modelem = ollama_dziala()
    tmp = Path(tempfile.mkdtemp())
    wynik = []
    for plik, raport, kto, slepy, zimno_r, zimno_m in ZESTAWY:
        wiersz = {"zestaw": plik, "kto": kto, "slepy": slepy, "na_zimno_reguly": zimno_r, "na_zimno_model": zimno_m,
                  "reguly": uruchom(plik, raport, False, tmp)}
        if z_modelem:
            wiersz["model"] = uruchom(plik, raport, True, tmp)
        wynik.append(wiersz)
        print(plik, wiersz["reguly"]["macro_f1"], wiersz.get("model", {}).get("macro_f1", "—"), flush=True)
    techniki = {}
    for tryb in ("slownik", "model") if z_modelem else ("slownik",):
        env = {**os.environ, "PRAWDOWID_POROWNANIE": "ollama" if tryb == "model" else ""}
        wyj = tmp / f"techniki-{tryb}.json"
        md = subprocess.run([sys.executable, "-W", "ignore", str(KATALOG / "skrypty" / "ewaluacja_technik.py"), "--json", str(wyj)],
                            env=env, capture_output=True, text=True, check=True).stdout
        (KATALOG / "docs" / f"EWALUACJA-TECHNIK{'-MODEL' if tryb == 'model' else ''}.md").write_text(md, encoding="utf-8")
        techniki[tryb] = json.loads(wyj.read_text(encoding="utf-8"))
    (KATALOG / "dane" / "jakosc.json").write_text(json.dumps(
        {"wygenerowano": datetime.now().isoformat(timespec="minutes"), "z_modelem": z_modelem, "zestawy": wynik, "techniki": techniki},
        ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
