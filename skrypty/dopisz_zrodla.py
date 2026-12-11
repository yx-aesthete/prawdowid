"""Dopisuje do dane/korpus.jsonl rekordy z dodatkowej listy (domyślnie dane/zrodla_organizatora.yaml).

W odróżnieniu od buduj_korpus.py nie przebudowuje korpusu: istniejące rekordy zostają bez zmian,
duplikaty URL są pomijane. Te same zasady pobierania (robots.txt, przerwy, jawny User-Agent).
Uruchomienie: .venv/bin/python skrypty/dopisz_zrodla.py [dane/zrodla_organizatora.yaml]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

from buduj_korpus import KAT, Pobieracz, linki_z_listy, z_html


def main(lista: Path) -> int:
    katalog = {z["domena"]: z for z in yaml.safe_load((KAT / "katalog_zrodel.yaml").read_text())["zrodla"]}
    wej = yaml.safe_load(lista.read_text())
    sciezka = KAT / "korpus.jsonl"
    istniejace = [json.loads(l) for l in sciezka.read_text(encoding="utf-8").splitlines() if l.strip()]
    znane = {r["url"] for r in istniejace}
    p = Pobieracz()
    nowe, bledy = [], []
    adresy = [(w["url"], w["tagi"]) for w in wej.get("url", [])]
    for w in wej.get("lista", []):
        try:
            adresy += [(link, w["tagi"]) for link in linki_z_listy(p, w)]
        except Exception as e:  # lista niedostępna: raportujemy, idziemy dalej
            bledy.append({"zrodlo": w["url"], "powod": f"lista: {e}"[:200]})
    for url, tagi in adresy:
        if url in znane:
            continue
        try:
            rek = z_html(p, katalog, url, tagi)
        except Exception as e:
            bledy.append({"zrodlo": url, "powod": f"{type(e).__name__}: {e}"[:200]})
            print(f"  --  {url[:90]} -> {e}", flush=True)
            continue
        if rek["url"] not in znane:
            znane.add(rek["url"])
            nowe.append(rek)
            print(f"  OK  {rek['domena']:24} {rek['tytul'][:70]}", flush=True)
    with sciezka.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in nowe)
    raport = {"lista": lista.name, "dopisane": len(nowe), "nieudane": len(bledy), "bledy": bledy}
    (KAT / f"raport_{lista.stem}.json").write_text(json.dumps(raport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in raport.items() if k != "bledy"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else KAT / "zrodla_organizatora.yaml"))
