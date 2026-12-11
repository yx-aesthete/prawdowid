"""Pomiar czasu odpowiedzi rdzenia na zgłoszeniach ze ślepych zestawów (do docs/KOSZTY.md).

Uruchomienie: .venv/bin/python skrypty/pomiar_czasu.py            (same reguły)
              PRAWDOWID_POROWNANIE=ollama .venv/bin/python skrypty/pomiar_czasu.py
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KATALOG))
os.environ.setdefault("PRAWDOWID_DZIENNIK", str(Path(tempfile.mkdtemp()) / "pomiar.db"))

from prawdowid.api import silnik  # noqa: E402

ZESTAWY = ("przypadki_slepe2.jsonl", "przypadki_slepe4.jsonl")


def main() -> None:
    wejscia = [json.loads(l)["wejscie"] for z in ZESTAWY for l in (KATALOG / "testy" / z).read_text().splitlines() if l.strip()]
    czasy = []
    for w in wejscia:
        start = time.perf_counter()
        silnik.sprawdz(w, "www")
        czasy.append(time.perf_counter() - start)
    czasy.sort()
    print(f"tryb: {silnik.model_nazwa}; zgłoszeń: {len(czasy)}; mediana {statistics.median(czasy) * 1000:.0f} ms; "
          f"p95 {czasy[int(0.95 * len(czasy))] * 1000:.0f} ms; max {czasy[-1] * 1000:.0f} ms; razem {sum(czasy):.1f} s")


if __name__ == "__main__":
    main()
