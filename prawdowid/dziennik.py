"""Dziennik sprawdzeń i zdarzeń (SQLite). Zapisujemy tekst już zamaskowany; retencja ograniczona."""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

RETENCJA_DNI = 7
SPRZATANIE_CO_S = 3600  # retencja egzekwowana przy starcie i najwyżej raz na godzinę przy zapisie

_SCHEMAT = """
CREATE TABLE IF NOT EXISTS sprawdzenia (
  id TEXT PRIMARY KEY, sesja TEXT, kanal TEXT, czas TEXT, pytanie TEXT,
  wynik TEXT, czas_ms INTEGER, model TEXT, koszt_usd REAL, status TEXT);
CREATE TABLE IF NOT EXISTS zdarzenia (
  id INTEGER PRIMARY KEY AUTOINCREMENT, sprawdzenie TEXT, czas TEXT, rodzaj TEXT, opis TEXT);
"""


class Dziennik:
    def __init__(self, sciezka: Path | str):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(sciezka), check_same_thread=False)
        self._db.executescript(_SCHEMAT)
        from .sprawy import Sprawy
        self.sprawy = Sprawy(self._db, self._lock)
        self._ostatnie_sprzatanie = 0.0
        self.sprzataj()

    def zapisz(self, rek: dict) -> None:
        with self._lock:
            self._db.execute(
                "INSERT OR REPLACE INTO sprawdzenia VALUES (?,?,?,?,?,?,?,?,?,?)",
                (rek["id"], rek["sesja"], rek["kanal"], rek["czas"], rek["pytanie"],
                 json.dumps(rek["wynik"], ensure_ascii=False), rek["czas_ms"], rek["model"], rek["koszt_usd"], rek["status"]),
            )
            for z in rek.get("zdarzenia", []):
                self._db.execute("INSERT INTO zdarzenia (sprawdzenie, czas, rodzaj, opis) VALUES (?,?,?,?)",
                                 (rek["id"], rek["czas"], z["rodzaj"], z["opis"]))
            self._db.commit()
        if time.monotonic() - self._ostatnie_sprzatanie > SPRZATANIE_CO_S:
            self.sprzataj()

    def pobierz(self, id_: str) -> dict | None:
        with self._lock:
            return self._pobierz(id_)

    def _pobierz(self, id_: str) -> dict | None:
        r = self._db.execute("SELECT id, sesja, kanal, czas, pytanie, wynik, czas_ms, model, koszt_usd, status FROM sprawdzenia WHERE id=?", (id_,)).fetchone()
        if not r:
            return None
        kl = ("id", "sesja", "kanal", "czas", "pytanie", "wynik", "czas_ms", "model", "koszt_usd", "status")
        d = dict(zip(kl, r))
        d["wynik"] = json.loads(d["wynik"])
        d["zdarzenia"] = [dict(zip(("czas", "rodzaj", "opis"), z)) for z in self._db.execute("SELECT czas, rodzaj, opis FROM zdarzenia WHERE sprawdzenie=?", (id_,))]
        return d

    def usun_sesje(self, sesja: str) -> int:
        with self._lock:
            ids = [r[0] for r in self._db.execute("SELECT id FROM sprawdzenia WHERE sesja=?", (sesja,))]
            self._db.executemany("DELETE FROM zdarzenia WHERE sprawdzenie=?", [(i,) for i in ids])
            self._db.execute("DELETE FROM sprawdzenia WHERE sesja=?", (sesja,))
            self._db.commit()
            return len(ids)

    def sprzataj(self) -> None:
        granica = (datetime.now(timezone.utc) - timedelta(days=RETENCJA_DNI)).isoformat()
        with self._lock:
            self._db.execute("DELETE FROM zdarzenia WHERE czas < ?", (granica,))
            self._db.execute("DELETE FROM sprawdzenia WHERE czas < ?", (granica,))
            self._db.commit()
            self._ostatnie_sprzatanie = time.monotonic()

    def statystyki(self) -> dict:
        with self._lock:
            return self._statystyki()

    def _statystyki(self) -> dict:
        r = self._db.execute("SELECT COUNT(*), AVG(czas_ms), SUM(koszt_usd) FROM sprawdzenia").fetchone()
        zd = dict(self._db.execute("SELECT rodzaj, COUNT(*) FROM zdarzenia GROUP BY rodzaj").fetchall())
        return {"sprawdzen": r[0], "sredni_czas_ms": round(r[1] or 0), "koszt_usd": round(r[2] or 0, 4), "zdarzenia": zd}
