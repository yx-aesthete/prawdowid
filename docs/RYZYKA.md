# Najważniejsze ryzyka i jak je ograniczamy

| Ryzyko | Co może pójść źle | Jak ograniczamy | Co zostaje |
|---|---|---|---|
| **Halucynacje** | system podaje źródło albo cytat, którego nie ma | werdykt liczy kod, nie model; każdy cytat jest sprawdzany w treści dokumentu (`cytat_w_dokumencie`), źródło bez cytatu odpada; model (jeśli włączony) nie wybiera źródeł ani cytatów | reguła kierunku dowodu może źle odczytać sens poprawnego cytatu → przy sprzeczności system się wstrzymuje |
| **Halucynacje modelu porównującego** (tryb `make start-model`) | model uznaje, że źródło mówi to samo, choć mówi o czym innym | model odpowiada tylko o relacji tekstów; kod odrzuca odpowiedź bez dosłownego cytatu ze źródła, bez wspólnych słów, z brakującymi liczbami lub nazwami własnymi, „sprzeczne” bez różnicy liczb ani przeczenia; odpowiedź „przeciwne” wyłączona po pomiarze; ślepe zestawy mierzą fałszywą pewność osobno (`/jakosc`) | rzadkie przypadki zgodności tematu bez zgodności faktu; przy wątpliwości wybieramy wstrzymanie |
| **Stronniczość źródeł** | katalog faworyzuje jedną stronę sporu | jawny katalog z zasadą kwalifikacji (organy państwa, sygnatariusze IFCN/EFCSN), różne typy źródeł, werdykt nigdy po domenie, autorze ani popularności | dobór tematów korpusu zrobił zespół; w pilotażu katalog zatwierdza zespół ekspertów |
| **Prywatność** | użytkownik wkleja dane osobowe | maskowanie e-maili, telefonów, PESEL, IBAN przed zapisem; numer SMS zapisany tylko jako skrót; retencja 7 dni; usuwanie sesji; domyślnie brak przekazania danych poza serwer | maskowanie nie wykryje imion i nazwisk w zwykłym tekście |
| **Prompt injection** | wiadomość albo strona źródłowa każe systemowi zmienić wynik | treść to dane: polecenia nie mają jak zmienić reguł werdyktu; wykrywamy i logujemy próby (`proba_injekcji`), zdanie-polecenie dostaje „nie podlega weryfikacji”; do modelu treść trafia w znacznikach jako dane; twierdzenia modelu muszą wynikać ze słów wejścia | nowe sformułowania ataku mogą nie zostać odnotowane, ale nadal nie zmienią werdyktu |
| **Dostępność** | osoba o niskich kompetencjach cyfrowych nie zrozumie wyniku | prosty język, jeden przycisk, kontrast, obsługa klawiatury, ciemny motyw, SMS jako kanał bez aplikacji | brak wersji audio i języka łatwego do czytania (ETR) |
| **Nadużycia** | zalewanie usługi zapytaniami, użycie wyniku jako „pieczątki prawdy” | limit żądań na klienta, limit długości, blokada adresów prywatnych przy pobieraniu stron (SSRF); komunikat, że to narzędzie pomocnicze, a nie sędzia prawdy; siła podstawy przy każdym werdykcie | ktoś może wyciąć zrzut ekranu z kontekstu |
| **Awaria zależności** | brak sieci, klucza, limit API | brak modelu to tryb domyślny; błąd pobrania strony i awaria to statusy techniczne, nigdy werdykt | — |
| **Nieaktualność** | stary materiał użyty jako potwierdzenie bieżących wydarzeń | data publikacji i pobrania przy każdym źródle, ostrzeżenie o materiale starszym niż 2 lata, twierdzenie o teraźniejszości potwierdzone tylko starym materiałem → „wprowadzające w błąd” | korpus trzeba odświeżać (`make korpus`) |

## Przegląd bezpieczeństwa (21.11.2026)

Niezależny przegląd kodu (tylko odczyt) zgłosił 8 problemów; XSS i wstrzyknięć SQL nie znalazł (dane w HTML przechodzą przez `esc()`, zapytania są parametryzowane).

| Znalezisko | Stan |
|---|---|
| SSRF przez podmianę DNS między sprawdzeniem a połączeniem; przekierowania | naprawione: sprawdzamy adres, z którym klient HTTP faktycznie się połączył; do 3 przekierowań, każde sprawdzane (`pobieranie.py`, `testy/test_pobieranie.py`) |
| Brak limitu rozmiaru i czasu całego pobrania (bomba gzip, wolny serwer) | naprawione: odczyt strumieniowy do 2 MB, limit 15 s, bez kompresji |
| Retencja 7 dni zadeklarowana, ale nie egzekwowana | naprawione: sprzątanie przy starcie i najwyżej co godzinę przy zapisie (test) |
| Adres URL z danymi osobowymi w parametrach trafiał do dziennika | naprawione: zapisujemy adres bez parametrów i fragmentu, z maskowaniem PII (test) |
| Identyfikator sesji w publicznym zapisie; skrót numeru SMS do policzenia | naprawione: pole `sesja` nie wychodzi z API; skrót numeru z solą |
| Kolejka moderatora bez ochrony | częściowo: opcjonalny token (`PRAWDOWID_TOKEN_MODERATORA`); w pilotażu logowanie |
| Limit zapytań do obejścia polem `From`; rosnący słownik okien | naprawione: limit globalny 600/min, czyszczenie starych okien, limity długości pól SMS. **Zostaje na pilotaż:** weryfikacja podpisu bramki SMS (zależy od wybranego operatora) |
| Tekst ukryty stylem na stronie; ocena tylko początku długiej strony | naprawione: pomijamy elementy `hidden`, `aria-hidden`, `display:none`, `font-size:0`; przy długiej stronie wynik mówi wprost, że oceniono tylko pierwsze 4000 znaków |
| Odczyty SQLite bez blokady | naprawione: odczyty pod tą samą blokadą co zapisy |
