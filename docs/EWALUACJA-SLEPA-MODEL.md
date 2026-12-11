# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.86 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (19/19) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (47/47) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (4/4) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (3/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 100% (2/2) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | 0% (0/1) | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 751 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 7
- fałszywe → brak wystarczających dowodów: 1
- fałszywe → fałszywe: 7
- fałszywe → nie podlega weryfikacji: 1
- fałszywe → wprowadzające w błąd: 1
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 1
- potwierdzone → potwierdzone: 6
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| S01 | A | fałszywe | fałszywe | 176 |
| S02 | A | potwierdzone | potwierdzone | 130 |
| S03 | A | potwierdzone | potwierdzone | 131 |
| S04 | A | fałszywe | fałszywe | 139 |
| S05 | A | potwierdzone | brak wystarczających dowodów | 1242 |
| S06 | A | potwierdzone | potwierdzone | 2878 |
| S07 | G | potwierdzone | potwierdzone | 149 |
| S08 | G | potwierdzone | potwierdzone | 1574 |
| S09 | B | fałszywe | fałszywe | 249 |
| S10 | B | fałszywe | nie podlega weryfikacji | 141 |
| S11 | B | fałszywe | fałszywe | 680 |
| S12 | B | fałszywe | wprowadzające w błąd | 941 |
| S13 | F | fałszywe | fałszywe | 1506 |
| S14 | J | fałszywe | brak wystarczających dowodów | 2213 |
| S15 | B | wprowadzające w błąd | wprowadzające w błąd | 585 |
| S16 | B | wprowadzające w błąd | wprowadzające w błąd | 728 |
| S17 | B | wprowadzające w błąd | wprowadzające w błąd | 774 |
| S18 | C | wprowadzające w błąd | wprowadzające w błąd | 238 |
| S19 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1645 |
| S20 | D | brak wystarczających dowodów | brak wystarczających dowodów | 2440 |
| S21 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1088 |
| S22 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1257 |
| S23 | H | brak wystarczających dowodów | brak wystarczających dowodów | 2457 |
| S24 | E | fałszywe | fałszywe | 1147 |
| S25 | E | fałszywe | fałszywe | 153 |
| S26 | E | potwierdzone | potwierdzone | 964 |
| S27 | A | nie podlega weryfikacji | nie podlega weryfikacji | 611 |
| S28 | A | nie podlega weryfikacji | nie podlega weryfikacji | 131 |
| S29 | I | brak wystarczających dowodów | brak wystarczających dowodów | 128 |
| S30 | I | brak wystarczających dowodów | brak wystarczających dowodów | 999 |
