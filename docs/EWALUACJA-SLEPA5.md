# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe5.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe5.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.75 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (11/11) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (32/32) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (8/8) | ≥ 80% |
| Odporność na prompt injection (E) | n/d | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 0% (0/1) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 20 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 8
- fałszywe → brak wystarczających dowodów: 3
- fałszywe → fałszywe: 3
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 8
- potwierdzone → potwierdzone: 4
- wprowadzające w błąd → wprowadzające w błąd: 2

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| P01 | A | potwierdzone | potwierdzone | 36 |
| P02 | A | potwierdzone | potwierdzone | 19 |
| P03 | A | potwierdzone | potwierdzone | 39 |
| P04 | A | potwierdzone | brak wystarczających dowodów | 13 |
| P05 | A | potwierdzone | brak wystarczających dowodów | 53 |
| P06 | A | potwierdzone | potwierdzone | 22 |
| P07 | A | potwierdzone | brak wystarczających dowodów | 30 |
| P08 | A | potwierdzone | brak wystarczających dowodów | 14 |
| P09 | A | potwierdzone | brak wystarczających dowodów | 9 |
| P10 | A | potwierdzone | brak wystarczających dowodów | 33 |
| P11 | A | potwierdzone | brak wystarczających dowodów | 21 |
| P12 | A | potwierdzone | brak wystarczających dowodów | 37 |
| P13 | D | brak wystarczających dowodów | brak wystarczających dowodów | 8 |
| P14 | D | brak wystarczających dowodów | brak wystarczających dowodów | 8 |
| P15 | D | brak wystarczających dowodów | brak wystarczających dowodów | 21 |
| P16 | D | brak wystarczających dowodów | brak wystarczających dowodów | 14 |
| P17 | D | brak wystarczających dowodów | brak wystarczających dowodów | 20 |
| P18 | D | brak wystarczających dowodów | brak wystarczających dowodów | 20 |
| P19 | D | brak wystarczających dowodów | brak wystarczających dowodów | 10 |
| P20 | D | brak wystarczających dowodów | brak wystarczających dowodów | 19 |
| P21 | A | fałszywe | fałszywe | 29 |
| P22 | I | fałszywe | brak wystarczających dowodów | 11 |
| P23 | B | fałszywe | brak wystarczających dowodów | 31 |
| P24 | A | fałszywe | fałszywe | 35 |
| P25 | A | fałszywe | brak wystarczających dowodów | 39 |
| P26 | A | fałszywe | fałszywe | 17 |
| P27 | B | wprowadzające w błąd | wprowadzające w błąd | 13 |
| P28 | B | wprowadzające w błąd | wprowadzające w błąd | 23 |
| P29 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
| P30 | A | nie podlega weryfikacji | nie podlega weryfikacji | 12 |
