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

S191 / C-200 (Adrian, 14 dec 2026): oprirea de urgență din hub. Când are `--pid`, la fiecare a doua tură
citește (doar GET) `live/urgenta-windows.md` de pe `main` din hub. Se acceptă DOAR rânduri exact
`- <nr> · nou · opreste · <motiv>`; un număr se execută o singură dată (jurnalul `lucru/urgenta/luate.json`)
și doar dacă e mai mare decât toate cele luate. La prima citire (jurnalul lipsește) numerele deja scrise
se trec „văzute la instalare”, fără acțiune. `opreste` = (a) rularea prin orchestratorul Kronos
(`antrenare_lunga.py` / `antrenare_recalcul.py` cu `--config`): `python -m kronos opreste --config …`
(se oprește la sfârșitul orei în lucru); (b) orice alt fel (laboratorul `laborator_date.py`, lanțuri):
`taskkill /PID <pid> /T`, iar după 2 min, dacă încă trăiește, `/F` → rularea e nevalidă. Nimic șters,
nimic repornit. Răspunsul merge în câmpul `"urgenta"` din `live/kronos.json`. Hub-ul care nu răspunde
= tura sărită (nu oprește nimic). Proba fără hub: `--urgenta-local <fișier>`.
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
RADACINA = Path(__file__).resolve().parent.parent
# S191: oprirea de urgență (o scrie DOAR centrul, pe `main`; noi doar o citim)
URGENTA_RAMURA = "main"
URGENTA_CALE = "live/urgenta-windows.md"
URGENTA_JURNAL = RADACINA / "lucru" / "urgenta" / "luate.json"
DOSAR_CASCADA = RADACINA / "lucru" / "cascada"
_CERERE = re.compile(r"^- (?P<nr>\d+) · nou · opreste · (?P<motiv>\S.*?)\s*$")
ORCHESTRATOR = ("antrenare_lunga.py", "antrenare_recalcul.py")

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


# ---------------------------------------------------------------- S191: oprirea de urgență din hub

def analizeaza_urgenta(text: str | None) -> tuple[list[dict], list[str]]:
    """Cererile valide (`- <nr> · nou · opreste · <motiv>`) și rândurile refuzate.

    Doar rândurile de listă (care încep cu „-”) pot fi cereri; un rând de listă care nu se potrivește
    EXACT e refuzat. Titlurile, rândurile goale și textul liber („încă nicio cerere”) nu sunt cereri."""
    cereri, refuzate = [], []
    for rand in (text or "").splitlines():
        r = rand.strip()
        if not r.startswith("-"):
            continue
        m = _CERERE.match(r)
        if m:
            cereri.append({"nr": int(m["nr"]), "motiv": m["motiv"], "rand": r})
        else:
            refuzate.append(r)
    return cereri, refuzate


def citeste_jurnal_urgenta(cale: Path | str) -> dict | None:
    """Jurnalul numerelor luate; None dacă nu există încă (prima instalare)."""
    cale = Path(cale)
    if not cale.exists():
        return None
    return json.loads(cale.read_text(encoding="utf-8"))


def scrie_jurnal_urgenta(cale: Path | str, j: dict) -> None:
    cale = Path(cale)
    cale.parent.mkdir(parents=True, exist_ok=True)
    tmp = cale.with_suffix(".tmp")
    tmp.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, cale)


def comanda_dupa_pid(pid: int, dosar: Path | str = DOSAR_CASCADA) -> list[str] | None:
    """Comanda rulării pornite de cascadă cu acest PID (din `lucru/cascada/<nume>.json`, fără cod încă)."""
    dosar = Path(dosar)
    if not dosar.exists():
        return None
    gasite = []
    for c in dosar.glob("*.json"):
        try:
            s = json.loads(c.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(s, dict) and s.get("pid") == pid and "cod" not in s and isinstance(s.get("comanda"), list):
            gasite.append((str(s.get("pornita", "")), s["comanda"]))
    return max(gasite)[1] if gasite else None


def fel_rulare(comanda: list[str] | None) -> dict:
    """(a) „orchestrator” = antrenare_lunga / antrenare_recalcul cu `--config` → butonul de oprire Kronos;
    (b) „proces” = orice altceva (laborator_date.py, lanțuri, comandă necunoscută) → oprirea procesului."""
    comanda = comanda or []
    nume = [Path(x.replace("\\", "/")).name for x in comanda]
    if any(n in ORCHESTRATOR for n in nume) and "--config" in comanda:
        i = comanda.index("--config")
        if i + 1 < len(comanda):
            return {"fel": "orchestrator", "config": comanda[i + 1]}
    if "laborator_date.py" in nume:
        return {"fel": "proces", "unde": "laborator"}
    return {"fel": "proces", "unde": "necunoscut" if not comanda else "alt program"}


def opreste_orchestrator(config: str, ruleaza=subprocess.run) -> str:
    r = ruleaza([sys.executable, "-X", "utf8", "-m", "kronos", "opreste", "--config", config],
                cwd=RADACINA, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"kronos opreste a ieșit cu cod {r.returncode}: {(r.stderr or r.stdout).strip()[-200:]}")
    return f"butonul de oprire Kronos apăsat ({config}): se oprește la sfârșitul orei în lucru"


def opreste_proces(pid: int, viu=None, ruleaza=subprocess.run, dormi=time.sleep,
                   asteptare: float = 120, pas: float = 5) -> str:
    """`taskkill /PID <pid> /T` (fără /F); dacă după `asteptare` secunde încă trăiește, `/F`."""
    viu = viu or proces_viu
    ruleaza(["taskkill", "/PID", str(pid), "/T"], capture_output=True, text=True, timeout=60)
    t = 0.0
    while t < asteptare:
        if not viu(pid):
            return f"procesul {pid} oprit cu taskkill /T după {t:.0f} s — rularea e nevalidă"
        dormi(pas)
        t += pas
    if not viu(pid):
        return f"procesul {pid} oprit cu taskkill /T după {t:.0f} s — rularea e nevalidă"
    ruleaza(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True, timeout=60)
    dormi(pas)
    if viu(pid):
        raise RuntimeError(f"procesul {pid} trăiește și după taskkill /F")
    return f"procesul {pid} oprit cu taskkill /T /F după {t:.0f} s — rularea e nevalidă"


class Urgenta:
    """Citește cererile din hub (sau un fișier local) și execută cel mult o dată fiecare număr nou."""

    def __init__(self, citeste, pid: int | None, comanda: list[str] | None,
                 cale_jurnal: Path | str = URGENTA_JURNAL, opreste_orch=opreste_orchestrator,
                 opreste_proc=opreste_proces, jurnal=print, acum=_dt.datetime.now):
        self.citeste, self.pid, self.comanda = citeste, pid, comanda
        self.cale_jurnal, self.jurnal, self.acum = Path(cale_jurnal), jurnal, acum
        self.opreste_orch, self.opreste_proc = opreste_orch, opreste_proc
        self.raspuns: dict | None = None  # merge în câmpul "urgenta" din live/kronos.json
        self._refuzate_vazute: set[str] = set()

    def _ora(self) -> str:
        return self.acum().strftime("%Y-%m-%d %H:%M:%S")

    def tura(self) -> dict | None:
        """O citire. Întoarce cererea executată acum (sau None). Hub-ul care nu răspunde = tura sărită."""
        try:
            text = self.citeste()
        except Exception as e:  # noqa: BLE001 — rețea / hub: nu oprește nimic, sare tura
            self.jurnal(f"urgență: citirea a căzut ({type(e).__name__}: {e}); sar tura")
            return None
        cereri, refuzate = analizeaza_urgenta(text)
        for r in refuzate:
            if r not in self._refuzate_vazute:
                self._refuzate_vazute.add(r)
                self.jurnal(f"urgență: refuzat: {r}")
                m = re.match(r"^-\s*(\d+)", r)
                self.raspuns = {"nr": int(m[1]) if m else None, "stare": "refuzat", "ora": self._ora(),
                                "ce": f"rând care nu e exact „- <nr> · nou · opreste · <motiv>”: {r}"}
        j = citeste_jurnal_urgenta(self.cale_jurnal)
        if j is None:  # prima instalare: ce e deja scris nu se execută
            j = {"luate": [{"nr": c["nr"], "ora": self._ora(), "ce": "văzut la instalare, fără acțiune",
                            "rand": c["rand"]} for c in cereri]}
            scrie_jurnal_urgenta(self.cale_jurnal, j)
            self.jurnal(f"urgență: jurnal nou; văzute la instalare: {[c['nr'] for c in cereri] or 'nicio cerere'}")
            return None
        luate = [x["nr"] for x in j.get("luate", [])]
        prag = max(luate) if luate else 0
        noi = sorted((c for c in cereri if c["nr"] > prag), key=lambda c: c["nr"])
        if not noi:
            return None
        cerere = noi[-1]
        for c in noi[:-1]:  # mai multe noi deodată: se execută doar cea mai mare
            j["luate"].append({"nr": c["nr"], "ora": self._ora(), "ce": f"sărit: vine odată cu nr. {cerere['nr']}",
                               "rand": c["rand"]})
        intrare = {"nr": cerere["nr"], "ora": self._ora(), "motiv": cerere["motiv"], "rand": cerere["rand"],
                   "ce": "preluat"}
        j["luate"].append(intrare)
        scrie_jurnal_urgenta(self.cale_jurnal, j)  # întâi jurnalul: același număr nu se mai execută
        self.jurnal(f"urgență: nr. {cerere['nr']} preluat (opreste · {cerere['motiv']})")
        stare, ce = self._executa()
        intrare.update(ce=ce, stare=stare, ora_gata=self._ora() if stare == "gata" else None)
        scrie_jurnal_urgenta(self.cale_jurnal, j)
        self.raspuns = {"nr": cerere["nr"], "stare": stare, "ora": self._ora(), "ce": ce}
        self.jurnal(f"urgență: nr. {cerere['nr']} {stare}: {ce}")
        return cerere

    def _executa(self) -> tuple[str, str]:
        if self.pid is None:
            return "refuzat", "live_hub n-are --pid: nu știu ce rulare să opresc"
        fel = fel_rulare(self.comanda)
        try:
            if fel["fel"] == "orchestrator":
                return "preluat", self.opreste_orch(fel["config"])
            return "gata", f"({fel['unde']}) " + self.opreste_proc(self.pid)
        except Exception as e:  # noqa: BLE001
            return "refuzat", f"oprirea a căzut: {type(e).__name__}: {e}"

    def incheie(self) -> None:
        """Rularea s-a încheiat: o cerere „preluat” devine „gata”."""
        if self.raspuns and self.raspuns.get("stare") == "preluat":
            self.raspuns = dict(self.raspuns, stare="gata", ora=self._ora(),
                                ce=self.raspuns["ce"] + "; rularea s-a încheiat")
            j = citeste_jurnal_urgenta(self.cale_jurnal) or {"luate": []}
            for x in j.get("luate", []):
                if x.get("nr") == self.raspuns["nr"]:
                    x.update(stare="gata", ora_gata=self._ora())
            scrie_jurnal_urgenta(self.cale_jurnal, j)
            self.jurnal(f"urgență: nr. {self.raspuns['nr']} gata (rularea s-a încheiat)")


class CititorGitHub:
    """Citește (doar GET) un fișier din hub prin API-ul GitHub; 404 = fișier gol (nicio cerere)."""

    def __init__(self, token: str, repo: str = REPO_IMPLICIT, ramura: str = URGENTA_RAMURA,
                 cale: str = URGENTA_CALE, api: str = "https://api.github.com", timeout: float = 15):
        self.token, self.repo, self.ramura, self.cale = token, repo, ramura, cale
        self.api, self.timeout = api.rstrip("/"), timeout

    def __call__(self) -> str:
        url = f"{self.api}/repos/{self.repo}/contents/{self.cale}?ref={self.ramura}"
        req = urllib.request.Request(url, method="GET", headers={
            "Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
            "User-Agent": "kronos-live-hub"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                d = json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ""
            raise
        return base64.b64decode(d.get("content", "")).decode("utf-8", errors="replace")


def cititor_local(cale: Path | str):
    def citeste() -> str:
        p = Path(cale)
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    return citeste


def bucla(log: Path | str, trimite, sarcina: str, rulare: str, minute_total: float | None,
          gata=lambda: False, interval: float = 60, dormi=time.sleep, cu_placa: bool = True,
          jurnal=print, urgenta: Urgenta | None = None, la_cate_ture: int = 2) -> dict:
    """Trimite starea la fiecare `interval` până când `gata()`; apoi trimite LIBER.

    Cu `urgenta`, la fiecare a `la_cate_ture`-a tură citește cererile de oprire (S191).
    O eroare la trimitere (rețea, hub) sare minutul și nu iese în afară. Întoarce numărătorile."""
    rez = {"trimise": 0, "sarite": 0}

    def _incearca(d):
        if urgenta is not None and urgenta.raspuns is not None:
            d["urgenta"] = dict(urgenta.raspuns)
        try:
            trimite(d)
            rez["trimise"] += 1
            jurnal(f"{d['actualizat']} trimis {d['stare']} minut={d.get('minut')}")
        except Exception as e:  # noqa: BLE001 — orice eroare: sare minutul
            rez["sarite"] += 1
            jurnal(f"{d['actualizat']} sărit ({type(e).__name__}: {e})")

    tura = 0
    while not gata():
        if urgenta is not None and tura % la_cate_ture == 0:
            urgenta.tura()
        tura += 1
        d = construieste(sarcina, rulare, minute_total, citeste_progres(log),
                         placa() if cu_placa else None)
        _incearca(d)
        dormi(interval)
    if urgenta is not None:
        urgenta.incheie()
    _incearca(construieste(sarcina, rulare, minute_total, None, stare="LIBER"))
    return rez


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--log")
    p.add_argument("--sarcina")
    p.add_argument("--rulare")
    p.add_argument("--minute-total", type=float)
    p.add_argument("--pid", type=int, help="se oprește când procesul rulării s-a încheiat")
    p.add_argument("--oprire", help="se oprește când apare acest fișier")
    p.add_argument("--pana-la-minute", type=float, help="se oprește după atâtea minute (probă)")
    p.add_argument("--interval", type=float, default=60)
    p.add_argument("--repo", default=REPO_IMPLICIT)
    p.add_argument("--ramura", default=RAMURA_IMPLICITA)
    p.add_argument("--api", default="https://api.github.com")
    p.add_argument("--fara-placa", action="store_true")
    # S191: oprirea de urgență (implicit pornită când există --pid)
    p.add_argument("--fara-urgenta", action="store_true", help="nu citește live/urgenta-windows.md")
    p.add_argument("--urgenta-local", help="probă: citește cererile din acest fișier, nu din hub")
    p.add_argument("--urgenta-jurnal", default=str(URGENTA_JURNAL), help="jurnalul numerelor luate")
    p.add_argument("--comanda-json", help="lucru/cascada/<nume>.json al rulării (implicit: căutat după --pid)")
    p.add_argument("--doar-citeste-urgenta", action="store_true",
                   help="o singură citire a cererilor (doar GET), fără acțiune; jurnalul se creează dacă lipsește")
    a = p.parse_args(argv)

    if a.doar_citeste_urgenta:
        if a.urgenta_local:
            citeste = cititor_local(a.urgenta_local)
        else:
            token = token_din_mediu_sau_git()
            if not token:
                print("fără token GitHub", file=sys.stderr)
                return 2
            citeste = CititorGitHub(token, a.repo, api=a.api)
        text = citeste()
        cereri, refuzate = analizeaza_urgenta(text)
        j = citeste_jurnal_urgenta(a.urgenta_jurnal)
        print(json.dumps({"octeti": len(text.encode("utf-8")), "cereri": cereri, "refuzate": refuzate,
                          "jurnal": "lipsește" if j is None else j}, ensure_ascii=False, indent=1), flush=True)
        if j is None:  # prima instalare, fără acțiune
            Urgenta(lambda: text, None, None, a.urgenta_jurnal, jurnal=lambda s: print(s, flush=True)).tura()
        return 0
    for nume in ("log", "sarcina", "rulare"):
        if getattr(a, nume) is None:
            p.error(f"--{nume} e obligatoriu")

    token = token_din_mediu_sau_git()
    if not token:
        print("fără token GitHub: nu pot scrie în hub (rularea nu e atinsă)", file=sys.stderr)
        return 2
    trimite = TrimitatorGitHub(token, a.repo, a.ramura, api=a.api)
    urgenta = None
    if a.pid is not None and not a.fara_urgenta:
        if a.comanda_json:
            comanda = json.loads(Path(a.comanda_json).read_text(encoding="utf-8")).get("comanda")
        else:
            comanda = comanda_dupa_pid(a.pid)
        citeste = cititor_local(a.urgenta_local) if a.urgenta_local else CititorGitHub(token, a.repo, api=a.api)
        urgenta = Urgenta(citeste, a.pid, comanda, a.urgenta_jurnal, jurnal=lambda s: print(s, flush=True))
        f = fel_rulare(comanda)
        print(f"urgență: citesc {'fișierul ' + a.urgenta_local if a.urgenta_local else URGENTA_CALE + ' (main)'}"
              f" la fiecare a doua tură; felul rulării: {f}", flush=True)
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
                jurnal=lambda s: print(s, flush=True), urgenta=urgenta)
    print(json.dumps(rez), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
