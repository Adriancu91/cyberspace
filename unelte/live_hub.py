"""S162 / C-182 (a): starea antrenării, la ~60 s, în hub (`live/kronos.json` pe ramura `kronos/live`).

Unealta DOAR citește: ultimul rând de progres din ieșirea rulării
(`[  1.00 min] bucati    pași    531  eroare 6.6218  3321.0 MB 56.0 °C`) și, dacă se poate,
`nvidia-smi`. Scrie un singur fișier în hub, prin API-ul GitHub (fără clonă). Dacă hub-ul
nu răspunde, sare minutul: nu oprește, nu încetinește și nu atinge rularea.
La sfârșit (procesul rulării s-a încheiat sau a apărut fișierul de oprire) scrie `"stare": "LIBER"`.

Folosire:
  python -X utf8 unelte/live_hub.py --log lucru/cascada/S160_A_t40.log --sarcina S160 \
      --rulare S160_A_t40 --minute-total 40 --pid 1234

Tokenul: din `KRONOS_HUB_TOKEN` sau `GITHUB_TOKEN`; altfel din `git credential fill` (același cu
care se face push). Nu se scrie nicăieri.
"""
from __future__ import annotations

import argparse
import base64
import datetime as _dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO_IMPLICIT = "Adriancu91/cyber-hub"
RAMURA_IMPLICITA = "kronos/live"
CALE_IN_HUB = "live/kronos.json"

_RAND = re.compile(
    r"\[\s*(?P<minut>[\d.]+)\s*min\]\s*(?P<faza>\S+)(?:\s+ctx\s+(?P<ctx>\d+))?\s+pa[șs]i\s+(?P<pas>\d+)\s+eroare\s+(?P<pierdere>[\d.]+)"
    r"(?:\s+(?P<mb>[\d.]+)\s*MB)?(?:\s+(?P<grade>[\d.]+)\s*°C)?"
)


def citeste_progres(cale: Path | str) -> dict | None:
    """Ultimul rând de progres din fișier, sau None dacă nu există încă niciunul."""
    try:
        text = Path(cale).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    ultim = None
    for rand in text.splitlines():
        m = _RAND.search(rand)
        if m:
            ultim = m
    if ultim is None:
        return None
    d = {
        "minut": float(ultim["minut"]),
        "faza": ultim["faza"],
        "pas": int(ultim["pas"]),
        "pierdere": float(ultim["pierdere"]),
    }
    if ultim["ctx"]:  # S177: doar rândurile rulărilor cu L3 au `ctx <n>`
        d["ctx"] = int(ultim["ctx"])
    if ultim["mb"]:
        d["memorie_mb"] = round(float(ultim["mb"]))
    if ultim["grade"]:
        d["temperatura_c"] = round(float(ultim["grade"]))
    return d


def placa() -> dict:
    """Memoria (MB) și temperatura plăcii din nvidia-smi; {} dacă nu se poate."""
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,temperature.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        mb, grade = (x.strip() for x in r.stdout.strip().splitlines()[0].split(","))
        return {"memorie_mb": int(float(mb)), "temperatura_c": int(float(grade))}
    except Exception:
        return {}


def construieste(sarcina: str, rulare: str, minute_total: float | None, progres: dict | None,
                 placa_acum: dict | None = None, acum: _dt.datetime | None = None,
                 stare: str = "ANTRENARE") -> dict:
    acum = acum or _dt.datetime.now()
    d: dict = {"sarcina": sarcina, "rulare": rulare, "stare": stare}
    if stare != "LIBER":
        progres = progres or {}
        d["minut"] = progres.get("minut")
        d["minute_total"] = minute_total
        d["pas"] = progres.get("pas")
        d["pierdere"] = progres.get("pierdere")
        d["ctx"] = progres.get("ctx")
        d["memorie_mb"] = progres.get("memorie_mb")
        d["temperatura_c"] = progres.get("temperatura_c")
        for k, v in (placa_acum or {}).items():
            d[k] = v
        if minute_total is not None and progres.get("minut") is not None:
            ramas = max(0.0, float(minute_total) - float(progres["minut"]))
            d["sfarsit_estimat"] = (acum + _dt.timedelta(minutes=ramas)).strftime("%H:%M")
        else:
            d["sfarsit_estimat"] = None
    d["actualizat"] = acum.strftime("%Y-%m-%d %H:%M:%S")
    return d


def token_din_mediu_sau_git() -> str | None:
    for nume in ("KRONOS_HUB_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(nume):
            return os.environ[nume]
    try:
        r = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                           capture_output=True, text=True, timeout=20)
        for rand in r.stdout.splitlines():
            if rand.startswith("password="):
                return rand[len("password="):]
    except Exception:
        pass
    return None


class TrimitatorGitHub:
    """Scrie un fișier pe o ramură a hub-ului prin API-ul GitHub (contents API)."""

    def __init__(self, token: str, repo: str = REPO_IMPLICIT, ramura: str = RAMURA_IMPLICITA,
                 cale: str = CALE_IN_HUB, api: str = "https://api.github.com", timeout: float = 15):
        self.token, self.repo, self.ramura, self.cale = token, repo, ramura, cale
        self.api, self.timeout = api.rstrip("/"), timeout
        self._ramura_verificata = False

    def _cere(self, metoda: str, url: str, corp: dict | None = None):
        date = json.dumps(corp).encode() if corp is not None else None
        req = urllib.request.Request(url, data=date, method=metoda, headers={
            "Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
            "User-Agent": "kronos-live-hub", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return json.loads(r.read() or b"{}")

    def _asigura_ramura(self):
        if self._ramura_verificata:
            return
        baza = f"{self.api}/repos/{self.repo}"
        try:
            self._cere("GET", f"{baza}/git/ref/heads/{self.ramura}")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            main = self._cere("GET", f"{baza}/git/ref/heads/main")
            self._cere("POST", f"{baza}/git/refs",
                       {"ref": f"refs/heads/{self.ramura}", "sha": main["object"]["sha"]})
        self._ramura_verificata = True

    def __call__(self, d: dict):
        self._asigura_ramura()
        url = f"{self.api}/repos/{self.repo}/contents/{self.cale}"
        sha = None
        try:
            sha = self._cere("GET", f"{url}?ref={self.ramura}").get("sha")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        corp = {"message": f"live: {d.get('rulare')} {d.get('stare')} {d.get('actualizat')}",
                "content": base64.b64encode(
                    json.dumps(d, ensure_ascii=False, indent=1).encode("utf-8")).decode(),
                "branch": self.ramura}
        if sha:
            corp["sha"] = sha
        self._cere("PUT", url, corp)


def proces_viu(pid: int) -> bool:
    if os.name == "nt":
        try:
            r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                               capture_output=True, text=True, timeout=10)
            return f'"{pid}"' in r.stdout
        except Exception:
            return True  # nu știm: mai bine continuăm
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def bucla(log: Path | str, trimite, sarcina: str, rulare: str, minute_total: float | None,
          gata=lambda: False, interval: float = 60, dormi=time.sleep, cu_placa: bool = True,
          jurnal=print) -> dict:
    """Trimite starea la fiecare `interval` până când `gata()`; apoi trimite LIBER.

    O eroare la trimitere (rețea, hub) sare minutul și nu iese în afară. Întoarce numărătorile."""
    rez = {"trimise": 0, "sarite": 0}

    def _incearca(d):
        try:
            trimite(d)
            rez["trimise"] += 1
            jurnal(f"{d['actualizat']} trimis {d['stare']} minut={d.get('minut')}")
        except Exception as e:  # noqa: BLE001 — orice eroare: sare minutul
            rez["sarite"] += 1
            jurnal(f"{d['actualizat']} sărit ({type(e).__name__}: {e})")

    while not gata():
        d = construieste(sarcina, rulare, minute_total, citeste_progres(log),
                         placa() if cu_placa else None)
        _incearca(d)
        dormi(interval)
    _incearca(construieste(sarcina, rulare, minute_total, None, stare="LIBER"))
    return rez


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--log", required=True)
    p.add_argument("--sarcina", required=True)
    p.add_argument("--rulare", required=True)
    p.add_argument("--minute-total", type=float)
    p.add_argument("--pid", type=int, help="se oprește când procesul rulării s-a încheiat")
    p.add_argument("--oprire", help="se oprește când apare acest fișier")
    p.add_argument("--pana-la-minute", type=float, help="se oprește după atâtea minute (probă)")
    p.add_argument("--interval", type=float, default=60)
    p.add_argument("--repo", default=REPO_IMPLICIT)
    p.add_argument("--ramura", default=RAMURA_IMPLICITA)
    p.add_argument("--api", default="https://api.github.com")
    p.add_argument("--fara-placa", action="store_true")
    a = p.parse_args(argv)

    token = token_din_mediu_sau_git()
    if not token:
        print("fără token GitHub: nu pot scrie în hub (rularea nu e atinsă)", file=sys.stderr)
        return 2
    trimite = TrimitatorGitHub(token, a.repo, a.ramura, api=a.api)
    inceput = time.monotonic()

    def gata():
        if a.pid is not None and not proces_viu(a.pid):
            return True
        if a.oprire and Path(a.oprire).exists():
            return True
        if a.pana_la_minute is not None and time.monotonic() - inceput >= a.pana_la_minute * 60:
            return True
        return False

    rez = bucla(a.log, trimite, a.sarcina, a.rulare, a.minute_total, gata=gata,
                interval=a.interval, cu_placa=not a.fara_placa,
                jurnal=lambda s: print(s, flush=True))
    print(json.dumps(rez), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
