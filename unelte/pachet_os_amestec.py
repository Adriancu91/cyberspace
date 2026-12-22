"""S219 (C-205, K-C1): pachetul OS pentru o antrenare pe un ȘIR UNIC făcut din mai multe șiruri pe bucăți (de exemplu
W2 + conversație), cu o parte din ferestrele unui pachet vechi mutate în ultimul șir. NU schimbă `unelte/pachet_os.py`
și nici pachetele vechi: citește un pachet făcut de el (`ferestre.bin`, `reteta.json`) și scrie un dosar nou.

Comenzi:
  sir      --surse lucru/bucati/w2_amestec_be12 lucru/bucati/conv_ec1_be12 --iesire lucru/bucati/w2conv_kc1_be12
           Șirul unic: bucățile surselor, în ordine, LEGATE TARE (hard link, fără copiere) în dosarul nou. Bucățile
           primei surse își păstrează numele (aceleași nume și sume); ale celorlalte primesc numerele următoare
           (bucata_00027.bin …). `index.json` nou: simbolurile totale, `sha256_tot`, sursa fiecărei bucăți și granițele
           dintre surse. Fără hard link (alt disc) refuză, afară de `--copiaza`.
  pachet   --din-pachet lucru/pachet_os/S174_A_t304_s1163_lung --sir lucru/bucati/w2conv_kc1_be12 --procent 10
           --samanta 2219 --start <model.kgr> --iesire lucru/pachet_os/S218_kc1_t304
           Ferestrele = cele din pachetul vechi, afară de exact `procent` % din ele (indicii aleși cu
           `random.Random(samanta).sample`), înlocuite cu începuturi trase cu același generator (`randint`), în ordinea
           indicilor, în ULTIMA sursă a șirului, cu fereastra întreagă (context + K) înăuntru. Grupa lor: `conversatie`
           (indicele = numărul de grupe vechi). Startul: copiat neschimbat, după ce i se verifică forma față de
           `start_f32.kgr` din pachetul vechi (aceleași nume, aceleași forme, aceleași mărimi ale modelului).
  verifica --pachet lucru/pachet_os/S218_kc1_t304 [--din-pachet …] [--sir …]
           Sumele din SHA256SUMS, procentul, granițele, ferestrele rămase = cele vechi (JSON; cod 1 dacă pică ceva).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

from unelte import exporta_greutati as eg  # noqa: E402
from unelte import pachet_os as po  # noqa: E402

GRUPA_NOUA = "conversatie"
CHEI_FORMA = ("arhitectura", "fel", "n_straturi", "n_capete", "n_emb", "context", "vocabular", "cap_legat")

FORMAT_MD = """# `ferestre.bin` (KFE1, versiunea 1) — pachetul pe șirul unic (S219)

Același format ca la pachetele 1.9 (scris de `unelte/pachet_os.py`, S165), totul little-endian:

| loc | ce | tip |
|---|---|---|
| 0 | `KFE1` | 4 octeți |
| 4 | versiunea (1) | uint32 |
| 8 | pași | uint64 |
| 16 | adunare (loturi pe pas) | uint32 |
| 20 | lot (ferestre pe lot) | uint32 |
| 24 | context | uint32 |
| 28 | K (faza pe bucăți) | uint32 |
| 32 | numărul de grupe G | uint32 |
| 36 | G nume: fiecare = uint32 lungimea + octeții UTF-8 | text |
| apoi | N = pași × adunare × lot începuturi (în simboluri, în ȘIRUL UNIC de mai jos) | int64 × N |
| apoi | N grupe (indicele în lista de nume) | uint8 × N |

**Ce e altfel față de 1.9:** începuturile sunt în șirul unic descris de `index.json` din acest dosar (bucățile W2, cu
aceleași nume și sume, urmate de bucata conversației), nu doar în W2. Grupa ultimă, `conversatie`, înseamnă o fereastră
care începe în partea de conversație a șirului; ea încape întreagă (context + K) în conversație. Toate celelalte
ferestre sunt EXACT cele din pachetul `S174_A_t304_s1163_lung`, la aceleași poziții. Lungimea ferestrei și trecerea între
faze: ca la 1.9 (context + K în faza pe bucăți, după ceas; context + 1 după aceea).
"""


def _sha(cale: Path, bloc: int = 1 << 22) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for b in iter(lambda: f.read(bloc), b""):
            h.update(b)
    return h.hexdigest()


def _rel(p: Path) -> str:
    try:
        return Path(p).resolve().relative_to(RADACINA).as_posix()
    except ValueError:
        return Path(p).as_posix()


# --- șirul unic -----------------------------------------------------------------------------------------------------

def leaga_sir(surse: list[Path], iesire: Path, copiaza: bool = False) -> dict[str, Any]:
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    indexuri = [json.loads((Path(s) / "index.json").read_text(encoding="utf-8")) for s in surse]
    for s, ix in zip(surse, indexuri):
        if ix.get("partial"):
            raise SystemExit(f"{s}: șir parțial")
    tipuri = {ix["tip"] for ix in indexuri}
    tok = {json.dumps(ix.get("tokenizer"), sort_keys=True) for ix in indexuri}
    if len(tipuri) != 1 or len(tok) != 1:
        raise SystemExit(f"sursele au tipuri / tokenizere diferite: {tipuri}")
    t0 = time.perf_counter()
    iesire.mkdir(parents=True)
    bucati, granite, folosite = [], [], set()
    inceput, nr, fel = 0, 0, "hard link"
    for s, ix in zip(surse, indexuri):
        granite.append({"sursa": _rel(s), "inceput": inceput, "simboluri": int(ix["simboluri_total"]),
                        "sha256_tot": ix["sha256_tot"]})
        for b in ix["bucati"]:
            nume = b["fisier"]
            if nume in folosite:
                nume = f"bucata_{nr:05d}.bin"
            if nume in folosite:
                raise SystemExit(f"nume dublu {nume}")
            folosite.add(nume)
            nr = max(nr, int(nume[7:12]) + 1)
            src, dst = Path(s) / b["fisier"], iesire / nume
            try:
                os.link(src, dst)
            except OSError:
                if not copiaza:
                    shutil.rmtree(iesire)
                    raise SystemExit(f"nu pot face hard link {src} → {dst} (alt disc?); cu --copiaza se copiază")
                shutil.copyfile(src, dst)
                fel = "copiere"
            bucati.append({"fisier": nume, "inceput": inceput, "simboluri": int(b["simboluri"]),
                           "sha256": b["sha256"], "din": f"{_rel(s)}/{b['fisier']}"})
            inceput += int(b["simboluri"])
    tot = hashlib.sha256()
    for b in bucati:
        with (iesire / b["fisier"]).open("rb") as f:
            for blk in iter(lambda: f.read(1 << 24), b""):
                tot.update(blk)
    index = {"versiune": 1, "tip": indexuri[0]["tip"], "ordine_octeti": "little",
             "marime_bucata": indexuri[0]["marime_bucata"], "simboluri_total": inceput, "simboluri_sursa": inceput,
             "partial": False, "sha256_tot": tot.hexdigest(),
             "sursa": {"fel": "șir unic (S219)", "surse": granite, "legare": fel},
             "tokenizer": indexuri[0].get("tokenizer"), "bucati": bucati,
             "scris_la": time.strftime("%Y-%m-%dT%H:%M:%S"), "secunde": round(time.perf_counter() - t0, 2)}
    (iesire / "index.json").write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")
    return index


# --- ferestrele -----------------------------------------------------------------------------------------------------

def amesteca(inceputuri: np.ndarray, grupe: np.ndarray, procent: float, samanta: int, lo: int, hi: int,
             grupa_noua: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mută exact round(N × procent / 100) ferestre în [lo, hi] (începuturi, inclusiv). Întoarce (începuturi, grupe,
    indicii mutați, crescători)."""
    n = len(inceputuri)
    m = int(round(n * procent / 100.0))
    if hi < lo:
        raise ValueError("sursa nouă e mai scurtă decât o fereastră")
    rng = random.Random(samanta)
    idx = np.array(sorted(rng.sample(range(n), m)), dtype=np.int64)
    noi = np.array([rng.randint(lo, hi) for _ in range(m)], dtype=np.int64)
    poz, gr = inceputuri.copy(), grupe.copy()
    poz[idx], gr[idx] = noi, grupa_noua
    return poz, gr, idx


def forma_kgr(cale: Path) -> dict[str, Any]:
    chei, tensori = eg.citeste(cale)
    return {"chei": {k: chei.get(k) for k in CHEI_FORMA},
            "tensori": {n: list(getattr(t, "shape", ())) for n, t in tensori.items()},
            "kronos": sorted(k for k in chei if k.startswith("kronos.")),
            "setari": json.loads(chei["kronos.setari"]) if "kronos.setari" in chei else None}


def compara_forma(nou: dict[str, Any], vechi: dict[str, Any]) -> list[str]:
    dif = []
    for k in CHEI_FORMA:
        if nou["chei"][k] != vechi["chei"][k]:
            dif.append(f"cheia {k}: {nou['chei'][k]} ≠ {vechi['chei'][k]}")
    lipsa = sorted(set(vechi["tensori"]) - set(nou["tensori"]))
    plus = sorted(set(nou["tensori"]) - set(vechi["tensori"]))
    if lipsa:
        dif.append(f"lipsesc tensorii {lipsa}")
    if plus:
        dif.append(f"tensori în plus {plus}")
    for n in set(nou["tensori"]) & set(vechi["tensori"]):
        if nou["tensori"][n] != vechi["tensori"][n]:
            dif.append(f"{n}: {nou['tensori'][n]} ≠ {vechi['tensori'][n]}")
    if list(nou["tensori"]) != list(vechi["tensori"]) and not lipsa and not plus:
        dif.append("ordinea tensorilor diferă")
    if set(vechi["kronos"]) - set(nou["kronos"]):
        dif.append(f"lipsesc cheile {sorted(set(vechi['kronos']) - set(nou['kronos']))}")
    return dif


def pachet(din_pachet: Path, sir: Path, procent: float, samanta: int, start: Path | None, iesire: Path,
           sume_date: bool = True) -> dict[str, Any]:
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    surse = index["sursa"]["surse"]
    prima, ultima = surse[0], surse[-1]
    vechi = po.citeste_ferestre(din_pachet / "ferestre.bin")
    lung = int(vechi["context"]) + int(vechi["k"])
    if (vechi["inceputuri"] + lung > prima["inceput"] + prima["simboluri"]).any():
        raise SystemExit("pachetul vechi are ferestre în afara primei surse")
    forma = None
    if start is not None:
        forma = compara_forma(forma_kgr(start), forma_kgr(din_pachet / "start_f32.kgr"))
        if forma:
            raise SystemExit("startul nu are forma pachetului vechi: " + "; ".join(forma))
    lo, hi = int(ultima["inceput"]), int(ultima["inceput"]) + int(ultima["simboluri"]) - lung
    g_noua = len(vechi["grupe"])
    poz, gr, idx = amesteca(vechi["inceputuri"], vechi["grupa"], procent, samanta, lo, hi, g_noua)
    nume_grupe = list(vechi["grupe"]) + [GRUPA_NOUA]

    iesire.mkdir(parents=True)
    po.scrie_ferestre(iesire / "ferestre.bin", poz, gr, int(vechi["pasi"]), int(vechi["adunare"]), int(vechi["lot"]),
                      int(vechi["context"]), int(vechi["k"]), nume_grupe)
    (iesire / "FORMAT.md").write_text(FORMAT_MD, encoding="utf-8")
    shutil.copyfile(sir / "index.json", iesire / "index.json")
    start_info = None
    if start is not None:
        shutil.copyfile(start, iesire / "start_f32.kgr")
        f = forma_kgr(iesire / "start_f32.kgr")
        start_info = {"fisier": "start_f32.kgr", "din": Path(start).as_posix(), "sha256_sursa": _sha(start),
                      "copiat_neschimbat": True, "tensori": len(f["tensori"]),
                      "marime": f"{f['chei']['n_straturi']} × {f['chei']['n_emb']}",
                      "forma_ca_la": _rel(din_pachet / "start_f32.kgr"),
                      "egal_cu_startul_din_windows": False,
                      "nota": "model deja antrenat (fără momentele AdamW: AdamW și rata pornesc de la zero, ca la 1.9)"}

    reteta = json.loads((din_pachet / "reteta.json").read_text(encoding="utf-8"))
    pe_grupe = {g: int((gr == i).sum()) for i, g in enumerate(nume_grupe)}
    reteta["ce_este"] = ("S219 (C-205, K-C1): rețeta pachetului 1.9 de noapte, pe ȘIRUL UNIC W2 + conversație, cu "
                         f"{procent:g} % din ferestre în conversație și startul antrenat")
    reteta["din_pachet"] = _rel(din_pachet)
    reteta["amestec_conversatie"] = {
        "text": f"{procent:g} % {Path(ultima['sursa']).name} ({ultima['sha256_tot'][:8]}…), {100 - procent:g} % w2",
        "procent": procent, "samanta": samanta, "generator": "random.Random(samanta): sample(indici), apoi randint",
        "ferestre_mutate": int(len(idx)), "grupa": GRUPA_NOUA, "interval_inceputuri": [lo, hi],
        "pierderea": "pe tot textul ferestrei (nu doar pe răspunsuri), ca la W2"}
    reteta["sir"] = {"director": _rel(sir), "index": "index.json", "simboluri_total": index["simboluri_total"],
                     "sha256_tot": index["sha256_tot"], "surse": surse}
    reteta["ferestre"] = {**reteta.get("ferestre", {}), "pasi": int(vechi["pasi"]), "ferestre": int(len(poz)),
                          "pe_grupe": pe_grupe}
    reteta["start"] = start_info
    if sume_date:
        fis = sorted(p for p in sir.iterdir() if p.is_file())
        reteta["date"] = {**reteta.get("date", {}), "director_bucati": _rel(sir),
                          "bucati": {p.name: {"sha256": _sha(p), "octeti": p.stat().st_size} for p in fis}}
    fisiere = sorted(p.name for p in iesire.iterdir() if p.is_file() and p.name != "reteta.json")
    reteta["sha256"] = {f: _sha(iesire / f) for f in fisiere}
    (iesire / "reteta.json").write_text(json.dumps(reteta, ensure_ascii=False, indent=1), encoding="utf-8")
    toate = sorted(p.name for p in iesire.iterdir() if p.is_file())
    (iesire / "SHA256SUMS").write_text("".join(f"{_sha(iesire / f)}  {f}\n" for f in toate), encoding="utf-8")
    return {"iesire": _rel(iesire), "ferestre": int(len(poz)), "mutate": int(len(idx)), "pe_grupe": pe_grupe,
            "start": start_info, "sha256": {f: _sha(iesire / f) for f in toate}}


def verifica(pach: Path, din_pachet: Path | None = None, sir: Path | None = None) -> dict[str, Any]:
    probleme: list[str] = []
    sume = {}
    for rand in (pach / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        s, f = rand.split("  ", 1)
        sume[f] = s == _sha(pach / f)
        if not sume[f]:
            probleme.append(f"suma {f}")
    reteta = json.loads((pach / "reteta.json").read_text(encoding="utf-8"))
    index = json.loads((pach / "index.json").read_text(encoding="utf-8"))
    if sir is not None and (sir / "index.json").read_bytes() != (pach / "index.json").read_bytes():
        probleme.append("index.json din pachet ≠ cel al șirului")
    f = po.citeste_ferestre(pach / "ferestre.bin")
    lung = int(f["context"]) + int(f["k"])
    surse = index["sursa"]["surse"]
    gran = int(surse[-1]["inceput"])
    total = int(index["simboluri_total"])
    g_noua = f["grupe"].index(GRUPA_NOUA)
    e_conv = f["grupa"] == g_noua
    n, m = len(f["inceputuri"]), int(e_conv.sum())
    procent = 100.0 * m / n
    tinta = float(reteta["amestec_conversatie"]["procent"])
    if abs(procent - tinta) > 0.1:
        probleme.append(f"procent {procent}")
    conv_ok = bool(((f["inceputuri"][e_conv] >= gran) & (f["inceputuri"][e_conv] + lung <= total)).all())
    w2_ok = bool((f["inceputuri"][~e_conv] + lung <= gran).all() and (f["inceputuri"][~e_conv] >= 0).all())
    if not conv_ok:
        probleme.append("o fereastră de conversație iese din conversație")
    if not w2_ok:
        probleme.append("o fereastră W2 trece granița")
    rez: dict[str, Any] = {"sume": sume, "ferestre": n, "in_conversatie": m, "procent": round(procent, 6),
                           "conversatie_inauntru": conv_ok, "w2_sub_granita": w2_ok, "granita": gran, "total": total}
    if din_pachet is not None:
        v = po.citeste_ferestre(din_pachet / "ferestre.bin")
        la_fel = bool(np.array_equal(v["inceputuri"][~e_conv], f["inceputuri"][~e_conv])
                      and np.array_equal(v["grupa"][~e_conv], f["grupa"][~e_conv]))
        antet = all(v[k] == f[k] for k in ("pasi", "adunare", "lot", "context", "k"))
        rez["w2_la_fel_ca_vechiul"], rez["antet_la_fel"] = la_fel, antet
        if not la_fel:
            probleme.append("ferestrele W2 diferă de pachetul vechi")
        if not antet:
            probleme.append("antetul diferă")
    rez["probleme"] = probleme
    rez["ok"] = not probleme
    return rez


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sir")
    s.add_argument("--surse", nargs="+", required=True, type=Path)
    s.add_argument("--iesire", required=True, type=Path)
    s.add_argument("--copiaza", action="store_true")
    s = sub.add_parser("pachet")
    s.add_argument("--din-pachet", required=True, type=Path)
    s.add_argument("--sir", required=True, type=Path)
    s.add_argument("--procent", required=True, type=float)
    s.add_argument("--samanta", required=True, type=int)
    s.add_argument("--start", type=Path, default=None)
    s.add_argument("--iesire", required=True, type=Path)
    s.add_argument("--fara-sume-date", action="store_true")
    s = sub.add_parser("verifica")
    s.add_argument("--pachet", required=True, type=Path)
    s.add_argument("--din-pachet", type=Path, default=None)
    s.add_argument("--sir", type=Path, default=None)
    a = p.parse_args(argv)
    if a.cmd == "sir":
        ix = leaga_sir(a.surse, a.iesire, a.copiaza)
        print(json.dumps({k: ix[k] for k in ("simboluri_total", "sha256_tot", "sursa")}, ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "pachet":
        print(json.dumps(pachet(a.din_pachet, a.sir, a.procent, a.samanta, a.start, a.iesire, not a.fara_sume_date),
                         ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.din_pachet, a.sir)
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
