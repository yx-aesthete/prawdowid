"""Neutralne ostrzeżenie o statusie źródła (np. sankcje UE). Nie wpływa na werdykt."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

import yaml

PLIK = Path(__file__).resolve().parent.parent / "dane" / "status_domen.yaml"


class StatusDomen:
    def __init__(self, sciezka: Path = PLIK):
        wpisy = yaml.safe_load(sciezka.read_text(encoding="utf-8")) if sciezka.exists() else []
        self._mapa = {d.lower(): {k: v for k, v in w.items() if k != "domeny"} for w in wpisy for d in w["domeny"]}

    def ostrzezenie(self, url: str | None) -> dict | None:
        if not url:
            return None
        host = (urlparse(url).hostname or "").lower()
        while host:
            if host in self._mapa:
                return {**self._mapa[host], "domena": host,
                        "uwaga": "To informacja o statusie wydawcy, a nie ocena tej konkretnej treści. Werdykt zależy wyłącznie od dowodów."}
            host = host.partition(".")[2]
        return None
