PY=.venv/bin/python
.PHONY: start start-model setup run test eval korpus
start: setup run
setup:
	test -x $(PY) || (command -v uv >/dev/null && uv venv -q -p 3.12 .venv || python3 -m venv .venv)
	(command -v uv >/dev/null && uv pip install -q -p .venv -r requirements.txt) || $(PY) -m pip install -q -r requirements.txt
start-model: setup
	PRAWDOWID_POROWNANIE=ollama $(PY) -m uvicorn prawdowid.api:app --host 127.0.0.1 --port 8012
run:
	$(PY) -m uvicorn prawdowid.api:app --host 127.0.0.1 --port 8012
test:
	$(PY) -m pytest -q testy
korpus:
	$(PY) skrypty/buduj_korpus.py
eval:
	$(PY) skrypty/raporty.py
