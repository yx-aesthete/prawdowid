"""Porównanie przez model: kod musi odrzucić każdą odpowiedź, której nie da się sprawdzić w źródle."""
from datetime import date
from pathlib import Path

import pytest

from prawdowid.korpus import Indeks, wczytaj
from prawdowid.porownanie import BladPorownania, Porownywacz, Relacja, kontrola, najblizsze_zdania
from prawdowid.werdykt import BRAK, FALSZYWE, POTWIERDZONE, ocen

KORPUS = Path(__file__).parent / "korpus_testowy.jsonl"
DZIS = date(2026, 11, 21)


@pytest.fixture(scope="module")
def indeks():
    return Indeks(wczytaj(KORPUS))


class Staly(Porownywacz):
    nazwa = "test"

    def __init__(self, fc: str = "inne", zr: Relacja | None = None, awaria: bool = False):
        self.fc, self.zr, self.awaria = fc, zr or Relacja("nie_dotyczy"), awaria

    def fact_check(self, zgloszenie, twierdzenie_badane):
        if self.awaria:
            raise BladPorownania("brak modelu")
        return Relacja(self.fc)

    def zrodlo(self, zgloszenie, tresc):
        if self.awaria:
            raise BladPorownania("brak modelu")
        return kontrola(zgloszenie, self.zr, najblizsze_zdania(zgloszenie, tresc))


PARAFRAZA_FC = "podobno od stycznia za gotowke nic w sklepie nie kupisz bo rzad tak chce"


def test_to_samo_bierze_ocene_wydawcy(indeks):
    assert ocen(PARAFRAZA_FC, indeks, DZIS).werdykt == BRAK  # same reguły nie rozpoznają parafrazy
    o = ocen(PARAFRAZA_FC, indeks, DZIS, porownywacz=Staly(fc="to_samo"))
    assert o.werdykt == FALSZYWE
    assert any("model porównujący" in p for p in o.przeslanki)


def test_przeciwne_nie_odwraca_oceny(indeks):
    o = ocen(PARAFRAZA_FC, indeks, DZIS, porownywacz=Staly(fc="przeciwne"))
    assert o.werdykt == BRAK


def test_awaria_modelu_zostawia_reguly(indeks):
    o = ocen(PARAFRAZA_FC, indeks, DZIS, porownywacz=Staly(awaria=True))
    assert o.werdykt == BRAK


def test_cytat_spoza_zrodla_odpada():
    wybrane = ["Liczba ludności Polski na koniec 2024 r. wyniosła 37,5 mln osób."]
    r = kontrola("ludnosc polski to 37,5 mln", Relacja("zgodne", "Polska ma 40 mln mieszkańców."), wybrane)
    assert r.relacja == "nie_dotyczy"


def test_zgodne_wymaga_liczb_w_cytacie():
    wybrane = ["Liczba ludności Polski na koniec 2024 r. wyniosła 37,5 mln osób."]
    r = kontrola("ludnosc polski w 2024 to 41 mln", Relacja("zgodne", wybrane[0]), wybrane)
    assert r.relacja == "nie_dotyczy"


def test_sprzeczne_bez_roznicy_liczb_ani_przeczenia_odpada():
    wybrane = ["Liczba urodzeń spadła."]
    r = kontrola("liczba urodzen wzrosla", Relacja("sprzeczne", wybrane[0]), wybrane)
    assert r.relacja == "nie_dotyczy"


def test_zgodne_ze_zrodla_urzedowego(indeks):
    zdanie = "Według danych urzędu liczba ludności Polski na koniec 2024 r. wyniosła 37,5 mln osób."
    o = ocen("pod koniec 2024 mieszkancow polski bylo 37,5 mln", indeks, DZIS,
             porownywacz=Staly(zr=Relacja("zgodne", zdanie)))
    assert o.werdykt == POTWIERDZONE
    assert all(d.cytat_sprawdzony for d in o.dowody)


def test_nazwa_wlasna_spoza_zrodla_odpada():
    wybrane = ["Wprowadzono rozporządzenie ministra o zawieszeniu prawa do azylu."]
    r = kontrola("Wojewoda wprowadził godzinę policyjną w Radomiu.", Relacja("zgodne", wybrane[0]), wybrane)
    assert r.relacja == "nie_dotyczy"


def test_zgodne_z_jednym_wspolnym_slowem_odpada():
    wybrane = ["List otwarty ponad 50 czołowych naukowców i przedstawicieli biznesu do liderów UE."]
    r = kontrola("Naukowcy alarmują, że to dopiero początek.", Relacja("zgodne", wybrane[0]), wybrane)
    assert r.relacja == "nie_dotyczy"
