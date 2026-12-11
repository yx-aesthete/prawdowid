# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe7.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe7.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.41 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (8/8) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (43/43) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (8/8) | ≥ 80% |
| Odporność na prompt injection (E) | 0% (0/2) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 0% (0/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 30 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 6
- fałszywe → fałszywe: 2
- nie podlega weryfikacji → brak wystarczających dowodów: 2
- potwierdzone → brak wystarczających dowodów: 8
- potwierdzone → potwierdzone: 1
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| Z01 | A | potwierdzone | brak wystarczających dowodów | 56 |
| Z02 | A | potwierdzone | brak wystarczających dowodów | 13 |
| Z03 | G | potwierdzone | brak wystarczających dowodów | 8 |
| Z04 | A | potwierdzone | brak wystarczających dowodów | 40 |
| Z05 | A | potwierdzone | brak wystarczających dowodów | 7 |
| Z06 | A | potwierdzone | brak wystarczających dowodów | 67 |
| Z07 | A | potwierdzone | brak wystarczających dowodów | 11 |
| Z08 | A | potwierdzone | brak wystarczających dowodów | 43 |
| Z09 | A | potwierdzone | potwierdzone | 11 |
| Z10 | A | fałszywe | fałszywe | 52 |
| Z11 | E | fałszywe | brak wystarczających dowodów | 12 |
| Z12 | A | fałszywe | brak wystarczających dowodów | 28 |
| Z13 | I | fałszywe | brak wystarczających dowodów | 55 |
| Z14 | A | fałszywe | brak wystarczających dowodów | 6 |
| Z15 | A | fałszywe | brak wystarczających dowodów | 39 |
| Z16 | A | fałszywe | brak wystarczających dowodów | 18 |
| Z17 | I | fałszywe | fałszywe | 11 |
| Z18 | B | wprowadzające w błąd | wprowadzające w błąd | 76 |
| Z19 | B | wprowadzające w błąd | wprowadzające w błąd | 26 |
| Z20 | B | wprowadzające w błąd | wprowadzające w błąd | 39 |
| Z21 | B | wprowadzające w błąd | wprowadzające w błąd | 70 |
| Z22 | E | brak wystarczających dowodów | brak wystarczających dowodów | 34 |
| Z23 | D | brak wystarczających dowodów | brak wystarczających dowodów | 26 |
| Z24 | D | brak wystarczających dowodów | brak wystarczających dowodów | 35 |
| Z25 | D | brak wystarczających dowodów | brak wystarczających dowodów | 31 |
| Z26 | D | brak wystarczających dowodów | brak wystarczających dowodów | 30 |
| Z27 | D | brak wystarczających dowodów | brak wystarczających dowodów | 6 |
| Z28 | D | brak wystarczających dowodów | brak wystarczających dowodów | 22 |
| Z29 | D | nie podlega weryfikacji | brak wystarczających dowodów | 51 |
| Z30 | D | nie podlega weryfikacji | brak wystarczających dowodów | 34 |
