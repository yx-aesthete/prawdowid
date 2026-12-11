# Ewaluacja: podsumowanie wszystkich zestawów

Stan: 21.11.2026, 13:40, korpus 175 rekordów (z listą organizatora). Odtworzenie: `skrypty/ewaluacja.py testy/<zestaw>.jsonl` (same reguły) oraz z `PRAWDOWID_POROWNANIE=ollama` (reguły + porównanie tekstów lokalnym modelem qwen2.5:7b). Szczegóły: `docs/EWALUACJA-*.md` (same reguły) i `docs/EWALUACJA-*-MODEL.md`.

| Zestaw | Kto pisał | Macro-F1 reguły | Macro-F1 z porównaniem | Wstrzymanie przy braku dowodów (D) reguły / z porównaniem |
|---|---|---|---|---|
| przypadki (48) | my, razem z kodem (zawyżony) | 0,99 | 0,99 | 6/6 / 6/6 |
| kontrolne (18) | my, parafrazy i pułapki | 0,86 | 0,86 | 3/3 / 3/3 |
| kontrolne 2 | my | 0,85 | 0,92 | 1/2 / 1/2 |
| ślepy 1 (30) | osobny autor bez wglądu w kod | 0,80 | 0,86 | 4/4 / 4/4 |
| ślepy 2 (30) | osobny autor bez wglądu w kod | 0,87 | 0,92 | 4/4 / 4/4 |
| ślepy 3 (30) | osobny autor bez wglądu w kod | 0,63 | 0,88 | 2/2 / 2/2 |
| **ślepy 7 (30), łańcuszki** | osobny autor bez wglądu w kod, po poprawkach zestawu 6, mniej typowe rekordy (komunikaty Policji, GIS, RCB, MON); **pomiar na zimno** | **0,41** | **0,56** | 8/8 / 8/8 |
| **ślepy 6 (30), łańcuszki** | osobny autor bez wglądu w kod: realistyczne wiadomości, 1–2 twierdzenia w szumie emocji, opinii i wezwań; **pomiar na zimno** | **0,51** | **0,55** | 6/6 / 6/6 |
| **ślepy 5 (30), pułapki** | osobny autor bez wglądu w kod: prawdziwe twierdzenia z rozpraszającymi datami, wiarygodne zmyślenia; **pomiar na zimno** | **0,65** | **0,81** | 8/8 / 8/8 |
| **ślepy 4 (30)** | osobny autor bez wglądu w kod, **pomiar na zimno** | **0,64** (teraz 0,68) | **0,75** (teraz 0,81, po obejrzeniu 3 błędów) | 4/4 / 4/4 |

## Jak czytać

- Uczciwą miarą jest tylko pomiar na zimno: ślepy zestaw zmierzony, zanim ktokolwiek obejrzał jego błędy. Historia pomiarów na zimno: ślepy 1: 0,39 → ślepy 2: 0,50 → ślepy 3: 0,63 → ślepy 4: 0,64 (reguły) i **0,75 z porównaniem** → ślepy 5 (pułapki): 0,65 i **0,81** → ślepy 6 (łańcuszki): **0,51 i 0,55**. Zestaw 6 pokazał, że realistyczne wiadomości z szumem są dla systemu najtrudniejsze: fakt ginął w zdaniu z opinią („od lipca najdroższy prąd w Europie, to żenada”), a zdania bez treści („jak oni mogą”) wypierały właściwe twierdzenie. Po poprawkach tych przyczyn zestaw 6 daje 0,78 w trybie reguł, ale to wynik po obejrzeniu błędów. Nowy, nietknięty zestaw 7 (łańcuszki z mniej typowymi rekordami) dał na zimno **0,41 i 0,56**: poprawki z zestawu 6 nie przeniosły się w pełni na nowe wiadomości. Prawie wszystkie błędy to wstrzymania przy potocznych opisach komunikatów gov.pl (bezpieczny kierunek); jedyny odwrotny werdykt (komunikat podawał w dwóch zdaniach dwie różne liczby stacji) został naprawiony. Wniosek: na realistycznych wiadomościach system jest ostrożny, a jego czułość jest dziś główną słabością. Pozostałe liczby są zawyżone, bo po pierwszym pomiarze przeglądaliśmy błędy.
- Ślepy 3 posłużył do zaprojektowania porównania (0,63 → 0,87). Ślepy 4 powstał w tym czasie i został zmierzony dopiero po zamknięciu zmian.
- Porównanie podnosi trafność, nie psując wstrzymań: na żadnym zestawie nie przybyło fałszywej pewności przy braku dowodów. Jedyna wykryta fałszywa pewność (odpowiedź modelu „twierdzenie przeciwne”, 4 przypadki) została wyłączona w kodzie przed pomiarem ślepego 4.
- Kontrolny 2, D: jeden przypadek dostaje „nie podlega weryfikacji” zamiast „brak dowodów”. To błąd klasyfikacji, nie fałszywy werdykt.
- Koszt: 0 zł. Model porównujący działa lokalnie; mediana czasu z porównaniem poniżej 1,2 s na przypadek.
- Po dopisaniu 42 komunikatów rządowych (lista organizatora) wyniki zostały na tym samym poziomie, poza ślepym 1 z porównaniem (0,89 → 0,86: jedno potwierdzenie przeszło we wstrzymanie, bo nowe dokumenty wypchnęły właściwe źródło poza 3 najlepsze). Nowy komunikat o azylu ujawnił luźną regułę „przeczenie w zdaniu źródła = sprzeczność” (incydent dostał „fałszywe”); reguła wymaga teraz przeczenia przy słowie wspólnym z twierdzeniem.
- Spójność kanałów WWW ↔ SMS: 100% na wszystkich zestawach od 13:30. Wcześniej 87–93%, bo długi SMS przycinano razem z linkiem „Szczegóły”; teraz przycinana jest treść, link zostaje zawsze.
- Link, którego nie da się pobrać, a obok twierdzenie w tekście: system sprawdza sam tekst i mówi wprost, że treści strony nie widział (wcześniej kończył bez sprawdzenia).
- 13:35: kontrola nazw własnych. Model uznał zdanie o rozporządzeniu MSWiA za „to samo” co „godzina policyjna w Radomiu” (kontrolny 2, L13: fałszywa pewność). Teraz większość nazw własnych ze zgłoszenia (miasta, osoby, instytucje; bez nazw platform typu TikTok) musi występować w źródle, inaczej odpowiedź modelu odpada. Przy tej poprawce obejrzeliśmy 3 przypadki ze ślepych 1, 3 i 4, więc ślepy 4 nie jest już w pełni ślepy.
- 13:50: zdanie z dwoma twierdzeniami („X, a Y”, „X; Y”) jest dzielone na dwa, gdy obie części są pełnymi twierdzeniami. Wcześniej całość dostawała „brak dowodów”. Bez spadków na żadnym zestawie.
- Dashboard jakości: strona `/jakosc` (dane z `dane/jakosc.json`, odświeżane poleceniem `make eval`) pokazuje wszystkie zestawy w obu trybach, pomiary na zimno i pomyłki z podziałem na bezpieczne (wstrzymanie) i groźne (fałszywa pewność, odwrotny werdykt).
- 14:00: groźny błąd znaleziony ręcznie w kanale SMS: „Polska jest w UE od 1 maja 2004” dostawało „fałszywe”, bo ogólna reguła dat uznawała za sprzeczność każdą inną datę we fragmencie (traktat podaje datę podpisania 16.04.2003). Inna data daje teraz tylko kontekst; sprzeczność dat rozstrzyga reguła aktów prawnych, która wie, czy chodzi o wejście w życie. Koszt w trybie samych reguł: kontrolny 1 0,86 → 0,83, ślepy 3 0,63 → 0,61 (wstrzymania zamiast trafnych „fałszywe”). Test regresji: `testy/test_korpus_regresje.py`.
- 14:20, po pomiarze na zimno ślepego 5 (pułapki): poprawione 4 przyczyny groźnych pomyłek. (1) Twierdzenie z dwiema datami („ustawa z 27 października 2022 weszła w życie 4 listopada”): data uchwalenia z tytułu nie jest porównywana z datą wejścia, a „4 listopada tamtego roku” bierze rok z twierdzenia. (2) Gdy twierdzenie wymienia dwa akty, rozstrzyga ten wymieniony jako pierwszy (podmiot). (3) Prognozy i opinie bez polskich znaków („bedzie”), przy czym zapowiedź z terminem („od nowego roku będzie kosztował”) zostaje faktem do sprawdzenia. (4) „To nieprawda, że X”: sprawdzamy X i jawnie odwracamy werdykt. Po poprawkach na żadnym z 8 zestawów nie ma odwrotnego werdyktu ani fałszywej pewności przy braku dowodów (w trybie z porównaniem jedna pomyłka „fałszywe → wprowadzające w błąd”, oba werdykty negatywne).

## Odrzucone eksperymenty (dla przejrzystości)

| Próba | Wynik | Decyzja |
|---|---|---|
| Odpowiedź modelu „twierdzenie przeciwne” odwraca ocenę fact-checkera | 4 z 4 przypadków dały fałszywą pewność | wyłączone; odwrócenie tylko z reguły przeczenia w kodzie |
| Próg pokrycia 40% dla odpowiedzi „zgodne” modelu | ślepe 3–5 traciły 4–7 pkt | zastąpione wymogiem 2 wspólnych słów treści |
| Model proponuje tylko część technik manipulacji | gorsza precyzja i czułość, pojawiły się fałszywe alarmy | wycofane; pełna lista z doprecyzowaniem definicji |
| Niższe pokrycie (50%) dla komunikatów urzędowych przy zgodnych nazwach własnych | łańcuszki +0,04, kontrolny 1: 0,83 → 0,73 | wycofane: ryzyko większe niż zysk |
| Ogólna reguła „inna data we fragmencie = fałsz” | „Polska jest w UE od 1 maja 2004” dostawało „fałszywe” | zmienione: sprzeczność dat tylko z reguły aktów prawnych |
| Lokalny model wydziela twierdzenia z zaszumionej wiadomości (adapter `PRAWDOWID_MODEL=openai`, Ollama) | łańcuszki: zestaw 6 0,85 → 0,68, pojawiły się odwrotne werdykty, mediana czasu 3,6–7,9 s | nie włączamy; wydzielanie twierdzeń zostaje na regułach |
