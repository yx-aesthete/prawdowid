# Źródła, cytowania i licencje

Wymóg HackNation (FAQ, pyt. 11): wcześniej ukończone lub zewnętrzne zasoby, narzędzia i repozytoria trzeba rzetelnie wymienić. Kod tego repozytorium napisano od zera w trakcie hackathonu (21–22.11.2026).

## Biblioteki w działającym rozwiązaniu

| Co | Skąd | Licencja | Do czego |
|---|---|---|---|
| FastAPI | https://github.com/fastapi/fastapi | MIT | serwer HTTP, OpenAPI |
| Uvicorn | https://github.com/encode/uvicorn | BSD-3-Clause | serwer ASGI |
| Starlette (zależność FastAPI) | https://github.com/encode/starlette | BSD-3-Clause | pliki statyczne |
| Pydantic (zależność FastAPI) | https://github.com/pydantic/pydantic | MIT | walidacja wejścia API |
| HTTPX | https://github.com/encode/httpx | BSD-3-Clause | pobieranie stron |
| python-multipart | https://github.com/Kludex/python-multipart | Apache-2.0 | formularz webhooka SMS |
| PyYAML | https://github.com/yaml/pyyaml | MIT | katalog źródeł |
| pytest | https://github.com/pytest-dev/pytest | MIT | testy |

Algorytm BM25 (Robertson i Zaragoza, „The Probabilistic Relevance Framework: BM25 and Beyond”, 2009) zaimplementowano samodzielnie w `prawdowid/korpus.py`.

## Wzorce i inspiracje (bez kopiowania kodu)

| Co | Skąd | Licencja | Jak użyte |
|---|---|---|---|
| Loki / OpenFactVerification (potok: twierdzenia → wyszukiwanie → weryfikacja) | https://github.com/Libr-AI/OpenFactVerification | MIT | tylko jako wzorzec kolejności kroków |
| Skala ocen Demagoga | https://demagog.org.pl | — | nazewnictwo ocen fact-checkerów przy mapowaniu na werdykty |
| SemEval-2023 Task 3: taksonomia technik perswazji (Piskorski i in., 2023) | https://aclanthology.org/2023.semeval-1.317/ | CC BY 4.0 (ACL Anthology) | nazwy technik w słowniku `dane/techniki.yaml`; wzorce napisaliśmy sami |
| Roozenbeek, van der Linden i in. (2022), Psychological inoculation improves resilience against misinformation on social media, Science Advances | https://pmc.ncbi.nlm.nih.gov/articles/PMC9401631 | CC BY | pięć technik prebunkingu (język emocji, fałszywa dychotomia, kozioł ofiarny, ad hominem, niespójność) jako punkt wyjścia słownika |

## Modele / API w działającym rozwiązaniu

- Wersja domyślna nie używa modelu językowego ani zewnętrznego API. Werdykt liczy kod z jawnych reguł.
- Opcjonalnie (`make start-model`): Qwen2.5-7B-Instruct (Alibaba Cloud, licencja Apache-2.0, https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) uruchamiany lokalnie przez Ollama (MIT, https://github.com/ollama/ollama), wyłącznie do porównania twierdzenia ze zdaniami źródła i do propozycji technik manipulacji (fragment sprawdzany w tekście). Nie wydaje werdyktu.

## Dane

- Korpus demonstracyjny: patrz `docs/ZRODLA-KORPUSU.md` i `dane/katalog_zrodel.yaml` (każdy rekord z adresem, wydawcą, datą publikacji i pobrania, licencją).
- `testy/korpus_testowy.jsonl`: rekordy syntetyczne do testów jednostkowych (domeny `*.example`), nie są źródłami.

## Narzędzia użyte przy wytwarzaniu kodu

- `uv` (Astral, MIT/Apache-2.0): środowisko Pythona.
- Materiały (nie są częścią działającego rozwiązania): Google Chrome w trybie bez okna (zrzuty ekranu, PDF prezentacji), FFmpeg (LGPL/GPL, składanie filmu), synteza mowy systemu macOS (`say`, głos Zosia) jako lektor filmu.
- Ślepe zestawy testów `testy/przypadki_slepe*.jsonl` i `testy/techniki_slepe*.jsonl` przygotowali osobni autorzy bez wglądu w kod; każdy przypadek opiera się na rekordzie korpusu albo jest oznaczony „brak rekordu”.
