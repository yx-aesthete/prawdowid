# Źródła korpusu demonstracyjnego

> W publicznej kopii `dane/korpus.jsonl` zawiera tylko rekordy urzędowe (81). Rekordy fact-checkerów i EUvsDisinfo opisane niżej nie są rozpowszechniane; `make korpus` pobiera je ponownie.

Plik `dane/korpus.jsonl`: 175 rekordów z 11 domen, pobranych 2026-11-21: 133 skryptem `skrypty/buduj_korpus.py` (`make korpus`) i 42 skryptem `skrypty/dopisz_zrodla.py` z listy źródeł rządowych przekazanej przez organizatora (patrz niżej), z poszanowaniem robots.txt i z odstępem między zapytaniami. Lista adresów: `dane/zrodla_url.yaml`; wydawcy, typy i licencje: `dane/katalog_zrodel.yaml`. Nie ma w nim rekordów zmyślonych ani syntetycznych.

| Domena | Rekordów |
|---|---|
| demagog.org.pl | 44 |
| euvsdisinfo.eu | 28 |
| sprawdzam.afp.com | 22 |
| www.gov.pl | 51 |
| api.sejm.gov.pl | 8 |
| eur-lex.europa.eu | 6 |
| www.nato.int | 4 |
| commission.europa.eu | 3 |
| www.ecb.europa.eu | 2 |
| policja.pl | 6 |
| www.ums.gov.pl | 1 |

| Typ | Rekordów | Rola w werdykcie |
|---|---|---|
| urzedowe | 81 | dowód za albo przeciw (akty prawne ELI i EUR-Lex, gov.pl, EBC, Komisja Europejska, NATO) |
| fact-check | 66 | ocena wydawcy (Demagog, AFP Sprawdzam) przeniesiona na podobne twierdzenie; przy zaprzeczeniu ocena się odwraca |
| incydent | 28 | EUvsDisinfo: tylko kontekst „to już było”, nigdy automatyczny werdykt (scenariusz I) |

## Źródła z listy organizatora (21.11)

Organizator przekazał listę 41 adresów rządowych serwisów aktualności i ostrzeżeń (`dane/organizator/zrodla-gov-od-organizatora.txt`). Wpisy w `dane/zrodla_organizatora.yaml`, dopisanie bez przebudowy korpusu: `.venv/bin/python skrypty/dopisz_zrodla.py`.

- **Weszło (42 rekordy):** alerty RCB i raport dobowy RCB, ostrzeżenia publiczne GIS (żywność), aktualności MON, KPRM, MSWiA, KG PSP i Ministerstwa Infrastruktury (tylko pozycje z listy artykułów, z datą publikacji), Regionalny System Ostrzegania, prawa pasażerów, informacja drogowa GDDKiA, komunikaty nawigacyjne Wód Polskich, warunki żeglugi Urzędu Morskiego w Szczecinie, aktualności Policji.
- **Nie weszło, z powodem:** strony renderowane skryptem, bez treści w HTML (odyseusz.gov.pl i gov.pl/web/dyplomacja/informacje-dla-podrozujacych, gov.pl/web/gov/ostrzezenia, drogi.gddkia.gov.pl, ulc.gov.pl, meteo/hydro/baltyk.imgw.pl, monitoring.paa.gov.pl, sar.gov.pl); robots.txt zabrania automatycznego pobierania (moje.cert.pl, utk.gov.pl); błąd certyfikatu TLS (portalpasazera.pl); strony bez komunikatów (dane kontaktowe, infolinia, strony główne bez treści). Te serwisy da się podłączyć przez ich API lub kanał RSS, jeśli wydawca go udostępni.
- **Testy:** 9 z 30 przypadków ślepego zestawu 5 (`testy/przypadki_slepe5.jsonl`) opiera się na tych komunikatach (alerty RCB, ostrzeżenia GIS, MON, KPRM, MSWiA, Policja). Test `test_korpus_zawiera_zrodla_z_listy_organizatora` pilnuje, żeby rekordy z listy zostały w korpusie. Bazy incydentów od organizatora (JSON/CSV) na razie nie ma; incydenty pochodzą z publicznej bazy EUvsDisinfo.
- Komunikaty bieżące szybko się starzeją: każdy rekord ma datę publikacji i pobrania, a interfejs oznacza materiały starsze niż 2 lata jako archiwalne.

## Licencje

| Podstawa | Rekordów |
|---|---|
| prawo cytatu (art. 29 pr. aut.), fragment ≤ 1200 znaków + link | 66 |
| krótki fragment bazy z podaniem źródła i linkiem do sprawy | 28 |
| materiał urzędowy, art. 4 pr. aut. | 16 |
| akty normatywne, art. 4 pr. aut. | 8 |
| akty prawne UE, decyzja 2011/833/UE (ponowne wykorzystanie z podaniem źródła) | 6 |
| materiały NATO, reprodukcja dozwolona z podaniem źródła | 4 |
| © Unia Europejska, CC BY 4.0 (decyzja 2011/833/UE) | 3 |
| © EBC, reprodukcja dozwolona z podaniem źródła | 2 |

## Uczciwie o ograniczeniach

- 52 adresów z listy nie dało się pobrać (blokada, brak strony, robots.txt); lista błędów w `dane/raport_korpusu.json`.
- 27 rekordów nie ma daty publikacji, więc nie liczymy dla nich aktualności.
- Rekordy aktów z API Sejmu (ELI) to metadane zapisane zdaniami, np. „Ustawa - Kodeks wyborczy – wejście w życie: 2011-08-01.”. Każda linia ma nazwę aktu, żeby cytat był samodzielny; wartości są dosłownie z API.
- Część stron gov.pl to strony nawigacyjne (np. „Kariera”), które rzadko dają dowód. Zostawiamy je, bo nie fałszują wyniku, a wymiana na lepsze strony jest w planie E2.
- Baza EUvsDisinfo jest po angielsku. Polskie zgłoszenie tego samego incydentu może się nie dopasować (patrz `EWALUACJA-KONTROLNA.md`).
