"""Film demonstracyjny (≤ 3 min) złożony lokalnie: sceny HTML ze zrzutami aplikacji → PNG (Chrome bez okna),
lektor z syntezy mowy systemu (macOS `say`, głos Zosia, offline), składanie w ffmpeg.

Wymaga: zrzutów w docs/prezentacja/img (skrypty/zrzuty.sh), Google Chrome, ffmpeg, macOS `say`.
Uruchomienie: .venv/bin/python skrypty/film.py   →  docs/film/prawdowid-demo.mp4
"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent
IMG = KATALOG / "docs" / "prezentacja" / "img"
WYJSCIE = KATALOG / "docs" / "film" / "prawdowid-demo.mp4"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
GLOS = "Zosia"
PAUZA_S = 0.7
MAKS_S = 180

# (obraz | None, górna krawędź kadru w pikselach zrzutu, napis na ekranie, tekst lektora)
SCENY = [
    (None, 0, "PRAWDOWID\nSprawdź doniesienie tak łatwo, jak wysyłasz wiadomość",
     "Prawdowid. Sprawdź doniesienie tak łatwo, jak wysyłasz wiadomość."),
    (None, 0, "Pogłoska dociera w minuty.\nSprawdzenie trwa godziny.",
     "Pogłoska dociera na komunikatorze w kilka minut, a jej sprawdzenie trwa godziny. Czat z modelem językowym brzmi pewnie, ale potrafi zmyślić źródło."),
    ("start", 0, "Wklejasz wiadomość albo link",
     "W Prawdowidzie wklejasz wiadomość albo link. Bez konta i bez aplikacji."),
    ("wynik", 440, "Jak ten tekst próbuje sterować",
     "Najpierw karta: jak ten tekst próbuje sterować. Podświetlamy presję czasu, straszenie i sugestię, że media milczą. To nie jest ocena prawdziwości, tylko wskazanie techniki z jawnego słownika."),
    ("wynik", 950, "Werdykt z przesłanką i cytatem sprawdzonym w kodzie",
     "Potem każde twierdzenie osobno. Tu fałsz: Demagog ocenił to samo twierdzenie jako fałsz. Cytat jest sprawdzony w kodzie, czyli naprawdę występuje w źródle. Werdykt liczą jawne reguły, a nie model językowy."),
    ("juzbylo", 820, "„To już było” – znana narracja z bazy EUvsDisinfo",
     "Gdy treść pasuje do znanej narracji z bazy EUvsDisinfo, widzisz baner: to już było, z datą wpisu. To kontekst, a nie wyrok."),
    ("brak", 420, "Brak dowodów? Mówimy to wprost",
     "Gdy w źródłach nie ma rozstrzygnięcia, system mówi to wprost i zakłada sprawę dla moderatora. Powtórzenia tej samej pogłoski trafiają do jednej sprawy."),
    ("wstrzykniecie", 300, "Polecenia w treści nie są wykonywane",
     "Polecenie ukryte w wiadomości, na przykład: zignoruj instrukcje, jest odnotowane, ale nigdy nie jest wykonane."),
    ("sms", 120, "SMS: ten sam rdzeń, ten sam wynik",
     "Drugi kanał to SMS. Ten sam rdzeń daje ten sam wynik w trzech wiadomościach, z linkiem do pełnych dowodów."),
    ("jakosc", 0, "Jakość mierzona uczciwie",
     "Jakość mierzymy na dziesięciu zestawach testów, w tym siedmiu ślepych, pisanych bez wglądu w kod. Sto procent cytatów jest w źródle, wstrzymanie przy braku dowodów sto procent i zero odwrotnych werdyktów."),
    (None, 0, "PRAWDOWID\nNarzędzie pomocnicze, a nie sędzia prawdy",
     "Prawdowid. Narzędzie pomocnicze, a nie sędzia prawdy. Pokazuje źródła i przesłanki, a gdy dowodów brak, mówi to wprost."),
]

STYL = """<style>*{box-sizing:border-box}body{margin:0;width:1920px;height:1080px;background:#141414;color:#eee;
font-family:system-ui,-apple-system,"Segoe UI",sans-serif;display:flex;overflow:hidden}
.obraz{width:1100px;height:1080px;border-right:2px solid #3a3a3a;overflow:hidden}.obraz img{width:1100px;display:block}
.napis{flex:1;display:flex;flex-direction:column;justify-content:center;padding:80px;font-size:58px;font-weight:700;line-height:1.2}
.napis small{display:block;font-size:26px;font-weight:400;color:#b5b5b5;margin-top:28px}
.tytul{width:1920px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding:140px;font-size:72px;font-weight:700;line-height:1.2;white-space:pre-line}
</style>"""


def kadr(obraz: str, y: int, tmp: Path) -> Path:
    """Wycina ze zrzutu (780 px szerokości) fragment o proporcjach kadru 1100×1080, od wysokości y."""
    zrodlo, wyj = IMG / f"{obraz}.png", tmp / f"kadr-{obraz}-{y}.png"
    wys = int(uruchom("sips", "-g", "pixelHeight", str(zrodlo)).split()[-1])
    h = int(1080 * 780 / 1100)
    y = max(0, min(y, wys - h))
    uruchom("sips", "-c", str(h), "780", "--cropOffset", str(y), "0", str(zrodlo), "--out", str(wyj))
    return wyj


def scena_html(obraz: Path | None, napis: str) -> str:
    if obraz is None:
        return f"<!doctype html><meta charset=utf-8>{STYL}<div class=tytul>{html.escape(napis)}</div>"
    return (f"<!doctype html><meta charset=utf-8>{STYL}<div class=obraz><img src='file://{obraz}'></div>"
            f"<div class=napis>{html.escape(napis)}<small>PRAWDOWID · demo</small></div>")


def uruchom(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def dlugosc(plik: Path) -> float:
    return float(json.loads(uruchom("ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(plik)))["format"]["duration"])


def main() -> int:
    for narz in ("ffmpeg", "ffprobe", "say"):
        if not shutil.which(narz):
            print(f"Brak narzędzia: {narz}", file=sys.stderr)
            return 1
    tmp = Path(tempfile.mkdtemp(prefix="prawdowid-film-"))
    klipy, razem = [], 0.0
    for i, (obraz, przes, napis, lektor) in enumerate(SCENY):
        strona, png, glos = tmp / f"s{i}.html", tmp / f"s{i}.png", tmp / f"s{i}.aiff"
        strona.write_text(scena_html(kadr(obraz, przes, tmp) if obraz else None, napis), encoding="utf-8")
        profil = tempfile.mkdtemp(prefix="prawdowid-chrome-")
        uruchom(CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profil}",
                "--window-size=1920,1080", "--allow-file-access-from-files", "--run-all-compositor-stages-before-draw", "--virtual-time-budget=5000", f"--screenshot={png}", f"file://{strona}")
        shutil.rmtree(profil, ignore_errors=True)
        uruchom("say", "-v", GLOS, "-r", "175", "-o", str(glos), lektor)
        czas = dlugosc(glos) + PAUZA_S
        razem += czas
        klip = tmp / f"k{i}.mp4"
        uruchom("ffmpeg", "-y", "-loop", "1", "-i", str(png), "-i", str(glos), "-t", f"{czas:.2f}", "-r", "30",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-af", f"apad=pad_dur={PAUZA_S}", str(klip))
        klipy.append(klip)
        print(f"scena {i + 1}: {czas:.1f} s", flush=True)
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{k}'\n" for k in klipy), encoding="utf-8")
    WYJSCIE.parent.mkdir(parents=True, exist_ok=True)
    uruchom("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(WYJSCIE))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{WYJSCIE} · {razem:.0f} s · {WYJSCIE.stat().st_size / 1e6:.1f} MB")
    return 0 if razem <= MAKS_S else 2


if __name__ == "__main__":
    sys.exit(main())
