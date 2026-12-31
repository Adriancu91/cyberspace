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


def _leaga(sursa: Path, tinta: Path) -> str:
    try:
        os.link(sursa, tinta)
        return "legat"
    except OSError:
        shutil.copyfile(sursa, tinta)
        return "copiat"


# --- fa ---------------------------------------------------------------------------------------------------------------

def fa(pachet: str | Path, reteta: str | Path, tokenizer: str | Path, samanta: int, iesire: str | Path,
       marime: dict[str, int] | None = None, total: int = TOTAL, ferestre_sha: str | None = FERESTRE_SHA) -> dict:
    marime = dict(marime or MARIME)
    pachet, iesire, tokenizer = _cale(pachet), _cale(iesire), _cale(tokenizer)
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
    model = construieste_start(setari)
    parametri = sum(t.numel() for t in model.retea.parameters())
    salvat = po.salvat_din_model(model)
    nefinite = sum(int((~torch.isfinite(t)).sum()) for t in salvat["stare"].values())
    if nefinite:
        raise Refuz(f"startul are {nefinite} numere nefinite")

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
    kmp.salvat_in_kgr1(salvat, iesire / "start_f32.kgr",
                       sursa=f"S263 pachet_linia_noua_os: pasul 0, de la zero, cpu, samanta {samanta}")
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
    r["start"] = {"init_pe": "cpu", "samanta": int(samanta), "de_la_zero": True}
    r["sha256"] = {f: sume[f] for f in sorted(sume)}
    (iesire / "reteta.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    sume["reteta.json"] = _sha(iesire / "reteta.json")
    (iesire / "SHA256SUMS").write_text("".join(f"{sume[f]}  {f}\n" for f in sorted(sume)), encoding="utf-8")
    octeti = sum(p.stat().st_size for p in iesire.iterdir())
    return {"iesire": iesire.as_posix(), "fisiere": len(list(iesire.iterdir())), "octeti": octeti,
            "bucati": len(bucati), "legare": legare, "simboluri_total": total, "sha256_tot": sha_tot,
            "parametri": parametri, "setari_start": {k: v for k, v in setari.items() if k != "cale_tokenizer"},
            "kronos_setari": salvat["setari"],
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
             pachet_s260b: str | Path | None = PACHET_S260B) -> dict[str, Any]:
    marime = dict(marime or MARIME)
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
    if samanta is not None and r.get("start") != start_cerut:
        probleme.append(f"reteta.json: blocul `start` e {r.get('start')}")
    asteptat_sha = {f: calc[f] for f in fisiere if f not in ("reteta.json", "SHA256SUMS")}
    if r.get("sha256") != asteptat_sha:
        probleme.append("reteta.json: câmpul `sha256` ≠ sumele fișierelor pachetului")
    if pachet_s260b is not None:
        vechi = _json(_cale(pachet_s260b) / "reteta.json")
        dif = sorted(k for k in set(vechi) | set(r) if k not in ("sha256", "sir", "start") and vechi.get(k) != r.get(k))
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
        if not (math.isfinite(pierdere) and PIERDERE_MIN <= pierdere <= PIERDERE_MAX):
            probleme.append(f"pierderea startului {pierdere} nu e în [{PIERDERE_MIN}, {PIERDERE_MAX}]")
    except Exception as e:  # noqa: BLE001 — orice eroare la încărcare e o problemă de raportat
        probleme.append(f"startul nu se încarcă înapoi: {type(e).__name__}: {e}")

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
    v = sub.add_parser("verifica")
    v.add_argument("--pachet", required=True)
    v.add_argument("--reteta", required=True)
    v.add_argument("--tokenizer", default=TOKENIZER)
    v.add_argument("--samanta", type=int, default=20261231)
    v.add_argument("--pachet-s260b", default=PACHET_S260B)
    a = p.parse_args(argv)
    if a.comanda == "fa":
        try:
            rez = fa(a.pachet, a.reteta, a.tokenizer, a.samanta, a.iesire)
        except Refuz as e:
            print(f"REFUZ: {e}", file=sys.stderr)
            return 2
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.reteta, a.tokenizer, samanta=a.samanta, pachet_s260b=a.pachet_s260b)
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
