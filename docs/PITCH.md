# Pitch 5 min + pytania jury

Przygotowanie: `make start-model` (albo `make start`, jeśli nie ma Ollamy), otwarte karty: `/`, `/telefon`, `/jakosc`. Przyciski przykładów na stronie głównej dają każdy werdykt na prawdziwych źródłach. Zapasowo: film `docs/film/prawdowid-demo.mp4` (111 s).

## Przebieg

| Czas | Ekran | Co mówimy |
|---|---|---|
| 0:00–0:30 | slajd 2 | „Pogłoska dociera w minuty, sprawdzenie trwa godziny. Czat z modelem brzmi pewnie, ale potrafi zmyślić źródło. EEAS: 540 incydentów manipulacji w 2025 r., co czwarty z AI.” |
| 0:30–0:45 | slajd 1 | „PRAWDOWID: wklejasz wiadomość albo wysyłasz SMS i w kilka sekund widzisz, co mówią sprawdzone źródła. Gdy dowodów brak, mówimy to wprost.” |
| 0:45–1:30 | `/` wklejamy łańcuszek: „PILNE!!! Media milczą, a Unia zakaże sprzedaży roślin doniczkowych. Kodeks wyborczy obowiązuje od 1 stycznia 2015 roku. Udostępnij, zanim usuną!” | Karta technik: „presja czasu, sugestia, że media milczą; to nie werdykt, tylko technika z jawnego słownika”. Dwa twierdzenia: „fałsz według Demagoga”, „data wejścia w życie według aktu: 1.08.2011”. Pokazać znaczek „cytat sprawdzony” i podświetlone słowa. |
| 1:30–1:50 | przycisk „to już było” | „Narracja z bazy EUvsDisinfo, wpis z 2018 r.: kontekst, a nie wyrok.” |
| 1:50–2:10 | przycisk „brak źródeł”, potem „próba sterowania” | „Gdy nie ma rozstrzygnięcia, system się wstrzymuje i zakłada sprawę dla moderatora. Polecenie ukryte w wiadomości jest odnotowane, nigdy wykonane.” |
| 2:10–2:40 | `/telefon` (ta sama wiadomość z błędem pisowni) | „Drugi kanał: SMS. Ten sam rdzeń, ten sam wynik, 3 wiadomości i link do pełnych dowodów.” |
| 2:40–3:40 | `/jakosc` | „Siedem ślepych zestawów pisanych bez wglądu w kod, liczonych na zimno. Pułapki: 0,81 z porównaniem lokalnym; najtrudniejsze, realistyczne łańcuszki: 0,41–0,56, i to pokazujemy wprost. 100% cytatów w źródle, zero odwrotnych werdyktów, wstrzymanie przy braku dowodów 100%. Pomyłki dzielimy na bezpieczne i groźne.” |
| 3:40–4:30 | slajd 4 i 10 | „Werdykt liczą reguły, model tylko porównuje teksty i jest pilnowany kodem. Działa lokalnie, bez chmury i dostawcy spoza EOG, koszt 0 zł; nowy kanał to jedna funkcja.” |
| 4:30–5:00 | slajd 11 | „Narzędzie pomocnicze, a nie sędzia prawdy. Dalej: zestaw referencyjny z MSZ, WhatsApp, polski model lokalny.” |

## Pytania jury

| Pytanie | Odpowiedź |
|---|---|
| Czym to się różni od ChatGPT „czy to prawda?” | Werdykt liczy kod z jawnych reguł, a każdy cytat jest sprawdzany: jeśli fragmentu nie ma w źródle, źródło odpada. Brak dowodów to pełnoprawny wynik. |
| Co, jeśli model się myli? | Model tylko porównuje teksty; kod odrzuca odpowiedź bez dosłownego cytatu, z innymi liczbami lub brakującymi nazwami własnymi. Groźne pomyłki liczymy osobno: na 10 zestawach zero odwrotnych werdyktów. Bez modelu system działa w pełni. |
| Skąd dane i czy są aktualne? | Jawny katalog 175 dokumentów: akty prawne, gov.pl (w tym lista źródeł organizatora: RCB, GIS, MON, KPRM, MSWiA, Policja), UE, NATO, Demagog, AFP, EUvsDisinfo. Data publikacji i pobrania przy każdym; korpus odtwarza skrypt. |
| Kto decyduje, co jest manipulacją? Czy to nie cenzura? | Nikt niczego nie usuwa. Słownik technik jest jawny i oparty na badaniach (SemEval-2023, Roozenbeek i in. 2022); nie zawiera nazw partii ani osób, a test symetrii (zamiana stron) daje 10/10. |
| RODO i bezpieczeństwo? | Maskowanie PII przed zapisem, numer SMS tylko jako skrót, retencja 7 dni, „usuń moją sesję”, przetwarzanie lokalne. Polecenia w treści nie są wykonywane; blokada adresów prywatnych przy pobieraniu stron. |
| Ile kosztuje utrzymanie? | Jedna usługa w Pythonie; same reguły: mediana 12 ms, 0 zł za model. Najdroższy jest SMS u operatora, dlatego odpowiedź mieści się w 3 wiadomościach (`docs/KOSZTY.md`). |
| Co zbudowaliście tutaj, a co było wcześniej? | Cały kod powstał na hackathonie; biblioteki, model i dane wymieniamy w `ZRODLA-I-CYTOWANIA.md`. |
