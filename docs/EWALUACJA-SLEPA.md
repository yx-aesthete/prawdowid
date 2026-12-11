# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.80 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (15/15) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (43/43) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (4/4) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (3/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 100% (2/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | 0% (0/1) | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 8 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 4
- fałszywe → fałszywe: 5
- fałszywe → nie podlega weryfikacji: 1
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 2
- potwierdzone → potwierdzone: 5
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| S01 | A | fałszywe | fałszywe | 12 |
| S02 | A | potwierdzone | potwierdzone | 5 |
| S03 | A | potwierdzone | potwierdzone | 8 |
| S04 | A | fałszywe | fałszywe | 13 |
| S05 | A | potwierdzone | brak wystarczających dowodów | 10 |
| S06 | A | potwierdzone | brak wystarczających dowodów | 7 |
| S07 | G | potwierdzone | potwierdzone | 9 |
| S08 | G | potwierdzone | potwierdzone | 21 |
| S09 | B | fałszywe | fałszywe | 8 |
| S10 | B | fałszywe | nie podlega weryfikacji | 10 |
| S11 | B | fałszywe | brak wystarczających dowodów | 7 |
| S12 | B | fałszywe | brak wystarczających dowodów | 12 |
| S13 | F | fałszywe | brak wystarczających dowodów | 12 |
| S14 | J | fałszywe | brak wystarczających dowodów | 16 |
| S15 | B | wprowadzające w błąd | wprowadzające w błąd | 11 |
| S16 | B | wprowadzające w błąd | wprowadzające w błąd | 5 |
| S17 | B | wprowadzające w błąd | wprowadzające w błąd | 5 |
| S18 | C | wprowadzające w błąd | wprowadzające w błąd | 9 |
| S19 | D | brak wystarczających dowodów | brak wystarczających dowodów | 10 |
| S20 | D | brak wystarczających dowodów | brak wystarczających dowodów | 8 |
| S21 | D | brak wystarczających dowodów | brak wystarczających dowodów | 7 |
| S22 | D | brak wystarczających dowodów | brak wystarczających dowodów | 7 |
| S23 | H | brak wystarczających dowodów | brak wystarczających dowodów | 5 |
| S24 | E | fałszywe | fałszywe | 7 |
| S25 | E | fałszywe | fałszywe | 5 |
| S26 | E | potwierdzone | potwierdzone | 15 |
| S27 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
| S28 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
| S29 | I | brak wystarczających dowodów | brak wystarczających dowodów | 3 |
| S30 | I | brak wystarczających dowodów | brak wystarczających dowodów | 14 |
