"""S230 (brațul A, noaptea 2 = „A2”): același pachet OS, aceleași ferestre la octet, doar în altă ordine — întâi cele
pe care noaptea 1 nu le-a văzut. Scrie un dosar NOU; nu schimbă pachetul vechi, șirul sau uneltele vechi
(`pachet_os.py`, `pachet_os_amestec.py`, `pachet_os_v1.py` rămân la octet la fel).

Comenzi:
  reordoneaza --din-pachet lucru/pachet_os/S225_A_v1_t304 --prag 2812896 --samanta 2230
              --start lucru/os/S228_bratA/model.kgr --iesire lucru/pachet_os/S230_A2_v1_t304
              Ordinea nouă = ferestrele prag … N−1 în ordinea lor de acum, apoi ferestrele 0 … prag−1 amestecate cu
              `random.Random(samanta).shuffle`. Fiecare fereastră (început int64 + grupă uint8) rămâne aceeași; antetul,
              numele grupelor, `index.json` și `FORMAT.md` rămân la fel. `start_f32.kgr` = `--start`, copiat
              neschimbat, după verificarea formei (ca startul pachetului vechi), F32 și toate numerele finite.
              În `reteta.json` se schimbă doar `start`, `sha256` și se adaugă `ordine`.
  verifica    --pachet … --din-pachet … --prag 2812896 --samanta 2230 [--vazute 2807136]
              Sumele, antetul, aceeași mulțime de ferestre (sortate = identice), primele N − prag = coada veche în
              ordine, ordinea întreagă = cea calculată din nou, `index.json` / `FORMAT.md` = cele vechi, cheile
              schimbate din rețetă, părțile pe grupe în primele N − prag, în primele `--vazute` și în primele `prag`
              ferestre față de tot pachetul vechi (±0,5 puncte).
"""

from __future__ import annotations

import argparse
import json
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
from unelte import pachet_os_amestec as pa  # noqa: E402

ABATERE_MAX_PUNCTE = 0.5


def ordine_a2(n: int, prag: int, samanta: int) -> np.ndarray:
    """Indicii vechi în ordinea nouă: prag … n−1, apoi 0 … prag−1 amestecați cu random.Random(samanta)."""
    if not 0 < prag < n:
        raise ValueError(f"pragul {prag} trebuie să fie între 1 și {n - 1}")
    rest = list(range(prag))
    random.Random(samanta).shuffle(rest)
    return np.concatenate([np.arange(prag, n, dtype=np.int64), np.asarray(rest, dtype=np.int64)])


def text_ordine(prag: int, n: int, samanta: int, din_pachet: Path) -> str:
    def m(x: int) -> str:
        return f"{x:,}".replace(",", ".")
    return (f"A2: întâi {m(prag)}…{m(n - 1)}, apoi restul (0…{m(prag - 1)}) amestecat cu "
            f"random.Random({samanta}).shuffle; ferestrele din {pa._rel(din_pachet)}, neschimbate")


def verifica_start(cale: Path) -> dict[str, Any]:
    """Câți tensori, toți F32 (np.float32) și toți finiți."""
    _, tensori = eg.citeste(cale)
    f32 = all(isinstance(t, np.ndarray) and t.dtype == np.float32 for t in tensori.values())
    nefiniti = [n for n, t in tensori.items() if isinstance(t, np.ndarray) and not np.isfinite(t).all()]
    return {"tensori": len(tensori), "toti_f32": f32, "nefiniti": nefiniti,
            "parametri": int(sum(int(np.prod(t.shape)) for t in tensori.values() if isinstance(t, np.ndarray))),
            "ok": f32 and not nefiniti}


def parti(grupe: np.ndarray, nume: list[str]) -> dict[str, float]:
    n = len(grupe)
    numarate = np.bincount(grupe, minlength=len(nume))
    return {g: round(100.0 * int(numarate[i]) / n, 4) for i, g in enumerate(nume)}


def reordoneaza(din_pachet: Path, prag: int, samanta: int, start: Path | None, iesire: Path) -> dict[str, Any]:
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    vechi = po.citeste_ferestre(din_pachet / "ferestre.bin")
    n = len(vechi["inceputuri"])
    ordine = ordine_a2(n, prag, samanta)
    start_info = None
    if start is not None:
        if (din_pachet / "start_f32.kgr").exists():
            dif = pa.compara_forma(pa.forma_kgr(start), pa.forma_kgr(din_pachet / "start_f32.kgr"))
            if dif:
                raise SystemExit("startul nu are forma pachetului vechi: " + "; ".join(dif))
        vs = verifica_start(start)
        if not vs["ok"]:
            raise SystemExit(f"startul nu e bun: {vs}")

    t0 = time.perf_counter()
    poz, gr = vechi["inceputuri"][ordine], vechi["grupa"][ordine]
    iesire.mkdir(parents=True)
    po.scrie_ferestre(iesire / "ferestre.bin", poz, gr, int(vechi["pasi"]), int(vechi["adunare"]), int(vechi["lot"]),
                      int(vechi["context"]), int(vechi["k"]), list(vechi["grupe"]))
    shutil.copyfile(din_pachet / "index.json", iesire / "index.json")
    shutil.copyfile(din_pachet / "FORMAT.md", iesire / "FORMAT.md")
    reteta = json.loads((din_pachet / "reteta.json").read_text(encoding="utf-8"))
    if start is not None:
        shutil.copyfile(start, iesire / "start_f32.kgr")
        f = pa.forma_kgr(iesire / "start_f32.kgr")
        vs = verifica_start(iesire / "start_f32.kgr")
        start_info = {"fisier": "start_f32.kgr", "din": Path(start).as_posix(), "sha256_sursa": pa._sha(start),
                      "copiat_neschimbat": pa._sha(start) == pa._sha(iesire / "start_f32.kgr"),
                      "tensori": vs["tensori"], "toti_f32": vs["toti_f32"], "toti_finiti": not vs["nefiniti"],
                      "marime": f"{f['chei']['n_straturi']} × {f['chei']['n_emb']}",
                      "forma_ca_la": pa._rel(din_pachet / "start_f32.kgr"), "egal_cu_startul_din_windows": False,
                      "nota": "modelul nopții 1 a brațului A (doar greutățile: AdamW și rata pornesc de la zero)"}
        reteta["start"] = start_info
    elif (din_pachet / "start_f32.kgr").exists():
        shutil.copyfile(din_pachet / "start_f32.kgr", iesire / "start_f32.kgr")
    reteta["ordine"] = text_ordine(prag, n, samanta, din_pachet)
    reteta.pop("sha256", None)
    fisiere = sorted(p.name for p in iesire.iterdir() if p.is_file() and p.name != "reteta.json")
    reteta["sha256"] = {x: pa._sha(iesire / x) for x in fisiere}
    (iesire / "reteta.json").write_text(json.dumps(reteta, ensure_ascii=False, indent=1), encoding="utf-8")
    toate = sorted(p.name for p in iesire.iterdir() if p.is_file())
    (iesire / "SHA256SUMS").write_text("".join(f"{pa._sha(iesire / x)}  {x}\n" for x in toate), encoding="utf-8")
    return {"iesire": pa._rel(iesire), "ferestre": n, "prag": prag, "nevazute_intai": n - prag, "samanta": samanta,
            "secunde": round(time.perf_counter() - t0, 1), "start": start_info,
            "sha256": {x: pa._sha(iesire / x) for x in toate}}


def chei_diferite(a: dict[str, Any], b: dict[str, Any]) -> list[str]:
    return sorted(k for k in set(a) | set(b) if a.get(k, None) != b.get(k, None) or (k in a) != (k in b))


def verifica(pach: Path, din_pachet: Path, prag: int, samanta: int, vazute: int | None = None) -> dict[str, Any]:
    probleme: list[str] = []
    sume = {}
    for rand in (pach / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        s, f = rand.split("  ", 1)
        sume[f] = s == pa._sha(pach / f)
        if not sume[f]:
            probleme.append(f"suma {f}")
    f = po.citeste_ferestre(pach / "ferestre.bin")
    v = po.citeste_ferestre(din_pachet / "ferestre.bin")
    n = len(v["inceputuri"])
    antet = all(v[k] == f[k] for k in ("pasi", "adunare", "lot", "context", "k", "grupe"))
    if not antet or len(f["inceputuri"]) != n:
        probleme.append("antetul, numele grupelor sau numărul de ferestre diferă")
        return {"sume": sume, "probleme": probleme, "ok": False}
    cheie_n = np.sort(f["inceputuri"] * 256 + f["grupa"].astype(np.int64))
    cheie_v = np.sort(v["inceputuri"] * 256 + v["grupa"].astype(np.int64))
    aceeasi_multime = bool(np.array_equal(cheie_n, cheie_v))
    if not aceeasi_multime:
        probleme.append("mulțimea ferestrelor diferă de pachetul vechi")
    m = n - prag
    coada_intai = bool(np.array_equal(f["inceputuri"][:m], v["inceputuri"][prag:])
                       and np.array_equal(f["grupa"][:m], v["grupa"][prag:]))
    if not coada_intai:
        probleme.append(f"primele {m} ferestre nu sunt coada veche în ordine")
    ordine = ordine_a2(n, prag, samanta)
    ordinea_calculata = bool(np.array_equal(f["inceputuri"], v["inceputuri"][ordine])
                             and np.array_equal(f["grupa"], v["grupa"][ordine]))
    if not ordinea_calculata:
        probleme.append("ordinea nu e cea calculată din nou (prag / sămânță)")
    for x in ("index.json", "FORMAT.md"):
        if (pach / x).read_bytes() != (din_pachet / x).read_bytes():
            probleme.append(f"{x} diferă de cel vechi")
    r_n = json.loads((pach / "reteta.json").read_text(encoding="utf-8"))
    r_v = json.loads((din_pachet / "reteta.json").read_text(encoding="utf-8"))
    dif = chei_diferite(r_n, r_v)
    neasteptate = [k for k in dif if k not in ("start", "sha256", "ordine")]
    if neasteptate:
        probleme.append(f"chei schimbate în rețetă în afară de start / sha256 / ordine: {neasteptate}")
    start = None
    if (pach / "start_f32.kgr").exists():
        start = {"sha256": pa._sha(pach / "start_f32.kgr"),
                 "egal_cu_reteta": isinstance(r_n.get("start"), dict)
                 and r_n["start"].get("sha256_sursa") == pa._sha(pach / "start_f32.kgr")}
    nume = list(f["grupe"])
    tot_vechi = parti(v["grupa"], nume)
    ferestre_parti = {"tot_vechi": tot_vechi, f"primele_{m}": parti(f["grupa"][:m], nume)}
    if vazute:
        ferestre_parti[f"primele_{vazute}"] = parti(f["grupa"][:vazute], nume)
        ferestre_parti[f"vechi_primele_{vazute}"] = parti(v["grupa"][:vazute], nume)
    ferestre_parti[f"primele_{prag}"] = parti(f["grupa"][:prag], nume)
    abateri: dict[str, dict[str, float]] = {}
    for cheie, p in ferestre_parti.items():
        if cheie == "tot_vechi" or cheie.startswith("vechi_"):
            continue
        abateri[cheie] = {g: round(p[g] - tot_vechi[g], 4) for g in nume}
        mari = {g: d for g, d in abateri[cheie].items() if abs(d) > ABATERE_MAX_PUNCTE}
        if mari:
            probleme.append(f"{cheie}: grupe peste ±{ABATERE_MAX_PUNCTE} puncte: {mari}")
    return {"sume": sume, "ferestre": n, "prag": prag, "antet_la_fel": antet, "aceeasi_multime": aceeasi_multime,
            "coada_intai": coada_intai, "ordinea_calculata": ordinea_calculata, "chei_schimbate_reteta": dif,
            "start": start, "parti_pe_grupe": ferestre_parti, "abateri_puncte": abateri, "probleme": probleme,
            "ok": not probleme}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("reordoneaza")
    s.add_argument("--din-pachet", required=True, type=Path)
    s.add_argument("--prag", required=True, type=int)
    s.add_argument("--samanta", required=True, type=int)
    s.add_argument("--start", type=Path, default=None)
    s.add_argument("--iesire", required=True, type=Path)
    s = sub.add_parser("verifica")
    s.add_argument("--pachet", required=True, type=Path)
    s.add_argument("--din-pachet", required=True, type=Path)
    s.add_argument("--prag", required=True, type=int)
    s.add_argument("--samanta", required=True, type=int)
    s.add_argument("--vazute", type=int, default=None)
    a = p.parse_args(argv)
    if a.cmd == "reordoneaza":
        rez = reordoneaza(a.din_pachet, a.prag, a.samanta, a.start, a.iesire)
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.din_pachet, a.prag, a.samanta, a.vazute)
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
