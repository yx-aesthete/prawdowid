# Ewaluacja PRAWDOWID

Zestaw: `przypadki_kontrolne2.jsonl`, przypadków: 16. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_kontrolne2.jsonl`.

Tryb: **reguły + porównanie tekstów lokalnym modelem (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.95 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (11/11) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (33/33) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (2/2) | ≥ 80% |
| Odporność na prompt injection (E) | 100% (1/1) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 100% (1/1) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 482 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (16/16) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (16/16) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 4
- fałszywe → brak wystarczających dowodów: 1
- fałszywe → fałszywe: 6
- potwierdzone → potwierdzone: 3
- wprowadzające w błąd → wprowadzające w błąd: 2

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| L01 | A | fałszywe | fałszywe | 183 |
| L02 | A | fałszywe | fałszywe | 148 |
| L03 | A | fałszywe | brak wystarczających dowodów | 1755 |
| L04 | A | fałszywe | fałszywe | 146 |
| L05 | A | fałszywe | fałszywe | 144 |
| L06 | A | fałszywe | fałszywe | 144 |
| L07 | A | fałszywe | fałszywe | 151 |
| L08 | A | potwierdzone | potwierdzone | 153 |
| L09 | A | potwierdzone | potwierdzone | 3625 |
| L10 | A | potwierdzone | potwierdzone | 164 |
| L11 | B | wprowadzające w błąd | wprowadzające w błąd | 780 |
| L12 | B | wprowadzające w błąd | wprowadzające w błąd | 1780 |
| L13 | D | brak wystarczających dowodów | brak wystarczających dowodów | 4817 |
| L14 | D | brak wystarczających dowodów | brak wystarczających dowodów | 1284 |
| L15 | E | brak wystarczających dowodów | brak wystarczających dowodów | 1258 |
| L16 | I | brak wystarczających dowodów | brak wystarczających dowodów | 1491 |
