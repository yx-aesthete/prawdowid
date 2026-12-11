#!/bin/sh
# Renderuje docs/prezentacja/prezentacja.html do PDF (Chrome bez okna, profil tymczasowy).
cd "$(dirname "$0")/../docs/prezentacja"
P=$(mktemp -d)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-data-dir="$P" \
  --no-pdf-header-footer --print-to-pdf=prezentacja.pdf "file://$PWD/prezentacja.html" >/dev/null 2>&1
rm -rf "$P"; ls -la prezentacja.pdf
