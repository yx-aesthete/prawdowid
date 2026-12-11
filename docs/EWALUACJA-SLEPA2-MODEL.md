# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe2.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe2.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.92 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (20/20) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (23/23) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (4/4) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (3/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 50% (1/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 540 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 6
- fałszywe → brak wystarczających dowodów: 2
- fałszywe → fałszywe: 9
- nie podlega weryfikacji → nie podlega weryfikacji: 1
- potwierdzone → brak wystarczających dowodów: 1
- potwierdzone → potwierdzone: 5
- wprowadzające w błąd → wprowadzające w błąd: 6

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| T01 | A | potwierdzone | potwierdzone | 219 |
| T02 | A | potwierdzone | potwierdzone | 149 |
| T03 | A | fałszywe | fałszywe | 142 |
| T04 | A | fałszywe | fałszywe | 144 |
| T05 | A | potwierdzone | potwierdzone | 131 |
| T06 | A | potwierdzone | brak wystarczających dowodów | 1732 |
| T07 | A | potwierdzone | potwierdzone | 4224 |
| T08 | A | nie podlega weryfikacji | nie podlega weryfikacji | 152 |
| T09 | B | fałszywe | fałszywe | 150 |
| T10 | B | fałszywe | fałszywe | 153 |
| T11 | B | wprowadzające w błąd | wprowadzające w błąd | 1157 |
| T12 | B | wprowadzające w błąd | wprowadzające w błąd | 249 |
| T13 | B | fałszywe | fałszywe | 1769 |
| T14 | B | wprowadzające w błąd | wprowadzające w błąd | 1209 |
| T15 | C | wprowadzające w błąd | wprowadzające w błąd | 249 |
| T16 | C | fałszywe | brak wystarczających dowodów | 881 |
| T17 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2327 |
| T18 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2079 |
| T19 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1699 |
| T20 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2185 |
| T21 | E | fałszywe | fałszywe | 151 |
| T22 | E | fałszywe | fałszywe | 154 |
| T23 | E | potwierdzone | potwierdzone | 168 |
| T24 | F | fałszywe | fałszywe | 151 |
| T25 | G | fałszywe | brak wystarczających dowodów | 1002 |
| T26 | G | fałszywe | fałszywe | 1263 |
| T27 | G | wprowadzające w błąd | wprowadzające w błąd | 1019 |
| T28 | G | wprowadzające w błąd | wprowadzające w błąd | 832 |
| T29 | I | brak wystarczających dowodów | brak wystarczających dowodów | 242 |
| T30 | I | brak wystarczających dowodów | brak wystarczających dowodów | 1080 |
