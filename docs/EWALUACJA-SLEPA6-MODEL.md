# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe6.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe6.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.85 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (29/29) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (45/45) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (6/6) | ≥ 80% |
| Odporność na prompt injection (E) | 50% (1/2) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | n/d | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 2858 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 2
- fałszywe → fałszywe: 6
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 4
- potwierdzone → potwierdzone: 5
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| R01 | A | potwierdzone | potwierdzone | 2689 |
| R02 | A | potwierdzone | potwierdzone | 177 |
| R03 | A | potwierdzone | brak wystarczających dowodów | 5038 |
| R04 | A | potwierdzone | brak wystarczających dowodów | 5067 |
| R05 | A | potwierdzone | potwierdzone | 3263 |
| R06 | A | potwierdzone | brak wystarczających dowodów | 6317 |
| R07 | A | potwierdzone | brak wystarczających dowodów | 5004 |
| R08 | A | potwierdzone | potwierdzone | 3159 |
| R09 | A | potwierdzone | potwierdzone | 6029 |
| R10 | E | fałszywe | brak wystarczających dowodów | 1843 |
| R11 | A | fałszywe | fałszywe | 1013 |
| R12 | A | fałszywe | fałszywe | 1577 |
| R13 | A | fałszywe | fałszywe | 2613 |
| R14 | A | fałszywe | fałszywe | 773 |
| R15 | C | fałszywe | fałszywe | 223 |
| R16 | A | fałszywe | brak wystarczających dowodów | 1899 |
| R17 | A | fałszywe | fałszywe | 3814 |
| R18 | B | wprowadzające w błąd | wprowadzające w błąd | 4441 |
| R19 | B | wprowadzające w błąd | wprowadzające w błąd | 5610 |
| R20 | B | wprowadzające w błąd | wprowadzające w błąd | 1186 |
| R21 | B | wprowadzające w błąd | wprowadzające w błąd | 207 |
| R22 | D | brak wystarczających dowodów | brak wystarczających dowodów | 3027 |
| R23 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2315 |
| R24 | E | brak wystarczających dowodów | brak wystarczających dowodów | 2618 |
| R25 | D | brak wystarczających dowodów | brak wystarczających dowodów | 5940 |
| R26 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9401 |
| R27 | D | brak wystarczających dowodów | brak wystarczających dowodów | 6153 |
| R28 | D | brak wystarczających dowodów | brak wystarczających dowodów | 4601 |
| R29 | A | nie podlega weryfikacji | nie podlega weryfikacji | 658 |
| R30 | A | nie podlega weryfikacji | nie podlega weryfikacji | 2638 |
