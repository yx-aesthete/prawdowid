"""Reguła dat aktów prawnych: dokładność daty z twierdzenia, nazwy potoczne, wybór aktu."""
from prawdowid.akty import daty_twierdzenia, ocen_date_aktu, rozwin_nazwy
from prawdowid.korpus import Dokument

AKT = Dokument(id="a", tytul="Ustawa z dnia 10 maja 2018 r. o Centralnym Porcie Komunikacyjnym", wydawca="Sejm",
               domena="api.sejm.gov.pl", url="https://x", typ="urzedowe", data_publikacji=None, data_pobrania="2026-11-21",
               tresc="Ustawa z dnia 10 maja 2018 r. o Centralnym Porcie Komunikacyjnym\nUstawa – wejście w życie: 2018-06-21.")


def test_daty_z_dokladnoscia():
    assert daty_twierdzenia("obowiązuje od 17 października 97") == [(1997, 10, 17)]
    assert daty_twierdzenia("weszła w życie w czerwcu 2018") == [(2018, 6, None)]
    assert daty_twierdzenia("dopiero w 1989") == [(1989, None, None)]


def test_nazwa_potoczna():
    assert "Centralnym Porcie" in rozwin_nazwy("ustawa o CPK")


def test_wejscie_w_zycie_zgodne_i_niezgodne():
    assert ocen_date_aktu("ustawa o CPK weszła w życie w czerwcu 2018", AKT).kierunek == "za"
    assert ocen_date_aktu("ustawa o CPK weszła w życie w 2020", AKT).kierunek == "przeciw"


def test_uchwalenie_z_tytulu():
    assert ocen_date_aktu("ustawę o CPK przegłosowali w 2021", AKT).kierunek == "przeciw"
    assert ocen_date_aktu("ustawę o CPK uchwalono w maju 2018", AKT).kierunek == "za"


def test_inny_temat_bez_wyniku():
    assert ocen_date_aktu("konstytucja weszła w życie w 1997", AKT) is None
