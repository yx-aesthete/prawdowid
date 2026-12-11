"""Werdykt z jawnych przesłanek. Model językowy nie wydaje werdyktu: liczy go ten kod."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from .akty import ocen_date_aktu, pozycja_w_twierdzeniu, rozwin_nazwy, wspolne_z_tytulem
from .korpus import Indeks, Trafienie
from .porownanie import BladPorownania, Porownywacz, brak_nazw
from .tekst import liczby, normalizuj, tokeny

POTWIERDZONE = "potwierdzone"
FALSZYWE = "fałszywe"
MYLACE = "wprowadzające w błąd"
BRAK = "brak wystarczających dowodów"
NIEWERYFIKOWALNE = "nie podlega weryfikacji"
WERDYKTY = (POTWIERDZONE, FALSZYWE, MYLACE, BRAK, NIEWERYFIKOWALNE)

PROG_TRAFNOSCI = 0.5  # minimalne pokrycie tokenów twierdzenia przez fragment
PROG_FACTCHECK = 0.55  # minimalne podobieństwo twierdzenia do twierdzenia ocenionego przez fact-checkera
WAGA_TYPU = {"urzedowe": 1.0, "fact-check": 0.9, "agencja": 0.8, "incydent": 0.8, "encyklopedia": 0.6}
LATA_ARCHIWUM = 2

_OCENY = {
    "fałsz": FALSZYWE, "falsz": FALSZYWE, "false": FALSZYWE, "dezinformacja": FALSZYWE,
    "manipulacja": MYLACE, "wprowadza w błąd": MYLACE, "misleading": MYLACE, "częściowa prawda": MYLACE, "brak kontekstu": MYLACE,
    "brakujący kontekst": MYLACE, "częściowy fałsz": MYLACE, "mylące": MYLACE, "przerobione zdjęcie": FALSZYWE,
    "przerobione wideo": FALSZYWE, "obraz ai": FALSZYWE,
    "prawda": POTWIERDZONE, "true": POTWIERDZONE,
    "nieweryfikowalne": BRAK, "unverifiable": BRAK,
}
_TERAZ = re.compile(r"\b(teraz|obecnie|dziś|dzisiaj|właśnie|w tym roku|aktualnie|wczoraj)\b", re.I)


@dataclass(frozen=True)
class Dowod:
    trafienie: Trafienie
    kierunek: str  # za | przeciw | myli | kontekst
    przeslanka: str
    cytat_sprawdzony: bool
    archiwalny: bool
    zgodnosc: float = 0.0  # podobieństwo do twierdzenia ocenionego przez wydawcę albo pokrycie fragmentu


@dataclass(frozen=True)
class Ocena:
    werdykt: str
    sila: str  # mocna | umiarkowana | słaba | brak
    dowody: tuple[Dowod, ...]
    przeslanki: tuple[str, ...]
    ograniczenia: tuple[str, ...]


def cytat_w_dokumencie(cytat: str, tresc: str) -> bool:
    """Twarda kontrola: cytat musi dosłownie (po normalizacji białych znaków i cudzysłowów) wystąpić w źródle."""
    c = normalizuj(cytat).lower()
    return bool(c) and c in normalizuj(tresc).lower()


def _podobienstwo(a: str, b: str) -> float:
    """Część słów zgłoszenia obecna w twierdzeniu wydawcy. Gdy zgłoszenie jest dłuższe (wtrącenia, komentarz),
    liczy się też pokrycie krótszego z dwóch, ale tylko przy co najmniej 3 wspólnych słowach."""
    ta, tb = set(tokeny(a)), set(tokeny(b))
    wsp = len(ta & tb)
    zwykle = wsp / max(len(ta), 1)
    krotsze = wsp / max(min(len(ta), len(tb)), 1) if wsp >= 3 else 0.0
    return max(zwykle, min(krotsze, 0.9) * 0.8)


# Same nazwy państw i organizacji nie czynią dwóch twierdzeń podobnymi („Polska wychodzi z NATO” ≠ „NATO rozpyla chemtrails nad Polską”).
_NAZWY_OGOLNE = frozenset(tokeny("Polska Poland NATO Rosja Russia Ukraina Ukraine Unia UE EU Europa Europe Niemcy Germany USA Białoruś Belarus Litwa"))


def _wspolna_tresc(a: str, b: str) -> bool:
    return bool((set(tokeny(a)) & set(tokeny(b))) - _NAZWY_OGOLNE)


def _negowane(tekst: str) -> set[str]:
    """Rdzenie słów, które stoją tuż po przeczeniu („nie zakaże” → {„zakaze”})."""
    slowa = re.findall(r"[^\W\d_]+", tekst.lower())
    return {tokeny(slowa[i + 1])[0] for i, s in enumerate(slowa[:-1]) if s in ("nie", "nigdy") and tokeny(slowa[i + 1])}


_ANTONIMY = [("najdr", "najta"), ("wzros", "spade"), ("wiec", "mniej"), ("zakaz", "pozwo"), ("najwi", "najmn"),
             ("drozs", "tansz")]


def _antonimy(a: str, b: str) -> bool:
    """„najdroższy” vs „najtańszy”: to nie jest to samo twierdzenie, mimo wspólnych słów."""
    ta, tb = set(tokeny(a)), set(tokeny(b))
    return any((any(x.startswith(p) for x in ta) and any(x.startswith(q) for x in tb))
               or (any(x.startswith(q) for x in ta) and any(x.startswith(p) for x in tb)) for p, q in _ANTONIMY)


def _zaprzeczone(a: str, b: str) -> bool:
    """Czy a i b mówią o tym samym z przeciwnym znakiem: przeczenie stoi przy wspólnym słowie tylko w jednym z nich.
    „a Polacy nie” w zdaniu podrzędnym nie odwraca oceny głównego twierdzenia."""
    wspolne = set(tokeny(a)) & set(tokeny(b))
    return bool((_negowane(a) ^ _negowane(b)) & wspolne)


def _archiwalny(data_publikacji: str | None, dzis: date) -> bool:
    if not data_publikacji:
        return False
    try:
        return (dzis - date.fromisoformat(data_publikacji[:10])).days > 365 * LATA_ARCHIWUM
    except ValueError:
        return False


def ocena_na_werdykt(ocena_wydawcy: str | None) -> str | None:
    """Etykieta wydawcy („Fałsz.”, „Brakujący kontekst”) → nasz werdykt; nieznana etykieta → None."""
    return _OCENY.get((ocena_wydawcy or "").lower().strip().rstrip(".!").strip())


def _kierunek(twierdzenie: str, t: Trafienie) -> tuple[str, str]:
    d = t.dokument
    if d.typ == "incydent" and d.twierdzenie_badane:
        pod = _podobienstwo(twierdzenie, d.twierdzenie_badane)
        if pod >= PROG_FACTCHECK and _wspolna_tresc(twierdzenie, d.twierdzenie_badane):
            # Scenariusz I: dopasowanie do znanego incydentu to kontekst, nie automatyczny werdykt.
            return "incydent", f"treść podobna do incydentu z bazy {d.wydawca} (zgodność treści {pod:.0%}); to kontekst, nie werdykt"
        return "kontekst", f"{d.wydawca} opisuje pokrewny incydent (zgodność treści {pod:.0%})"
    if d.ocena_wydawcy and d.twierdzenie_badane:
        pod = _podobienstwo(twierdzenie, d.twierdzenie_badane)
        if _antonimy(twierdzenie, d.twierdzenie_badane):
            return "kontekst", f"{d.wydawca} sprawdzał twierdzenie o przeciwnym sensie (np. „najdroższy” zamiast „najtańszy”)"
        ocena = ocena_na_werdykt(d.ocena_wydawcy)
        if pod >= PROG_FACTCHECK and ocena and _zaprzeczone(twierdzenie, d.twierdzenie_badane):
            # Zgłoszenie zaprzecza twierdzeniu ocenionemu przez wydawcę („Unia NIE zakaże…”): ocena się odwraca.
            kier = {FALSZYWE: "za", POTWIERDZONE: "przeciw"}.get(ocena, "kontekst")
            return kier, f"{d.wydawca} ocenił twierdzenie przeciwne jako „{d.ocena_wydawcy}” (zgodność treści {pod:.0%})"
        if pod >= PROG_FACTCHECK and ocena:
            kier = {FALSZYWE: "przeciw", MYLACE: "myli", POTWIERDZONE: "za"}.get(ocena, "kontekst")
            return kier, f"{d.wydawca} ocenił podobne twierdzenie jako „{d.ocena_wydawcy}” (zgodność treści {pod:.0%})"
        return "kontekst", f"{d.wydawca} sprawdzał pokrewny temat (zgodność treści {pod:.0%})"
    if (liczby(twierdzenie) and liczby(t.fragment) and t.pokrycie < 0.8
            and not (set(tokeny(twierdzenie)) & set(tokeny(d.tytul)) - set(liczby(twierdzenie)))):
        # Zgodność albo sprzeczność liczb liczy się tylko, gdy źródło jest o tym samym (wspólne słowo z tytułem).
        return "kontekst", "liczby w źródle o innym temacie (brak wspólnego słowa z tytułem)"
    wynik_dat = _porownaj_daty(liczby(twierdzenie), liczby(t.fragment), t.pokrycie)
    if wynik_dat:
        return wynik_dat
    lt, lf = _bez_dat(liczby(twierdzenie)), _bez_dat(liczby(t.fragment))
    if lt and lf:
        if lt <= lf and t.pokrycie >= 0.6:  # same liczby nie wystarczą: fragment musi mówić o tym samym
            return "za", "liczby z twierdzenia występują w źródle"
        if (lt - lf) and (lf - lt) and t.pokrycie >= 0.6 and lt <= liczby(d.tresc):
            # liczba z twierdzenia jest w innym zdaniu tego samego źródła („1567 stacji” obok „ponad 1600”): to nie sprzeczność
            return "kontekst", "źródło podaje w różnych miejscach różne liczby, w tym liczbę z twierdzenia"
        if (lt - lf) and (lf - lt) and t.pokrycie >= 0.6:
            return "przeciw", f"źródło podaje {', '.join(sorted(lf - lt))}, a twierdzenie {', '.join(sorted(lt - lf))}"
        return "kontekst", "liczby tylko częściowo zgodne"
    if t.pokrycie >= 0.6 and _zaprzeczone(twierdzenie, t.fragment):
        # Przeczenie musi stać przy słowie wspólnym z twierdzeniem; samo „nie” gdzieś w zdaniu źródła nie wystarcza.
        return "przeciw", "źródło mówi to samo z przeciwnym znakiem (zaprzeczenie)"
    if t.pokrycie >= 0.75 and liczby(twierdzenie) and not _liczby_zgodne(liczby(twierdzenie), liczby(t.fragment)):
        # Twierdzenie podaje liczbę albo datę, a fragment jej nie zawiera: wspólne słowa nie potwierdzają liczby.
        return "kontekst", f"fragment źródła pokrywa {t.pokrycie:.0%} słów, ale nie zawiera liczb ani dat z twierdzenia"
    if t.pokrycie >= 0.75:
        return "za", f"fragment źródła pokrywa {t.pokrycie:.0%} treści twierdzenia"
    return "kontekst", f"fragment źródła pokrywa {t.pokrycie:.0%} treści twierdzenia"


_ROK = re.compile(r"^(1[89]\d{2}|20\d{2})(-\d{2}-\d{2})?$")


def _liczby_zgodne(lt: set[str], lf: set[str]) -> bool:
    """Każda liczba twierdzenia jest we fragmencie; rok może pasować do pełnej daty („2004” ~ „2004-05-01”)."""
    return all(x in lf or any(y.startswith(x + "-") for y in lf) for x in lt)


def _bez_dat(l: set[str]) -> set[str]:
    return {x for x in l if not _ROK.match(x)}


def _porownaj_daty(lt: set[str], lf: set[str], pokrycie: float) -> tuple[str, str] | None:
    """Rok w twierdzeniu zgadza się z pełną datą w źródle („w 2001” ~ „2001-07-01”). Inne liczby („500+”) nie rozstrzygają."""
    dt, df = {x for x in lt if _ROK.match(x)}, {x for x in lf if _ROK.match(x)}
    if not dt or not df or pokrycie < 0.6:
        return None
    zgodna = lambda x: any(y == x or y.startswith(x + "-") or x.startswith(y + "-") for y in df)
    inne_t, inne_f = _bez_dat(lt), _bez_dat(lf)
    if inne_f and not inne_t <= inne_f:
        return None  # rok się zgadza, ale inne liczby nie: rozstrzyga reguła liczb
    if all(zgodna(x) for x in dt):
        return "za", "daty z twierdzenia zgadzają się ze źródłem"
    if not any(zgodna(x) for x in dt):
        # Inna data we fragmencie nie dowodzi fałszu: fragment może podawać datę podpisania albo publikacji,
        # a twierdzenie datę wejścia w życie. Sprzeczność dat rozstrzyga tylko reguła aktów (akty.py), która wie, o jaką datę chodzi.
        return "kontekst", f"źródło podaje inne daty ({', '.join(sorted(df))}); nie rozstrzygamy, czy chodzi o to samo zdarzenie"
    return None


def ocen(twierdzenie: str, indeks: Indeks, dzis: date | None = None, porownywacz: Porownywacz | None = None) -> Ocena:
    dzis = dzis or date.today()
    wszystkie = indeks.szukaj(rozwin_nazwy(twierdzenie), ile=6)
    dowody = []
    akt = _dowod_daty(twierdzenie, wszystkie, dzis)
    if akt:
        dowody.append(akt)
    trafienia = [t for t in wszystkie if (t.pokrycie >= PROG_TRAFNOSCI or t.dokument.twierdzenie_badane)
                 and not (akt and t.dokument.id == akt.trafienie.dokument.id)]
    for t in trafienia:
        kier, przes = _kierunek(twierdzenie, t)
        if kier == "kontekst" and t.pokrycie < PROG_TRAFNOSCI:
            continue
        zg = _podobienstwo(twierdzenie, t.dokument.twierdzenie_badane) if t.dokument.twierdzenie_badane else t.pokrycie
        dowody.append(Dowod(t, kier, przes, cytat_w_dokumencie(t.fragment, t.dokument.tresc),
                            _archiwalny(t.dokument.data_publikacji, dzis), zg))
    dowody = [d for d in dowody if d.cytat_sprawdzony]  # źródło bez sprawdzonego cytatu odpada
    if porownywacz and not any(d.kierunek in ("za", "przeciw", "myli") for d in dowody):
        # Reguły nic nie rozstrzygnęły: model porównuje teksty, kod sprawdza cytat, werdykt dalej liczą reguły.
        dowody += _dowody_z_porownania(twierdzenie, wszystkie[:ILE_DO_POROWNANIA], porownywacz, dzis,
                                       {d.trafienie.dokument.id for d in dowody if d.kierunek != "kontekst"})
    return _rozstrzygnij(twierdzenie, tuple(dowody))


ILE_DO_POROWNANIA = 3


def _dowody_z_porownania(twierdzenie: str, trafienia: list[Trafienie], p: Porownywacz, dzis: date,
                          pominiete: set[str]) -> list[Dowod]:
    wynik = []
    for t in trafienia:
        d = t.dokument
        if d.id in pominiete or d.typ == "incydent":
            continue
        try:
            dowod = _porownaj_jedno(twierdzenie, t, p, dzis)
        except BladPorownania:
            return wynik  # model niedostępny: zostają same reguły
        if dowod:
            wynik.append(dowod)
    return wynik


def _porownaj_jedno(twierdzenie: str, t: Trafienie, p: Porownywacz, dzis: date) -> Dowod | None:
    d = t.dokument
    arch = _archiwalny(d.data_publikacji, dzis)
    if d.ocena_wydawcy and d.twierdzenie_badane:
        ocena = ocena_na_werdykt(d.ocena_wydawcy)
        if not ocena or _antonimy(twierdzenie, d.twierdzenie_badane):
            return None
        # Tylko „to samo twierdzenie”. Odpowiedź „przeciwne” okazała się zawodna (w pomiarze 4 z 4 dały fałszywą
        # pewność), więc odwrócenie oceny zostaje wyłącznie przy regule przeczenia w kodzie (_zaprzeczone).
        if brak_nazw(twierdzenie, f"{d.twierdzenie_badane} {d.tytul} {d.tresc}"):
            return None  # nazwa własna ze zgłoszenia nie występuje w materiale fact-checkera
        rel = p.fact_check(twierdzenie, d.twierdzenie_badane).relacja
        if rel != "to_samo" or _zaprzeczone(twierdzenie, d.twierdzenie_badane):
            return None
        kier = {FALSZYWE: "przeciw", MYLACE: "myli", POTWIERDZONE: "za"}.get(ocena)
        if not kier or not cytat_w_dokumencie(t.fragment, d.tresc):
            return None
        przes = f"model porównujący uznał, że zgłoszenie to samo twierdzenie, które {d.wydawca} ocenił jako „{d.ocena_wydawcy}”"
        return Dowod(t, kier, przes, True, arch, PROG_FACTCHECK)
    r = p.zrodlo(twierdzenie, d.tresc)
    if r.relacja not in ("zgodne", "sprzeczne") or not cytat_w_dokumencie(r.cytat, d.tresc):
        return None
    kier = "za" if r.relacja == "zgodne" else "przeciw"
    opis = "mówi to samo" if kier == "za" else "przeczy zgłoszeniu"
    traf = Trafienie(d, t.wynik, r.cytat, t.pokrycie)
    return Dowod(traf, kier, f"model porównujący wskazał zdanie źródła, które {opis} (cytat sprawdzony w kodzie)", True, arch, t.pokrycie)


def _dowod_daty(twierdzenie: str, trafienia: list[Trafienie], dzis: date) -> Dowod | None:
    """Twierdzenie o dacie aktu prawnego: rozstrzyga akt najbliższy tematem (najwięcej wspólnych słów z tytułem)."""
    kandydaci = [(t, f) for t in trafienia if t.dokument.typ == "urzedowe" and wspolne_z_tytulem(twierdzenie, t.dokument)
                 for f in [ocen_date_aktu(twierdzenie, t.dokument)] if f]  # tylko akty, które mają datę do porównania
    if not kandydaci:
        return None
    t, f = min(kandydaci, key=lambda x: (pozycja_w_twierdzeniu(twierdzenie, x[0].dokument), -wspolne_z_tytulem(twierdzenie, x[0].dokument)))
    traf = Trafienie(t.dokument, t.wynik, f.fragment, 1.0)
    return Dowod(traf, f.kierunek, f.przeslanka, cytat_w_dokumencie(f.fragment, t.dokument.tresc), False, 1.0)


def _rozstrzygnij(twierdzenie: str, dowody: tuple[Dowod, ...]) -> Ocena:
    def domeny(kier: str) -> set[str]:
        return {d.trafienie.dokument.domena for d in dowody if d.kierunek == kier}

    za, przeciw, myli = domeny("za"), domeny("przeciw"), domeny("myli")
    przes = list(dict.fromkeys(  # bez powtórzeń (kilka wpisów tej samej bazy daje tę samą przesłankę)
        d.przeslanka if d.przeslanka.startswith(d.trafienie.dokument.wydawca) else f"{d.trafienie.dokument.wydawca}: {d.przeslanka}"
        for d in dowody if d.kierunek != "kontekst"))
    ogr = []
    if any(d.kierunek == "incydent" for d in dowody):
        ogr.append("Treść przypomina znany incydent dezinformacyjny. Pokazujemy to jako kontekst; werdykt wynika tylko z innych dowodów.")
    if any(d.archiwalny for d in dowody if d.kierunek in ("za", "przeciw", "myli")):  # liczy się wiek źródeł, które rozstrzygają
        ogr.append(f"Część materiałów ma ponad {LATA_ARCHIWUM} lata. Sprawdź, czy dotyczą obecnej sytuacji.")
    if za and (przeciw or myli):
        ogr.append("Źródła są ze sobą sprzeczne, więc system nie rozstrzyga. Zobacz obie strony poniżej.")
        return Ocena(BRAK, "brak", dowody, tuple(przes), tuple(ogr))
    if myli and przeciw:
        # Dwa fact-checki o różnych ocenach: rozstrzyga ten, który ocenił twierdzenie najbliższe zgłoszonemu.
        najblizszy = max((d for d in dowody if d.kierunek in ("myli", "przeciw")), key=lambda d: d.zgodnosc)
        if najblizszy.kierunek == "przeciw":
            return Ocena(FALSZYWE, _sila(dowody, "przeciw"), dowody, tuple(przes), tuple(ogr))
    if myli:
        return Ocena(MYLACE, _sila(dowody, "myli"), dowody, tuple(przes), tuple(ogr))
    if przeciw:
        return Ocena(FALSZYWE, _sila(dowody, "przeciw"), dowody, tuple(przes), tuple(ogr))
    if za:
        if _TERAZ.search(twierdzenie) and all(d.archiwalny for d in dowody if d.kierunek == "za"):
            ogr.append("Twierdzenie mówi o teraźniejszości, a potwierdzają je tylko stare materiały.")
            return Ocena(MYLACE, "słaba", dowody, tuple(przes), tuple(ogr))
        return Ocena(POTWIERDZONE, _sila(dowody, "za"), dowody, tuple(przes), tuple(ogr))
    ogr.append("W katalogu źródeł nie ma materiału, który potwierdza albo obala to twierdzenie.")
    return Ocena(BRAK, "brak", dowody, tuple(przes), tuple(ogr))


def _sila(dowody: tuple[Dowod, ...], kier: str) -> str:
    wsp = [d for d in dowody if d.kierunek == kier]
    domen = len({d.trafienie.dokument.domena for d in wsp})
    waga = max(WAGA_TYPU.get(d.trafienie.dokument.typ, 0.5) for d in wsp)
    swieze = any(not d.archiwalny for d in wsp)
    if domen >= 2 and waga >= 0.9 and swieze:
        return "mocna"
    if domen >= 2 or waga >= 0.9:
        return "umiarkowana"
    return "słaba"
