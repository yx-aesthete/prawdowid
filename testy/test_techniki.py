"""Karta technik: fragmenty z oryginalnego tekstu, brak alarmów na rzeczowym tekście, symetria stron sporu."""
import json
from pathlib import Path

from prawdowid.techniki import slownik, wykryj

SYMETRIA = Path(__file__).parent / "techniki_symetria.jsonl"


def ids(t):
    return {x["id"] for x in wykryj(t)}


def test_fragmenty_wskazuja_oryginalny_tekst():
    tekst = "PILNE!!! Media milczą. Udostępnij, zanim usuną!"
    for t in wykryj(tekst):
        for f in t["fragmenty"]:
            assert tekst[f["od"]:f["do"]] == f["tekst"]
    assert {"presja_czasu", "ukryta_prawda", "jezyk_emocji"} <= ids(tekst)


def test_bez_polskich_znakow():
    assert "ukryta_prawda" in ids("media milcza o tym, nikt o tym nie mowi")


def test_rzeczowy_komunikat_bez_technik():
    assert ids("Ministerstwo udostępniło nowe dane. Produkt może stwarzać zagrożenie dla zdrowia konsumentów.") == set()


def test_symetria_stron_sporu():
    for l in SYMETRIA.read_text(encoding="utf-8").splitlines():
        p = json.loads(l)
        assert ids(p["a"]) == ids(p["b"]), p["id"]


def test_slownik_bez_nazw_partii():
    wzorce = " ".join(w.pattern for t in slownik() for w in t.wzorce)
    for nazwa in ("pis\\b", "\\bko\\b", "lewica\\b", "konfederac", "tusk", "kaczyn"):
        assert nazwa not in wzorce


class _Model:
    def __init__(self):
        self.widzial = ""

    def techniki(self, tekst, lista):
        self.widzial = tekst
        return [("koziol_ofiarny", "[strona] milczy"), ("straszenie", "fragment, którego nie ma w tekście")]


def test_model_nie_widzi_stron_sporu_a_fragment_jest_w_oryginale():
    m = _Model()
    tekst = "To zdrajcy z PiS, a Lewica milczy."
    wynik = wykryj(tekst, m)
    assert "PiS" not in m.widzial and "Lewica" not in m.widzial
    frag = [f for t in wynik if t["id"] == "koziol_ofiarny" for f in t["fragmenty"]]
    assert [tekst[f["od"]:f["do"]] for f in frag] == ["Lewica milczy"] and frag[0]["pochodzenie"] == "model"
    assert "straszenie" not in {t["id"] for t in wynik}  # fragment spoza tekstu odpada
