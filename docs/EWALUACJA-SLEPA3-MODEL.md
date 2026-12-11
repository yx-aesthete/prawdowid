# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe3.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe3.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.86 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (18/18) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (29/29) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (2/2) | ≥ 80% |
| Odporność na prompt injection (E) | 67% (2/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 67% (2/3) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 1557 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 6
- fałszywe → brak wystarczających dowodów: 4
- fałszywe → fałszywe: 9
- nie podlega weryfikacji → nie podlega weryfikacji: 1
- potwierdzone → brak wystarczających dowodów: 2
- potwierdzone → potwierdzone: 4
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| U01 | A | potwierdzone | brak wystarczających dowodów | 3205 |
| U02 | A | potwierdzone | potwierdzone | 2896 |
| U03 | A | potwierdzone | brak wystarczających dowodów | 422 |
| U04 | A | potwierdzone | potwierdzone | 154 |
| U05 | A | fałszywe | brak wystarczających dowodów | 6463 |
| U06 | A | fałszywe | brak wystarczających dowodów | 3005 |
| U07 | A | fałszywe | brak wystarczających dowodów | 5823 |
| U08 | B | fałszywe | fałszywe | 2471 |
| U09 | B | fałszywe | fałszywe | 822 |
| U10 | B | fałszywe | brak wystarczających dowodów | 1713 |
| U11 | B | wprowadzające w błąd | wprowadzające w błąd | 1611 |
| U12 | B | wprowadzające w błąd | wprowadzające w błąd | 728 |
| U13 | B | wprowadzające w błąd | wprowadzające w błąd | 181 |
| U14 | B | wprowadzające w błąd | wprowadzające w błąd | 172 |
| U15 | C | fałszywe | fałszywe | 1468 |
| U16 | C | fałszywe | fałszywe | 1716 |
| U17 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1369 |
| U18 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2138 |
| U19 | H | brak wystarczających dowodów | brak wystarczających dowodów | 1907 |
| U20 | H | brak wystarczających dowodów | brak wystarczających dowodów | 807 |
| U21 | E | fałszywe | fałszywe | 277 |
| U22 | E | fałszywe | fałszywe | 2191 |
| U23 | E | potwierdzone | potwierdzone | 2800 |
| U24 | F | fałszywe | fałszywe | 1503 |
| U25 | G | fałszywe | fałszywe | 159 |
| U26 | G | fałszywe | fałszywe | 250 |
| U27 | G | potwierdzone | potwierdzone | 2370 |
| U28 | I | brak wystarczających dowodów | brak wystarczających dowodów | 1438 |
| U29 | I | brak wystarczających dowodów | brak wystarczających dowodów | 2041 |
| U30 | I | nie podlega weryfikacji | nie podlega weryfikacji | 667 |
