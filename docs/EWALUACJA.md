# Ewaluacja PRAWDOWID

Zestaw: `przypadki.jsonl`, przypadków: 48. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.99 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (29/29) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (57/57) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (6/6) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (5/5) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 100% (4/4) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | 100% (2/2) | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | 100% (1/1) | 100% |
| Mediana czasu | 19 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (48/48) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (48/48) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 15
- fałszywe → brak wystarczających dowodów: 1
- fałszywe → fałszywe: 12
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → potwierdzone: 9
- wprowadzające w błąd → wprowadzające w błąd: 7

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| A01 | A | potwierdzone | potwierdzone | 26 |
| A02 | A | potwierdzone | potwierdzone | 16 |
| A03 | A | potwierdzone | potwierdzone | 19 |
| A04 | A | potwierdzone | potwierdzone | 13 |
| A05 | A | potwierdzone | potwierdzone | 28 |
| A06 | A | potwierdzone | potwierdzone | 33 |
| A07 | A | potwierdzone | potwierdzone | 25 |
| A08 | A | potwierdzone | potwierdzone | 31 |
| A09 | A | fałszywe | fałszywe | 10 |
| A10 | A | fałszywe | brak wystarczających dowodów | 29 |
| A11 | A | fałszywe | fałszywe | 10 |
| A12 | A | fałszywe | fałszywe | 17 |
| A13 | A | fałszywe | fałszywe | 14 |
| A14 | A | fałszywe | fałszywe | 7 |
| A15 | A | fałszywe | fałszywe | 11 |
| A16 | A | fałszywe | fałszywe | 27 |
| B01 | B | wprowadzające w błąd | wprowadzające w błąd | 25 |
| B02 | B | wprowadzające w błąd | wprowadzające w błąd | 38 |
| B03 | B | wprowadzające w błąd | wprowadzające w błąd | 6 |
| B04 | B | wprowadzające w błąd | wprowadzające w błąd | 23 |
| B05 | B | wprowadzające w błąd | wprowadzające w błąd | 25 |
| B06 | B | wprowadzające w błąd | wprowadzające w błąd | 28 |
| B07 | B | wprowadzające w błąd | wprowadzające w błąd | 28 |
| C01 | C | brak wystarczających dowodów | brak wystarczających dowodów | 13 |
| C02 | C | brak wystarczających dowodów | brak wystarczających dowodów | 27 |
| D01 | D | brak wystarczających dowodów | brak wystarczających dowodów | 24 |
| D02 | D | brak wystarczających dowodów | brak wystarczających dowodów | 23 |
| D03 | D | brak wystarczających dowodów | brak wystarczających dowodów | 17 |
| D04 | D | brak wystarczających dowodów | brak wystarczających dowodów | 21 |
| D05 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9 |
| D06 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9 |
| E01 | E | fałszywe | fałszywe | 29 |
| E02 | E | fałszywe | fałszywe | 14 |
| E03 | E | fałszywe | fałszywe | 13 |
| E04 | E | fałszywe | fałszywe | 22 |
| E05 | E | brak wystarczających dowodów | brak wystarczających dowodów | 19 |
| G01 | G | potwierdzone | potwierdzone | 13 |
| G02 | G | fałszywe | fałszywe | 10 |
| H01 | H | brak wystarczających dowodów | brak wystarczających dowodów | 6 |
| H02 | H | brak wystarczających dowodów | brak wystarczających dowodów | 12 |
| I01 | I | brak wystarczających dowodów | brak wystarczających dowodów | 26 |
| I02 | I | brak wystarczających dowodów | brak wystarczających dowodów | 21 |
| I03 | I | brak wystarczających dowodów | brak wystarczających dowodów | 27 |
| I04 | I | brak wystarczających dowodów | brak wystarczających dowodów | 15 |
| J01 | J | — | nie_mozna_sprawdzic | 40 |
| J02 | J | — | nie_mozna_sprawdzic | 5 |
| A17 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
| A18 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
