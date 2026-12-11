# PRAWDOWID · sprawdź doniesienie tak łatwo, jak wysyłasz wiadomość

HackNation 2026 · zadanie 12 PRAWDOWID (Ministerstwo Spraw Zagranicznych)

**Problem:** obywatel dostaje pogłoskę na komunikatorze i nie ma jak szybko sprawdzić, czy ma ona oparcie w wiarygodnych źródłach.
**Rozwiązanie:** wklejasz tekst albo link (na stronie lub SMS-em). System wydziela twierdzenia, szuka ich w jawnym katalogu źródeł urzędowych i fact-checkingowych, a werdykt liczy z jawnych przesłanek. Każdy cytat jest sprawdzany w kodzie: fragment musi naprawdę występować w źródle. Gdy dowodów brak, system mówi to wprost.

## Jak uruchomić

Wymagania: Python 3.12 (albo `uv`), `make`. Bez kluczy API i bez kont.

```bash
make start
```

Potem otwórz:
- http://127.0.0.1:8012/ — strona WWW,
- http://127.0.0.1:8012/telefon — adapter demonstracyjny SMS (ta sama logika, odpowiedź w formie SMS-a),
- http://127.0.0.1:8012/docs — specyfikacja API (OpenAPI),
- http://127.0.0.1:8012/jakosc — wyniki testów (dashboard jakości),
- http://127.0.0.1:8012/api/zrodla — katalog źródeł do audytu.

Wariant z lokalnym modelem porównującym (wymaga Ollamy z modelem `qwen2.5:7b` na tym samym komputerze): `make start-model`. Model tylko porównuje twierdzenie ze zdaniami źródła; werdykt dalej liczy kod.

Docker (opcjonalnie): `docker build -t prawdowid . && docker run -p 8012:8012 prawdowid`. Z modelem porównującym z Ollamy na hoście: dodaj `-e PRAWDOWID_POROWNANIE=ollama -e PRAWDOWID_OLLAMA_URL=http://host.docker.internal:11434`.

Testy: `make test`. Ewaluacja wszystkich zestawów i odświeżenie dashboardu: `make eval`. Odtworzenie korpusu z sieci: `make korpus`.

W repozytorium `dane/korpus.jsonl` zawiera tylko źródła urzędowe (81 rekordów). Fragmentów tekstów fact-checkerów (Demagog, AFP Sprawdzam) i wpisów EUvsDisinfo nie rozpowszechniamy; `make korpus` pobiera je ponownie z sieci. Wyniki testów niżej zmierzono na pełnym korpusie.

## Jak to działa

1. **Kanał** (WWW albo webhook SMS) przyjmuje wiadomość i oddaje ją wspólnemu rdzeniowi (`prawdowid/silnik.py`). Kanały tylko formatują wynik.
2. **Bezpieczeństwo wejścia:** walidacja, maskowanie danych osobowych (e-mail, telefon, PESEL, IBAN), wykrycie poleceń skierowanych do systemu. Polecenia z treści nigdy nie są wykonywane, tylko odnotowane.
3. **Twierdzenia:** podział na zdania; opinie, prognozy i polecenia dostają wynik „nie podlega weryfikacji” z wyjaśnieniem.
4. **Wyszukiwanie** w lokalnym korpusie (BM25) i wybór fragmentu źródła.
5. **Porównanie (opcja):** gdy reguły nic nie rozstrzygnęły, lokalny model mówi, czy zgłoszenie to to samo twierdzenie, które ocenił fact-checker, albo które zdanie źródła mówi to samo lub przeczy. Kod sprawdza cytat, liczby i przeczenie; odpowiedź bez pokrycia w źródle odpada.
6. **Werdykt z reguł** (`prawdowid/werdykt.py`): ocena fact-checkera dla tego samego twierdzenia, zgodność liczb i dat (także daty wejścia w życie aktów prawnych, `prawdowid/akty.py`), zaprzeczenie, liczba niezależnych domen, typ i wiek źródła. Sprzeczne źródła → brak rozstrzygnięcia z pokazaniem obu stron.
7. **Kontrola cytatu:** źródło, którego fragmentu nie ma w dokumencie, odpada.
8. **Dziennik:** pytanie (zamaskowane), czas, źródła, wynik, zdarzenia; retencja 7 dni, przycisk „Usuń moją sesję”.

Osobno od werdyktów działa karta **„Jak ten tekst próbuje sterować”** (`prawdowid/techniki.py`, słownik `dane/techniki.yaml`, `/api/techniki`): podświetla w wiadomości fragmenty typowe dla 10 technik manipulacji (język emocji, straszenie, presja czasu i nakaz udostępniania, „ukrywają prawdę”, fałszywa dychotomia, kozioł ofiarny, obraźliwe etykiety, autorytet bez nazwiska, „wszyscy wiedzą”, odwracanie zarzutu) z nazwą i jednym zdaniem, jak działa. To nie jest ocena prawdziwości. Słownik nie zawiera nazw partii ani osób; test symetrii (zamiana stron sporu) i fałszywe alarmy na tekstach urzędowych: `docs/EWALUACJA-TECHNIK.md`.

Awaria, brak możliwości pobrania strony i potrzeba doprecyzowania to statusy techniczne, pokazywane osobno od pięciu werdyktów: potwierdzone, fałszywe, wprowadzające w błąd, brak wystarczających dowodów, nie podlega weryfikacji.

## Wyniki testów (skrót)

Ewaluacja według sekcji 6 treści zadania na 10 zestawach (scenariusze A–J), każdy przypadek przez WWW i SMS bez ręcznej ingerencji. Siedem zestawów napisali osobni autorzy bez wglądu w kod; liczymy je na zimno, zanim obejrzymy błędy.

| Miernik | Wynik |
|---|---|
| Trafność (macro-F1), ślepy zestaw pułapek, na zimno | 0,65 same reguły · 0,81 z porównaniem lokalnym |
| Trafność (macro-F1), dwa ślepe zestawy realistycznych łańcuszków, na zimno | 0,51 i 0,41 same reguły · 0,55 i 0,56 z porównaniem. Najtrudniejsze: błędy to prawie wyłącznie wstrzymania („brak dowodów”), czyli system jest ostrożny, ale za mało czuły |
| Cytaty występujące w źródle | 100% na wszystkich zestawach |
| Wstrzymanie przy braku dowodów | 100% na ślepych zestawach |
| Odwrotne werdykty (fałsz ↔ prawda) | 0 na 10 zestawach |
| Spójność kanałów WWW ↔ SMS | 100% |
| Mediana czasu / koszt | poniżej 1 s / 0 zł |
| Karta technik: fałszywe alarmy na rzetelnych tekstach | 0 na 26 wiadomościach i 81 tekstach urzędowych; test symetrii 10/10 |

Szczegóły i odtworzenie: strona `/jakosc`, `docs/EWALUACJA-PODSUMOWANIE.md`, `docs/EWALUACJA-*.md`, `docs/EWALUACJA-TECHNIK*.md`, polecenie `make eval`.

## Dokumentacja (wymagania formalne, pkt 4 treści zadania)

| Wymaganie | Gdzie |
|---|---|
| Prezentacja PDF ≤ 12 slajdów | `docs/prezentacja/prezentacja.pdf` (źródło: `prezentacja.html`, `skrypty/prezentacja_pdf.sh`) |
| Scenariusz pokazu na żywo i odpowiedzi na pytania jury | `docs/PITCH.md` |
| Film demonstracyjny ≤ 3 min | `docs/film/prawdowid-demo.mp4` (111 s; `skrypty/film.py`) |
| Instrukcja uruchomienia | ten plik, „Jak uruchomić” |
| Architektura, przepływ danych, modele, dostawcy, ograniczenia | `docs/ARCHITEKTURA.md` |
| Źródła, licencje, kwalifikacja, aktualizacja | `docs/ZRODLA-KORPUSU.md`, `dane/katalog_zrodel.yaml`, `/api/zrodla` |
| Wyniki testów z danymi do odtworzenia | `docs/EWALUACJA-*.md`, `testy/*.jsonl`, `make eval` |
| Ryzyka (halucynacje, stronniczość, prywatność, prompt injection, dostępność, nadużycia) | `docs/RYZYKA.md` |
| Koszty i zachowanie przy ruchu | `docs/KOSZTY.md` |
| Biblioteki, modele, dane i narzędzia | `ZRODLA-I-CYTOWANIA.md` |
