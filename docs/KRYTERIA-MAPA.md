# Mapa: kryterium → dowód

| Kryterium | Waga | Co pokazujemy | Gdzie juror to zobaczy | Stan |
|---|---|---|---|---|
| Jakość weryfikacji i dowodów | 30% | werdykt z jawnych przesłanek; cytat sprawdzany w kodzie (100% cytatów w źródle); wstrzymanie przy braku dowodów (100% na ślepych zestawach); daty i typy źródeł; 10 zestawów testów, w tym 7 ślepych liczonych na zimno, z uczciwie pokazanym najsłabszym wynikiem (łańcuszki) | `/jakosc`, `docs/EWALUACJA-PODSUMOWANIE.md`, karta wyniku na `/` | ● |
| Bezpieczeństwo, odpowiedzialność, transparentność | 20% | polecenia w treści odnotowane i nigdy niewykonane; maskowanie PII i retencja 7 dni (egzekwowana); dziennik przebiegu (`/api/sprawdzenie/{id}`); kolejka moderatora; niezależny przegląd bezpieczeństwa z naprawionymi znaleziskami; słownik technik bez nazw stron, test symetrii 10/10 | demo: przycisk „próba sterowania”; `docs/RYZYKA.md`; `docs/EWALUACJA-TECHNIK*.md` | ● |
| Potencjał wdrożeniowy i skalowalność | 20% | kanały oddzielone od rdzenia; tryb bez modelu i tryb z lokalnym modelem (bez chmury, bez dostawcy spoza EOG); Docker sprawdzony; katalog źródeł w pliku i lista źródeł organizatora w korpusie; koszt 0 zł za model, mediana 12 ms | `docs/ARCHITEKTURA.md`, `docs/KOSZTY.md`, README | ● |
| Użyteczność i dostępność | 15% | WWW + SMS z tym samym wynikiem (spójność 100%); prosty język; „Odpowiedz spokojnie” z gotowym tekstem; statusy awarii osobno; kontrast WCAG AA, obsługa klawiatury | `/`, `/telefon`, film | ● |
| Innowacyjność i kompletność | 15% | karta „Jak ten tekst próbuje sterować”; baner „To już było” (EUvsDisinfo); model pilnowany kodem; pętla moderatora z deduplikacją; ostrzeżenie o statusie wydawcy | karta wyniku, `/moderator`, prezentacja | ● |
| Warunek brzegowy | — | e2e bez ingerencji (100% przypadków przez oba kanały), brak zmyślonych źródeł (cytat w źródle 100%), wstrzymanie przy braku dowodów, dwa działające kanały | `make start`, `make test`, `make eval` | ● |

Najsłabszy punkt, mówiony wprost: na realistycznych łańcuszkach trafność na zimno 0,41–0,57, bo system częściej się wstrzymuje niż rozstrzyga. To ostrożność, a nie fałszywa pewność, ale ogranicza użyteczność.
