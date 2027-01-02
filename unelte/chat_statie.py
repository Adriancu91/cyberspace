"""S270 (C-220, Adrian 1 ian 2027 19:15): chatul cu Kronos pe stație — pagina de chat din noiembrie
(`module/interfata`, neschimbată: doar importată) cu un „creier” care citește un `model.pt` dat prin cale, pe placă
(doar răspunsuri, nicio antrenare), văzut de pe calculator (127.0.0.1) și de pe legătura privată (Tailscale).

- Creierul (`CreierStatie`): încarcă `model.pt` leneș, la prima întrebare, cu zăvor (ca `CreierKronos`); îi dă
  modelului textul în forma `Întrebare: <text>⏎Răspuns:`; scrie cu `model.genereaza(...)` (scrierea cu întâmplare a
  modelelor de text, cu sămânța modelului); taie răspunsul la primul rând care începe cu `Întrebare:` / `Intrebare:`
  (orice literă mare / mică) sau la `<|endoftext|>`; fără spații la capete. Exact ce scrie modelul, nimic înfrumusețat.
- Dialogul, în forma FORMA.md („Dialog”): din baza paginii se rescriu două fișiere în `<lucru>/dialog/`:
  `AAAA-LL-ZZ_noaptea2_<8 din SHA-256 kgr>-original.txt` și `…-indreptat.txt` (unde omul a scris „răspunsul corect
  ar fi”, răspunsul e al lui). Textul discuțiilor stă doar pe stație (lucru/ nu intră în git).
- Oprirea curată (verificată la ~30 s): (a) `porneste-test.txt` / `urmatorul-test.txt` scris după pornire; (b)
  `laborator-ocupat.txt` = OCUPAT pentru altcineva (nu pentru sarcinile din `--ocupat-permis`); (c) există
  `<lucru>/OPRESTE`; (d) placa peste 7.000 MB sau 83 °C. Salvează întâi dialogul, închide serverul, cod 0.

S273 (C-220 a–d, Adrian 2 ian 2027 05:52):
- (a) după `taie_raspuns`, `scurteaza`: cel mult 2 fraze și 280 de litere, niciun cuvânt schimbat, nimic adăugat. În
  pagină, în bază și în dialog intră textul scurt; textul întreg stă doar pe stație, în `<lucru>/brut.jsonl`.
- (b) rândul de sus (`<p id="ce-stie">`) se înlocuiește la citire, doar în pagina servită de unealta asta
  (fișierul din `module/interfata/static/` rămâne neschimbat).
- (c) `numara`: doar numere din bază → `<lucru>/numaratoare.json` (fără discuția „proba executantului”).
- (d) al treilea fișier de dialog, `…-date.txt`: doar schimburile cu răspuns scris de om sau cu „bine”.

    python -X utf8 unelte/chat_statie.py porneste --model lucru/chat_statie/model_n2/model.pt --kgr <kgr> [--lungime 900]
    python -X utf8 unelte/chat_statie.py opreste
    python -X utf8 unelte/chat_statie.py salveaza --kgr <kgr>
    python -X utf8 unelte/chat_statie.py numara
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from module.interfata import retea  # noqa: E402
from module.interfata.catalog import ROL_CREIER, ROL_OM, Catalog  # noqa: E402
from module.interfata.server import DIRECTOR_STATIC, Aplicatie, Cerere, porneste as porneste_server  # noqa: E402

LUCRU = RADACINA / "lucru" / "chat_statie"
LABORATOR = Path(r"C:\Kronos\cyber-test")
SEMNE_TEST = ("porneste-test.txt", "urmatorul-test.txt")
OCUPAT = "laborator-ocupat.txt"
PORT = 8787                      # același port ca interfața din noiembrie (S112–S118)
LUNGIME = 900                    # litere pe răspuns
MEMORIE_MAXIMA_MB = 7000
TEMPERATURA_MAXIMA = 83
PAS_VERIFICARE = 30.0            # secunde
# OCUPAT pus de executant pentru unealta chatului / lucrul pe procesor care lasă chatul pornit (S271, S273, S274)
OCUPAT_PERMIS = ("S270", "S271", "S273", "S274")
SEPARATOR = "<|endoftext|>"
_RAND_INTREBARE = re.compile(r"^\s*[iîIÎ]ntrebare\s*:", re.IGNORECASE)
FRAZE_SCURT = 2
LITERE_SCURT = 280
_SEMN_SFARSIT = re.compile(r"[.!?…]+(?=\s|$)")
_CUVANT_LA_CAPAT = re.compile(r"[^\W\d_]+$")
PRESCURTARI = ("nr", "art", "dr", "etc")
CE_STIE = ("Kronos, modelul nopții 2: scrie în română, dar încă învață să răspundă la întrebări. Dacă greșește, "
           "scrie-i tu răspunsul corect — așa învață la noaptea următoare.")
_RAND_CE_STIE = re.compile(r'<p id="ce-stie">.*?</p>', re.DOTALL)
PROBA = "proba executantului"     # titlul discuției de probă a executantului (nu intră în numărătoare / date)


# --- creierul ---------------------------------------------------------------------------------------------------

def forma_intrebarii(text: str) -> str:
    return f"Întrebare: {text}\nRăspuns:"


def taie_raspuns(text: str) -> str:
    """Până la `<|endoftext|>` și până la primul rând care începe cu „Întrebare:” / „Intrebare:”; fără spații la capete."""
    text = text.split(SEPARATOR)[0]
    randuri = text.split("\n")
    for i, rand in enumerate(randuri):
        if _RAND_INTREBARE.match(rand):
            randuri = randuri[:i]
            break
    return "\n".join(randuri).strip()


def _e_sfarsit_de_fraza(text: str, inceput: int) -> bool:
    """Semnul de la `inceput` închide o frază? Nu după o cifră („1815.”) și nu după un cuvânt de cel mult 2 litere
    sau o prescurtare („nr.”, „art.”, „dr.”, „etc.”)."""
    inainte = text[:inceput]
    if not inainte.strip():
        return False
    if inainte[-1].isdigit():
        return False
    m = _CUVANT_LA_CAPAT.search(inainte)
    if m and (len(m.group(0)) <= 2 or m.group(0).lower() in PRESCURTARI):
        return False
    return True


def scurteaza(text: str, fraze: int = FRAZE_SCURT, litere: int = LITERE_SCURT) -> str:
    """S273 (a): începutul textului, cel mult `fraze` fraze și cel mult `litere` litere. Niciun cuvânt schimbat, nimic
    adăugat: rezultatul e mereu un început al textului dat (fără spații la capăt).
    - sfârșit de frază = `.` `!` `?` `…` urmat de spațiu, rând nou sau capătul textului (vezi `_e_sfarsit_de_fraza`);
    - fără niciun sfârșit de frază în `litere`: textul, dacă are cel mult `litere`; altfel tăiat la ultimul spațiu
      (sau rând nou) de până la `litere`;
    - dacă rămâne gol: primele `litere` litere."""
    capete = [m.end() for m in _SEMN_SFARSIT.finditer(text) if _e_sfarsit_de_fraza(text, m.start())]
    bune = [c for c in capete[:fraze] if c <= litere]
    if bune:
        scurt = text[:bune[-1]]
    elif len(text) <= litere:
        scurt = text
    else:
        spatiu = max(text.rfind(c, 0, litere + 1) for c in (" ", "\n", "\t"))
        scurt = text[:spatiu] if spatiu > 0 else ""
    scurt = scurt.rstrip()
    if not scurt.strip():
        scurt = text[:litere].rstrip()
    return scurt


def incarca_model(cale: str | Path, dispozitiv: str = "cuda") -> Any:
    from unelte.martori_date import incarca

    return incarca(cale, dispozitiv)


class CreierStatie:
    """Modelul dat prin cale (nu prin jurnal). Se încarcă la prima întrebare; un singur răspuns pe rând.
    Întoarce textul scurt (S273 a); textul întreg al ultimului răspuns din firul curent îl dă `ia_brut()`."""

    def __init__(self, model: str | Path, eticheta: str, dispozitiv: str = "cuda",
                 incarcator: Callable[[str | Path, str], Any] = incarca_model) -> None:
        self.cale = Path(model)
        self.eticheta = eticheta
        self.dispozitiv = dispozitiv
        self.ce_stie = CE_STIE  # rândul de sus al paginii (aplicatie.js îl pune din /api/stare)
        self._incarcator = incarcator
        self._model: Any = None
        self._zavor = threading.Lock()
        self._brut: dict[int, dict[str, str]] = {}

    @property
    def incarcat(self) -> bool:
        return self._model is not None

    def raspunde(self, text: str, lungime: int) -> str:
        with self._zavor:
            if self._model is None:
                self._model = self._incarcator(self.cale, self.dispozitiv)
            generat = str(self._model.genereaza(forma_intrebarii(text), int(lungime)))
        intreg = taie_raspuns(generat)
        self._brut[threading.get_ident()] = {"intreg": intreg, "generat": generat}
        return scurteaza(intreg)

    def ia_brut(self) -> dict[str, str] | None:
        """Textul întreg al ultimului răspuns dat în firul curent (și îl uită)."""
        return self._brut.pop(threading.get_ident(), None)


class AplicatieStatie(Aplicatie):
    """Aplicația din noiembrie, neschimbată, plus: după fiecare răspuns, textul întreg (netăiat de `scurteaza`) intră
    într-un rând JSON în `brut` (ora, id-ul mesajului din bază, discuția, textul întreg) — doar pe stație."""

    def __init__(self, *args: Any, brut: Path | None = None, **kw: Any) -> None:
        super().__init__(*args, **kw)
        self.brut = brut
        self._zavor_brut = threading.Lock()

    def mesaj_nou(self, cerere: Any) -> dict[str, Any]:
        rezultat = super().mesaj_nou(cerere)
        luat = getattr(self.creier, "ia_brut", lambda: None)()
        if self.brut is not None and luat is not None and rezultat.get("raspuns"):
            rand = {"ora": dt.datetime.now().isoformat(timespec="seconds"), "mesaj": rezultat["raspuns"]["id"],
                    "conversatie": rezultat["conversatie"], "intreg": luat["intreg"], "generat": luat["generat"]}
            with self._zavor_brut:
                self.brut.parent.mkdir(parents=True, exist_ok=True)
                with open(self.brut, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rand, ensure_ascii=False) + "\n")
        return rezultat


def pagina_statie(director: Path = DIRECTOR_STATIC, ce_stie: str = CE_STIE) -> bytes:
    """S273 (b): `index.html` din noiembrie, citit de pe disc, cu rândul `<p id="ce-stie">` înlocuit (doar în ce se
    trimite; fișierul rămâne neschimbat)."""
    text = (director / "index.html").read_text(encoding="utf-8")
    nou = _RAND_CE_STIE.sub(lambda _: f'<p id="ce-stie">{html.escape(ce_stie)}</p>', text, count=1)
    return nou.encode("utf-8")


class CerereStatie(Cerere):
    """Cererile paginii din noiembrie; doar `/` și `/index.html` vin din `pagina_statie()`."""

    def do_GET(self) -> None:  # noqa: N802
        if self.path.split("?", 1)[0] in ("/", "/index.html"):
            if self._are_voie():
                self._trimite(200, pagina_statie(), "text/html; charset=utf-8")
            return
        super().do_GET()

    do_HEAD = do_GET  # noqa: N815


# --- dialogul (FORMA.md, felul „Dialog”) ---------------------------------------------------------------------

def strange_randuri(text: str) -> str:
    """Liniile goale dintr-un răspuns se strâng într-un singur rând nou (niciun cuvânt schimbat)."""
    return re.sub(r"\n[ \t\r]*(?:\n[ \t\r]*)+", "\n", text.strip())


def schimburi(catalog: Catalog, fara_proba: bool = False) -> list[list[dict[str, Any]]]:
    """Pe discuții (în ordinea lor): perechile întrebare → răspuns, cu corectura omului (dacă a scris-o) și nota
    (1 = „bine”, -1 = „rău”, None). Cu `fara_proba`, fără discuția „proba executantului”."""
    rez: list[list[dict[str, Any]]] = []
    for conv in sorted(catalog.conversatii(), key=lambda c: c["id"]):
        if fara_proba and conv["titlu"] == PROBA:
            continue
        perechi: list[dict[str, Any]] = []
        intrebare: str | None = None
        for m in catalog.mesaje(conv["id"]):
            if m["rol"] == ROL_OM:
                intrebare = m["text"]
            elif m["rol"] == ROL_CREIER and intrebare is not None:
                perechi.append({"intrebare": intrebare, "raspuns": m["text"], "corectura": m.get("corectura") or "",
                                "nota": m.get("nota")})
                intrebare = None
        if perechi:
            rez.append(perechi)
    return rez


def fel_schimb(p: dict[str, Any]) -> str:
    """Un singur fel pe schimb, în ordinea asta: răspuns scris de om > „bine” > „rău” fără răspuns scris > fără notă."""
    if p.get("corectura"):
        return "cu_raspuns_scris"
    if p.get("nota") == 1:
        return "cu_bine"
    if p.get("nota") == -1:
        return "cu_rau_fara_raspuns_scris"
    return "fara_nota"


def pentru_date(discutii: list[list[dict[str, Any]]]) -> list[list[dict[str, Any]]]:
    """S273 (d): doar schimburile cu răspuns scris de om (răspunsul lui) sau cu „bine” (răspunsul lui Kronos)."""
    rez = []
    for perechi in discutii:
        alese = [p for p in perechi if fel_schimb(p) in ("cu_raspuns_scris", "cu_bine")]
        if alese:
            rez.append(alese)
    return rez


def numara(catalog: Catalog) -> dict[str, int]:
    """S273 (c): doar numere, fără discuția „proba executantului”. Fiecare schimb are un singur fel (`fel_schimb`)."""
    conversatii = [c for c in catalog.conversatii() if c["titlu"] != PROBA]
    discutii = schimburi(catalog, fara_proba=True)
    rez = {"discutii": len(conversatii), "discutii_cu_schimburi": len(discutii),
           "schimburi": sum(len(p) for p in discutii), "cu_raspuns_scris": 0, "cu_bine": 0,
           "cu_rau_fara_raspuns_scris": 0, "fara_nota": 0}
    for perechi in discutii:
        for p in perechi:
            rez[fel_schimb(p)] += 1
    rez["in_fisierul_date"] = rez["cu_raspuns_scris"] + rez["cu_bine"]
    return rez


def text_dialog(discutii: list[list[dict[str, str]]], indreptat: bool) -> str:
    bucati = []
    for perechi in discutii:
        randuri = []
        for p in perechi:
            raspuns = p["corectura"] if indreptat and p["corectura"] else p["raspuns"]
            randuri.append(f"Întrebare: {strange_randuri(p['intrebare'])}\nRăspuns: {strange_randuri(raspuns)}")
        bucati.append("\n".join(randuri))
    return "\n\n".join(bucati) + ("\n" if bucati else "")


def nume_dialog(data: dt.date, sha_kgr: str) -> tuple[str, str, str]:
    baza = f"{data.isoformat()}_noaptea2_{sha_kgr[:8]}"
    return f"{baza}-original.txt", f"{baza}-indreptat.txt", f"{baza}-date.txt"


def salveaza_dialog(catalog: Catalog, director: Path, data: dt.date, sha_kgr: str) -> int:
    """Rescrie cele trei fișiere (original, îndreptat, date); întoarce câte schimburi sunt (toate)."""
    discutii = schimburi(catalog)
    director.mkdir(parents=True, exist_ok=True)
    original, indreptat, date = nume_dialog(data, sha_kgr)
    texte = ((original, text_dialog(discutii, False)), (indreptat, text_dialog(discutii, True)),
             (date, text_dialog(pentru_date(schimburi(catalog, fara_proba=True)), True)))
    for nume, continut in texte:
        tmp = director / (nume + ".tmp")
        tmp.write_text(continut, encoding="utf-8")
        os.replace(tmp, director / nume)
    return sum(len(p) for p in discutii)


# --- oprirea ------------------------------------------------------------------------------------------------------

def placa_acum() -> tuple[int, int] | None:
    """(memoria folosită în MB, temperatura în °C) sau None."""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,temperature.gpu", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=30)
        m, t = (int(x) for x in r.stdout.strip().splitlines()[0].split(","))
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None
    return m, t


def motiv_de_oprire(pornit: float, lucru: Path = LUCRU, laborator: Path = LABORATOR,
                    placa: Callable[[], tuple[int, int] | None] = placa_acum,
                    ocupat_permis: tuple[str, ...] = OCUPAT_PERMIS) -> str | None:
    """None = chatul merge mai departe; altfel motivul opririi."""
    for nume in SEMNE_TEST:
        p = laborator / nume
        if p.exists() and p.stat().st_mtime > pornit:
            return f"a apărut {nume} (scris după pornirea chatului)"
    p = laborator / OCUPAT
    if p.exists():
        try:
            continut = p.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            continut = ""
        if continut.upper().startswith("OCUPAT") and not any(s in continut for s in ocupat_permis):
            return "laborator-ocupat.txt = OCUPAT pentru altcineva"
    if (lucru / "OPRESTE").exists():
        return "există OPRESTE"
    stare = placa()
    if stare is not None:
        m, t = stare
        if m > MEMORIE_MAXIMA_MB or t > TEMPERATURA_MAXIMA:
            return f"placa {m} MB / {t} °C (peste {MEMORIE_MAXIMA_MB} MB sau {TEMPERATURA_MAXIMA} °C)"
    return None


def jurnal(lucru: Path, rand: str) -> None:
    lucru.mkdir(parents=True, exist_ok=True)
    with open(lucru / "jurnal_chat.txt", "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now().isoformat(timespec='seconds')} {rand}\n")


def sha256(cale: str | Path) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def pas_din_nume(kgr: str | Path) -> str:
    m = re.search(r"pas_(\d+)", Path(kgr).name)
    return m.group(1) if m else "?"


# --- comenzile ----------------------------------------------------------------------------------------------------

def ruleaza(model: Path, kgr: Path, lungime: int = LUNGIME, port: int = PORT, lucru: Path = LUCRU,
            laborator: Path = LABORATOR, dispozitiv: str = "cuda", pas: float = PAS_VERIFICARE,
            incarcator: Callable[[str | Path, str], Any] = incarca_model,
            placa: Callable[[], tuple[int, int] | None] = placa_acum,
            tailscale: str | None | bool = True) -> str:
    """Pornește serverul și stă până la primul motiv de oprire; întoarce motivul."""
    lucru.mkdir(parents=True, exist_ok=True)
    opreste = lucru / "OPRESTE"
    if opreste.exists():  # semnul opririi trecute se păstrează, cu ora lui (nu se șterge)
        os.replace(opreste, lucru / f"OPRESTE-folosit-{dt.datetime.now():%Y%m%d-%H%M%S}")
    sha_kgr = sha256(kgr)
    pornit = time.time()
    data = dt.date.today()
    creier = CreierStatie(model, f"Kronos, noaptea 2 (pasul {pas_din_nume(kgr)})", dispozitiv, incarcator)
    catalog = Catalog(lucru / "discutii.sqlite")
    aplicatie = AplicatieStatie(catalog, creier, [], "chat pe stație (S273)", lungime, brut=lucru / "brut.jsonl")
    adresa_ts = retea.adresa_tailscale() if tailscale is True else (tailscale or None)
    servere = porneste_server(aplicatie, port, retea.adrese_de_ascultat(adresa_ts))
    for s in servere.servere:  # S273 (b): pagina cu rândul de sus nou, doar pe serverele acestei unelte
        s.RequestHandlerClass = CerereStatie
    (lucru / "pid.txt").write_text(str(os.getpid()), encoding="utf-8")
    locuri = ["calculatorul"] + (["legătura privată"] if len(servere.servere) > 1 else [])
    jurnal(lucru, f"pornit: port {servere.servere[0].port}, ascultă pe {' + '.join(locuri)}, lungime {lungime}, "
                  f"schimburi {salveaza_dialog(catalog, lucru / 'dialog', data, sha_kgr)}")
    motiv: str | None = None
    try:
        while motiv is None:
            time.sleep(pas)
            salveaza_dialog(catalog, lucru / "dialog", data, sha_kgr)
            motiv = motiv_de_oprire(pornit, lucru, laborator, placa)
    except KeyboardInterrupt:
        motiv = "Ctrl+C"
    finally:
        n = salveaza_dialog(catalog, lucru / "dialog", data, sha_kgr)
        servere.opreste()
        jurnal(lucru, f"oprit: {motiv}; schimburi {n}")
    return str(motiv)


def _opriri(lucru: Path) -> int:
    j = lucru / "jurnal_chat.txt"
    if not j.exists():
        return 0
    return sum(" oprit: " in r for r in j.read_text(encoding="utf-8", errors="replace").splitlines())


def opreste(lucru: Path = LUCRU, asteapta: float = 120.0, cine: str = "executant", pas: float = 2.0) -> bool:
    """Scrie OPRESTE și așteaptă un rând „oprit:” nou în jurnalul chatului (True = s-a oprit), oricare ar fi portul."""
    lucru.mkdir(parents=True, exist_ok=True)
    inainte = _opriri(lucru)
    (lucru / "OPRESTE").write_text(f"{cine} {dt.datetime.now().isoformat(timespec='seconds')}\n", encoding="utf-8")
    capat = time.time() + asteapta
    while time.time() < capat:
        if _opriri(lucru) > inainte:
            return True
        time.sleep(pas)
    return False


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="comanda", required=True)
    a = sub.add_parser("porneste")
    a.add_argument("--model", required=True)
    a.add_argument("--kgr", required=True)
    a.add_argument("--lungime", type=int, default=LUNGIME)
    a.add_argument("--port", type=int, default=PORT)
    a.add_argument("--dispozitiv", default="cuda")
    sub.add_parser("opreste")
    s = sub.add_parser("salveaza")
    s.add_argument("--kgr", required=True)
    n = sub.add_parser("numara")
    n.add_argument("--lucru", default=str(LUCRU))
    args = p.parse_args(argv)
    if args.comanda == "numara":
        lucru = Path(args.lucru)
        rez = numara(Catalog(lucru / "discutii.sqlite"))
        rez["ora"] = dt.datetime.now().isoformat(timespec="seconds")
        (lucru / "numaratoare.json").write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    if args.comanda == "porneste":
        print(ruleaza(Path(args.model), Path(args.kgr), args.lungime, args.port, dispozitiv=args.dispozitiv))
        return 0
    if args.comanda == "opreste":
        return 0 if opreste() else 1
    print(salveaza_dialog(Catalog(LUCRU / "discutii.sqlite"), LUCRU / "dialog", dt.date.today(), sha256(args.kgr)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
