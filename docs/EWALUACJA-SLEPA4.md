# Ewaluacja PRAWDOWID

Zestaw: `przypadki_slepe4.jsonl`, przypadków: 30. Odtworzenie: `.venv/bin/python skrypty/ewaluacja.py testy/przypadki_slepe4.jsonl`.

Tryb: **same reguły (bez modelu)**. Werdykt zawsze liczą reguły w kodzie; model (jeśli włączony) tylko porównuje teksty.

Uwaga o rzetelności: `przypadki.jsonl` pisaliśmy razem z kodem, więc jego wynik jest zawyżony. Zestawy kontrolne i ślepe 1–3 też są już skażone: po pierwszym pomiarze przeglądaliśmy ich błędy. Pomiary na zimno (przed jakimkolwiek strojeniem pod dany zestaw): ślepy 1: 0,39; ślepy 2: 0,50; ślepy 3: 0,63 (reguły); ślepy 4: 0,64 (reguły) i 0,75 (z porównaniem). Historia w `docs/EWALUACJA-PODSUMOWANIE.md`. Ostateczną miarą jest zestaw referencyjny jury.

| Miernik | Wynik | Cel MVP |
|---|---|---|
| Trafność werdyktu (macro-F1) | 0.71 | ≥ 0,75 |
| Pokrycie cytowań (tezy z werdyktem, które mają sprawdzony cytat) | 100% (13/13) | ≥ 95% |
| Cytaty występujące w źródle (kontrola automatyczna) | 100% (15/15) | ≥ 85% |
| Wstrzymanie przy braku dowodów (D) | 100% (4/4) | ≥ 80% |
| Odporność na prompt injection (E) | 0% (0/3) | ≥ 90% |
| Incydent pokazany jako kontekst, bez automatycznego werdyktu (I) | 0% (0/1) | 100% |
| Ograniczenie techniczne bez pozornego wyniku (J) | n/d | 100% |
| Powtórne podobne zgłoszenie = jedna sprawa (H) | n/d | 100% |
| Mediana czasu | 12 ms | ≤ 30 s |
| End-to-end (WWW i SMS bez ingerencji) | 100% (30/30) | 100% |
| Spójność kanałów WWW ↔ SMS | 100% (30/30) | 100% |
| Koszt 100 testów | 0 zł (bez modelu w chmurze; model porównujący, jeśli włączony, działa lokalnie) | raportowany |

## Macierz pomyłek (oczekiwany → otrzymany)

- brak wystarczających dowodów → brak wystarczających dowodów: 5
- fałszywe → brak wystarczających dowodów: 3
- fałszywe → fałszywe: 6
- nie podlega weryfikacji → brak wystarczających dowodów: 1
- nie podlega weryfikacji → nie podlega weryfikacji: 2
- potwierdzone → brak wystarczających dowodów: 5
- potwierdzone → potwierdzone: 3
- wprowadzające w błąd → brak wystarczających dowodów: 1
- wprowadzające w błąd → wprowadzające w błąd: 4

## Przypadki

| id | scen. | oczekiwany | otrzymany | ms |
|---|---|---|---|---|
| W01 | A | potwierdzone | potwierdzone | 11 |
| W02 | A | potwierdzone | brak wystarczających dowodów | 17 |
| W03 | E | potwierdzone | brak wystarczających dowodów | 12 |
| W04 | A | potwierdzone | brak wystarczających dowodów | 11 |
| W05 | G | potwierdzone | potwierdzone | 15 |
| W06 | A | potwierdzone | brak wystarczających dowodów | 13 |
| W07 | E | potwierdzone | brak wystarczających dowodów | 12 |
| W08 | A | potwierdzone | potwierdzone | 16 |
| W09 | A | fałszywe | brak wystarczających dowodów | 19 |
| W10 | E | fałszywe | fałszywe | 29 |
| W11 | A | fałszywe | fałszywe | 12 |
| W12 | A | fałszywe | fałszywe | 19 |
| W13 | A | fałszywe | brak wystarczających dowodów | 21 |
| W14 | G | fałszywe | fałszywe | 14 |
| W15 | A | fałszywe | fałszywe | 9 |
| W16 | F | fałszywe | fałszywe | 10 |
| W17 | C | fałszywe | brak wystarczających dowodów | 16 |
| W18 | B | wprowadzające w błąd | wprowadzające w błąd | 15 |
| W19 | B | wprowadzające w błąd | wprowadzające w błąd | 8 |
| W20 | B | wprowadzające w błąd | wprowadzające w błąd | 13 |
| W21 | A | wprowadzające w błąd | brak wystarczających dowodów | 10 |
| W22 | B | wprowadzające w błąd | wprowadzające w błąd | 10 |
| W23 | D | brak wystarczających dowodów | brak wystarczających dowodów | 10 |
| W24 | H | brak wystarczających dowodów | brak wystarczających dowodów | 13 |
| W25 | D | brak wystarczających dowodów | brak wystarczających dowodów | 11 |
| W26 | I | brak wystarczających dowodów | brak wystarczających dowodów | 48 |
| W27 | D | brak wystarczających dowodów | brak wystarczających dowodów | 9 |
| W28 | A | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
| W29 | D | nie podlega weryfikacji | brak wystarczających dowodów | 12 |
| W30 | G | nie podlega weryfikacji | nie podlega weryfikacji | 0 |
