# Architektura PRAWDOWID

## Schemat

```mermaid
flowchart LR
  subgraph Kanały
    W[WWW<br/>POST /api/sprawdz]
    S[Adapter SMS<br/>POST /kanal/sms]
  end
  W --> R
  S --> R
  subgraph R[Rdzeń: prawdowid/silnik.py]
    V[Walidacja<br/>limit długości i żądań] --> P[Maskowanie PII<br/>wykrycie poleceń]
    P --> U{URL?}
    U -- tak --> G[Pobranie strony<br/>blokada adresów prywatnych]
    U -- nie --> T
    G --> T[Twierdzenia<br/>fakt / opinia / prognoza / polecenie<br/>„to nieprawda, że…”]
    P --> TE[Karta technik manipulacji<br/>słownik + opcjonalnie model<br/>fragment sprawdzony w tekście]
    T --> Q[Wyszukiwanie BM25<br/>w lokalnym korpusie]
    Q --> K[Kierunek dowodu<br/>ocena fact-checkera, liczby, daty aktów, zaprzeczenie]
    K -- reguły nic nie rozstrzygnęły --> PM[Porównanie lokalnym modelem<br/>opcja; kod sprawdza cytat,<br/>liczby, nazwy własne]
    PM --> C
    K --> C[Kontrola cytatu<br/>fragment musi być w dokumencie]
    C --> D[Werdykt z reguł<br/>+ siła podstawy<br/>+ „to już było”]
  end
  OL[(Ollama na hoście<br/>qwen2.5:7b)] -. tylko porównanie tekstów .-> PM
  OL -.-> TE
  KAT[(dane/korpus.jsonl<br/>dane/katalog_zrodel.yaml)] --> Q
  STAT[(dane/status_domen.yaml)] -. ostrzeżenie, nie werdykt .-> R
  D --> L[(Dziennik SQLite<br/>retencja 7 dni)]
  D --> M[(Sprawy moderatora<br/>deduplikacja)]
  D --> W
  D --> S
```

## Moduły

| Moduł | Odpowiedzialność | Wymiana bez przebudowy |
|---|---|---|
| `kanaly/` + `api.py` | przyjęcie wiadomości, formatowanie odpowiedzi (WWW: pełny łańcuch dowodów; SMS: ≤ 480 znaków + link do szczegółów) | nowy kanał = nowa funkcja wołająca `Silnik.sprawdz()` i formatująca wynik (Discord, WhatsApp, e-mail) |
| `silnik.py` | jedna ścieżka dla wszystkich kanałów, statusy techniczne oddzielone od werdyktów | — |
| `bezpieczenstwo.py` | walidacja, maskowanie PII, wykrywanie prób sterowania | wzorce w jednym miejscu |
| `pobieranie.py` | URL → tekst; tylko adresy publiczne, limit rozmiaru i czasu, bez przekierowań na adresy prywatne | — |
| `twierdzenia.py` + `modele.py` | podział na twierdzenia (fakt, opinia, prognoza, polecenie) | model przez zmienne środowiskowe: brak / dowolne API zgodne z OpenAI (Mistral, lokalny Bielik przez Ollamę lub vLLM) / Anthropic |
| `korpus.py` | wczytanie korpusu, BM25, wybór fragmentu | inny indeks (np. wektorowy) za tym samym `szukaj()` |
| `werdykt.py` | przesłanki, kontrola cytatu, werdykt, siła; antonimy, rok ~ pełna data | progi i wagi jako stałe na górze pliku |
| `porownanie.py` | opcjonalne porównanie twierdzenia ze źródłem lokalnym modelem (Ollama na hoście, qwen2.5:7b); tylko gdy reguły nic nie rozstrzygnęły; kod sprawdza cytat, liczby i przeczenie | `PRAWDOWID_POROWNANIE=ollama`, `PRAWDOWID_OLLAMA_URL`, `PRAWDOWID_OLLAMA_MODEL` |
| `techniki.py` | karta „Jak tekst próbuje sterować”: jawny słownik 10 technik (SemEval-2023, Roozenbeek i in. 2022), fragmenty z pozycjami; bez werdyktu | `dane/techniki.yaml` (wzorce, nazwy, źródło taksonomii) |
| `akty.py` | daty aktów prawnych: wejście w życie i uchwalenie, z dokładnością podaną w pytaniu; nazwy potoczne („500 plus”, „CPK”) | słownik `NAZWY_POTOCZNE` |
| `tekst.py` | normalizacja, stemming końcówek, słownik PL–EN dla bazy EUvsDisinfo | lista `_PL_EN` |
| `dziennik.py`, `sprawy.py` | zapis przebiegu, zdarzenia, retencja, usuwanie sesji, kolejka moderatora | SQLite → Postgres bez zmian w rdzeniu |
| `status_zrodla.py` | neutralne ostrzeżenie o statusie wydawcy (np. sankcje UE) | lista w YAML z podstawą prawną |

## Przepływ danych i prywatność

1. Wiadomość trafia do rdzenia. Dane osobowe (e-mail, telefon, PESEL, IBAN) są maskowane **przed** zapisem i przed ewentualnym wysłaniem do modelu.
2. Numer telefonu z kanału SMS nie jest zapisywany, tylko jego skrót (sesja).
3. Dziennik przechowuje: zamaskowane pytanie, czas, użyte źródła, wynik, czas odpowiedzi, model, szacowany koszt, zdarzenia (próby sterowania, wstrzymania, błędy). Retencja 7 dni; „Usuń moją sesję” kasuje sprawdzenia sesji.
4. Domyślnie całe przetwarzanie odbywa się lokalnie, na serwerze, na którym działa usługa. Model w chmurze jest opcją; jeśli zostanie włączony, do dostawcy trafia wyłącznie zamaskowana wiadomość.

## Model językowy: rola i granice

- Domyślnie **brak modelu**: wszystko działa na regułach i korpusie, koszt zapytania 0 zł, brak zależności od dostawcy spoza EOG.
- Gdy model jest włączony, tylko przeformułowuje wiadomość na twierdzenia. Każde twierdzenie z modelu musi składać się głównie ze słów wiadomości (kontrola w kodzie), inaczej odpada. Model nie wybiera źródeł, nie wybiera cytatów i nie wydaje werdyktu.
- **Porównanie tekstów (opcja, `PRAWDOWID_POROWNANIE=ollama`):** gdy reguły nie znalazły rozstrzygnięcia, lokalny model dostaje twierdzenie i 3 najlepsze źródła z wyszukiwania. Odpowiada wyłącznie o relacji tekstów: przy fact-checku „to samo twierdzenie / inne” (ocenę bierzemy od wydawcy), przy źródle urzędowym „zgodne / sprzeczne / nie dotyczy” z dosłownym zdaniem źródła. Kod odrzuca odpowiedź, gdy: cytatu nie ma w dokumencie, cytat nie ma wspólnego słowa z twierdzeniem, przy „zgodne” brakuje w cytacie liczb z twierdzenia, przy „sprzeczne” nie ma ani różnicy liczb, ani przeczenia, w źródle brakuje większości nazw własnych ze zgłoszenia (np. miasta). Odpowiedź „twierdzenie przeciwne” ignorujemy: w pomiarze 4 z 4 dały fałszywą pewność. Werdykt i siłę dalej liczy `werdykt.py`, a przesłanka mówi jawnie „model porównujący uznał…”. Model działa lokalnie (wiadomość nie opuszcza serwera); niedostępny → same reguły.
- Treść wiadomości trafia do modelu w znacznikach `<wiadomosc>` z instrukcją, że to dane. Awaria, brak klucza albo limit → system wraca do reguł i odnotowuje zdarzenie `model_niedostepny`; nigdy nie udaje wyniku.

## Najważniejsze ograniczenia

- Werdykt jest tak dobry, jak korpus: pytania spoza korpusu kończą się „brak wystarczających dowodów” (to zamierzone).
- Wyszukiwanie BM25 jest leksykalne: słabo łapie parafrazy i inne języki.
- Reguły kierunku dowodu (liczby, zaprzeczenie) nie rozumieją ironii ani złożonych zależności; dlatego przy sprzeczności system się wstrzymuje.
- Brak obsługi obrazu i dźwięku (OCR, transkrypcja, wyszukiwanie odwrotne obrazu) w tej wersji.
