"""S263 (C-216, nota 07:17 (1)): pachetul liniei noi 16 × 768 în FORMA PE CARE O CITEȘTE OS-UL — un singur dosar, fără
subdosare: `FORMAT.md`, `ferestre.bin` (cele de la S260 b, neschimbate), `reteta.json` (cea de la S260 b + blocurile
`sir` și `start` + sumele noi), `start_f32.kgr` (modelul de la zero, pasul 0, pe procesor), `index.json` + toate bucățile
șirului lipit al celor 32 de surse, în ordinea din rețetă (`bucata_00000.bin` …), și `SHA256SUMS`.

Nu schimbă nimic din `amestec_linia_noua.py`, `pachet_os*.py`, `date_bucati.py`, `kgr1_in_model_pt.py`, `module/`: doar
le importă.

    python -X utf8 unelte/pachet_linia_noua_os.py fa --pachet lucru/pachet_os/linia_noua_16x768/ \\
        --reteta lucru/linia_noua/reteta_linia_noua.json --tokenizer date/ws/bpe_16384.json --samanta 20261231 \\
        --iesire lucru/pachet_os/linia_noua_16x768_os/
    python -X utf8 unelte/pachet_linia_noua_os.py verifica --pachet lucru/pachet_os/linia_noua_16x768_os/ \\
        --reteta lucru/linia_noua/reteta_linia_noua.json

S264 (C-216 nota 09:54 (1)): `reteta.json` în forma citită de OS (`argumente`, `comanda_windows`, `setari_model`,
`faze`, `ferestre`, ca `pachet_os.py`), într-un dosar NOU (fișierele S263 legate tare), și verificările OS-ului:

    python -X utf8 unelte/pachet_linia_noua_os.py reteta-os --pachet lucru/pachet_os/linia_noua_16x768_os/ \\
        --reteta-b lucru/pachet_os/S232_B_16x768_t304/reteta.json --iesire lucru/pachet_os/linia_noua_16x768_os2/
    python -X utf8 unelte/pachet_linia_noua_os.py verifica --os --pachet lucru/pachet_os/linia_noua_16x768_os2/

S267 (noaptea 2, continuare): startul poate fi un model învățat, copiat la octet (`fa --start-kgr`, verificat: forma,
parametrii, 0 nefinite, încărcare strictă, pierderea pe 1 lot de 2 × context în `--pierdere-start`, implicit 1,5–3,5);
`verifica --pierdere-start MIN MAX` (implicit 9,0 10,5); `reteta-os --schimbari <json>` (cheile argumentelor + `texte`)
și `--sha-pachet`; rețeta 0 e primită doar cu `minute_bucati` 0 (fără faza pe bucăți). Fără opțiunile noi, ca înainte.

Bucățile se leagă tare (hard link) din dosarele surselor; unde nu se poate, se copiază (scris în ieșire, la `legare`).
`fa` refuză (cod ≠ 0, nimic scris) dacă ieșirea există, dacă o bucată are altă sumă sau mărime decât indexul ei, dacă
începutul unei surse în șirul lipit diferă de `reteta.json` S260 b, sau dacă totalul nu e cel așteptat. `verifica` dă
un JSON și cod 1 dacă pică ceva.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from unelte import exporta_greutati as eg  # noqa: E402
from unelte import kgr1_in_model_pt as kmp  # noqa: E402
from unelte import pachet_os as po  # noqa: E402

# Forma liniei noi: `kronos.setari` al modelului 513 (12 × 768, 12 capete, context 512, dropout 0) cu DOAR straturile
# schimbate la 16 (S263 pasul 1 b). Sămânța nu e în `kronos.setari`: intră la construcție (torch.manual_seed).
MARIME = {"n_straturi": 16, "n_capete": 12, "n_emb": 768}
TOTAL = 482_623_688
PARAMETRI = 126_383_616
FERESTRE_SHA = "3aa4ba212fb5aa6ac9a6f225a80e99053a9e04bd3b543ab6f1c5d1fb91dd0193"
TOKENIZER = "date/ws/bpe_16384.json"
PACHET_S260B = "lucru/pachet_os/linia_noua_16x768"
PIERDERE_MIN, PIERDERE_MAX = 9.0, 10.5
PIERDERE_INVATAT = (1.5, 3.5)  # S267: startul = un model învățat (noaptea 1), nu unul de la zero
ABATERE_INCORPORARI = 0.02  # ca la rândul nopții / pachetele OS (laborator_trepte.setari_model)
BLOC = 1 << 22


class Refuz(SystemExit):
    """`fa` refuză: mesajul spune de ce; nimic nu se scrie."""


def _cale(text: str | Path) -> Path:
    p = Path(text)
    return p if p.is_absolute() else RADACINA / p


def _sha(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for b in iter(lambda: f.read(BLOC), b""):
            h.update(b)
    return h.hexdigest()


def _json(cale: Path) -> Any:
    return json.loads(Path(cale).read_text(encoding="utf-8"))


def nume_bucata(i: int) -> str:
    return f"bucata_{i:05d}.bin"


def parametri_asteptati(n_straturi: int, n_emb: int, context: int, vocabular: int) -> int:
    """Greutățile `_GPTTrepte` cu ieșirea legată de intrare: L × (12 e² + 13 e) + V e + ctx e + 2 e."""
    e = n_emb
    return n_straturi * (12 * e * e + 13 * e) + vocabular * e + context * e + 2 * e


# --- startul ----------------------------------------------------------------------------------------------------------

def setari_start(marime: dict[str, int], context: int, k: int, lot: int, adunare: int, tokenizer: Path,
                 samanta: int) -> dict[str, Any]:
    """Setările `ModelDate` pentru startul de la zero (aceleași chei ca `laborator_trepte.setari_model`), pe procesor.
    Rata și ceasul nu ating greutățile de la pasul 0; le punem neutre."""
    return {"n_straturi": int(marime["n_straturi"]), "n_capete": int(marime["n_capete"]), "n_emb": int(marime["n_emb"]),
            "context": int(context), "lot": int(lot), "rata_invatare": 0.0006, "dropout": 0.0, "tokenizer": "bpe",
            "cale_tokenizer": str(tokenizer), "dispozitiv": "cpu", "samanta": int(samanta),
            "adunare_loturi": int(adunare), "abatere_incorporari": ABATERE_INCORPORARI, "incalzire_secunde": 0.0,
            "racire_secunde": 0.0, "k_bucata": int(k), "minute_bucati": 0.0}


def construieste_start(setari: dict[str, Any]):
    torch.manual_seed(int(setari["samanta"]))
    return po.model_la_pasul_0(setari)


# --- bucățile ---------------------------------------------------------------------------------------------------------

def _bucati_surse(reteta_in: dict[str, Any], reteta_pachet: dict[str, Any], sha_tok: str | None,
                  total: int) -> tuple[list[dict[str, Any]], str]:
    """Citește și verifică toate bucățile, în ordinea surselor din rețetă. Întoarce lista (sursa, calea, global) și
    `sha256_tot` peste tot șirul. Refuză la prima nepotrivire."""
    nume_in = [s["nume"] for s in reteta_in["surse"]]
    surse_p = reteta_pachet["surse"]
    if nume_in != [s["nume"] for s in surse_p]:
        raise Refuz("sursele din rețetă și din reteta.json S260 b nu sunt aceleași, în aceeași ordine")
    tot = hashlib.sha256()
    lista: list[dict[str, Any]] = []
    pozitie = 0
    for s_in, s_p in zip(reteta_in["surse"], surse_p):
        dosar = _cale(s_in["sir"])
        index = _json(dosar / "index.json")
        if index.get("partial"):
            raise Refuz(f"sursa {s_in['nume']}: dosarul de bucăți e parțial")
        if index.get("tip") != "int16" or index.get("ordine_octeti") != "little":
            raise Refuz(f"sursa {s_in['nume']}: nu e int16 little")
        if sha_tok is not None and (index.get("tokenizer") or {}).get("sha256") != sha_tok:
            raise Refuz(f"sursa {s_in['nume']}: alt tokenizer decât {sha_tok[:16]}…")
        if pozitie != int(s_p["inceput"]):
            raise Refuz(f"sursa {s_in['nume']}: începe la {pozitie} în șirul lipit, dar reteta.json S260 b spune "
                        f"{s_p['inceput']} (graniță diferită)")
        h_sursa = hashlib.sha256()
        local = 0
        for b in index["bucati"]:
            cale = dosar / b["fisier"]
            n = int(b["simboluri"])
            if int(b["inceput"]) != local:
                raise Refuz(f"sursa {s_in['nume']}: {b['fisier']} începe la {b['inceput']}, nu la {local}")
            if not cale.is_file() or cale.stat().st_size != 2 * n:
                raise Refuz(f"sursa {s_in['nume']}: {b['fisier']} lipsește sau are altă mărime decât {n} × 2")
            h = hashlib.sha256()
            with cale.open("rb") as f:
                for bloc in iter(lambda: f.read(BLOC), b""):
                    h.update(bloc)
                    h_sursa.update(bloc)
                    tot.update(bloc)
            if h.hexdigest() != b["sha256"]:
                raise Refuz(f"sursa {s_in['nume']}: {b['fisier']} are altă sumă decât indexul ei")
            lista.append({"sursa": s_in["nume"], "cale": cale, "inceput": pozitie + local, "simboluri": n,
                          "sha256": b["sha256"]})
            local += n
        if local != int(index["simboluri_total"]) or local != int(s_p["simboluri"]):
            raise Refuz(f"sursa {s_in['nume']}: {local} simboluri în bucăți, indexul / rețeta spun altceva")
        if h_sursa.hexdigest() != index.get("sha256_tot") or h_sursa.hexdigest() != s_p.get("sha256_tot"):
            raise Refuz(f"sursa {s_in['nume']}: sha256_tot refăcut ≠ indexul / reteta.json S260 b")
        pozitie += local
        if pozitie != int(s_p["sfarsit"]):
            raise Refuz(f"sursa {s_in['nume']}: se termină la {pozitie}, reteta.json S260 b spune {s_p['sfarsit']}")
    if pozitie != total or pozitie != int(surse_p[-1]["sfarsit"]):
        raise Refuz(f"totalul șirului lipit e {pozitie}, nu {total} (sau ≠ sfârșitul ultimei surse)")
    return lista, tot.hexdigest()


def _simboluri_lista(lista: list[dict[str, Any]], inceput: int, n: int) -> np.ndarray:
    """Ca `_simboluri`, dar pe lista din `_bucati_surse` (căile bucăților din dosarele surselor)."""
    out = []
    for b in lista:
        a, z = int(b["inceput"]), int(b["inceput"]) + int(b["simboluri"])
        if z <= inceput or a >= inceput + n:
            continue
        m = np.memmap(b["cale"], dtype="<i2", mode="r")
        lo, hi = max(inceput, a) - a, min(inceput + n, z) - a
        out.append(np.array(m[lo:hi], dtype=np.int64))
        del m
    return np.concatenate(out)


def verifica_start_kgr(cale: Path, marime: dict[str, int], context: int, k: int, lot: int, adunare: int,
                       tokenizer: Path, parametri: int | None, sir_pentru_lot: Any,
                       pierdere: tuple[float, float]) -> dict[str, Any]:
    """S267: verifică un start învățat, fără să-l schimbe. `sir_pentru_lot(n)` dă 2 rânduri de n simboluri.
    Refuză (Refuz) la formă greșită, alt număr de parametri, nefinite, încărcare nestrictă sau pierdere în afara
    intervalului."""
    chei, tensori = eg.citeste(cale)
    forma = {c: chei.get(c) for c in ("arhitectura", "fel", "n_straturi", "n_capete", "n_emb", "context", "vocabular")}
    cerut = {"arhitectura": "kronos_gpt", "fel": "f32", **marime, "context": int(context), "vocabular": 16384}
    if forma != cerut:
        raise Refuz(f"--start-kgr: forma {forma}, nu {cerut}")
    n_par = sum(int(np.asarray(t).size) for t in tensori.values())
    p_cerut = parametri if parametri is not None else parametri_asteptati(
        marime["n_straturi"], marime["n_emb"], int(context), 16384)
    if n_par != p_cerut:
        raise Refuz(f"--start-kgr: {n_par} parametri, nu {p_cerut}")
    nefinite = sum(int((~np.isfinite(np.asarray(t, dtype=np.float32))).sum()) for t in tensori.values())
    if nefinite:
        raise Refuz(f"--start-kgr: {nefinite} numere nefinite")
    del tensori
    salvat = kmp.kgr1_in_salvat(cale)
    s = salvat["setari"]
    if {c: s.get(c) for c in ("n_straturi", "n_capete", "n_emb", "context")} != {**marime, "context": int(context)}:
        raise Refuz(f"--start-kgr: kronos.setari {s} nu are forma cerută")
    setari = setari_start(marime, context, k, lot, adunare, tokenizer, 0)
    model = construieste_start(setari)
    try:
        model.retea.load_state_dict(salvat["stare"], strict=True)
    except Exception as e:  # noqa: BLE001
        raise Refuz(f"--start-kgr: nu se încarcă strict: {type(e).__name__}: {e}") from e
    model.retea.eval()
    sir = torch.from_numpy(np.stack(sir_pentru_lot(int(context) + 1)))
    with torch.no_grad():
        p = float(model.pierdere_simboluri(sir[:, :-1], sir[:, 1:]))
    if not (math.isfinite(p) and pierdere[0] <= p <= pierdere[1]):
        raise Refuz(f"--start-kgr: pierderea pe 1 lot de 2 × {context} e {p}, nu în [{pierdere[0]}, {pierdere[1]}]")
    return {"forma": forma, "parametri": n_par, "nefinite": 0, "pierdere_2x_context": p,
            "kronos_setari": s}


def _leaga(sursa: Path, tinta: Path) -> str:
    try:
        os.link(sursa, tinta)
        return "legat"
    except OSError:
        shutil.copyfile(sursa, tinta)
        return "copiat"


# --- fa ---------------------------------------------------------------------------------------------------------------

def fa(pachet: str | Path, reteta: str | Path, tokenizer: str | Path, samanta: int, iesire: str | Path,
       marime: dict[str, int] | None = None, total: int = TOTAL, ferestre_sha: str | None = FERESTRE_SHA,
       start_kgr: str | Path | None = None, pierdere_start: tuple[float, float] = PIERDERE_INVATAT,
       parametri: int | None = PARAMETRI) -> dict:
    marime = dict(marime or MARIME)
    pachet, iesire, tokenizer = _cale(pachet), _cale(iesire), _cale(tokenizer)
    start_kgr = None if start_kgr is None else _cale(start_kgr)
    if start_kgr is not None and marime != MARIME and parametri == PARAMETRI:
        parametri = None  # alt model decât 16 × 768: parametrii din formulă
    if iesire.exists():
        raise Refuz(f"{iesire} există deja: nu scriu peste el")
    reteta_in = _json(_cale(reteta))
    reteta_p = _json(pachet / "reteta.json")
    sume_p = dict(reversed(r.split("  ", 1)) for r in (pachet / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
    for f in ("FORMAT.md", "ferestre.bin", "reteta.json"):
        if _sha(pachet / f) != sume_p.get(f):
            raise Refuz(f"pachetul S260 b: {f} nu mai are suma din SHA256SUMS lui")
    if ferestre_sha is not None and sume_p.get("ferestre.bin") != ferestre_sha:
        raise Refuz(f"ferestre.bin S260 b are altă sumă decât {ferestre_sha[:16]}…")
    sha_tok = _sha(tokenizer)

    lista, sha_tot = _bucati_surse(reteta_in, reteta_p, sha_tok, total)

    # startul, înainte de orice scriere pe disc (dacă pică, nu rămâne nimic pe jumătate)
    setari = setari_start(marime, reteta_p["context"], reteta_p["k"], reteta_p["lot"], reteta_p["adunare"], tokenizer,
                          samanta)
    start_info = None
    if start_kgr is None:
        model = construieste_start(setari)
        parametri = sum(t.numel() for t in model.retea.parameters())
        salvat = po.salvat_din_model(model)
        nefinite = sum(int((~torch.isfinite(t)).sum()) for t in salvat["stare"].values())
        if nefinite:
            raise Refuz(f"startul are {nefinite} numere nefinite")
        kronos_setari = salvat["setari"]
    else:
        if not start_kgr.is_file():
            raise Refuz(f"--start-kgr: {start_kgr} nu există")
        poz = po.citeste_ferestre(pachet / "ferestre.bin")["inceputuri"][:2]
        start_info = verifica_start_kgr(
            start_kgr, marime, reteta_p["context"], reteta_p["k"], reteta_p["lot"], reteta_p["adunare"], tokenizer,
            parametri, lambda n: [_simboluri_lista(lista, int(p), n) for p in poz], pierdere_start)
        start_info["sha256"] = _sha(start_kgr)
        parametri = start_info["parametri"]
        kronos_setari = start_info["kronos_setari"]

    iesire.mkdir(parents=True)
    legare = {"legat": 0, "copiat": 0}
    bucati = []
    for i, b in enumerate(lista):
        legare[_leaga(b["cale"], iesire / nume_bucata(i))] += 1
        bucati.append({"fisier": nume_bucata(i), "inceput": b["inceput"], "simboluri": b["simboluri"],
                       "sha256": b["sha256"]})
    index = {"versiune": 1, "tip": "int16", "ordine_octeti": "little", "partial": False, "simboluri_total": total,
             "sha256_tot": sha_tot, "bucati": bucati}
    (iesire / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    if start_kgr is None:
        kmp.salvat_in_kgr1(salvat, iesire / "start_f32.kgr",
                           sursa=f"S263 pachet_linia_noua_os: pasul 0, de la zero, cpu, samanta {samanta}")
    else:
        shutil.copyfile(start_kgr, iesire / "start_f32.kgr")
        if _sha(iesire / "start_f32.kgr") != start_info["sha256"]:
            raise Refuz(f"start_f32.kgr: copia are altă sumă decât {start_kgr} (dosarul {iesire} rămâne de văzut)")
    shutil.copyfile(pachet / "ferestre.bin", iesire / "ferestre.bin")
    shutil.copyfile(pachet / "FORMAT.md", iesire / "FORMAT.md")

    sume = {b["fisier"]: b["sha256"] for b in bucati}
    sume["ferestre.bin"] = sume_p["ferestre.bin"]
    sume["FORMAT.md"] = sume_p["FORMAT.md"]
    sume["index.json"] = _sha(iesire / "index.json")
    sume["start_f32.kgr"] = _sha(iesire / "start_f32.kgr")
    for f in ("ferestre.bin", "FORMAT.md"):
        if _sha(iesire / f) != sume[f]:
            raise Refuz(f"{f}: copia are altă sumă (dosarul {iesire} rămâne de văzut)")
    r = dict(reteta_p)
    r["sir"] = {"simboluri_total": total, "sha256_tot": sha_tot}
    if start_kgr is None:
        r["start"] = {"init_pe": "cpu", "samanta": int(samanta), "de_la_zero": True}
    else:
        r["start"] = {"init_pe": "fisier", "de_la_zero": False, "din": start_kgr.name, "sha256": start_info["sha256"]}
    r["sha256"] = {f: sume[f] for f in sorted(sume)}
    (iesire / "reteta.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    sume["reteta.json"] = _sha(iesire / "reteta.json")
    (iesire / "SHA256SUMS").write_text("".join(f"{sume[f]}  {f}\n" for f in sorted(sume)), encoding="utf-8")
    octeti = sum(p.stat().st_size for p in iesire.iterdir())
    extra = {} if start_info is None else {"start_kgr": {k: v for k, v in start_info.items() if k != "kronos_setari"}}
    return {"iesire": iesire.as_posix(), "fisiere": len(list(iesire.iterdir())), "octeti": octeti,
            "bucati": len(bucati), "legare": legare, "simboluri_total": total, "sha256_tot": sha_tot,
            "parametri": parametri, "setari_start": {k: v for k, v in setari.items() if k != "cale_tokenizer"},
            "kronos_setari": kronos_setari, **extra,
            "sha256": {f: sume[f] for f in ("start_f32.kgr", "index.json", "reteta.json", "ferestre.bin",
                                             "FORMAT.md")},
            "sha256_SHA256SUMS": _sha(iesire / "SHA256SUMS")}


# --- verifica ---------------------------------------------------------------------------------------------------------

def _simboluri(dosar: Path, bucati: list[dict[str, Any]], inceput: int, n: int) -> np.ndarray:
    """n simboluri de la poziția `inceput` a șirului lipit (pot trece peste o graniță de bucată)."""
    out = []
    for b in bucati:
        a, z = int(b["inceput"]), int(b["inceput"]) + int(b["simboluri"])
        if z <= inceput or a >= inceput + n:
            continue
        m = np.memmap(dosar / b["fisier"], dtype="<i2", mode="r")
        lo, hi = max(inceput, a) - a, min(inceput + n, z) - a
        out.append(np.array(m[lo:hi], dtype=np.int64))
        del m
    return np.concatenate(out)


def verifica(pachet: str | Path, reteta: str | Path, tokenizer: str | Path = TOKENIZER,
             marime: dict[str, int] | None = None, total: int = TOTAL, parametri: int | None = PARAMETRI,
             ferestre_sha: str | None = FERESTRE_SHA, samanta: int | None = 20261231,
             pachet_s260b: str | Path | None = PACHET_S260B,
             pierdere_start: tuple[float, float] = (PIERDERE_MIN, PIERDERE_MAX)) -> dict[str, Any]:
    marime = dict(marime or MARIME)
    p_min, p_max = float(pierdere_start[0]), float(pierdere_start[1])
    pachet = _cale(pachet)
    probleme: list[str] = []
    rez: dict[str, Any] = {"pachet": pachet.as_posix()}

    intrari = sorted(pachet.iterdir())
    subdosare = [p.name for p in intrari if p.is_dir()]
    if subdosare:
        probleme.append(f"subdosare: {subdosare}")
    fisiere = sorted(p.name for p in intrari if p.is_file())
    rez["fisiere"] = len(fisiere)
    rez["octeti"] = sum((pachet / f).stat().st_size for f in fisiere)

    # SHA256SUMS = exact fișierele dosarului (fără el)
    sume: dict[str, str] = {}
    for r in (pachet / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        s, f = r.split("  ", 1)
        sume[f] = s
    if sorted(sume) != [f for f in fisiere if f != "SHA256SUMS"]:
        probleme.append("SHA256SUMS nu are exact fișierele dosarului")

    index = _json(pachet / "index.json")
    r = _json(pachet / "reteta.json")
    bucati = index.get("bucati", [])
    if (index.get("versiune"), index.get("tip"), index.get("ordine_octeti"), index.get("partial")) != \
            (1, "int16", "little", False):
        probleme.append("index.json: antetul nu e versiunea 1 / int16 / little / partial false")
    surse = r["surse"]
    inceputuri_surse = {int(s["inceput"]): i for i, s in enumerate(surse)}
    granite_ok = all(int(surse[i]["sfarsit"]) == int(surse[i + 1]["inceput"]) for i in range(len(surse) - 1)) and \
        int(surse[0]["inceput"]) == 0 and int(surse[-1]["sfarsit"]) == total

    # o singură citire a fiecărui fișier: suma lui, sha256_tot al șirului, sha256_tot pe sursă
    calc: dict[str, str] = {}
    tot = hashlib.sha256()
    h_sursa = None
    surse_sha: list[str] = []
    pozitie = 0
    for i, b in enumerate(bucati):
        cale = pachet / b["fisier"]
        n = int(b["simboluri"])
        if b["fisier"] != nume_bucata(i):
            probleme.append(f"bucata {i}: numele {b['fisier']} nu e {nume_bucata(i)}")
        if int(b["inceput"]) != pozitie:
            probleme.append(f"{b['fisier']}: începe la {b['inceput']}, nu la {pozitie} (gaură)")
        if pozitie in inceputuri_surse:
            if h_sursa is not None:
                surse_sha.append(h_sursa.hexdigest())
            h_sursa = hashlib.sha256()
        elif h_sursa is None:
            probleme.append("prima bucată nu începe la granița primei surse")
            h_sursa = hashlib.sha256()
        if not cale.is_file():
            probleme.append(f"{b['fisier']} lipsește")
            pozitie += n
            continue
        if cale.stat().st_size != 2 * n:
            probleme.append(f"{b['fisier']}: {cale.stat().st_size} octeți, nu {2 * n}")
        h = hashlib.sha256()
        with cale.open("rb") as f:
            for bloc in iter(lambda: f.read(BLOC), b""):
                h.update(bloc)
                tot.update(bloc)
                h_sursa.update(bloc)
        calc[b["fisier"]] = h.hexdigest()
        if calc[b["fisier"]] != b["sha256"]:
            probleme.append(f"{b['fisier']}: suma ≠ index.json")
        pozitie += n
    if h_sursa is not None:
        surse_sha.append(h_sursa.hexdigest())
    for f in fisiere:
        if f not in calc and f != "SHA256SUMS":
            calc[f] = _sha(pachet / f)
    rau = sorted(f for f in sume if calc.get(f) != sume[f])
    rez["sume_ok"] = f"{len(sume) - len(rau)} / {len(sume)}"
    if rau:
        probleme.append(f"sume greșite: {rau[:10]}")
    rez["bucati"] = len(bucati)
    rez["simboluri_total"] = pozitie
    rez["sha256_tot"] = tot.hexdigest()
    if pozitie != total or int(index.get("simboluri_total", -1)) != total:
        probleme.append(f"șirul are {pozitie} simboluri (index: {index.get('simboluri_total')}), nu {total}")
    if tot.hexdigest() != index.get("sha256_tot"):
        probleme.append("sha256_tot refăcut ≠ index.json")
    if not granite_ok:
        probleme.append("granițele surselor din reteta.json nu sunt la rând, de la 0 la total")
    bucati_inceputuri = {int(b["inceput"]) for b in bucati}
    if not all(int(s["inceput"]) in bucati_inceputuri for s in surse):
        probleme.append("o sursă nu începe la începutul unei bucăți")
    if surse_sha != [s.get("sha256_tot") for s in surse]:
        probleme.append("sha256_tot pe sursă (din bucățile pachetului) ≠ reteta.json")
    rez["surse_sha_ok"] = surse_sha == [s.get("sha256_tot") for s in surse]

    # rețeta: numele din rețeta de intrare; blocurile noi; sumele; restul = S260 b
    reteta_in = _json(_cale(reteta))
    if [s["nume"] for s in reteta_in["surse"]] != [s["nume"] for s in surse]:
        probleme.append("sursele din reteta.json ≠ rețeta de intrare (nume / ordine)")
    if r.get("sir") != {"simboluri_total": total, "sha256_tot": index.get("sha256_tot")}:
        probleme.append("reteta.json: blocul `sir` ≠ index.json")
    start_cerut = {"init_pe": "cpu", "samanta": samanta, "de_la_zero": True}
    st = r.get("start") if isinstance(r.get("start"), dict) else {}
    if st.get("init_pe") == "fisier":  # S267: start învățat, copiat la octet
        if not (set(st) == {"init_pe", "de_la_zero", "din", "sha256"} and st["de_la_zero"] is False
                and isinstance(st["din"], str) and st["sha256"] == calc.get("start_f32.kgr")):
            probleme.append(f"reteta.json: blocul `start` (din fișier) e {st}, start_f32.kgr are "
                            f"{calc.get('start_f32.kgr')}")
    elif samanta is not None and r.get("start") != start_cerut:
        probleme.append(f"reteta.json: blocul `start` e {r.get('start')}")
    asteptat_sha = {f: calc[f] for f in fisiere if f not in ("reteta.json", "SHA256SUMS")}
    if r.get("sha256") != asteptat_sha:
        probleme.append("reteta.json: câmpul `sha256` ≠ sumele fișierelor pachetului")
    if pachet_s260b is not None:
        vechi = _json(_cale(pachet_s260b) / "reteta.json")
        sarite = {"sha256", "sir", "start"} | (set(CHEI_OS) if "argumente" in r else set())  # S264: forma OS
        dif = sorted(k for k in set(vechi) | set(r) if k not in sarite and vechi.get(k) != r.get(k))
        rez["chei_diferite_de_S260b"] = dif
        if dif:
            probleme.append(f"reteta.json: chei schimbate față de S260 b: {dif}")

    # ferestrele
    rez["ferestre_sha"] = calc.get("ferestre.bin")
    if ferestre_sha is not None and calc.get("ferestre.bin") != ferestre_sha:
        probleme.append("ferestre.bin nu are suma așteptată")
    fe = po.citeste_ferestre(pachet / "ferestre.bin")
    lung = int(fe["context"]) + int(fe["k"])
    poz, gr = fe["inceputuri"], fe["grupa"].astype(np.int64)
    if fe["grupe"] != [s["nume"] for s in surse]:
        probleme.append("grupele din ferestre.bin ≠ sursele din reteta.json")
    lo = np.array([int(s["inceput"]) for s in surse] + [0], dtype=np.int64)
    hi = np.array([int(s["sfarsit"]) for s in surse] + [0], dtype=np.int64)
    gr_ok = np.where(gr < len(surse), gr, len(surse))
    afara_sir = int(((poz < 0) | (poz > total - lung)).sum())
    afara_sursa = int(((gr >= len(surse)) | (poz < lo[gr_ok]) | (poz + lung > hi[gr_ok])).sum())
    rez["ferestre"] = {"numar": int(len(poz)), "lungime": lung, "afara_din_sir": afara_sir,
                       "peste_granita_sursei": afara_sursa}
    if afara_sir or afara_sursa:
        probleme.append(f"ferestre: {afara_sir} afară din șir, {afara_sursa} peste granița sursei")

    # startul
    chei, tensori = eg.citeste(pachet / "start_f32.kgr")
    vocab = int(chei.get("vocabular", -1))
    forma = {k: chei.get(k) for k in ("arhitectura", "fel", "n_straturi", "n_capete", "n_emb", "context", "vocabular")}
    rez["start"] = dict(forma)
    cerut = {"arhitectura": "kronos_gpt", "fel": "f32", **marime, "context": int(r["context"]), "vocabular": 16384}
    if forma != cerut:
        probleme.append(f"start_f32.kgr: forma {forma}, nu {cerut}")
    for k in ("sursa", "kronos.setari", "kronos.vocabular", "kronos.ordine"):
        if k not in chei:
            probleme.append(f"start_f32.kgr: lipsește cheia {k}")
    n_par = sum(int(np.asarray(t).size) for t in tensori.values())
    nefinite = sum(int((~np.isfinite(np.asarray(t, dtype=np.float32))).sum()) for t in tensori.values())
    rez["start"].update({"parametri": n_par, "nefinite": nefinite})
    p_cerut = parametri if parametri is not None else parametri_asteptati(
        marime["n_straturi"], marime["n_emb"], int(r["context"]), vocab)
    if n_par != p_cerut:
        probleme.append(f"start_f32.kgr: {n_par} parametri, nu {p_cerut}")
    if nefinite:
        probleme.append(f"start_f32.kgr: {nefinite} numere nefinite")
    try:
        salvat = kmp.kgr1_in_salvat(pachet / "start_f32.kgr")
        s = salvat["setari"]
        setari = setari_start({k: s[k] for k in ("n_straturi", "n_capete", "n_emb")}, s["context"], r["k"], r["lot"],
                              r["adunare"], _cale(tokenizer), samanta or 0)
        model = construieste_start(setari)
        model.retea.load_state_dict(salvat["stare"], strict=True)
        model.retea.eval()
        ctx = int(s["context"])
        rand = [_simboluri(pachet, bucati, int(p), ctx + 1) for p in poz[:2]]
        sir = torch.from_numpy(np.stack(rand))
        with torch.no_grad():
            pierdere = float(model.pierdere_simboluri(sir[:, :-1], sir[:, 1:]))
        rez["start"]["pierdere_2x_context"] = pierdere
        rez["start"]["ln_V"] = math.log(vocab)
        if not (math.isfinite(pierdere) and p_min <= pierdere <= p_max):
            probleme.append(f"pierderea startului {pierdere} nu e în [{p_min}, {p_max}]")
    except Exception as e:  # noqa: BLE001 — orice eroare la încărcare e o problemă de raportat
        probleme.append(f"startul nu se încarcă înapoi: {type(e).__name__}: {e}")

    rez["probleme"] = probleme
    rez["ok"] = not probleme
    return rez


# --- S264: reteta.json în forma citită de OS ----------------------------------------------------------------------------
# OS-ul (`cyber-universe` `pachet_kronos/src/noapte.rs` `verifica_reteta`, `reteta.rs`, commit 0b8b984c) cere în
# `reteta.json`: `argumente`, `comanda_windows`, `setari_model`, `faze`, `ferestre` (ca `pachet_os.py` r. 275–299), plus
# `sha256` și `sir` (S263). `reteta-os` face un dosar NOU cu fișierele S263 legate tare + `reteta.json` nou + `SHA256SUMS`
# nou; S263 rămâne neatins. `verifica --os` reface în Python verificările OS-ului.

SHA_S263 = "21d0ba8330a15544691ece2507cb7421c9a2b88bbb4b9d4b2253bad7f3ccddd7"  # SHA256SUMS al pachetului S263
SHA_B = "3e072b3a729c4f91741bda1c89c934167c78d28b2f79c43ab367d002852b9b6b"  # reteta.json a brațului B (S232)
RATA_B = 0.0006
FORMA_B = {"straturi": 16, "capete": 12, "n_emb": 768, "context": 512}  # ce trebuie să aibă B (doar verificat)
# Ceasul liniei noi (ciorna pre-înregistrării §14): aceleași proporții ca A / B (încălzirea 5 %, răcirea 25 %, faza pe
# bucăți 40 % din buget); lot / adunare / K / rețeta = cele ale pachetului (antetul ferestre.bin).
SCHIMBARI_OS = {"samanta": 20261231, "lot": 6, "adunare": 4, "k": 4, "reteta": 1, "minute": 625.0,
                "minute_bucati": 250.0, "incalzire_minute": 31.25, "racire_minute": 156.25, "amestec": None,
                "iesire": "lucru/linia_noua_16x768"}
NOTA_OS = ("linia nouă 16 × 768 de la zero: datele = index.json + ferestre.bin ale pachetului; harta și amestecul din "
           "argumente nu se folosesc; ceasul: ciorna §14")
DIN_RULARE_OS = "linia nouă, de la zero (nicio rulare)"
CE_ESTE_OS = "S264: rețeta liniei noi 16 × 768 în forma citită de OS"
# Cuvintele de comandă pe care le știe OS-ul (S264, din `reteta.rs`).
CUVINTE_OS = {"--reteta", "--minute", "--k", "--minute-bucati", "--straturi", "--capete", "--n-emb", "--context", "--lot",
              "--adunare", "--rata", "--incalzire-minute", "--racire-minute", "--secunde-intre-randuri", "--iesire",
              "--harta", "--amestec", "--samanta", "--dispozitiv", "--memorie-max-gb", "--martori", "--fara-r1",
              "--fara-examene"}
# Cheile pe care `reteta-os` le scrie / rescrie; `verifica` (vechi) nu le mai cere egale cu S260 b când rețeta e în forma OS.
CHEI_OS = ("ce_este", "din_rulare", "argumente", "comanda_windows", "setari_model", "optimizator", "precizie", "faze",
           "la_sfarsit", "ferestre", "nota_os")
# Proiecția pașilor (CALCUL, vitezele PF-4): ms / pas pe bucăți și pe simboluri.
MS_PAS_BUCATI, MS_PAS_SIMBOLURI = 114.7, 349.1


def _implicite_ld() -> dict[str, Any]:
    from unelte import laborator_date as ld

    return vars(ld.parser().parse_args(["--reteta", "0", "--iesire", "x"]))


def _sume_fisier(cale: Path) -> dict[str, str]:
    return {f: s for s, f in (r.split("  ", 1) for r in cale.read_text(encoding="utf-8").splitlines() if r)}


def campuri_os(argumente: dict[str, Any], antet: dict[str, Any]) -> dict[str, Any]:
    """`comanda_windows`, `setari_model`, `optimizator`, `precizie`, `faze`, `la_sfarsit`, `ferestre` — exact ca
    `pachet_os.main` (r. 279–296), din argumente și din `ferestre.bin` citit (`po.citeste_ferestre`)."""
    from unelte import laborator_trepte as lt

    a = argparse.Namespace(**argumente)
    setari = lt.setari_model(a)
    grupe = antet["grupa"]
    return {
        "comanda_windows": "python -X utf8 unelte/laborator_date.py " + " ".join(po._argv_din(a)),
        "setari_model": {**setari, "cale_tokenizer": lt.TOKENIZER, "dispozitiv": a.dispozitiv},
        "optimizator": {"fel": "AdamW", "beta1": 0.9, "beta2": 0.999, "eps": 1e-8, "scaderea_greutatilor": 0.1,
                        "taierea_gradientului": 1.0, "rata_varf": a.rata,
                        "rata_dupa_ceas": "încălzire liniară în incalzire_secunde, constantă, răcire liniară la 0 în "
                                          "ultimele racire_secunde ale bugetului (ModelTrepte.rata_dupa_ceas)",
                        "pierderea_pe_pas": "media celor `adunare` loturi (pierderea ÷ adunare, gradientele adunate)"},
        "precizie": "bf16 cu autocast pe placă (dacă torch.cuda.is_bf16_supported()), greutățile și AdamW în float32",
        "faze": {"buget_secunde": a.minute * 60.0, "bucati_secunde": setari["minute_bucati"] * 60.0,
                 "k_bucata": setari["k_bucata"],
                 "lungime_fereastra_bucati": int(setari["context"]) + int(setari["k_bucata"]),
                 "lungime_fereastra_simboluri": int(setari["context"]) + 1,
                 "nota": "faza după ceas; începuturile ferestrelor sunt aceleași în ambele faze"},
        "la_sfarsit": {"examene": not a.fara_examene, "r1": not a.fara_r1, "martori": a.martori,
                       "ce": "laborator_trepte.examene (română curat, examen_bpb) + martori_date.masoara_model"},
        "ferestre": {"fisier": "ferestre.bin", "pasi": int(antet["pasi"]), "ferestre": int(len(grupe)),
                     "pe_grupe": {g: int((grupe == i).sum()) for i, g in enumerate(antet["grupe"])}},
    }


def proiectie(minute: float, minute_bucati: float, pasi: int) -> dict[str, Any]:
    pb = round(minute_bucati * 60.0 / (MS_PAS_BUCATI / 1000.0))
    ps = round((minute - minute_bucati) * 60.0 / (MS_PAS_SIMBOLURI / 1000.0))
    return {"ms_pe_pas_bucati": MS_PAS_BUCATI, "ms_pe_pas_simboluri": MS_PAS_SIMBOLURI, "pasi_bucati": pb,
            "pasi_simboluri": ps, "pasi_total": pb + ps, "pasi_ferestre_bin": int(pasi),
            "procent": round(100.0 * (pb + ps) / pasi, 1), "incape": pb + ps <= pasi}


def reteta_os(pachet: str | Path, reteta_b: str | Path, iesire: str | Path, sha_pachet: str | None = SHA_S263,
              sha_b: str | None = SHA_B, rata: float = RATA_B, forma_b: dict[str, int] | None = None,
              schimbari: dict[str, Any] | None = None, texte: dict[str, str] | None = None) -> dict[str, Any]:
    forma_b = dict(FORMA_B if forma_b is None else forma_b)
    schimbari = dict(SCHIMBARI_OS if schimbari is None else schimbari)
    texte = {"ce_este": CE_ESTE_OS, "din_rulare": DIN_RULARE_OS, "nota_os": NOTA_OS, **(texte or {})}
    if set(texte) != {"ce_este", "din_rulare", "nota_os"}:
        raise Refuz(f"texte: doar ce_este / din_rulare / nota_os, nu {sorted(texte)}")
    pachet, reteta_b, iesire = _cale(pachet), _cale(reteta_b), _cale(iesire)
    if iesire.exists():
        raise Refuz(f"{iesire} există deja: nu scriu peste el")
    # 0. pachetul S263 neschimbat (SHA256SUMS lui și fiecare fișier) și rețeta B
    if sha_pachet is not None and _sha(pachet / "SHA256SUMS") != sha_pachet:
        raise Refuz(f"SHA256SUMS al pachetului nu e {sha_pachet[:8]}…: pachetul S263 s-a schimbat")
    sume_p = _sume_fisier(pachet / "SHA256SUMS")
    fisiere = sorted(p.name for p in pachet.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    if [p.name for p in pachet.iterdir() if p.is_dir()] or sorted(sume_p) != fisiere:
        raise Refuz("pachetul S263: SHA256SUMS nu are exact fișierele dosarului (sau are subdosare)")
    rele = [f for f in fisiere if _sha(pachet / f) != sume_p[f]]
    if rele:
        raise Refuz(f"pachetul S263: sume schimbate la {rele[:5]}")
    if sha_b is not None and _sha(reteta_b) != sha_b:
        raise Refuz(f"reteta.json B nu are suma {sha_b[:8]}…")
    b = _json(reteta_b)
    arg_b = b.get("argumente")
    if not isinstance(arg_b, dict):
        raise Refuz("reteta.json B n-are `argumente`")
    if float(arg_b.get("rata", -1)) != float(rata):
        raise Refuz(f"rata din B e {arg_b.get('rata')}, nu {rata}: mă opresc")
    for k, v in forma_b.items():
        if arg_b.get(k) != v:
            raise Refuz(f"B are {k} = {arg_b.get(k)}, nu {v}")

    # 1. argumentele: cheile parserului, în ordinea lui; valorile din B, cu schimbările liniei noi
    implicite = _implicite_ld()
    lipsa = sorted(set(implicite) - set(arg_b))
    if lipsa:
        raise Refuz(f"argumentele lui B n-au cheile {lipsa}")
    noi = {**schimbari, "harta": implicite["harta"]}
    argumente = {k: (noi[k] if k in noi else arg_b[k]) for k in implicite}
    for k in ("minute", "minute_bucati", "incalzire_minute", "racire_minute"):
        argumente[k] = float(argumente[k])
    lista_schimbari = [{"cheie": k, "B": arg_b.get(k), "nou": argumente[k]} for k in implicite
                       if arg_b.get(k) != argumente[k]]
    if argumente["reteta"] != 1:  # S268: noaptea OS-ului (--faza-bucati) primește doar rețeta 1
        raise Refuz(f"rețeta {argumente['reteta']}: noaptea (--faza-bucati) cere rețeta 1")
    if not float(argumente["minute_bucati"]) > 0:
        raise Refuz("rețeta 1 cere minute_bucati > 0")
    if not (2 <= int(argumente["k"]) <= 4) or int(argumente["context"]) % int(argumente["k"]):
        raise Refuz("rețeta 1 cere K de la 2 la 4 care împarte contextul")
    if argumente["amestec_2"] is not None or argumente["minut_schimb"] is not None or argumente["ferestre_trepte"]:
        raise Refuz("amestec_2 / minut_schimb / ferestre_trepte trebuie să lipsească")

    antet = po.citeste_ferestre(pachet / "ferestre.bin")
    for k_antet, k_arg in (("adunare", "adunare"), ("lot", "lot"), ("context", "context"), ("k", "k")):
        if int(antet[k_antet]) != int(argumente[k_arg]):
            raise Refuz(f"ferestre.bin are {k_antet} = {antet[k_antet]}, argumentele {argumente[k_arg]}")

    r = dict(_json(pachet / "reteta.json"))
    for k in ("sha256", "sir"):
        if k not in r:
            raise Refuz(f"reteta.json S263 n-are `{k}`")
    r.update({"ce_este": texte["ce_este"], "din_rulare": texte["din_rulare"], "argumente": argumente,
              **campuri_os(argumente, antet), "nota_os": texte["nota_os"]})

    # 2. dosarul nou: fișierele S263 legate tare, reteta.json nou, SHA256SUMS nou
    iesire.mkdir(parents=True)
    legare = {"legat": 0, "copiat": 0}
    for f in fisiere:
        if f != "reteta.json":
            legare[_leaga(pachet / f, iesire / f)] += 1
    (iesire / "reteta.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    sume = {f: sume_p[f] for f in fisiere if f != "reteta.json"}
    sume["reteta.json"] = _sha(iesire / "reteta.json")
    (iesire / "SHA256SUMS").write_text("".join(f"{sume[f]}  {f}\n" for f in sorted(sume)), encoding="utf-8")
    return {"iesire": iesire.as_posix(), "fisiere": len(list(iesire.iterdir())), "legare": legare,
            "schimbari_fata_de_B": lista_schimbari, "comanda_windows": r["comanda_windows"], "faze": r["faze"],
            "ferestre": r["ferestre"], "setari_model": r["setari_model"],
            "sha256_reteta": sume["reteta.json"], "sha256_SHA256SUMS": _sha(iesire / "SHA256SUMS"),
            "proiectie": proiectie(argumente["minute"], argumente["minute_bucati"], antet["pasi"])}


def _egal(x: Any, y: Any) -> bool:
    try:
        return float(x) == float(y)
    except (TypeError, ValueError):
        return False


def reguli_noapte(r: dict[str, Any], a: dict[str, Any], antet: dict[str, Any]) -> list[str]:
    """S268: regulile lui `noapte::verifica` (OS, cc24ac5) care lipseau, (c)–(i), citite direct din argumente
    (nu din ce reface `campuri_os`, care la rețeta 0 pune singur k_bucata 1)."""
    p: list[str] = []
    k, ctx = a.get("k"), a.get("context")
    fz = r.get("faze") if isinstance(r.get("faze"), dict) else {}
    sm = r.get("setari_model") if isinstance(r.get("setari_model"), dict) else {}
    if fz.get("k_bucata") != k:  # (c)
        p.append(f"faze.k_bucata = {fz.get('k_bucata')} ≠ argumente.k = {k}")
    if not _egal(fz.get("bucati_secunde"), (a.get("minute_bucati") or 0) * 60.0):  # (d)
        p.append(f"faze.bucati_secunde = {fz.get('bucati_secunde')} ≠ minute_bucati × 60")
    if not _egal(fz.get("buget_secunde"), (a.get("minute") or 0) * 60.0):  # (e)
        p.append(f"faze.buget_secunde = {fz.get('buget_secunde')} ≠ minute × 60")
    if isinstance(k, int) and isinstance(ctx, int):  # (f)
        if fz.get("lungime_fereastra_bucati") != ctx + k:
            p.append(f"faze.lungime_fereastra_bucati = {fz.get('lungime_fereastra_bucati')} ≠ context + K = {ctx + k}")
        if "lungime_fereastra_simboluri" in fz and fz["lungime_fereastra_simboluri"] != ctx + 1:
            p.append(f"faze.lungime_fereastra_simboluri = {fz['lungime_fereastra_simboluri']} ≠ context + 1")
    if int(antet["k"]) != k:  # (g)
        p.append(f"ferestre.bin: K = {antet['k']} în antet ≠ argumente.k = {k}")
    cmd = r.get("comanda_windows")  # (h)
    if isinstance(cmd, str):
        w = cmd.split()
        val = dict(zip(w, w[1:]))
        if val.get("--reteta") == "1":
            try:
                ok = float(val.get("--minute-bucati", "x")) > 0
            except ValueError:
                ok = False
            if not ok:
                p.append("comanda_windows: --reteta 1 fără --minute-bucati > 0")
    if sm.get("k_bucata") != k:  # (i)
        p.append(f"setari_model.k_bucata = {sm.get('k_bucata')} ≠ K-ul rețetei {k}")
    if not _egal(sm.get("minute_bucati"), a.get("minute_bucati")):
        p.append(f"setari_model.minute_bucati = {sm.get('minute_bucati')} ≠ argumente.minute_bucati "
                 f"{a.get('minute_bucati')}")
    return p


def verifica_os(pachet: str | Path) -> dict[str, Any]:
    """Verificările OS-ului pe `reteta.json` (1–6), refăcute punct cu punct. Orice nepotrivire = un rând în `probleme`."""
    from unelte import laborator_trepte as lt

    pachet = _cale(pachet)
    probleme: list[str] = []
    rez: dict[str, Any] = {"pachet": pachet.as_posix()}
    r = _json(pachet / "reteta.json")
    antet = po.citeste_ferestre(pachet / "ferestre.bin")

    # 1. argumentele
    implicite = _implicite_ld()
    a = r.get("argumente")
    if not isinstance(a, dict):
        probleme.append("reteta.json: lipsește `argumente` (obiect)")
        a = None
    else:
        if list(a) != list(implicite):
            probleme.append(f"argumente: cheile nu sunt cele {len(implicite)} ale parserului, în ordinea lui")
        # S268 (a): noaptea OS-ului (--faza-bucati) primește doar rețeta 1 (rețeta 0 a S267 e refuzată pe cc24ac5)
        if a.get("reteta") != 1:
            probleme.append(f"argumente: reteta = {a.get('reteta')}: noaptea (--faza-bucati) cere rețeta 1")
        k, ctx = a.get("k"), a.get("context")
        if not (isinstance(k, int) and isinstance(ctx, int) and 2 <= k <= 4 and ctx % k == 0):
            probleme.append(f"argumente: K = {k} nu e de la 2 la 4 sau nu împarte contextul {ctx}")
        mb = a.get("minute_bucati")
        if not (isinstance(mb, (int, float)) and mb > 0):  # S268 (b)
            probleme.append(f"argumente: rețeta 1 cere minute_bucati > 0, nu {mb}")
        probleme += reguli_noapte(r, a, antet)
        if a.get("amestec_2") is not None or a.get("minut_schimb") is not None:
            probleme.append("argumente: amestec_2 / minut_schimb trebuie să fie null")
        if a.get("ferestre_trepte") not in (None, False):
            probleme.append("argumente: ferestre_trepte trebuie să fie null / false")
        if set(implicite) - set(a):
            a = None  # fără toate cheile nu se poate reface restul
    if a is not None:
        asteptat = campuri_os(a, antet)
        # 2. comanda
        cmd = r.get("comanda_windows")
        if cmd is None:
            probleme.append("reteta.json: lipsește `comanda_windows`")
        elif cmd != asteptat["comanda_windows"]:
            probleme.append("comanda_windows ≠ cea refăcută din argumente (_argv_din)")
        if cmd is not None:
            if "\\" in cmd:
                probleme.append("comanda_windows conține `\\`")
            necunoscute = sorted({w for w in cmd.split() if w.startswith("--")} - CUVINTE_OS)
            if necunoscute:
                probleme.append(f"comanda_windows: cuvinte pe care OS-ul nu le știe: {necunoscute}")
        rez["comanda_windows"] = cmd
        # 3. setările modelului
        sm = r.get("setari_model")
        if sm is None:
            probleme.append("reteta.json: lipsește `setari_model`")
        elif sm != asteptat["setari_model"]:
            dif = sorted(k for k in set(sm) | set(asteptat["setari_model"]) if sm.get(k) != asteptat["setari_model"].get(k))
            probleme.append(f"setari_model ≠ laborator_trepte.setari_model(argumente): {dif}")
        if lt.TOKENIZER != (sm or {}).get("cale_tokenizer"):
            probleme.append("setari_model: cale_tokenizer nu e cea din laborator_trepte")
        # 4. fazele
        fz = r.get("faze")
        if not isinstance(fz, dict):
            probleme.append("reteta.json: lipsește `faze`")
        else:
            for k, v in asteptat["faze"].items():
                if k == "nota":
                    if not isinstance(fz.get("nota"), str):
                        probleme.append("faze: lipsește `nota`")
                elif fz.get(k) != v:
                    probleme.append(f"faze.{k} = {fz.get(k)}, nu {v}")
        # 5. ferestrele (antetul = argumentele)
        for k_antet in ("adunare", "lot", "context", "k"):
            if int(antet[k_antet]) != int(a[k_antet]):
                probleme.append(f"ferestre.bin: {k_antet} = {antet[k_antet]} în antet, {a[k_antet]} în argumente")
    fe = r.get("ferestre")
    cu_grupa = int((antet["grupa"] != po.FARA_GRUPA).sum())
    pe_grupe_antet = {g: int((antet["grupa"] == i).sum()) for i, g in enumerate(antet["grupe"])}
    if not isinstance(fe, dict):
        probleme.append("reteta.json: lipsește `ferestre`")
    else:
        if fe.get("fisier") != "ferestre.bin":
            probleme.append("ferestre.fisier nu e ferestre.bin")
        if fe.get("pasi") != int(antet["pasi"]):
            probleme.append(f"ferestre.pasi = {fe.get('pasi')}, antetul are {antet['pasi']}")
        if fe.get("ferestre") != int(len(antet["grupa"])):
            probleme.append(f"ferestre.ferestre = {fe.get('ferestre')}, antetul are {len(antet['grupa'])}")
        pg = fe.get("pe_grupe")
        if not isinstance(pg, dict) or pg != pe_grupe_antet:
            probleme.append("ferestre.pe_grupe ≠ grupele din ferestre.bin")
        elif sum(pg.values()) != cu_grupa:
            probleme.append(f"ferestre.pe_grupe: suma {sum(pg.values())} ≠ {cu_grupa} ferestre cu grupă")
    rez["ferestre"] = {"pasi": int(antet["pasi"]), "ferestre": int(len(antet["grupa"])), "cu_grupa": cu_grupa}
    # 6. sumele și șirul
    sh = r.get("sha256")
    if not isinstance(sh, dict) or not sh:
        probleme.append("reteta.json: lipsește `sha256`")
    else:
        rele = sorted(f for f, s in sh.items() if not (pachet / f).is_file() or _sha(pachet / f) != s)
        rez["sha256_ok"] = f"{len(sh) - len(rele)} / {len(sh)}"
        if rele:
            probleme.append(f"sha256: fișiere lipsă sau cu altă sumă: {rele[:10]}")
    index = _json(pachet / "index.json")
    if r.get("sir") != {"simboluri_total": index.get("simboluri_total"), "sha256_tot": index.get("sha256_tot")}:
        probleme.append("reteta.json: `sir` ≠ index.json (simboluri_total, sha256_tot)")
    # SHA256SUMS = fișierele dosarului (inclusiv reteta.json nouă)
    sume = _sume_fisier(pachet / "SHA256SUMS")
    fisiere = sorted(p.name for p in pachet.iterdir() if p.is_file() and p.name != "SHA256SUMS")
    if sorted(sume) != fisiere:
        probleme.append("SHA256SUMS nu are exact fișierele dosarului")
    if sume.get("reteta.json") != _sha(pachet / "reteta.json"):
        probleme.append("SHA256SUMS: suma reteta.json ≠ fișierul")
    if isinstance(sh, dict):
        if sorted(sh) != [f for f in fisiere if f != "reteta.json"]:
            probleme.append("sha256 din reteta.json nu are exact fișierele dosarului (fără reteta.json)")
        if any(sume.get(f) != s for f, s in sh.items()):
            probleme.append("sha256 din reteta.json ≠ SHA256SUMS")
    rez["probleme"] = probleme
    rez["ok"] = not probleme
    return rez


# --- unealta ----------------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="comanda", required=True)
    f = sub.add_parser("fa")
    f.add_argument("--pachet", required=True, help="pachetul S260 b (FORMAT.md, ferestre.bin, reteta.json)")
    f.add_argument("--reteta", required=True, help="rețeta de intrare (ordinea surselor, dosarele lor)")
    f.add_argument("--tokenizer", required=True)
    f.add_argument("--samanta", type=int, required=True)
    f.add_argument("--iesire", required=True)
    f.add_argument("--start-kgr", default=None,
                   help="S267: startul = acest fișier KGR1 F32, copiat la octet (după verificare), nu unul de la zero")
    f.add_argument("--pierdere-start", type=float, nargs=2, metavar=("MIN", "MAX"), default=list(PIERDERE_INVATAT),
                   help="S267: intervalul pierderii startului dat cu --start-kgr (implicit 1,5 3,5)")
    f.add_argument("--ferestre-sha", default=FERESTRE_SHA, help="suma cerută pentru ferestre.bin (implicit S260 b)")
    o = sub.add_parser("reteta-os", help="S264: dosar nou cu reteta.json în forma OS (S263 rămâne neatins)")
    o.add_argument("--pachet", required=True, help="pachetul S263 (linia_noua_16x768_os)")
    o.add_argument("--reteta-b", required=True, help="reteta.json a brațului B (S232_B_16x768_t304)")
    o.add_argument("--iesire", required=True)
    o.add_argument("--sha-pachet", default=SHA_S263, help="suma SHA256SUMS a pachetului de intrare (implicit S263)")
    o.add_argument("--schimbari", default=None,
                   help="S267: JSON cu argumentele schimbate (în locul SCHIMBARI_OS) și, opțional, `texte`")
    v = sub.add_parser("verifica")
    v.add_argument("--pachet", required=True)
    v.add_argument("--reteta", default=None, help="rețeta de intrare (nu trebuie la --os)")
    v.add_argument("--tokenizer", default=TOKENIZER)
    v.add_argument("--samanta", type=int, default=20261231)
    v.add_argument("--pachet-s260b", default=PACHET_S260B)
    v.add_argument("--ferestre-sha", default=FERESTRE_SHA)
    v.add_argument("--pierdere-start", type=float, nargs=2, metavar=("MIN", "MAX"),
                   default=[PIERDERE_MIN, PIERDERE_MAX], help="S267: intervalul pierderii startului (implicit 9,0 10,5)")
    v.add_argument("--os", action="store_true", help="S264: doar verificările OS-ului pe reteta.json (1–6)")
    a = p.parse_args(argv)
    if a.comanda == "reteta-os":
        try:
            schimbari = texte = None
            if a.schimbari is not None:
                sj = _json(_cale(a.schimbari))
                texte = sj.pop("texte", None)
                schimbari = sj
            rez = reteta_os(a.pachet, a.reteta_b, a.iesire, sha_pachet=a.sha_pachet, schimbari=schimbari,
                            texte=texte)
        except Refuz as e:
            print(f"REFUZ: {e}", file=sys.stderr)
            return 2
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    if a.comanda == "verifica" and a.os:
        rez = verifica_os(a.pachet)
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0 if rez["ok"] else 1
    if a.comanda == "verifica" and a.reteta is None:
        p.error("verifica fără --os cere --reteta")
    if a.comanda == "fa":
        try:
            rez = fa(a.pachet, a.reteta, a.tokenizer, a.samanta, a.iesire, ferestre_sha=a.ferestre_sha,
                     start_kgr=a.start_kgr, pierdere_start=tuple(a.pierdere_start))
        except Refuz as e:
            print(f"REFUZ: {e}", file=sys.stderr)
            return 2
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.reteta, a.tokenizer, samanta=a.samanta, pachet_s260b=a.pachet_s260b,
                   ferestre_sha=a.ferestre_sha, pierdere_start=tuple(a.pierdere_start))
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
