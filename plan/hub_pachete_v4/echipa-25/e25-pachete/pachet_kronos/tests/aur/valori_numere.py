"""Proba de aur a verigii 4 (runda a patra): rulează `text_numere` din unealta lui Kronos `unelte/numere_ws.py`
(din `Adriancu91/cyberspace`, NESCHIMBATĂ, importată) și scrie, pentru fiecare caz, mărimea în octeți și SHA-256 al
textului (UTF-8, cum îl scrie `scrie_numere` cu `newline="\\n"`) în `numere.txt`. Textele nu se păstrează (cel mare are
260 MB); testul Rust `tests/numere.rs` le refă și compară sumele.

    python3.12 -I valori_numere.py <dosarul clonei cyberspace> [--fara-mare]
"""
import hashlib
import sys
from pathlib import Path

KRONOS = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(KRONOS))
from unelte.numere_ws import text_numere  # noqa: E402

CAZURI = [(1, 0), (1_000, 0), (100_000, 0), (10_000_000, 0), (100_000, 1), (100_000, 7), (100_000, 2**40 + 3),
          (100_000, -5), (1_000_000, 123456789)]
if "--fara-mare" not in sys.argv:
    CAZURI.append((260_000_000, 0))  # cazul real: NUMERE_OCTETI, sămânța 0

randuri = [f"# python {sys.version.split()[0]}; unealta numere_ws.py SHA-256 "
           f"{hashlib.sha256((KRONOS / 'unelte/numere_ws.py').read_bytes()).hexdigest()}"]
for octeti, samanta in CAZURI:
    t = text_numere(octeti, samanta).encode("utf-8")
    randuri.append(f"{octeti} {samanta} {len(t)} {hashlib.sha256(t).hexdigest()}")
    print(randuri[-1], flush=True)
(Path(__file__).resolve().parent / "numere.txt").write_text("\n".join(randuri) + "\n", encoding="utf-8", newline="\n")
