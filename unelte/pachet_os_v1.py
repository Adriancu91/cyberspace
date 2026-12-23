"""S225 (C-205, brațul A pe datele V1): pachetul OS fără textele scrise de alte modele (Varianta 1, Adrian, hub
DECIZII 23 dec 19:54). Pornește dintr-un pachet făcut de `unelte/pachet_os_amestec.py` (de exemplu `S218_kc1_t304`) și
scrie un dosar NOU; nu schimbă unealta veche, pachetul vechi, șirul sau bucățile.

Comenzi:
  fara-surse --din-pachet lucru/pachet_os/S218_kc1_t304 --sir lucru/bucati/w2conv_kc1_be12
             --harta lucru/laborator/harta_surse_w2.json --scoate tinystories fabule_ro cod_instruct
             --in wikipedia_ro fineweb2_ro wikisource_ro --samanta 2225 --start <model.kgr>
             --iesire lucru/pachet_os/S225_A_v1_t304
             O fereastră e „scoasă” dacă oricare simbol al ei (context + K) cade într-o sursă din `--scoate`. Toate
             celelalte rămân EXACT la aceleași poziții și cu aceeași grupă. Fiecare fereastră scoasă se înlocuiește, în
             ordinea indicilor, cu `random.Random(samanta)`: întâi sursa (`choices`, ponderile = simbolurile surselor
             `--in` din hartă), apoi începutul (`randint`), cu fereastra întreagă înăuntrul acelei surse; grupa = grupa
             veche a sursei (din hartă). Numele grupelor și antetul rămân la fel.
  verifica   --pachet lucru/pachet_os/S225_A_v1_t304 --din-pachet … --sir … --harta …
             Sumele, 0 ferestre în sursele scoase, ferestrele păstrate = cele vechi, fiecare fereastră nouă înăuntrul
             unei surse `--in`, părțile pe grupe față de ținte (±0,1 puncte), fiecare fereastră într-o singură sursă.

Numele surselor: exact cum sunt în hartă sau o bucată din el care se potrivește cu O SINGURĂ sursă
(„tinystories” → `date/tinystories_tot/antrenare.txt`).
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

from unelte import pachet_os as po  # noqa: E402
from unelte import pachet_os_amestec as pa  # noqa: E402

AMESTEC_V1 = "V1 (Adrian, DECIZII 23 dec 19:54)"

FORMAT_MD_V1 = pa.FORMAT_MD + (
    "\n**Varianta 1 (S225, Adrian 23 dec 19:54):** ferestrele care atingeau TinyStories, `fabule_ro` sau `cod_instruct`\n"
    "au fost înlocuite cu ferestre din wikipedia_ro / fineweb2_ro / wikisource_ro (grupele `wiki` / `web` / `carti`);\n"
    "grupa `en` rămâne în listă, cu 0 ferestre. Restul ferestrelor sunt cele din `S218_kc1_t304`, la aceleași poziții.\n")


# --- sursele --------------------------------------------------------------------------------------------------------

def gaseste_sursa(harta: dict[str, Any], nume: str) -> dict[str, Any]:
    surse = harta["surse"]
    exact = [s for s in surse if s["sursa"] == nume]
    if exact:
        return exact[0]
    potrivite = [s for s in surse if nume in s["sursa"]]
    if len(potrivite) != 1:
        raise SystemExit(f"sursa „{nume}” se potrivește cu {len(potrivite)} surse din hartă")
    return potrivite[0]


def grupa_sursei(harta: dict[str, Any], nume_sursa: str) -> str:
    gasite = [g for g, d in harta["grupe"].items() if nume_sursa in d["surse"]]
    if len(gasite) != 1:
        raise SystemExit(f"sursa {nume_sursa} e în {len(gasite)} grupe")
    return gasite[0]


def intervale(harta: dict[str, Any], nume: list[str]) -> list[tuple[str, int, int]]:
    """[(numele din hartă, început, sfârșit exclusiv)] în simboluri."""
    rez = []
    for n in nume:
        s = gaseste_sursa(harta, n)
        rez.append((s["sursa"], int(s["simbol_inceput"]), int(s["simbol_sfarsit"])))
    return rez


# --- ferestrele -----------------------------------------------------------------------------------------------------

def ating(inceputuri: np.ndarray, lung: int, interv: list[tuple[str, int, int]]) -> tuple[np.ndarray, np.ndarray]:
    """(atinge oricare interval, atinge dar NU e înăuntru = la margine)."""
    atinge = np.zeros(len(inceputuri), dtype=bool)
    margine = np.zeros(len(inceputuri), dtype=bool)
    sf = inceputuri + lung
    for _, lo, hi in interv:
        t = (inceputuri < hi) & (sf > lo)
        atinge |= t
        margine |= t & ((inceputuri < lo) | (sf > hi))
    return atinge, margine


def inlocuieste(inceputuri: np.ndarray, grupe: np.ndarray, scoase: np.ndarray, lung: int,
                tinte: list[tuple[str, int, int, int]], samanta: int) -> tuple[np.ndarray, np.ndarray, list[int]]:
    """`tinte` = [(nume, început, sfârșit exclusiv, indicele grupei)]. Întoarce (începuturi, grupe, câte pe țintă)."""
    rng = random.Random(samanta)
    ponderi = [hi - lo for _, lo, hi, _ in tinte]
    for _, lo, hi, _ in tinte:
        if hi - lo < lung:
            raise ValueError("o sursă țintă e mai scurtă decât o fereastră")
    poz, gr = inceputuri.copy(), grupe.copy()
    idx = np.flatnonzero(scoase)
    noi_poz = np.empty(len(idx), dtype=np.int64)
    noi_gr = np.empty(len(idx), dtype=np.uint8)
    cate = [0] * len(tinte)
    alegeri = range(len(tinte))
    for j in range(len(idx)):
        t = rng.choices(alegeri, weights=ponderi, k=1)[0]
        _, lo, hi, g = tinte[t]
        noi_poz[j] = rng.randint(lo, hi - lung)
        noi_gr[j] = g
        cate[t] += 1
    poz[idx], gr[idx] = noi_poz, noi_gr
    return poz, gr, cate


def surse_ferestrelor(inceputuri: np.ndarray, lung: int, granite: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Indicele sursei pentru primul și ultimul simbol al fiecărei ferestre (`granite` = începuturile surselor +
    sfârșitul ultimei, crescătoare)."""
    a = np.searchsorted(granite, inceputuri, side="right") - 1
    b = np.searchsorted(granite, inceputuri + lung - 1, side="right") - 1
    return a, b


def granite_sir(harta: dict[str, Any], index: dict[str, Any]) -> np.ndarray:
    g = [int(s["simbol_inceput"]) for s in harta["surse"]]
    g.append(int(harta["simboluri_total"]))
    for s in index["sursa"]["surse"][1:]:
        g.append(int(s["inceput"]) + int(s["simboluri"]))
    return np.array(g, dtype=np.int64)


def verifica_sir_si_harta(harta: dict[str, Any], index: dict[str, Any]) -> None:
    prima = index["sursa"]["surse"][0]
    if int(prima["inceput"]) != 0 or int(prima["simboluri"]) != int(harta["simboluri_total"]):
        raise SystemExit("prima sursă a șirului nu are mărimea hărții")
    if prima["sha256_tot"] != harta["bucati"]["sha256_tot"]:
        raise SystemExit("prima sursă a șirului nu e W2 din hartă (sha256_tot diferit)")


# --- pachetul -------------------------------------------------------------------------------------------------------

def fara_surse(din_pachet: Path, sir: Path, harta_cale: Path, scoate: list[str], in_surse: list[str], samanta: int,
               start: Path | None, iesire: Path) -> dict[str, Any]:
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    harta = json.loads(harta_cale.read_text(encoding="utf-8"))
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    verifica_sir_si_harta(harta, index)
    vechi = po.citeste_ferestre(din_pachet / "ferestre.bin")
    lung = int(vechi["context"]) + int(vechi["k"])
    nume_grupe = list(vechi["grupe"])
    i_scoase = intervale(harta, scoate)
    i_in = intervale(harta, in_surse)
    tinte = [(n, lo, hi, nume_grupe.index(grupa_sursei(harta, n))) for n, lo, hi in i_in]
    if start is not None:
        forma = pa.compara_forma(pa.forma_kgr(start), pa.forma_kgr(din_pachet / "start_f32.kgr"))
        if forma:
            raise SystemExit("startul nu are forma pachetului vechi: " + "; ".join(forma))

    t0 = time.perf_counter()
    scoase, margine = ating(vechi["inceputuri"], lung, i_scoase)
    poz, gr, cate = inlocuieste(vechi["inceputuri"], vechi["grupa"], scoase, lung, tinte, samanta)
    n = len(poz)
    scoase_pe_grupe = {g: int(((vechi["grupa"] == i) & scoase).sum()) for i, g in enumerate(nume_grupe)}
    pe_grupe = {g: int((gr == i).sum()) for i, g in enumerate(nume_grupe)}
    procente = {g: round(100.0 * c / n, 4) for g, c in pe_grupe.items()}

    iesire.mkdir(parents=True)
    po.scrie_ferestre(iesire / "ferestre.bin", poz, gr, int(vechi["pasi"]), int(vechi["adunare"]), int(vechi["lot"]),
                      int(vechi["context"]), int(vechi["k"]), nume_grupe)
    (iesire / "FORMAT.md").write_text(FORMAT_MD_V1, encoding="utf-8")
    shutil.copyfile(sir / "index.json", iesire / "index.json")
    reteta = json.loads((din_pachet / "reteta.json").read_text(encoding="utf-8"))
    start_info = reteta.get("start")
    if start is not None:
        shutil.copyfile(start, iesire / "start_f32.kgr")
        f = pa.forma_kgr(iesire / "start_f32.kgr")
        start_info = {"fisier": "start_f32.kgr", "din": Path(start).as_posix(), "sha256_sursa": pa._sha(start),
                      "copiat_neschimbat": True, "tensori": len(f["tensori"]),
                      "marime": f"{f['chei']['n_straturi']} × {f['chei']['n_emb']}",
                      "forma_ca_la": pa._rel(din_pachet / "start_f32.kgr"), "egal_cu_startul_din_windows": False,
                      "nota": "model deja antrenat (fără momentele AdamW: AdamW și rata pornesc de la zero)"}

    reteta["ce_este"] = ("S225 (C-205, brațul A): pachetul " + pa._rel(din_pachet) + " pe datele V1 — fără "
                         "TinyStories, fabule_ro și cod_instruct; ferestrele lor înlocuite cu wiki / web / cărți")
    reteta["amestec_inainte_de_v1"] = reteta.get("amestec")
    reteta["amestec"] = AMESTEC_V1
    reteta["din_pachet"] = pa._rel(din_pachet)
    reteta["amestec_v1"] = {
        "scoase": [n for n, _, _ in i_scoase], "intervale_scoase": [[lo, hi] for _, lo, hi in i_scoase],
        "in": [n for n, _, _ in i_in], "intervale_in": [[lo, hi] for _, lo, hi in i_in],
        "ponderi_in": [hi - lo for _, lo, hi in i_in], "samanta": samanta,
        "generator": "random.Random(samanta): pentru fiecare fereastră scoasă, în ordinea indicilor, "
                     "choices(surse, weights=simboluri), apoi randint(început, sfârșit − (context + K))",
        "regula": "scoasă = oricare simbol din [început, început + context + K) cade într-o sursă scoasă",
        "lungime_fereastra": lung, "ferestre_scoase": int(scoase.sum()),
        "procent_scoase": round(100.0 * scoase.sum() / n, 4), "la_margine": int(margine.sum()),
        "scoase_pe_grupe": scoase_pe_grupe, "inlocuite_pe_sursa": dict(zip([x for x, _, _ in i_in], cate)),
        "harta": {"cale": pa._rel(harta_cale), "sha256": pa._sha(harta_cale)}}
    reteta["ferestre"] = {**reteta.get("ferestre", {}), "pasi": int(vechi["pasi"]), "ferestre": n,
                          "pe_grupe": pe_grupe, "procente_pe_grupe": procente}
    reteta["start"] = start_info
    reteta.pop("sha256", None)
    fisiere = sorted(p.name for p in iesire.iterdir() if p.is_file() and p.name != "reteta.json")
    reteta["sha256"] = {f: pa._sha(iesire / f) for f in fisiere}
    (iesire / "reteta.json").write_text(json.dumps(reteta, ensure_ascii=False, indent=1), encoding="utf-8")
    toate = sorted(p.name for p in iesire.iterdir() if p.is_file())
    (iesire / "SHA256SUMS").write_text("".join(f"{pa._sha(iesire / f)}  {f}\n" for f in toate), encoding="utf-8")
    return {"iesire": pa._rel(iesire), "ferestre": n, "scoase": int(scoase.sum()),
            "procent_scoase": round(100.0 * scoase.sum() / n, 4), "la_margine": int(margine.sum()),
            "scoase_pe_grupe": scoase_pe_grupe, "inlocuite_pe_sursa": reteta["amestec_v1"]["inlocuite_pe_sursa"],
            "pe_grupe": pe_grupe, "procente_pe_grupe": procente, "secunde": round(time.perf_counter() - t0, 1),
            "sha256": {f: pa._sha(iesire / f) for f in toate}}


def verifica(pach: Path, din_pachet: Path, sir: Path, harta_cale: Path,
             tinte_procent: dict[str, float] | None = None) -> dict[str, Any]:
    probleme: list[str] = []
    sume = {}
    for rand in (pach / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        s, f = rand.split("  ", 1)
        sume[f] = s == pa._sha(pach / f)
        if not sume[f]:
            probleme.append(f"suma {f}")
    reteta = json.loads((pach / "reteta.json").read_text(encoding="utf-8"))
    v1 = reteta["amestec_v1"]
    harta = json.loads(harta_cale.read_text(encoding="utf-8"))
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    if (sir / "index.json").read_bytes() != (pach / "index.json").read_bytes():
        probleme.append("index.json din pachet ≠ cel al șirului")
    f = po.citeste_ferestre(pach / "ferestre.bin")
    v = po.citeste_ferestre(din_pachet / "ferestre.bin")
    lung = int(f["context"]) + int(f["k"])
    antet = all(v[k] == f[k] for k in ("pasi", "adunare", "lot", "context", "k", "grupe"))
    if not antet:
        probleme.append("antetul sau numele grupelor diferă")
    i_scoase = intervale(harta, v1["scoase"])
    i_in = intervale(harta, v1["in"])
    atinge_nou, _ = ating(f["inceputuri"], lung, i_scoase)
    scoase_vechi, _ = ating(v["inceputuri"], lung, i_scoase)
    pastrate_la_fel = bool(np.array_equal(f["inceputuri"][~scoase_vechi], v["inceputuri"][~scoase_vechi])
                           and np.array_equal(f["grupa"][~scoase_vechi], v["grupa"][~scoase_vechi]))
    if int(atinge_nou.sum()):
        probleme.append(f"{int(atinge_nou.sum())} ferestre ating sursele scoase")
    if not pastrate_la_fel:
        probleme.append("ferestrele păstrate diferă de pachetul vechi")
    noi_ok = np.zeros(int(scoase_vechi.sum()), dtype=bool)
    p_noi, g_noi = f["inceputuri"][scoase_vechi], f["grupa"][scoase_vechi]
    for n, lo, hi in i_in:
        g = f["grupe"].index(grupa_sursei(harta, n))
        noi_ok |= (p_noi >= lo) & (p_noi + lung <= hi) & (g_noi == g)
    if not noi_ok.all():
        probleme.append(f"{int((~noi_ok).sum())} ferestre noi nu sunt înăuntrul unei surse țintă cu grupa ei")
    granite = granite_sir(harta, index)
    a, b = surse_ferestrelor(f["inceputuri"], lung, granite)
    peste = (a != b) | (f["inceputuri"] < 0) | (f["inceputuri"] + lung > granite[-1])
    a0, b0 = surse_ferestrelor(v["inceputuri"], lung, granite)
    peste_vechi = (a0 != b0)
    n = len(f["inceputuri"])
    procente = {g: round(100.0 * int((f["grupa"] == i).sum()) / n, 4) for i, g in enumerate(f["grupe"])}
    abateri = {}
    for g, t in (tinte_procent or {}).items():
        abateri[g] = round(procente.get(g, 0.0) - t, 4)
        if abs(abateri[g]) > 0.1:
            probleme.append(f"grupa {g}: {procente.get(g)} % față de ținta {t} %")
    if int(peste.sum()) > int(peste_vechi[~scoase_vechi].sum()):
        probleme.append(f"{int(peste.sum())} ferestre trec granița unei surse (în vechiul păstrat: "
                        f"{int(peste_vechi[~scoase_vechi].sum())})")
    rez = {"sume": sume, "ferestre": n, "scoase_vechi": int(scoase_vechi.sum()), "ating_scoasele": int(atinge_nou.sum()),
           "pastrate_la_fel": pastrate_la_fel, "antet_la_fel": antet, "noi_inauntru": bool(noi_ok.all()),
           "peste_o_granita": int(peste.sum()), "peste_o_granita_in_vechi_pastrate": int(peste_vechi[~scoase_vechi].sum()),
           "procente_pe_grupe": procente, "abateri_de_la_tinte": abateri, "probleme": probleme, "ok": not probleme}
    return rez


def _tinte(text: str | None) -> dict[str, float] | None:
    if not text:
        return None
    return {k: float(x) for k, x in (p.split("=") for p in text.split(","))}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fara-surse")
    s.add_argument("--din-pachet", required=True, type=Path)
    s.add_argument("--sir", required=True, type=Path)
    s.add_argument("--harta", required=True, type=Path)
    s.add_argument("--scoate", nargs="+", required=True)
    s.add_argument("--in", dest="in_surse", nargs="+", required=True)
    s.add_argument("--samanta", required=True, type=int)
    s.add_argument("--start", type=Path, default=None)
    s.add_argument("--iesire", required=True, type=Path)
    s = sub.add_parser("verifica")
    s.add_argument("--pachet", required=True, type=Path)
    s.add_argument("--din-pachet", required=True, type=Path)
    s.add_argument("--sir", required=True, type=Path)
    s.add_argument("--harta", required=True, type=Path)
    s.add_argument("--tinte", default=None, help="de ex. wiki=30.26,web=28.37,carti=8.52 (procente)")
    a = p.parse_args(argv)
    if a.cmd == "fara-surse":
        rez = fara_surse(a.din_pachet, a.sir, a.harta, a.scoate, a.in_surse, a.samanta, a.start, a.iesire)
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.din_pachet, a.sir, a.harta, _tinte(a.tinte))
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
