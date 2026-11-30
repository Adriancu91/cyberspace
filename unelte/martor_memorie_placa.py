"""Martorul de memorie a plăcii (S145, C-170 K1 (b); aprobat de Adrian, hub DECIZII 30 nov 2026 14:39).

Rulează ca proces SEPARAT lângă o probă de laborator (nu schimbă uneltele de laborator). La fiecare 30 s scrie în
`<dosar>/martor_memorie.csv` ora, memoria totală a plăcii (nvidia-smi), temperatura și memoria pe placă a fiecărui
proces Windows (contoarele „GPU Process Memory(*)\\Dedicated Usage” și „Shared Usage”, cu numele procesului din PID).
La pornire scrie lista completă a proceselor care țin memorie pe placă în `<dosar>/martor_procese_pornire.csv`.
Se oprește singur când procesul probei (`--pid`) s-a terminat. Doar citește: nu oprește nimic, nu schimbă nimic.

    python -X utf8 unelte/martor_memorie_placa.py --pid 12345 --dosar lucru/laborator/S144_Q3
    python -X utf8 unelte/martor_memorie_placa.py --pid 12345 --dosar ... --interval 30 --o-data   # o singură măsurare

Cu nvidia-smi în modul WDDM (Windows), „Used GPU Memory” pe proces nu se vede; de aceea contoarele Windows.
Un proces poate apărea pe mai multe plăci (coloana `luid`); placa NVIDIA e cea cu memoria mare.
"""

from __future__ import annotations

import argparse
import csv
import io
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

CONTOARE = (r"\GPU Process Memory(*)\Dedicated Usage", r"\GPU Process Memory(*)\Shared Usage")
COLOANE = ["ora", "placa_total_mb", "placa_temp_c", "pid", "proces", "luid", "dedicat_mb", "partajat_mb"]
_INSTANTA = re.compile(r"GPU Process Memory\(pid_(\d+)_luid_(0x[0-9a-fA-F]+_0x[0-9a-fA-F]+)_phys_\d+\)\\(Dedicated|Shared) Usage")

# (pid, luid) -> {"dedicat": octeți, "partajat": octeți}
Contoare = dict[tuple[int, str], dict[str, float]]


def parseaza_typeperf(text: str) -> Contoare:
    """Citește ieșirea CSV a lui `typeperf -sc 1 <contoare>` (antetul + un rând de valori)."""
    randuri = [r for r in csv.reader(io.StringIO(text)) if r]
    antet = next((r for r in randuri if r and r[0].startswith("(PDH-CSV")), None)
    if antet is None:
        return {}
    valori = next((r for r in randuri[randuri.index(antet) + 1:] if len(r) == len(antet)), None)
    if valori is None:
        return {}
    rezultat: Contoare = {}
    for coloana, valoare in zip(antet[1:], valori[1:]):
        m = _INSTANTA.search(coloana)
        if not m:
            continue
        try:
            v = float(valoare)
        except ValueError:
            continue
        cheie = (int(m.group(1)), m.group(2).lower())
        tip = "dedicat" if m.group(3) == "Dedicated" else "partajat"
        rezultat.setdefault(cheie, {"dedicat": 0.0, "partajat": 0.0})[tip] = v
    return rezultat


def citeste_contoare() -> Contoare:
    r = subprocess.run(["typeperf", "-sc", "1", *CONTOARE], capture_output=True, text=True, timeout=120)
    return parseaza_typeperf(r.stdout)


def citeste_placa() -> tuple[int | None, int | None]:
    """(memoria folosită în MB, temperatura în °C) din nvidia-smi; (None, None) dacă nu se poate citi."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,temperature.gpu", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=30)
        m, t = (int(x) for x in r.stdout.strip().splitlines()[0].split(","))
        return m, t
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None, None


def nume_proces(pid: int) -> str:
    try:
        import psutil
        return psutil.Process(pid).name()
    except Exception:  # proces terminat, fără drepturi sau fără psutil
        return "?"


def proces_viu(pid: int) -> bool:
    try:
        import psutil
        if not psutil.pid_exists(pid):
            return False
        return psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
    except ImportError:
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    except Exception:  # NoSuchProcess între cele două întrebări
        return False


def randuri_masurare(ora: str, placa: tuple[int | None, int | None], contoare: Contoare,
                     nume: Callable[[int], str]) -> list[dict]:
    """Un rând pe (proces, placă) cu memorie nenulă; dacă niciun proces nu ține memorie, un singur rând cu totalul."""
    total, temp = placa
    randuri = []
    for (pid, luid), v in sorted(contoare.items()):
        if v["dedicat"] <= 0 and v["partajat"] <= 0:
            continue
        randuri.append({"ora": ora, "placa_total_mb": total if total is not None else "",
                        "placa_temp_c": temp if temp is not None else "", "pid": pid, "proces": nume(pid),
                        "luid": luid, "dedicat_mb": round(v["dedicat"] / 2**20, 1),
                        "partajat_mb": round(v["partajat"] / 2**20, 1)})
    if not randuri:
        randuri.append({"ora": ora, "placa_total_mb": total if total is not None else "",
                        "placa_temp_c": temp if temp is not None else "", "pid": "", "proces": "", "luid": "",
                        "dedicat_mb": "", "partajat_mb": ""})
    return randuri


def scrie_randuri(cale: Path, randuri: list[dict]) -> None:
    nou = not cale.exists()
    with cale.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLOANE)
        if nou:
            w.writeheader()
        w.writerows(randuri)


def ruleaza(pid: int, dosar: Path, interval: float = 30.0, o_data: bool = False,
            contoare: Callable[[], Contoare] = citeste_contoare,
            placa: Callable[[], tuple[int | None, int | None]] = citeste_placa,
            nume: Callable[[int], str] = nume_proces, viu: Callable[[int], bool] = proces_viu,
            dormi: Callable[[float], None] = time.sleep, acum: Callable[[], datetime] = datetime.now) -> int:
    """Întoarce câte măsurări a scris în martor_memorie.csv (lista de la pornire nu se numără)."""
    dosar.mkdir(parents=True, exist_ok=True)
    pornire = dosar / "martor_procese_pornire.csv"
    if not pornire.exists():
        scrie_randuri(pornire, randuri_masurare(acum().isoformat(timespec="seconds"), placa(), contoare(), nume))
    cale = dosar / "martor_memorie.csv"
    n = 0
    while viu(pid):
        scrie_randuri(cale, randuri_masurare(acum().isoformat(timespec="seconds"), placa(), contoare(), nume))
        n += 1
        if o_data:
            break
        dormi(interval)
    return n


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pid", type=int, required=True, help="procesul probei; martorul se oprește când el se termină")
    p.add_argument("--dosar", type=Path, required=True, help="dosarul probei (acolo scrie martor_memorie.csv)")
    p.add_argument("--interval", type=float, default=30.0, help="secunde între măsurări (implicit 30)")
    p.add_argument("--o-data", action="store_true", help="o singură măsurare, apoi iese")
    a = p.parse_args(argv)
    if not proces_viu(a.pid):
        print(f"procesul {a.pid} nu rulează; martorul nu pornește", file=sys.stderr)
        return 1
    n = ruleaza(a.pid, a.dosar, a.interval, a.o_data)
    print(f"martorul s-a oprit: {n} măsurări în {a.dosar / 'martor_memorie.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
