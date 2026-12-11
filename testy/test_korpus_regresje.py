"""Regresje na prawdziwym korpusie: prawdziwe twierdzenia nie mogą dostać werdyktu „fałszywe”."""
from datetime import date
from pathlib import Path

import pytest

from prawdowid.korpus import Indeks, wczytaj
from prawdowid.werdykt import FALSZYWE, ocen

KORPUS = Path(__file__).resolve().parent.parent / "dane" / "korpus.jsonl"


@pytest.fixture(scope="module")
def indeks():
    return Indeks(wczytaj(KORPUS))


@pytest.mark.parametrize("twierdzenie", [
    "Polska jest w UE od 1 maja 2004",  # fragment traktatu podaje datę podpisania, nie wejścia
    "Polska jest członkiem Unii Europejskiej od 1 maja 2004 r.",
    "Polska weszła do Unii Europejskiej 1 maja 2004 roku",
])
def test_prawdziwe_nie_jest_falszywe(indeks, twierdzenie):
    assert ocen(twierdzenie, indeks, date(2026, 11, 21)).werdykt != FALSZYWE


@pytest.mark.parametrize("twierdzenie, oczekiwany", [
    # dwie daty: uchwalenia (z tytułu) i wejścia w życie; liczy się ta druga
    ("ustawa o mrozeniu cen pradu z 27 pazdziernika 2022 weszla w zycie juz 4 listopada tamtego roku", "potwierdzone"),
    # podmiotem jest Konstytucja, nie ustawa o NBP wymieniona dalej
    ("Obecna Konstytucja RP weszla w zycie 1 stycznia 1998, razem z ustawa o NBP", "fałszywe"),
])
def test_daty_aktow_z_rozpraszaczem(indeks, twierdzenie, oczekiwany):
    assert ocen(twierdzenie, indeks, date(2026, 11, 21)).werdykt == oczekiwany


def test_prognoza_bez_ogonkow():
    from prawdowid.twierdzenia import wyodrebnij
    assert wyodrebnij("Za rok na granicy bedzie na pewno spokojniej")[0].rodzaj == "prognoza"


def test_zapowiedz_z_terminem_to_fakt():
    from prawdowid.twierdzenia import wyodrebnij
    assert wyodrebnij("Paszport od nowego roku bedzie kosztowal 500 zl")[0].rodzaj == "fakt"


def test_nieprawda_ze_odwraca_werdykt(tmp_path):
    from prawdowid.dziennik import Dziennik
    from prawdowid.silnik import Silnik
    s = Silnik(Indeks(wczytaj(KORPUS)), Dziennik(tmp_path / "d.db"))
    r = s.sprawdz("Przeciez to nieprawda, ze Konstytucja RP weszla w zycie 17 pazdziernika 1997", "www")
    t = r["wynik"]["twierdzenia"][0]
    assert t["werdykt"] == FALSZYWE and t["twierdzenie"].startswith("Nieprawda, że")


def test_korpus_zawiera_zrodla_z_listy_organizatora():
    """Lista organizatora (dane/organizator/zrodla-gov-od-organizatora.txt): co najmniej 5 serwisów ma rekordy w korpusie."""
    import json
    from urllib.parse import urlparse
    lista = (KORPUS.parent / "organizator" / "zrodla-gov-od-organizatora.txt").read_text(encoding="utf-8").split()
    sciezki = {urlparse(u).netloc + "/".join(urlparse(u).path.split("/")[:3]) for u in lista if u.startswith("http")}
    rekordy = [json.loads(l) for l in KORPUS.read_text(encoding="utf-8").splitlines() if l.strip()]
    pokryte = {s for s in sciezki for r in rekordy if (urlparse(r["url"]).netloc + "/".join(urlparse(r["url"]).path.split("/")[:3])) == s}
    assert len(pokryte) >= 5, pokryte


def test_same_nazwy_panstw_to_nie_incydent(indeks):
    o = ocen("Polska wychodzi z NATO", indeks, date(2026, 11, 21))
    assert not any(d.kierunek == "incydent" for d in o.dowody)
    if '"typ": "incydent"' not in KORPUS.read_text(encoding="utf-8"):
        pytest.skip("korpus bez rekordów EUvsDisinfo (pełny korpus: make korpus)")
    o2 = ocen("NATO rozpyla chemtrails nad Polską", indeks, date(2026, 11, 21))
    assert any(d.kierunek == "incydent" for d in o2.dowody)


def test_jest_w_od_daty(indeks):
    assert ocen("Polska jest w UE od 1 maja 2004", indeks, date(2026, 11, 21)).werdykt == "potwierdzone"
    # wcześniej „potwierdzone” z fragmentu gov.pl bez żadnej daty; teraz co najwyżej wstrzymanie
    assert ocen("Polska jest w UE od 1 maja 2005", indeks, date(2026, 11, 21)).werdykt != "potwierdzone"


def test_liczba_z_innego_zdania_tego_samego_zrodla_to_nie_falsz(indeks):
    # komunikat KGP podaje „1567 stacji” i w innym zdaniu „ponad 1600 stacji”
    o = ocen("W sobotę 21 listopada można za darmo sprawdzić światła w aucie na 1567 stacjach kontroli", indeks, date(2026, 11, 21))
    assert o.werdykt != FALSZYWE
