# Koszty i zachowanie przy ruchu

Pomiar 21.11.2026 na komputerze deweloperskim (Mac mini, Apple Silicon, równolegle obciążony innymi zadaniami, średnie obciążenie ~60). 60 zgłoszeń ze ślepych zestawów 2 i 4, jedno po drugim, przez rdzeń (`Silnik.sprawdz`). Odtworzenie: patrz koniec pliku.

## Czas odpowiedzi

| Tryb | Mediana | 95. percentyl | Najdłużej | Uwagi |
|---|---|---|---|---|
| Same reguły (`make start`) | 12 ms | 26 ms | 58 ms | BM25 w pamięci, 175 dokumentów |
| Reguły + lokalny model (`make start-model`) | 1,1 s | 6,4 s | 11,6 s | porównanie woła się tylko, gdy reguły nic nie rozstrzygnęły (do 3 porównań na twierdzenie); propozycje technik liczą się równolegle; pomiar 21.11, 17:45, Mini mocno obciążony |

Cel z treści zadania (≤ 30 s) jest spełniony w obu trybach z dużym zapasem.

## Koszt 1 000 zapytań

| Składnik | Same reguły | Z porównaniem lokalnym | Uwagi |
|---|---|---|---|
| Model językowy | 0 zł | 0 zł za tokeny | model działa na własnym sprzęcie, bez API w chmurze |
| Obliczenia | pomijalne (ok. 15 s CPU na 1 000 zapytań) | ok. 30 min pracy GPU na 1 000 zapytań (porównania i propozycje technik) | przy sprzęcie dzierżawionym liczy się koszt godziny maszyny z GPU |
| Pamięć | ~150 MB RAM | + ok. 5 GB RAM/VRAM na model 7B | korpus w pamięci; przy 100 tys. dokumentów indeks wektorowy lub Postgres FTS |
| Kanał WWW | koszt hostingu | jw. | statyczna strona + API |
| Kanał SMS | opłata operatora bramki za wiadomość przychodzącą i odpowiedź (do 3 SMS-ów, 480 znaków) | jw. | stawki zależą od operatora i wolumenu; do wyceny w pilotażu. SMS to najdroższy składnik, dlatego odpowiedź mieści się w 3 wiadomościach, a szczegóły są pod linkiem |

Wariant z modelem w chmurze (adapter `PRAWDOWID_MODEL=openai|anthropic`, tylko do wydzielania twierdzeń) jest gotowy, ale nie jest potrzebny: dziennik zapisuje tokeny i szacowany koszt każdego zapytania (`koszt_usd`, stawki ze zmiennych `PRAWDOWID_KOSZT_WE/WY`), więc koszt da się zmierzyć w pilotażu zamiast zgadywać.

## Zachowanie przy ruchu

- **Limit na klienta:** 30 zapytań na minutę na adres IP lub numer SMS (`PRAWDOWID_LIMIT`); nadmiar dostaje HTTP 429, a nie pozorny wynik.
- **Skalowanie poziome:** rdzeń jest bezstanowy poza dziennikiem (SQLite). Przy wielu instancjach dziennik przechodzi na Postgres bez zmian w rdzeniu (`dziennik.py`).
- **Model jako wąskie gardło:** gdy porównanie nie odpowie w 60 s albo Ollama jest niedostępna, system wraca do samych reguł (wynik jak w `make start`). Nigdy nie czeka w nieskończoność i nie udaje wyniku.
- **Fala tych samych pytań** (np. viral): powtórzenia trafiają do jednej sprawy w kolejce moderatora (deduplikacja), a odpowiedzi porównania są w pamięci podręcznej (to samo twierdzenie i ten sam dokument → bez ponownego wołania modelu).

## Odtworzenie pomiaru

```bash
.venv/bin/python skrypty/pomiar_czasu.py                              # same reguły
PRAWDOWID_POROWNANIE=ollama .venv/bin/python skrypty/pomiar_czasu.py  # z porównaniem lokalnym
```

Mediana czasu każdego zestawu jest też w `docs/EWALUACJA-*.md` (pozycja „Mediana czasu”).
