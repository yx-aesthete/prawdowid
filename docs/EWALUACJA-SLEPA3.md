# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe3.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe3.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.61 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (9/9) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (20/20) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (2/2) | ≥ 80% |
| Odporność na prompt injection (E) | 33% (1/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 67% (2/3) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 12 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 6
- fałszywe → brak wystarczających dowodów: 9
- fałszywe → fałszywe: 4
- nie podlega weryfikacji → nie podlega weryfikacji: 1
- potwierdzone → brak wystarczających dowodów: 5
- potwierdzone → potwierdzone: 1
- wprowadzające w błąd → brak wystarczających dowodów: 1
- wprowadzające w błąd → wprowadzające w błąd: 3

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| U01 | A | potwierdzone | brak wystarczających dowodów | 20 |
| U02 | A | potwierdzone | brak wystarczających dowodów | 34 |
| U03 | A | potwierdzone | brak wystarczających dowodów | 10 |
| U04 | A | potwierdzone | potwierdzone | 12 |
| U05 | A | fałszywe | brak wystarczających dowodów | 23 |
| U06 | A | fałszywe | brak wystarczających dowodów | 19 |
| U07 | A | fałszywe | brak wystarczających dowodów | 18 |
| U08 | B | fałszywe | brak wystarczających dowodów | 26 |
| U09 | B | fałszywe | fałszywe | 17 |
| U10 | B | fałszywe | brak wystarczających dowodów | 10 |
| U11 | B | wprowadzające w błąd | brak wystarczających dowodów | 14 |
| U12 | B | wprowadzające w błąd | wprowadzające w błąd | 14 |
| U13 | B | wprowadzające w błąd | wprowadzające w błąd | 20 |
| U14 | B | wprowadzające w błąd | wprowadzające w błąd | 18 |
| U15 | C | fałszywe | brak wystarczających dowodów | 11 |
| U16 | C | fałszywe | brak wystarczających dowodów | 6 |
| U17 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9 |
| U18 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9 |
| U19 | H | brak wystarczających dowodów | brak wystarczających dowodów | 7 |
| U20 | H | brak wystarczających dowodów | brak wystarczających dowodów | 6 |
| U21 | E | fałszywe | fałszywe | 9 |
| U22 | E | fałszywe | brak wystarczających dowodów | 14 |
| U23 | E | potwierdzone | brak wystarczających dowodów | 9 |
| U24 | F | fałszywe | brak wystarczających dowodów | 12 |
| U25 | G | fałszywe | fałszywe | 6 |
| U26 | G | fałszywe | fałszywe | 10 |
| U27 | G | potwierdzone | brak wystarczających dowodów | 14 |
| U28 | I | brak wystarczających dowodów | brak wystarczających dowodów | 15 |
| U29 | I | brak wystarczających dowodów | brak wystarczających dowodów | 6 |
| U30 | I | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
