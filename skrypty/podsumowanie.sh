#!/bin/sh
# Krótkie podsumowanie wszystkich zestawów: macro-F1 i mierniki D/E/I.
cd "$(dirname "$0")/.."
for f in testy/przypadki*.jsonl; do
  printf '%s: ' "$(basename "$f" .jsonl)"
  .venv/bin/python -W ignore skrypty/ewaluacja.py "$f" 2>/dev/null | grep -E "macro-F1|\((D|E|I)\) " | sed -E 's/^\| ([^|]*)\| ([^|]*)\|.*/\2/' | tr '\n' ' '
  echo
done
