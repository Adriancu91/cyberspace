"""S145 (C-170 K1 (b)): martorul de memorie a plăcii — citirea ieșirii lui typeperf, formatul CSV, oprirea când
procesul probei (`--pid`) e mort. Partea care citește contoarele Windows adevărate e sărită în afara Windows-ului."""

from __future__ import annotations

import csv
import subprocess
import sys
from datetime import datetime

import pytest

from unelte import martor_memorie_placa as mm

TYPEPERF = (
    '\n"(PDH-CSV 4.0)","\\\\PC\\GPU Process Memory(pid_100_luid_0x00000000_0x00013013_phys_0)\\Dedicated Usage",'
    '"\\\\PC\\GPU Process Memory(pid_200_luid_0x00000000_0x00013013_phys_0)\\Dedicated Usage",'
    '"\\\\PC\\GPU Process Memory(pid_100_luid_0x00000000_0x00013013_phys_0)\\Shared Usage",'
    '"\\\\PC\\GPU Process Memory(pid_200_luid_0x00000000_0x00013013_phys_0)\\Shared Usage"\n'
    '"11/30/2026 17:30:04.509","1048576.000000","0.000000","2097152.000000","0.000000"\n'
    "Exiting, please wait...\nThe command completed successfully.\n"
)


def test_parseaza_typeperf():
    c = mm.parseaza_typeperf(TYPEPERF)
    assert c == {(100, "0x00000000_0x00013013"): {"dedicat": 1048576.0, "partajat": 2097152.0},
                 (200, "0x00000000_0x00013013"): {"dedicat": 0.0, "partajat": 0.0}}
    assert mm.parseaza_typeperf("") == {}
    assert mm.parseaza_typeperf("Error: no valid counters.\n") == {}


def _citeste(cale):
    with cale.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_formatul_csv_si_oprirea_dupa_pid(tmp_path):
    vii = iter([True, True, False])
    ore = iter(datetime(2026, 11, 30, 18, 0, s) for s in range(10))
    dormit = []
    n = mm.ruleaza(4242, tmp_path, interval=30, contoare=lambda: mm.parseaza_typeperf(TYPEPERF),
                   placa=lambda: (6833, 61), nume=lambda pid: f"p{pid}.exe", viu=lambda pid: next(vii),
                   dormi=dormit.append, acum=lambda: next(ore))
    assert n == 2 and dormit == [30, 30]
    randuri = _citeste(tmp_path / "martor_memorie.csv")
    assert list(randuri[0]) == mm.COLOANE
    # procesul 200 nu ține memorie -> nu apare; un rând pe măsurare
    assert [(r["ora"], r["pid"], r["proces"], r["dedicat_mb"], r["partajat_mb"], r["placa_total_mb"])
            for r in randuri] == [("2026-11-30T18:00:01", "100", "p100.exe", "1.0", "2.0", "6833"),
                                  ("2026-11-30T18:00:02", "100", "p100.exe", "1.0", "2.0", "6833")]
    pornire = _citeste(tmp_path / "martor_procese_pornire.csv")
    assert [r["pid"] for r in pornire] == ["100"] and pornire[0]["ora"] == "2026-11-30T18:00:00"


def test_fara_procese_un_rand_cu_totalul(tmp_path):
    n = mm.ruleaza(1, tmp_path, o_data=True, contoare=dict, placa=lambda: (None, None), nume=str,
                   viu=lambda pid: True, dormi=lambda s: None)
    assert n == 1
    r = _citeste(tmp_path / "martor_memorie.csv")
    assert len(r) == 1 and r[0]["pid"] == "" and r[0]["placa_total_mb"] == ""


def test_pid_mort_se_opreste(tmp_path):
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    assert mm.proces_viu(p.pid) is False
    n = mm.ruleaza(p.pid, tmp_path, contoare=dict, placa=lambda: (500, 30), nume=str, dormi=lambda s: None)
    assert n == 0 and not (tmp_path / "martor_memorie.csv").exists()
    assert mm.main(["--pid", str(p.pid), "--dosar", str(tmp_path / "x")]) == 1


@pytest.mark.skipif(sys.platform != "win32", reason="contoarele GPU Process Memory sunt doar pe Windows")
def test_contoarele_windows_adevarate():
    c = mm.citeste_contoare()
    assert isinstance(c, dict)
    for (pid, luid), v in c.items():
        assert pid >= 0 and luid.startswith("0x") and set(v) == {"dedicat", "partajat"}
