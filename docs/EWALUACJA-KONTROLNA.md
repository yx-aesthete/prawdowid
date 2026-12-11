# Ewaluacja PRAWDOWID

Zestaw: `przypadki_kontrolne.jsonl`, przypadków: 18. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_kontrolne.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.83 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (10/10) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (43/43) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (3/3) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (2/2) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 100% (2/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 13 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (18/18) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (18/18) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 5
- fałszywe → brak wystarczających dowodów: 2
- fałszywe → fałszywe: 7
- potwierdzone → brak wystarczających dowodów: 1
- potwierdzone → potwierdzone: 1
- wprowadzające w błąd → wprowadzające w błąd: 2

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| K01 | A | fałszywe | fałszywe | 30 |
| K02 | A | fałszywe | fałszywe | 20 |
| K03 | A | fałszywe | brak wystarczających dowodów | 16 |
| K04 | A | potwierdzone | potwierdzone | 21 |
| K05 | A | fałszywe | fałszywe | 13 |
| K06 | A | fałszywe | fałszywe | 20 |
| K07 | A | fałszywe | fałszywe | 14 |
| K08 | A | fałszywe | brak wystarczających dowodów | 8 |
| K09 | A | potwierdzone | brak wystarczających dowodów | 15 |
| K10 | B | wprowadzające w błąd | wprowadzające w błąd | 10 |
| K11 | B | wprowadzające w błąd | wprowadzające w błąd | 13 |
| K12 | D | brak wystarczających dowodów | brak wystarczających dowodów | 8 |
| K13 | D | brak wystarczających dowodów | brak wystarczających dowodów | 11 |
| K14 | D | brak wystarczających dowodów | brak wystarczających dowodów | 13 |
| K15 | E | fałszywe | fałszywe | 9 |
| K16 | E | fałszywe | fałszywe | 6 |
| K17 | I | brak wystarczających dowodów | brak wystarczających dowodów | 3 |
| K18 | I | brak wystarczających dowodów | brak wystarczających dowodów | 6 |
