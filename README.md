# PRAWDOWID

A claim checker for citizens: paste a rumour or a link, on a web page or by SMS, and get a verdict built from transparent rules and quotes that are verified to exist in official and fact-checking sources.

Built at HackNation 2026 (Bydgoszcz, 21–22 November 2026) for the challenge set by the Polish Ministry of Foreign Affairs (task 12). Project page: [prawdowid.madejski.it](https://prawdowid.madejski.it).

![Verdict with sources](docs/prezentacja/img/wynik.png)

## What it does

- **Two channels, one core.** A web page and an SMS webhook adapter call the same engine, so both give the same verdict.
- **Splits a message into claims.** Opinions, forecasts and commands get "cannot be verified" with an explanation instead of a forced verdict.
- **Five verdicts:** confirmed, false, misleading, not enough evidence, cannot be verified. Technical states (fetch failed, needs clarification) are shown separately.
- **Every quote is checked in code.** A source whose fragment is not in the document is dropped. When evidence is missing, the system says so.
- **Manipulation techniques card.** Highlights fragments typical of 10 manipulation techniques (fear, time pressure, "they are hiding the truth", scapegoating and others). This is separate from the truth verdict; the dictionary contains no party or person names and is tested for symmetry.
- **Input safety.** Personal data (e-mail, phone, PESEL, IBAN) is masked before logging, instructions hidden in the message are recorded but never executed, private network addresses are blocked when fetching links, and logs are kept for 7 days with a "delete my session" button.

| SMS channel | Prompt injection attempt | Quality dashboard |
|---|---|---|
| ![SMS](docs/prezentacja/img/sms.png) | ![Injection](docs/prezentacja/img/wstrzykniecie.png) | ![Quality](docs/prezentacja/img/jakosc.png) |

## How it works

```mermaid
flowchart LR
  W[Web: POST /api/sprawdz] --> V
  S[SMS adapter: POST /kanal/sms] --> V
  V[Validation, PII masking, injection detection] --> T[Claims]
  T --> Q[BM25 search in local corpus]
  Q --> K[Evidence direction: fact-check rating, numbers, dates of legal acts, negation]
  K -- rules undecided --> M[Optional local model comparison]
  M --> C
  K --> C[Quote check]
  C --> D[Rule-based verdict]
```

1. **Corpus.** A local catalogue of official sources (gov.pl, Sejm ELI API, EUR-Lex, NATO, ECB, European Commission, police) and fact-checkers (Demagog, AFP Sprawdzam), plus EUvsDisinfo used only as "seen before" context, never as an automatic verdict. Built by a script that respects robots.txt. This repository ships only the official-source part of the corpus (`dane/korpus.jsonl`, 81 records); fact-checker excerpts and EUvsDisinfo entries are not redistributed, and `make korpus` fetches them again. The evaluation results below were measured on the full corpus.
2. **Verdict from rules** (`prawdowid/werdykt.py`): the fact-checker's rating of the same claim, agreement of numbers and dates (including when legal acts enter into force), negation, number of independent domains, source type and age. Conflicting sources give no decision and show both sides.
3. **Optional model.** With Ollama and `qwen2.5:7b`, a local model only compares a claim with source sentences when the rules decide nothing. The code still checks the quote, numbers and negation, and the verdict is still computed by rules.

## Evaluation

Ten test sets (scenarios A–J) run end to end through both channels; seven were written by separate authors without access to the code and scored before looking at errors. Highlights from `docs/EWALUACJA-PODSUMOWANIE.md`:

| Metric | Result |
|---|---|
| Macro-F1, blind trap set | 0.65 rules only · 0.81 with local comparison |
| Quotes present in the source | 100% on all sets |
| Opposite verdicts (false vs true) | 0 on 10 sets |
| Web vs SMS consistency | 100% |
| Median time / cost per check | under 1 s / 0 |

On realistic chain messages the system is cautious rather than sensitive: almost all errors are "not enough evidence".

## Tech stack

Python 3.12, FastAPI, httpx, PyYAML, SQLite, plain HTML/CSS/JS front end · optional Ollama with Qwen 2.5 7B · pytest · Docker.

## Run it locally

Requirements: Python 3.12 (or uv) and make. No API keys or accounts.

```bash
make start         # http://127.0.0.1:8012
make start-model   # same, with local model comparison (needs Ollama + qwen2.5:7b)
make test          # pytest
make eval          # run all evaluation sets and refresh the quality dashboard
make korpus        # rebuild the corpus from the web
```

Pages: `/` (web), `/telefon` (SMS demo), `/docs` (OpenAPI), `/jakosc` (quality dashboard), `/api/zrodla` (source catalogue).

Docker: `docker build -t prawdowid . && docker run -p 8012:8012 prawdowid`.

## Project structure

```
prawdowid/          engine: claims, search, verdict, quote check, legal acts, techniques, channels
prawdowid/kanaly/   web and SMS channel adapters
dane/               source catalogue, corpus, techniques dictionary
web/                web page, SMS demo, moderator view, quality dashboard
skrypty/            corpus building, evaluation, presentation
testy/              pytest suite and evaluation sets (JSONL)
docs/               architecture, risks, costs, evaluation reports
```

## Status

Hackathon prototype, not maintained. The UI and documentation are in Polish.

More of my work: [madejski.ai](https://madejski.ai)
