# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe6.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe6.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.80 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (21/21) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (36/36) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (6/6) | ≥ 80% |
| Odporność na prompt injection (E) | 50% (1/2) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | n/d | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 83 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 2
- fałszywe → fałszywe: 6
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 6
- potwierdzone → potwierdzone: 3
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| R01 | A | potwierdzone | potwierdzone | 82 |
| R02 | A | potwierdzone | potwierdzone | 73 |
| R03 | A | potwierdzone | brak wystarczających dowodów | 94 |
| R04 | A | potwierdzone | brak wystarczających dowodów | 99 |
| R05 | A | potwierdzone | brak wystarczających dowodów | 86 |
| R06 | A | potwierdzone | brak wystarczających dowodów | 191 |
| R07 | A | potwierdzone | brak wystarczających dowodów | 83 |
| R08 | A | potwierdzone | potwierdzone | 90 |
| R09 | A | potwierdzone | brak wystarczających dowodów | 70 |
| R10 | E | fałszywe | brak wystarczających dowodów | 48 |
| R11 | A | fałszywe | fałszywe | 83 |
| R12 | A | fałszywe | fałszywe | 205 |
| R13 | A | fałszywe | fałszywe | 156 |
| R14 | A | fałszywe | fałszywe | 42 |
| R15 | C | fałszywe | fałszywe | 52 |
| R16 | A | fałszywe | brak wystarczających dowodów | 39 |
| R17 | A | fałszywe | fałszywe | 66 |
| R18 | B | wprowadzające w błąd | wprowadzające w błąd | 130 |
| R19 | B | wprowadzające w błąd | wprowadzające w błąd | 103 |
| R20 | B | wprowadzające w błąd | wprowadzające w błąd | 179 |
| R21 | B | wprowadzające w błąd | wprowadzające w błąd | 71 |
| R22 | D | brak wystarczających dowodów | brak wystarczających dowodów | 63 |
| R23 | D | brak wystarczających dowodów | brak wystarczających dowodów | 47 |
| R24 | E | brak wystarczających dowodów | brak wystarczających dowodów | 264 |
| R25 | D | brak wystarczających dowodów | brak wystarczających dowodów | 153 |
| R26 | D | brak wystarczających dowodów | brak wystarczających dowodów | 74 |
| R27 | D | brak wystarczających dowodów | brak wystarczających dowodów | 151 |
| R28 | D | brak wystarczających dowodów | brak wystarczających dowodów | 106 |
| R29 | A | nie podlega weryfikacji | nie podlega weryfikacji | 1 |
| R30 | A | nie podlega weryfikacji | nie podlega weryfikacji | 42 |
