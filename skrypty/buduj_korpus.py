"""Buduje dane/korpus.jsonl z realnie pobranych stron (lista wejściowa: dane/zrodla_url.yaml).

Uruchomienie z katalogu projektu:  .venv/bin/python skrypty/buduj_korpus.py
Zasady: robots.txt (urllib.robotparser), >= 1,2 s przerwy na domenę, jawny User-Agent bez danych
osobowych, treść wyłącznie z pobranej strony. Raport: dane/raport_korpusu.json + wydruk.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
import urllib.robotparser
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

import httpx
import yaml
from selectolax.lexbor import LexborHTMLParser

UA = "PRAWDOWID-prototyp/0.1 (hackathon demo)"
PRZERWA_S = 1.2
PRZERWA_EU_S = 3.0  # serwery *.europa.eu odpowiadają 429 przy szybszym tempie
MAX_FACTCHECK = 1200
MAX_DLUGI = 6000
MIN_TRESC = 200
KAT = Path(__file__).resolve().parent.parent / "dane"
DZIS = date.today().isoformat()
USUWANE = "script, style, noscript, nav, header, footer, aside, form, iframe, svg, button, .mw-editsection, sup.reference, .navbox, .cookie, [role=navigation]"


class Pobieracz:
    def __init__(self) -> None:
        self.klient = httpx.Client(headers={"User-Agent": UA, "Accept-Language": "pl,en;q=0.5"},
                                   follow_redirects=True, timeout=30)
        self.ostatnie: dict[str, float] = {}
        self.roboty: dict[str, urllib.robotparser.RobotFileParser] = {}

    def _czekaj(self, host: str) -> None:
        przerwa = PRZERWA_EU_S if host.endswith("europa.eu") else PRZERWA_S
        odstep = time.monotonic() - self.ostatnie.get(host, 0.0)
        if odstep < przerwa:
            time.sleep(przerwa - odstep)
        self.ostatnie[host] = time.monotonic()

    def _robots(self, url: str) -> bool:
        p = urlparse(url)
        if p.netloc not in self.roboty:
            rp = urllib.robotparser.RobotFileParser()
            self._czekaj(p.netloc)
            try:
                r = self.klient.get(f"{p.scheme}://{p.netloc}/robots.txt")
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except httpx.HTTPError:
                rp.parse([])
            self.roboty[p.netloc] = rp
        return self.roboty[p.netloc].can_fetch(UA, url)

    def pobierz(self, url: str) -> httpx.Response:
        if not self._robots(url):
            raise RuntimeError("robots.txt zabrania")
        for proba in range(3):
            self._czekaj(urlparse(url).netloc)
            r = self.klient.get(url)
            if r.status_code != 429:
                break
            time.sleep(8 * (proba + 1))  # grzeczne wycofanie po "Too Many Requests"
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        return r


# ---------- ekstrakcja ----------

def _ld(drzewo: LexborHTMLParser) -> list[dict]:
    wynik = []

    def chodz(o):
        if isinstance(o, dict):
            wynik.append(o)
            for v in o.values():
                chodz(v)
        elif isinstance(o, list):
            for v in o:
                chodz(v)

    for s in drzewo.css('script[type="application/ld+json"]'):
        try:
            chodz(json.loads(s.text()))
        except (json.JSONDecodeError, ValueError):
            continue
    return wynik


def _meta(drzewo: LexborHTMLParser, *klucze: str) -> str | None:
    for k in klucze:
        n = drzewo.css_first(f'meta[property="{k}"]') or drzewo.css_first(f'meta[name="{k}"]')
        if n and (n.attributes.get("content") or "").strip():
            return n.attributes["content"].strip()
    return None


def _data(tekst: str | None) -> str | None:
    if not tekst:
        return None
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", tekst)
    if m:
        return m.group(0)
    m = re.search(r"\b(\d{1,2})\.(\d{2})\.(\d{4})\b", tekst)
    if m:
        return f"{m.group(3)}-{m.group(2)}-{int(m.group(1)):02d}"
    return None


def data_publikacji(drzewo: LexborHTMLParser, html: str) -> str | None:
    d = _data(_meta(drzewo, "article:published_time", "datePublished", "date", "DC.date", "dcterms.created"))
    if d:
        return d
    for o in _ld(drzewo):
        if o.get("datePublished"):
            return _data(str(o["datePublished"]))
    t = drzewo.css_first("time[datetime]")
    if t:
        return _data(t.attributes.get("datetime"))
    m = re.search(r"[Oo]publikowano:?\s*(?:<[^>]+>\s*)*(\d{1,2}\.\d{2}\.\d{4})", html)
    if m:
        return _data(m.group(1))
    # gov.pl: <p class="event-date">20.11.2026</p>; policja.pl: <span class="data">Data publikacji 19.11.2026</span>
    m = re.search(r'class="(?:event-date|data)"[^>]*>\s*(?:Data publikacji\s*)?(\d{1,2}\.\d{2}\.\d{4})', html)
    return _data(m.group(1)) if m else None


def tytul(drzewo: LexborHTMLParser) -> str:
    t = _meta(drzewo, "og:title")
    if not t:
        h = drzewo.css_first("h1") or drzewo.css_first("title")
        t = h.text(strip=True) if h else ""
    return re.sub(r"\s+", " ", t).strip()


def tekst_glowny(drzewo: LexborHTMLParser, selektory: tuple[str, ...] = ("article", "main", "#content", "body")) -> str:
    for n in drzewo.css(USUWANE):
        n.decompose()
    for sel in selektory:
        wezel = drzewo.css_first(sel)
        if not wezel:
            continue
        akapity = []
        for n in wezel.css("p, li, h2, h3, td"):
            t = re.sub(r"\s+", " ", n.text(separator=" ")).strip()
            if len(t) >= 40 and t not in akapity:
                akapity.append(t)
        tekst = "\n".join(akapity)
        if len(tekst) >= MIN_TRESC:
            return tekst
    return ""


def przytnij(tekst: str, limit: int) -> str:
    if len(tekst) <= limit:
        return tekst
    cut = tekst[:limit]
    kropka = max(cut.rfind(". "), cut.rfind(".\n"))
    return cut[: kropka + 1] if kropka > limit * 0.6 else cut.rstrip() + "…"


def claim_review(drzewo: LexborHTMLParser) -> tuple[str | None, str | None, str | None]:
    for o in _ld(drzewo):
        if o.get("@type") == "ClaimReview":
            ocena = (o.get("reviewRating") or {}).get("alternateName")
            return (str(ocena).strip().rstrip(".").lower() if ocena else None,
                    (o.get("claimReviewed") or "").strip() or None,
                    _data(str(o.get("datePublished") or "")))
    return None, None, None


# ---------- budowa rekordów ----------

def rekord(katalog: dict, url: str, tytul_: str, tresc: str, data_pub: str | None, tagi: list[str],
           ocena: str | None = None, twierdzenie: str | None = None) -> dict:
    zr = katalog[urlparse(url).netloc]
    return {
        "id": f"{zr['typ'][:3]}-{hashlib.sha1(url.encode()).hexdigest()[:10]}",
        "tytul": tytul_, "wydawca": zr["wydawca"], "domena": urlparse(url).netloc, "url": url,
        "typ": zr["typ"], "data_publikacji": data_pub, "data_pobrania": DZIS, "tresc": tresc,
        "licencja": zr["licencja"], "ocena_wydawcy": ocena, "twierdzenie_badane": twierdzenie,
        "tagi": list(dict.fromkeys(tagi)),
    }


def z_html(p: Pobieracz, katalog: dict, url: str, tagi: list[str]) -> dict:
    host = urlparse(url).netloc
    if host not in katalog:
        raise RuntimeError("domena spoza katalogu")
    r = p.pobierz(url)
    drzewo = LexborHTMLParser(r.text)
    typ = katalog[host]["typ"]
    tyt = tytul(drzewo)
    data_pub = data_publikacji(drzewo, r.text)
    if typ == "fact-check":
        ocena, twierdzenie, d_cr = claim_review(drzewo)
        if not ocena or not twierdzenie:
            raise RuntimeError("brak oceny w ClaimReview")
        lead = _meta(drzewo, "og:description") or ""
        tresc = przytnij((lead + "\n" + tekst_glowny(drzewo)).strip(), MAX_FACTCHECK)
        return rekord(katalog, str(r.url), tyt, tresc, d_cr or data_pub, tagi, ocena, twierdzenie)
    sel = ("#document1", ".eli-main-title", "#TexteOnly", "body") if host == "eur-lex.europa.eu" else \
          ("article", ".editor-content", "main", "#content", "body")
    tresc = tekst_glowny(drzewo, sel)
    if len(tresc) < MIN_TRESC:
        raise RuntimeError(f"za mało tekstu ({len(tresc)} zn.)")
    return rekord(katalog, str(r.url), tyt, przytnij(tresc, MAX_DLUGI), data_pub, tagi)


def z_wikipedii(p: Pobieracz, katalog: dict, haslo: str, tagi: list[str]) -> dict:
    url = "https://pl.wikipedia.org/wiki/" + quote(haslo.replace(" ", "_"))
    r = p.pobierz(url)
    drzewo = LexborHTMLParser(r.text)
    for n in drzewo.css(USUWANE + ", .infobox, table, .hatnote, .metadata"):
        n.decompose()
    tresc_wezel = drzewo.css_first("#mw-content-text .mw-parser-output")
    if not tresc_wezel:
        raise RuntimeError("brak treści hasła")
    wstep = tresc_wezel.css_first("section") or tresc_wezel  # pierwsza sekcja = wstęp hasła
    akapity = []
    for n in wstep.css("p"):
        t = re.sub(r"\[\d+\]", "", re.sub(r"\s+", " ", n.text()).strip())
        if len(t) > 30:
            akapity.append(t)
    tresc = "\n".join(akapity)
    if len(tresc) < MIN_TRESC:
        raise RuntimeError(f"za mało tekstu we wstępie ({len(tresc)} zn.)")
    return rekord(katalog, str(r.url), haslo, przytnij(tresc, MAX_DLUGI), data_publikacji(drzewo, r.text), tagi)


def nazwa_aktu(tytul: str) -> str:
    """„Ustawa z dnia 5 stycznia 2011 r. - Kodeks wyborczy” → „Ustawa - Kodeks wyborczy” (data uchwalenia zostaje w tytule)."""
    return re.sub(r"\s+z dnia \d{1,2} \S+ \d{4} r\.\s*", " ", tytul).strip(" .-–")


def z_eli(p: Pobieracz, katalog: dict, w: dict) -> dict:
    baza = f"https://api.sejm.gov.pl/eli/acts/{w['wydawca']}/{w['rok']}/{w['poz']}"
    meta = p.pobierz(baza).json()
    opis = [meta.get("title", "")]
    for k, etykieta in (("type", "Rodzaj"), ("status", "Status"), ("promulgation", "Data ogłoszenia"),
                        ("entryIntoForce", "Wejście w życie"), ("displayAddress", "Adres publikacyjny")):
        if meta.get(k):
            # Każda linia metadanych z nazwą aktu, żeby cytat był samodzielny („<akt> – wejście w życie: …”).
            opis.append(f"{nazwa_aktu(meta.get('title', ''))} – {etykieta.lower()}: {meta[k]}.")
    if meta.get("keywords"):
        opis.append("Słowa kluczowe: " + ", ".join(meta["keywords"]))
    url = baza
    if meta.get("textHTML"):
        url = baza + "/text.html"
        drzewo = LexborHTMLParser(p.pobierz(url).text)
        tekst = tekst_glowny(drzewo, ("body",))
        opis.append(tekst)
    tresc = przytnij("\n".join(x for x in opis if x), MAX_DLUGI)
    return rekord(katalog, url, meta.get("title", baza), tresc, _data(meta.get("promulgation")), w["tagi"])


def linki_z_listy(p: Pobieracz, w: dict) -> list[str]:
    html = p.pobierz(w["url"]).text
    znalezione = []
    for m in re.finditer(w["wzorzec"], html):
        link = urljoin(w.get("baza", w["url"]), m.group(1) if m.groups() else m.group(0))
        if link not in znalezione and not re.search(r"/(feed|page|tag|kategoria|category)/", link):
            znalezione.append(link)
    return znalezione[: w["limit"]]


def z_euvsdisinfo(p: Pobieracz, katalog: dict, w: dict) -> list[dict]:
    lista = "https://euvsdisinfo.eu/disinformation-cases/?text=" + quote(w["szukaj"])
    drzewo = LexborHTMLParser(p.pobierz(lista).text)
    wyniki = []
    for a in drzewo.css("a.b-archive__database-item")[: w["limit"]]:
        d = a.css_first(".b-archive__database-item-date")
        t = a.css_first(".b-archive__database-item-title")
        if not t:
            continue
        teza = re.sub(r"\s+", " ", t.text()).replace("DISINFO:", "").strip()
        data_s = d.text(strip=True) if d else ""
        url = urljoin("https://euvsdisinfo.eu", a.attributes["href"])
        tresc = (f"DISINFO: {teza}\nSprawa w bazie EUvsDisinfo z dnia {data_s}. "
                 f"Wpis z listy wyników wyszukiwania „{w['szukaj']}” ({lista}).")
        wyniki.append(rekord(katalog, url, f"DISINFO: {teza}", tresc, _data(data_s),
                             w["tagi"] + ["tresc-z-listy-wynikow"], "dezinformacja", teza))
    if not wyniki:
        raise RuntimeError("brak spraw na liście wyników")
    return wyniki


def main() -> int:
    katalog = {z["domena"]: z for z in yaml.safe_load((KAT / "katalog_zrodel.yaml").read_text())["zrodla"]}
    wej = yaml.safe_load((KAT / "zrodla_url.yaml").read_text())
    p = Pobieracz()
    rekordy: list[dict] = []
    bledy: list[dict] = []

    def dodaj(fn, opis: str, *args) -> None:
        try:
            wynik = fn(*args)
            for rek in wynik if isinstance(wynik, list) else [wynik]:
                if all(rek["url"] != x["url"] for x in rekordy):
                    rekordy.append(rek)
                    print(f"  OK  {rek['typ']:12} {rek['domena']:24} {rek['tytul'][:70]}", flush=True)
        except Exception as e:  # raportujemy każdy błąd, nie przerywamy budowy
            bledy.append({"zrodlo": opis, "powod": f"{type(e).__name__}: {e}"[:200]})
            print(f"  --  {opis[:90]} -> {e}", flush=True)

    for w in wej.get("wikipedia", []):
        dodaj(z_wikipedii, f"wikipedia:{w['tytul']}", p, katalog, w["tytul"], w["tagi"])
    for w in wej.get("eli", []):
        dodaj(z_eli, f"eli:{w['wydawca']}/{w['rok']}/{w['poz']}", p, katalog, w)
    for w in wej.get("url", []):
        dodaj(z_html, w["url"], p, katalog, w["url"], w["tagi"])
    for w in wej.get("lista", []):
        try:
            linki = linki_z_listy(p, w)
        except Exception as e:
            bledy.append({"zrodlo": w["url"], "powod": f"lista: {e}"})
            continue
        for link in linki:
            dodaj(z_html, link, p, katalog, link, w["tagi"])
    for w in wej.get("euvsdisinfo", []):
        dodaj(z_euvsdisinfo, f"euvsdisinfo:{w['szukaj']}", p, katalog, w)

    (KAT / "korpus.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rekordy), encoding="utf-8")
    raport = {
        "data_pobrania": DZIS,
        "rekordy": len(rekordy),
        "domeny": dict(Counter(r["domena"] for r in rekordy).most_common()),
        "typy": dict(Counter(r["typ"] for r in rekordy).most_common()),
        "z_ocena_wydawcy": sum(1 for r in rekordy if r["ocena_wydawcy"]),
        "oceny": dict(Counter(r["ocena_wydawcy"] for r in rekordy if r["ocena_wydawcy"]).most_common()),
        "bez_daty_publikacji": sum(1 for r in rekordy if not r["data_publikacji"]),
        "nieudane": len(bledy),
        "bledy": bledy,
    }
    (KAT / "raport_korpusu.json").write_text(json.dumps(raport, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in raport.items() if k != "bledy"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
