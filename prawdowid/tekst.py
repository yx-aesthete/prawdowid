"""Normalizacja polskiego tekstu, tokeny, zdania, liczby."""
from __future__ import annotations

import re
import unicodedata

_ZNAKI = str.maketrans({"„": '"', "”": '"', "“": '"', "«": '"', "»": '"', "’": "'", "‘": "'", "–": "-", "—": "-", " ": " "})
_STOP = frozenset(
    "a aby ale albo ani aż bo by być był była było były czy dla do gdy go i ich im jak jakie jest jego jej już ją kiedy który która które którzy lub ma mają mi na nad nie niż o od oraz po pod przez przy się są ta tak tam te ten to tu tym w we z za ze że żeby co czy jako tego tej też tylko r roku rok jeszcze dopiero podobno serio nasza nasz nasze mamy niby".split()
)
_NEGACJE = frozenset("nie nigdy żaden żadna żadne brak bez".split())


def normalizuj(tekst: str) -> str:
    """Ujednolica cudzysłowy, myślniki i białe znaki (do porównań cytatów)."""
    t = unicodedata.normalize("NFC", tekst).translate(_ZNAKI)
    return re.sub(r"\s+", " ", t).strip()


def bez_ogonkow(tekst: str) -> str:
    t = tekst.replace("ł", "l").replace("Ł", "L")
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


_SKROTY = {"rp": ("rzeczypospolitej", "polskiej"), "ue": ("unia", "europejska"), "pe": ("parlament", "europejski"),
           "ke": ("komisja", "europejska"), "ebc": ("europejski", "bank", "centralny"), "nbp": ("narodowy", "bank", "polski")}


# Końcówki fleksyjne (bez ogonków), od najdłuższych. Ucinamy je przed skróceniem do 6 znaków,
# żeby „flagę”/„flaga”, „Węgrzy”/„węgierskiego” trafiały w ten sam rdzeń.
_KONCOWKI = tuple(sorted(
    "owie ami ach ego emu ymi imi ych ich owa owe owi ow om ie ia iu ej ym im a e i o u y".split(), key=len, reverse=True))


def rdzen(slowo: str) -> str:
    s = bez_ogonkow(slowo)
    if not s.isalpha():
        return s
    for k in _KONCOWKI:
        if s.endswith(k) and len(s) - len(k) >= 4:
            s = s[: -len(k)]
            break
    return s[:5]


# Mały słownik polsko-angielski dla bazy incydentów EUvsDisinfo (wpisy są po angielsku, zgłoszenia po polsku).
# Obie formy sprowadzamy do jednego rdzenia. To jawna lista, nie tłumaczenie maszynowe.
_PL_EN = [
    ("polska polski polsce polską polskę polsk polacy", "poland polish"), ("ukraina ukrainy ukrainie ukraińscy ukraińskich ukraińcy ukraiński", "ukraine ukrainian"),
    ("rosja rosji rosję rosyjska rosyjski rosyjskiej rosjanie", "russia russian"), ("litwa litwy litwie", "lithuania"),
    ("białoruś białorusi białoruska białoruskiej", "belarus belarusian"), ("chiny chin", "china"), ("niemcy niemiec", "germany german"),
    ("uchodźcy uchodźców uchodźcami uchodźca", "refugees refugee"), ("migranci migrantów migrantami migrant", "migrants migrant"),
    ("zboże zboża zbożem", "grain"), ("szczepionka szczepionki szczepionkę szczepionką szczepień", "vaccine vaccines"),
    ("rozpyla rozpylają rozpylanie opryskuje", "sprays spray"), ("broń broni", "weapons weapon"), ("granica granicy granicę", "border"),
    ("wybory wyborów wyborach prezydenckie", "elections presidential"), ("sankcje sankcji sankcjami", "sanctions"),
    ("łapówki łapówek", "bribes"), ("zabito zabici zabitych", "killed"), ("niewolnicy niewolników", "slaves"),
    ("deportuje deportuje deportacje", "deporting deport"), ("trucizna trucizną truje", "poison"), ("stan wyjątkowy", "emergency"),
("protesty protestów protest", "protests"), ("aborcja aborcji", "abortions"),
    ("zagrożenie zagrożeniem", "threat"), ("żołnierze żołnierzy", "soldiers"), ("kościół kościoła", "church"),
]
_ROWNOWAZNIK: dict[str, str] = {}
# Słowa, których rdzeń zderza się z innym („zakażeń” ≠ „zakaże”): mapowane po pełnej formie.
_DOKLADNE = {w: "outbr" for w in "zakażeń zakażenia zakażenie zakażeniami outbreak".split()}


def _rownowazniki() -> dict[str, str]:
    if not _ROWNOWAZNIK:
        for pl, en in _PL_EN:
            cel = rdzen(en.split()[0])
            for w in (pl + " " + en).split():
                _ROWNOWAZNIK[rdzen(w.lower())] = cel
    return _ROWNOWAZNIK


def tokeny(tekst: str) -> list[str]:
    """Tokeny do wyszukiwania: małe litery, bez stopwords, skróty rozwinięte (RP, UE…), prosty stemming:
    końcówka fleksyjna odcięta, potem rdzeń ucięty do 5 znaków."""
    slowa = re.findall(r"[0-9]+(?:[.,][0-9]+)?|[^\W\d_]+", normalizuj(tekst).lower())
    rozwiniete = [r for s in slowa for r in _SKROTY.get(s, (s,))]
    stop = _STOP | {bez_ogonkow(x) for x in _STOP}
    rown = _rownowazniki()
    return [_DOKLADNE.get(s) or rown.get(r, r) for s, r in ((s, rdzen(s)) for s in rozwiniete if s not in stop and len(s) > 1)]


def zdania(tekst: str) -> list[str]:
    t = normalizuj(tekst)
    czesci = re.split(r"(?<=[.!?])\s+(?=[A-ZĄĆĘŁŃÓŚŹŻ0-9\"\[#<])", t)
    return [c.strip() for c in czesci if len(c.strip()) > 3]


_MIESIACE = {m: i for i, m in enumerate(
    "stycz lut marc kwie maj czerw lip sierp wrze paźdz listop grud".split(), start=1)}
_DATA_SLOWNA = re.compile(
    r"\b(\d{1,2})\s+(stycz|lut|marc|kwie|maj|czerw|lip|sierp|wrze|paźdz|listop|grud)[a-ząćęłńóśźż]*\s+(\d{4})\b", re.I)
_DATA_ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_DATA_KROPKI = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")


def _daty(t: str) -> tuple[set[str], str]:
    """Daty w każdym zapisie („17 października 1997”, „1997-10-17”, „17.10.1997”) → ISO; zwraca też tekst bez dat."""
    wynik: set[str] = set()

    def dodaj(r: str, m: int | str, d: str) -> str:
        wynik.add(f"{int(r):04d}-{int(m):02d}-{int(d):02d}")
        return " "

    t = _DATA_SLOWNA.sub(lambda x: dodaj(x[3], _MIESIACE[x[2].lower()], x[1]), t)
    t = _DATA_ISO.sub(lambda x: dodaj(x[1], x[2], x[3]), t)
    t = _DATA_KROPKI.sub(lambda x: dodaj(x[3], x[2], x[1]), t)
    return wynik, t


def liczby(tekst: str) -> set[str]:
    """Liczby i daty w tekście, znormalizowane (daty → ISO, spacje tysięcy usunięte, przecinek → kropka)."""
    daty, tekst = _daty(normalizuj(tekst))
    t = re.sub(r"(?<=\d)[  ](?=\d{3}\b)", "", normalizuj(tekst))
    # zero wiodące nie zmienia liczby: „08:00” ~ „od 8”; dopisek „:00” godziny pomijamy
    t = re.sub(r"\b(\d{1,2}):00\b", r"\1", t)
    return daty | {_bez_zera(m.replace(",", ".")) for m in re.findall(r"\d+(?:[.,]\d+)?", t)}


def _bez_zera(liczba: str) -> str:
    calk, _, ulamek = liczba.partition(".")
    calk = calk.lstrip("0") or "0"
    return f"{calk}.{ulamek}" if ulamek else calk


def ma_negacje(tekst: str) -> bool:
    return any(s in _NEGACJE for s in re.findall(r"[^\W\d_]+", tekst.lower()))
