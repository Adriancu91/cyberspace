"""S165 (C-183 A0, L2 + L3): pachetul de pornire pentru o antrenare a laboratorului rulată în OS (Cyber-GPU), ca ea să
pornească EXACT ca rularea din Windows: aceleași greutăți de start, aceleași ferestre de text în aceeași ordine, aceeași
rețetă. Importă din `unelte/laborator_date.py`, `laborator_trepte.py`, `exporta_greutati.py` (neschimbate).

Argumentele rețetei se iau din `rezultat.json` al unei rulări din Windows (`--din-rulare`), nu din memorie; sămânța se
poate schimba (`--samanta`). În `<iesire>/`:
- `ferestre.bin` — începutul (și grupa) fiecărei ferestre, în ordinea în care le trage `ModelDate.bucla_date`: pentru
  fiecare pas, `adunare` loturi a câte `lot` ferestre. Formatul: `<iesire>/FORMAT.md`.
- `start_f32.kgr` — greutățile înainte de primul pas (KGR1 F32 + cheile `kronos.*` din `unelte/kgr1_in_model_pt.py`, deci
  se poate face și `model.pt` din el). Inițializarea pe DISPOZITIVUL RULĂRII: rețeta din Windows e pe placă, iar acolo
  încorporările (`normal_` după `.to(cuda)`) se trag cu generatorul plăcii, nu cu al procesorului. Fără placă, unealta
  refuză, afară de `--init-procesor` (doar la probe: atunci `reteta.json` scrie că NU e startul rulării din Windows) sau
  `--fara-start` (pachetul fără greutăți).
- `reteta.json` — toate setările + SHA-256 pentru fișierele pachetului și pentru datele citite; `SHA256SUMS`.

    python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S160_A_t38 --samanta 1163 \\
        --rulari-referinta lucru/laborator/S160_A_t38 lucru/laborator/S160_A_t38_conf --iesire lucru/pachet_os/S160_A_t38_s1163
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from unelte import kgr1_in_model_pt as kmp  # noqa: E402
from unelte import laborator_date as ld  # noqa: E402
from unelte import laborator_trepte as lt  # noqa: E402

MAGIC = b"KFE1"
VERSIUNE = 1
REZERVA_PASI = 1.3
FARA_GRUPA = 255  # fără --amestec: tragerea uniformă (torch.randint) nu are grupă

FORMAT_MD = """# `ferestre.bin` (KFE1, versiunea 1)

Scris de `unelte/pachet_os.py` (S165). Totul little-endian.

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
| apoi | N = pași × adunare × lot începuturi (în simboluri, în șirul W2) | int64 × N |
| apoi | N grupe (indicele în lista de nume; 255 = fără amestec, tragere uniformă) | uint8 × N |

Fereastra i (i = (pas × adunare + lot_din_pas) × lot + j) începe la `inceput[i]` în șirul de simboluri al datelor W2
(`lucru/bucati/w2_amestec_be12`, citit ca `ModelTrepte._sirul`) și are:
- **context + K** simboluri cât bucla e în faza pe bucăți (după CEAS: primele `minute_bucati` minute);
- **context + 1** simboluri după aceea.
Începuturile NU depind de fază (aceeași tragere în ambele): doar lungimea ferestrei se schimbă, iar trecerea se face după
ceas, nu la un pas fix. Pașii rulării de referință pe faze sunt în `reteta.json` → `referinta`.
"""


# --- rețeta ---------------------------------------------------------------------------------------------------------

def argumente_din_rulare(dosar: str | Path, samanta: int | None = None) -> argparse.Namespace:
    """Argumentele `laborator_date` ale unei rulări (din `rezultat.json`), trecute prin parserul uneltei (aceleași
    implicite, aceleași verificări). Sămânța se poate înlocui."""
    rez = json.loads((Path(dosar) / "rezultat.json").read_text(encoding="utf-8"))
    vechi = dict(rez["argumente"])
    if samanta is not None:
        vechi["samanta"] = samanta
    implicite = vars(ld.parser().parse_args(["--reteta", "0", "--iesire", "x"]))
    lipsa = sorted(set(implicite) - set(vechi))
    if lipsa:
        raise SystemExit(f"rularea {dosar} n-are argumentele {lipsa}: nu e o rulare laborator_date")
    a = argparse.Namespace(**{k: vechi[k] for k in implicite})
    if a.reteta == 1 and (a.k < 2 or a.minute_bucati <= 0):
        raise SystemExit("rețeta 1 cere --k ≥ 2 și --minute-bucati > 0")
    if a.amestec_2 is not None:
        raise SystemExit("--amestec-2 schimbă tragerea după ceas: pachetul de acum nu știe asta")
    if getattr(a, "ferestre_trepte", None):  # S179: L3 schimbă lungimea ferestrelor după ceas
        raise SystemExit("rularea are --ferestre-trepte (L3): formatul v1 nu poate descrie L3, vezi PACHET_OS.md")
    return a


def referinta(dosare: list[str]) -> dict[str, Any]:
    """Pașii rulărilor din Windows (pe faze) și cât trebuie să acopere lista de ferestre."""
    rulari = []
    for d in dosare:
        rez = json.loads((Path(d) / "rezultat.json").read_text(encoding="utf-8"))
        b = rez["bucla"]
        rulari.append({"dosar": Path(d).as_posix(), "samanta": rez["argumente"]["samanta"], "pasi": b["pasi"],
                       "pasi_bucati": b["pe_faza"]["bucati"]["pasi"], "pasi_simboluri": b["pe_faza"]["simboluri"]["pasi"],
                       "secunde_bucla": b["secunde_bucla"], "versiuni": rez.get("versiuni")})
    cel_mai_lung = max(r["pasi"] for r in rulari)
    return {"rulari": rulari, "pasi_max": cel_mai_lung, "rezerva": REZERVA_PASI,
            "pasi_ceruti": math.ceil(REZERVA_PASI * cel_mai_lung)}


# --- ferestrele -----------------------------------------------------------------------------------------------------

def tragator(a: argparse.Namespace, setari: dict[str, Any], harta: dict[str, Any]):
    """(trage(lot, generator) → (începuturi, grupe), numele grupelor) — exact cum trage `laborator_date.main`."""
    if a.amestec is not None:
        intervale = {g: harta["grupe"][g]["intervale"] for g in ld.GRUPE}
        am = ld.Amestec(ld.TragereGrupe(intervale, ld.lungime_fereastra(setari)), ld.citeste_amestec(a.amestec, harta))

        def trage(lot: int, gen: torch.Generator) -> tuple[np.ndarray, np.ndarray]:
            poz = am.trage(lot, gen, 0.0)
            return poz.numpy().astype(np.int64), am.trase[0][-1].astype(np.uint8)

        return trage, list(ld.GRUPE)
    lungime, ctx, k = int(harta["simboluri_total"]), int(setari["context"]), int(setari["k_bucata"])

    def trage_uniform(lot: int, gen: torch.Generator) -> tuple[np.ndarray, np.ndarray]:
        poz = torch.randint(lungime - ctx - k, (lot,), generator=gen)  # ca ModelDate.bucla_date cu trage=None
        return poz.numpy().astype(np.int64), np.full(lot, FARA_GRUPA, dtype=np.uint8)

    return trage_uniform, list(ld.GRUPE)


def trage_ferestre(trage, samanta: int, pasi: int, adunare: int, lot: int) -> tuple[np.ndarray, np.ndarray]:
    gen = torch.Generator(device="cpu").manual_seed(samanta)  # ca bucla_date(samanta_loturi=a.samanta)
    poz = np.empty(pasi * adunare * lot, dtype=np.int64)
    grupe = np.empty(pasi * adunare * lot, dtype=np.uint8)
    i = 0
    for _ in range(pasi * adunare):
        p, g = trage(lot, gen)
        poz[i : i + lot], grupe[i : i + lot] = p, g
        i += lot
    return poz, grupe


def scrie_ferestre(cale: Path, poz: np.ndarray, grupe: np.ndarray, pasi: int, adunare: int, lot: int, context: int,
                   k: int, nume_grupe: list[str]) -> None:
    if len(poz) != pasi * adunare * lot or len(grupe) != len(poz):
        raise ValueError("numărul de ferestre nu se potrivește cu pași × adunare × lot")
    with cale.open("wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<IQIIIII", VERSIUNE, pasi, adunare, lot, context, k, len(nume_grupe)))
        for g in nume_grupe:
            b = g.encode("utf-8")
            f.write(struct.pack("<I", len(b)))
            f.write(b)
        f.write(poz.astype("<i8").tobytes())
        f.write(grupe.astype(np.uint8).tobytes())


def citeste_ferestre(cale: str | Path) -> dict[str, Any]:
    b = Path(cale).read_bytes()
    if b[:4] != MAGIC:
        raise ValueError(f"{cale}: nu e ferestre.bin (KFE1)")
    versiune, pasi, adunare, lot, context, k, n_grupe = struct.unpack_from("<IQIIIII", b, 4)
    if versiune != VERSIUNE:
        raise ValueError(f"{cale}: versiunea {versiune}")
    poz = 4 + struct.calcsize("<IQIIIII")
    nume = []
    for _ in range(n_grupe):
        (n,) = struct.unpack_from("<I", b, poz)
        nume.append(b[poz + 4 : poz + 4 + n].decode("utf-8"))
        poz += 4 + n
    total = pasi * adunare * lot
    inceputuri = np.frombuffer(b, dtype="<i8", count=total, offset=poz).astype(np.int64)
    grupe = np.frombuffer(b, dtype=np.uint8, count=total, offset=poz + 8 * total).copy()
    if poz + 9 * total != len(b):
        raise ValueError(f"{cale}: mărimea nu se potrivește cu antetul")
    return {"pasi": pasi, "adunare": adunare, "lot": lot, "context": context, "k": k, "grupe": nume,
            "inceputuri": inceputuri, "grupa": grupe}


# --- greutățile de start --------------------------------------------------------------------------------------------

def model_la_pasul_0(setari: dict[str, Any]) -> ld.ModelDate:
    """Modelul exact ca în `laborator_date.main` înainte de buclă (aceeași clasă, aceleași setări, aceeași ordine)."""
    from module.tokenizer_bpe import TokenizerBPE

    model = ld.ModelDate(**setari)
    model.tok = TokenizerBPE.incarca(model.cale_tokenizer)
    model._pregateste_reteaua()
    return model


def salvat_din_model(model: Any) -> dict[str, Any]:
    """Ce ar scrie `model.salveaza` (fără să atingă discul)."""
    return model._stare_de_salvat()


# --- sumele ---------------------------------------------------------------------------------------------------------

def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with cale.open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def sume_date() -> dict[str, Any]:
    """SHA-256 pentru tot ce citește bucla din date: bucățile W2, indexul lor, harta, tokenizerul."""
    bucati = RADACINA / lt.BUCATI
    fisiere = sorted(p for p in bucati.iterdir() if p.is_file())
    return {"bucati": {p.name: {"sha256": sha256(p), "octeti": p.stat().st_size} for p in fisiere},
            "director_bucati": lt.BUCATI,
            "harta": {"cale": ld.HARTA, "sha256": sha256(RADACINA / ld.HARTA)},
            "tokenizer": {"cale": lt.TOKENIZER, "sha256": sha256(RADACINA / lt.TOKENIZER)}}


# --- unealta --------------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--din-rulare", required=True, help="dosarul unei rulări laborator_date (cu rezultat.json)")
    p.add_argument("--samanta", type=int, default=None, help="altfel sămânța rulării")
    p.add_argument("--rulari-referinta", nargs="+", required=True,
                   help="rulările din Windows după care se socotesc pașii (1,3 × cea mai lungă)")
    p.add_argument("--pasi", type=int, default=None, help="altfel 1,3 × pașii celei mai lungi rulări de referință")
    p.add_argument("--iesire", required=True)
    start = p.add_mutually_exclusive_group()
    start.add_argument("--init-procesor", action="store_true", help="doar la probe: startul pe procesor (NU = Windows)")
    start.add_argument("--fara-start", action="store_true", help="fără start_f32.kgr")
    p.add_argument("--fara-sume-date", action="store_true", help="doar la probe: fără SHA pe bucățile de date (2,5 GB)")
    a = p.parse_args(argv)

    iesire = Path(a.iesire)
    if not iesire.is_absolute():
        iesire = RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    ar = argumente_din_rulare(a.din_rulare, a.samanta)
    ref = referinta(a.rulari_referinta)
    pasi = a.pasi if a.pasi is not None else ref["pasi_ceruti"]
    if pasi < ref["pasi_ceruti"] and a.pasi is not None:
        print(f"ATENȚIE: {pasi} pași < {ref['pasi_ceruti']} (1,3 × {ref['pasi_max']})", file=sys.stderr)

    dispozitiv_init = ar.dispozitiv
    if not a.fara_start and dispozitiv_init == "cuda" and not a.init_procesor and not torch.cuda.is_available():
        raise SystemExit("rețeta e pe placă: startul exact cere inițializarea pe placă (CUDA nu e disponibil). "
                         "Pentru probe: --init-procesor; pachet fără greutăți: --fara-start")
    if a.init_procesor:
        dispozitiv_init = "cpu"
    setari = lt.setari_model(argparse.Namespace(**{**vars(ar), "dispozitiv": dispozitiv_init}))
    harta = ld.citeste_harta(ar.harta)

    iesire.mkdir(parents=True)
    trage, nume_grupe = tragator(ar, setari, harta)
    poz, grupe = trage_ferestre(trage, ar.samanta, pasi, ar.adunare, ar.lot)
    if (poz + ld.lungime_fereastra(setari) > int(harta["simboluri_total"])).any() or (poz < 0).any():
        raise SystemExit("o fereastră iese din șirul de simboluri")
    scrie_ferestre(iesire / "ferestre.bin", poz, grupe, pasi, ar.adunare, ar.lot, int(setari["context"]),
                   int(setari["k_bucata"]), nume_grupe)
    (iesire / "FORMAT.md").write_text(FORMAT_MD, encoding="utf-8")

    start_info: dict[str, Any] | None = None
    if not a.fara_start:
        model = model_la_pasul_0(setari)
        salvat = salvat_din_model(model)
        kmp.salvat_in_kgr1(salvat, iesire / "start_f32.kgr",
                           sursa=f"pachet_os: pasul 0, {Path(a.din_rulare).as_posix()}, sămânța {ar.samanta}")
        start_info = {"fisier": "start_f32.kgr", "init_pe": dispozitiv_init,
                      "egal_cu_startul_din_windows": dispozitiv_init == ar.dispozitiv,
                      "parametri": sum(t.numel() for t in model.retea.parameters())}

    grupe_trase = {g: int((grupe == i).sum()) for i, g in enumerate(nume_grupe)}
    reteta: dict[str, Any] = {
        "ce_este": "S165 (C-183 A0): rețeta unei antrenări laborator_date, ca să pornească în OS exact ca în Windows",
        "din_rulare": Path(a.din_rulare).as_posix(), "samanta": ar.samanta,
        "argumente": vars(ar),
        "comanda_windows": "python -X utf8 unelte/laborator_date.py " + " ".join(_argv_din(ar)),
        "setari_model": {**setari, "cale_tokenizer": lt.TOKENIZER, "dispozitiv": ar.dispozitiv},
        "optimizator": {"fel": "AdamW", "beta1": 0.9, "beta2": 0.999, "eps": 1e-8, "scaderea_greutatilor": 0.1,
                        "taierea_gradientului": 1.0, "rata_varf": ar.rata,
                        "rata_dupa_ceas": "încălzire liniară în incalzire_secunde, constantă, răcire liniară la 0 în "
                                          "ultimele racire_secunde ale bugetului (ModelTrepte.rata_dupa_ceas)",
                        "pierderea_pe_pas": "media celor `adunare` loturi (pierderea ÷ adunare, gradientele adunate)"},
        "precizie": "bf16 cu autocast pe placă (dacă torch.cuda.is_bf16_supported()), greutățile și AdamW în float32",
        "faze": {"buget_secunde": ar.minute * 60.0, "bucati_secunde": setari["minute_bucati"] * 60.0,
                 "k_bucata": setari["k_bucata"], "lungime_fereastra_bucati": int(setari["context"]) + int(setari["k_bucata"]),
                 "lungime_fereastra_simboluri": int(setari["context"]) + 1,
                 "nota": "faza după ceas; începuturile ferestrelor sunt aceleași în ambele faze"},
        "amestec": {"text": ar.amestec,
                    "ponderi": ld.citeste_amestec(ar.amestec, harta) if ar.amestec is not None else None},
        "la_sfarsit": {"examene": not ar.fara_examene, "r1": not ar.fara_r1, "martori": ar.martori,
                       "ce": "laborator_trepte.examene (română curat, examen_bpb) + martori_date.masoara_model"},
        "ferestre": {"fisier": "ferestre.bin", "pasi": pasi, "ferestre": int(len(poz)),
                     "pe_grupe": grupe_trase, "rezerva_fata_de_cea_mai_lunga": pasi / ref["pasi_max"]},
        "referinta": ref,
        "start": start_info,
    }
    if not a.fara_sume_date:
        reteta["date"] = sume_date()
    fisiere = sorted(p.name for p in iesire.iterdir() if p.is_file() and p.name != "reteta.json")
    reteta["sha256"] = {f: sha256(iesire / f) for f in fisiere}
    (iesire / "reteta.json").write_text(json.dumps(reteta, ensure_ascii=False, indent=1), encoding="utf-8")
    toate = sorted(p.name for p in iesire.iterdir() if p.is_file())
    (iesire / "SHA256SUMS").write_text("".join(f"{sha256(iesire / f)}  {f}\n" for f in toate), encoding="utf-8")
    print(json.dumps({"iesire": iesire.as_posix(), "samanta": ar.samanta, "pasi": pasi, "ferestre": int(len(poz)),
                      "start": start_info, "sha256": {f: sha256(iesire / f) for f in toate}}, ensure_ascii=False))
    return 0


def _argv_din(a: argparse.Namespace) -> list[str]:
    """Linia de comandă `laborator_date` echivalentă (doar ce diferă de implicite + cele obligatorii)."""
    implicite = vars(ld.parser().parse_args(["--reteta", "0", "--iesire", "x"]))
    out = ["--reteta", str(a.reteta)]
    for k, v in vars(a).items():
        if k in ("reteta",) or (k != "iesire" and v == implicite[k]):
            continue
        opt = "--" + k.replace("_", "-")
        if isinstance(v, bool):
            if v:
                out.append(opt)
        elif v is not None:
            out += [opt, str(v)]
    return out


if __name__ == "__main__":
    raise SystemExit(main())
