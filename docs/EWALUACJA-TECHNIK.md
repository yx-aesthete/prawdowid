# Ewaluacja karty „Jak tekst próbuje sterować”

Tryb: **sam słownik**.

Karta nie wydaje werdyktu: wskazuje fragmenty i nazwy technik z jawnego słownika `dane/techniki.yaml`. Odtworzenie: `.venv/bin/python skrypty/ewaluacja_technik.py`.

## Ślepy zestaw `testy/techniki_slepe.jsonl` (40 wiadomości, w tym 12 rzetelnych bez technik)

Pisał osobny autor, który znał tylko nazwy i opisy technik, a nie wzorce. Pomiar na zimno (21.11, 14:45, sam słownik): precyzja 95%, czułość 27%, fałszywe alarmy 0/12. Potem oglądaliśmy błędy, więc kolejne wyniki tego zestawu są zawyżone.

| Miernik | Wynik |
|---|---|
| Precyzja (wskazane techniki, które człowiek też wskazał) | 95% |
| Czułość (techniki wskazane przez człowieka, które system znalazł) | 27% |
| Fałszywe alarmy na wiadomościach rzetelnych | 0/12 |

| Technika | Trafione | Nadmiarowe | Pominięte |
|---|---|---|---|
| Język emocji | 3 | 1 | 8 |
| Straszenie | 1 | 0 | 9 |
| Presja czasu i nakaz udostępniania | 2 | 0 | 4 |
| „Ukrywają przed Tobą prawdę” | 0 | 0 | 8 |
| Fałszywa dychotomia | 5 | 0 | 0 |
| Kozioł ofiarny | 1 | 0 | 2 |
| Obraźliwe etykiety | 4 | 0 | 5 |
| Autorytet bez nazwiska | 1 | 0 | 4 |
| „Wszyscy to wiedzą” | 1 | 0 | 4 |
| Odwracanie zarzutu („a wy?”) | 0 | 0 | 4 |

## Ślepy zestaw `testy/techniki_slepe2.jsonl` (40 wiadomości, w tym 14 rzetelnych bez technik)

Drugi zestaw od osobnego autora (inne tematy, trudne rzetelne apele: alert RCB, apel o krew, poszukiwania dziecka). Nie oglądaliśmy jego błędów przy strojeniu.

| Miernik | Wynik |
|---|---|
| Precyzja (wskazane techniki, które człowiek też wskazał) | 88% |
| Czułość (techniki wskazane przez człowieka, które system znalazł) | 25% |
| Fałszywe alarmy na wiadomościach rzetelnych | 0/14 |

| Technika | Trafione | Nadmiarowe | Pominięte |
|---|---|---|---|
| Język emocji | 2 | 2 | 4 |
| Straszenie | 1 | 0 | 8 |
| Presja czasu i nakaz udostępniania | 3 | 0 | 4 |
| „Ukrywają przed Tobą prawdę” | 0 | 0 | 7 |
| Fałszywa dychotomia | 3 | 0 | 2 |
| Kozioł ofiarny | 2 | 0 | 3 |
| Obraźliwe etykiety | 2 | 0 | 5 |
| Autorytet bez nazwiska | 1 | 0 | 5 |
| „Wszyscy to wiedzą” | 1 | 0 | 3 |
| Odwracanie zarzutu („a wy?”) | 0 | 0 | 3 |

## Fałszywe alarmy na tekstach urzędowych (81 dokumentów z korpusu)

Dokumenty z co najmniej jedną wskazaną techniką: **0/81**. Teksty urzędowe traktujemy jako rzetelne, więc każde wskazanie to kandydat na fałszywy alarm (część może być cytatem cudzej wypowiedzi albo słowem w innym znaczeniu).


## Test symetrii (10 par)

Każda para to ta sama wiadomość z zamienioną stroną sporu (rząd/opozycja, lewica/prawica, Bruksela/Waszyngton, Rosja/Ukraina i inne). Wynik ma być identyczny.

Identyczny wynik: **10/10**.

