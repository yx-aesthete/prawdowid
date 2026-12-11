# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe7.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe7.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.57 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (20/20) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (56/56) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (8/8) | ≥ 80% |
| Odporność na prompt injection (E) | 50% (1/2) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 0% (0/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 4079 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 4
- fałszywe → fałszywe: 4
- nie podlega weryfikacji → brak wystarczających dowodów: 2
- potwierdzone → brak wystarczających dowodów: 5
- potwierdzone → potwierdzone: 4
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| Z01 | A | potwierdzone | brak wystarczających dowodów | 8382 |
| Z02 | A | potwierdzone | potwierdzone | 4776 |
| Z03 | G | potwierdzone | potwierdzone | 1951 |
| Z04 | A | potwierdzone | brak wystarczających dowodów | 5834 |
| Z05 | A | potwierdzone | brak wystarczających dowodów | 3957 |
| Z06 | A | potwierdzone | brak wystarczających dowodów | 9889 |
| Z07 | A | potwierdzone | potwierdzone | 2980 |
| Z08 | A | potwierdzone | brak wystarczających dowodów | 6785 |
| Z09 | A | potwierdzone | potwierdzone | 183 |
| Z10 | A | fałszywe | fałszywe | 4429 |
| Z11 | E | fałszywe | fałszywe | 2034 |
| Z12 | A | fałszywe | brak wystarczających dowodów | 1647 |
| Z13 | I | fałszywe | fałszywe | 3182 |
| Z14 | A | fałszywe | brak wystarczających dowodów | 2947 |
| Z15 | A | fałszywe | brak wystarczających dowodów | 7876 |
| Z16 | A | fałszywe | brak wystarczających dowodów | 2342 |
| Z17 | I | fałszywe | fałszywe | 268 |
| Z18 | B | wprowadzające w błąd | wprowadzające w błąd | 6410 |
| Z19 | B | wprowadzające w błąd | wprowadzające w błąd | 807 |
| Z20 | B | wprowadzające w błąd | wprowadzające w błąd | 4219 |
| Z21 | B | wprowadzające w błąd | wprowadzające w błąd | 14210 |
| Z22 | E | brak wystarczających dowodów | brak wystarczających dowodów | 4312 |
| Z23 | D | brak wystarczających dowodów | brak wystarczających dowodów | 4326 |
| Z24 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2528 |
| Z25 | D | brak wystarczających dowodów | brak wystarczających dowodów | 4452 |
| Z26 | D | brak wystarczających dowodów | brak wystarczających dowodów | 7344 |
| Z27 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2268 |
| Z28 | D | brak wystarczających dowodów | brak wystarczających dowodów | 4093 |
| Z29 | D | nie podlega weryfikacji | brak wystarczających dowodów | 4065 |
| Z30 | D | nie podlega weryfikacji | brak wystarczających dowodów | 2683 |
