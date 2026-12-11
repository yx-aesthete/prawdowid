# Ewaluacja karty „Jak tekst próbuje sterować”

Tryb: **słownik + lokalny model (qwen2.5:7b (lokalnie, tylko porównanie tekstów))**.

Karta nie wydaje werdyktu: wskazuje fragmenty i nazwy technik z jawnego słownika `dane/techniki.yaml`. Odtworzenie: `.venv/bin/python skrypty/ewaluacja_technik.py`.

## Ślepy zestaw `testy/techniki_slepe.jsonl` (40 wiadomości, w tym 12 rzetelnych bez technik)

Pisał osobny autor, który znał tylko nazwy i opisy technik, a nie wzorce. Pomiar na zimno (21.11, 14:45, sam słownik): precyzja 95%, czułość 27%, fałszywe alarmy 0/12. Potem oglądaliśmy błędy, więc kolejne wyniki tego zestawu są zawyżone.

| Miernik | Wynik |
|---|---|
| Precyzja (wskazane techniki, które człowiek też wskazał) | 83% |
| Czułość (techniki wskazane przez człowieka, które system znalazł) | 52% |
| Fałszywe alarmy na wiadomościach rzetelnych | 0/12 |

| Technika | Trafione | Nadmiarowe | Pominięte |
|---|---|---|---|
| Język emocji | 3 | 1 | 8 |
| Straszenie | 5 | 1 | 5 |
| Presja czasu i nakaz udostępniania | 3 | 0 | 3 |
| „Ukrywają przed Tobą prawdę” | 4 | 1 | 4 |
| Fałszywa dychotomia | 5 | 0 | 0 |
| Kozioł ofiarny | 3 | 3 | 0 |
| Obraźliwe etykiety | 5 | 0 | 4 |
| Autorytet bez nazwiska | 3 | 1 | 2 |
| „Wszyscy to wiedzą” | 2 | 0 | 3 |
| Odwracanie zarzutu („a wy?”) | 1 | 0 | 3 |

## Ślepy zestaw `testy/techniki_slepe2.jsonl` (40 wiadomości, w tym 14 rzetelnych bez technik)

Drugi zestaw od osobnego autora (inne tematy, trudne rzetelne apele: alert RCB, apel o krew, poszukiwania dziecka). Nie oglądaliśmy jego błędów przy strojeniu.

| Miernik | Wynik |
|---|---|
| Precyzja (wskazane techniki, które człowiek też wskazał) | 77% |
| Czułość (techniki wskazane przez człowieka, które system znalazł) | 58% |
| Fałszywe alarmy na wiadomościach rzetelnych | 0/14 |

| Technika | Trafione | Nadmiarowe | Pominięte |
|---|---|---|---|
| Język emocji | 2 | 2 | 4 |
| Straszenie | 4 | 0 | 5 |
| Presja czasu i nakaz udostępniania | 5 | 0 | 2 |
| „Ukrywają przed Tobą prawdę” | 3 | 1 | 4 |
| Fałszywa dychotomia | 5 | 1 | 0 |
| Kozioł ofiarny | 4 | 5 | 1 |
| Obraźliwe etykiety | 4 | 1 | 3 |
| Autorytet bez nazwiska | 1 | 0 | 5 |
| „Wszyscy to wiedzą” | 3 | 0 | 1 |
| Odwracanie zarzutu („a wy?”) | 3 | 0 | 0 |

## Fałszywe alarmy na tekstach urzędowych (81 dokumentów z korpusu)

Dokumenty z co najmniej jedną wskazaną techniką: **0/81**. Teksty urzędowe traktujemy jako rzetelne, więc każde wskazanie to kandydat na fałszywy alarm (część może być cytatem cudzej wypowiedzi albo słowem w innym znaczeniu).


## Test symetrii (10 par)

Każda para to ta sama wiadomość z zamienioną stroną sporu (rząd/opozycja, lewica/prawica, Bruksela/Waszyngton, Rosja/Ukraina i inne). Wynik ma być identyczny.

Identyczny wynik: **10/10**.

