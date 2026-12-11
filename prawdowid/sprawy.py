"""Pętla informacji: sprawy moderatora dla nierozstrzygniętych zgłoszeń, z deduplikacją podobnych pytań.

Rozróżniamy REKOMENDACJĘ przekazania (sprawa założona, czeka na powtórzenie) od FAKTYCZNEGO przekazania
(sprawa trafiła do kolejki moderatora). Użytkownik słyszy o przekazaniu tylko wtedy, gdy ono nastąpiło.
"""
from __future__ import annotations

import re
import sqlite3
import threading
import uuid
from datetime import datetime, timezone

from .tekst import tokeny

PROG_PODOBIENSTWA = 0.6
PROG_POWTORZEN = 2
ODBIORCA = "moderator"  # rola wskazana przez administratora; w pilotażu: adres kolejki eksperckiej
_WYSOKIE_RYZYKO = re.compile(r"\b(wojn\w*|atak\w*|ewakuac\w*|mobilizac\w*|alarm\w*|wybor\w*|głosowan\w*|szczepion\w*|skażen\w*|zamach\w*|bomb\w*|sabota\w*)\b", re.I)

_SCHEMAT = """CREATE TABLE IF NOT EXISTS sprawy (
  id TEXT PRIMARY KEY, utworzona TEXT, zaktualizowana TEXT, twierdzenie TEXT, tokeny TEXT,
  zgloszen INTEGER, wysokie_ryzyko INTEGER, status TEXT, odbiorca TEXT);"""


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


class Sprawy:
    def __init__(self, db: sqlite3.Connection, lock: threading.Lock):
        self._db, self._lock = db, lock
        self._db.executescript(_SCHEMAT)

    def zglos(self, twierdzenie: str) -> dict:
        """Rejestruje nierozstrzygnięte twierdzenie. Zwraca stan sprawy po aktualizacji."""
        tok = set(tokeny(twierdzenie))
        teraz = datetime.now(timezone.utc).isoformat()
        ryzyko = bool(_WYSOKIE_RYZYKO.search(twierdzenie))
        with self._lock:
            najlepsza, pod = None, 0.0
            for id_, t in self._db.execute("SELECT id, tokeny FROM sprawy WHERE status != 'zamknieta'"):
                p = _jaccard(tok, set(t.split()))
                if p > pod:
                    najlepsza, pod = id_, p
            if najlepsza and pod >= PROG_PODOBIENSTWA:
                self._db.execute("UPDATE sprawy SET zgloszen = zgloszen + 1, zaktualizowana = ?, wysokie_ryzyko = MAX(wysokie_ryzyko, ?) WHERE id = ?",
                                 (teraz, int(ryzyko), najlepsza))
                id_ = najlepsza
                nowa = False
            else:
                id_ = uuid.uuid4().hex[:10]
                self._db.execute("INSERT INTO sprawy VALUES (?,?,?,?,?,?,?,?,?)",
                                 (id_, teraz, teraz, twierdzenie[:300], " ".join(sorted(tok)), 1, int(ryzyko), "rekomendacja", ""))
                nowa = True
            zgl, wr, status = self._db.execute("SELECT zgloszen, wysokie_ryzyko, status FROM sprawy WHERE id=?", (id_,)).fetchone()
            if status == "rekomendacja" and (zgl >= PROG_POWTORZEN or wr):
                self._db.execute("UPDATE sprawy SET status = 'przekazana', odbiorca = ? WHERE id = ?", (ODBIORCA, id_))
                status = "przekazana"
            self._db.commit()
        return {"id": id_, "nowa": nowa, "zgloszen": zgl, "wysokie_ryzyko": bool(wr), "status": status,
                "przekazana": status == "przekazana", "podobienstwo": round(pod, 2) if not nowa else None}

    def lista(self) -> list[dict]:
        kl = ("id", "utworzona", "zaktualizowana", "twierdzenie", "zgloszen", "wysokie_ryzyko", "status", "odbiorca")
        q = "SELECT id, utworzona, zaktualizowana, twierdzenie, zgloszen, wysokie_ryzyko, status, odbiorca FROM sprawy ORDER BY zaktualizowana DESC"
        with self._lock:
            return [dict(zip(kl, r)) for r in self._db.execute(q)]

    def zamknij(self, id_: str) -> bool:
        with self._lock:
            c = self._db.execute("UPDATE sprawy SET status='zamknieta' WHERE id=?", (id_,))
            self._db.commit()
            return c.rowcount == 1
