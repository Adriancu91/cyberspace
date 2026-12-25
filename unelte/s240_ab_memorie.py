"""S240: A / B-ul piesei „memoria numărată” (module/memorie_numarata.py) — doar procesor, placa neatinsă.

A = modelul copiei S228_bratA prin piesa OPRITĂ (implicit; și cu tabelul încărcat și λ = 0); B = aceeași piesă cu
λ = 0,07 (din `config/ab_memorie_numarata.toml`). Pragurile L-0 … L-4: `docs/preinregistrari/2026-12-25_legarea_memoriei_ab.md`.

    python -X utf8 unelte/s240_ab_memorie.py ruleaza --iesire lucru/s240/s240.json
    python -X utf8 unelte/s240_ab_memorie.py ram --iesire lucru/s240/ram.json     (L-4a, proces separat)

Pașii făcuți stau în `<iesire>_pasi/` (o reluare îi sare); refuză dacă ieșirea există.
"""

from __future__ import annotations

import os

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

CONFIG = "config/ab_memorie_numarata.toml"
MODEL_PT = "lucru/os/S228_bratA/model.pt"
SHA_KGR = "98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7"
SHA_PT = "b10f71f0a7a7c7265a8c5e11e92143211867db969f098681393517ee1527b901"
S228_NOTE = {"romana": 1.1440494509570758, "examen_bpb": 1.5091276807237952, "cod": 0.8848831714456424,
             "numere": 0.482243413178535, "fabule": 0.8441666284881907, "europarl": 0.7772668686342481}
S229_B = {"romana": 1.1091821752470448, "N1": 0.2174043962047037}
S234 = "lucru/a2/s234_lucru/pasi"
PACHET = "lucru/pachet_os/S225_A_v1_t304"
SIR = "lucru/bucati/w2conv_kc1_be12"
VAZUTE = 2807136
LUNGIME = 516
BRATE_SCRIS = [("lam0_argmax", "oprit_argmax", None, None),
               ("B_argmax", "T1_007_argmax", None, None),
               ("B_t08_s1", "T1_007_t08_s1", 0.8, 1),
               ("B_t08_s2", "T1_007_t08_s2", 0.8, 2)]


def spune(*x: Any) -> None:
    print(time.strftime("%H:%M:%S"), *x, flush=True)


def config() -> dict[str, Any]:
    return tomllib.loads((RADACINA / CONFIG).read_text(encoding="utf-8"))["inferenta"]


def piesa_din_config(doar_cale: bool = False) -> Any:
    from kronos.registru import Registru

    c = config()
    setari = {k: (str(RADACINA / v) if k in ("cale", "cale_tabel") else v) for k, v in c["setari"].items()}
    if doar_cale:
        setari = {"cale": setari["cale"]}
    return Registru().creeaza("inferenta", c["modul"], setari).instanta


class Adaptor:
    """Modelul PyTorch văzut prin piesă, pentru examenele care cer `biti_pentru` / `genereaza`.
    Oprită: exact metodele modelului. Pornită: log p ale modelului (bucățile lui `biti_pentru`), apoi amestecul piesei."""

    def __init__(self, model: Any, piesa: Any) -> None:
        self.model, self.piesa = model, piesa
        self.inregistrari: list[dict[str, np.ndarray]] = []

    def __getattr__(self, nume: str) -> Any:
        return getattr(self.model, nume)

    def biti_pentru(self, text: str) -> float:
        if not self.piesa.pornita:
            return self.model.biti_pentru(text)
        from unelte import a2_memoria_numarata as a2

        if not text:
            return 0.0
        ids = self.model.tok.codifica(text)
        lp, buc = a2.logp_text(self.model, ids)
        b = self.piesa.biti_pozitii(lp, np.asarray(ids, dtype=np.int64), np.arange(1, len(ids)))
        self.inregistrari.append({"a": -lp / math.log(2), "b": b, "buc": buc})
        return math.log2(self.model.tok.marime) + float(b.sum())

    def genereaza(self, inceput: str, lungime: int) -> str:
        return self.model.genereaza(inceput, lungime)


def note_text(m: Any, date: Any) -> dict[str, Any]:
    """Română (ExamenRomana 100.000), `examen_bpb`, martorii — fiecare cu biții pe poziții dacă `m` e B."""
    import torch

    from module.examen_bpb import ExamenBpb
    from module.examen_romana import ExamenRomana
    from unelte.martori_date import felii

    rez: dict[str, Any] = {}
    poz: dict[str, Any] = {}
    with torch.no_grad():
        inr = getattr(m, "inregistrari", None)
        t = time.time()
        r = ExamenRomana(caractere=100_000, cu_r1=False).examineaza(m, date)
        rez["romana"] = float(r["romana_bpb"])
        rez["romana_pe_text"] = {k: float(v) for k, v in r.items() if k.startswith("bpb_")}
        if inr is not None:
            poz["romana"] = list(inr)
            inr.clear()
        rez["examen_bpb"] = float(ExamenBpb().examineaza(m, date)["val_bpb"])
        if inr is not None:
            poz["examen_bpb"] = list(inr)
            inr.clear()
        for nume, f in felii().items():
            rez[nume] = float(m.biti_pentru(f["text"])) / f["octeti"]
            if inr is not None:
                poz[nume] = list(inr)
                inr.clear()
        rez["secunde"] = round(time.time() - t, 1)
    return {"note": rez, "pozitii": poz}


def jumatati(inregistrari: list[dict[str, np.ndarray]]) -> dict[str, Any]:
    a = np.concatenate([x["a"] for x in inregistrari])
    b = np.concatenate([x["b"] for x in inregistrari])
    buc = np.concatenate([x["buc"] for x in inregistrari])
    rez = {}
    for nume, m in (("pare", buc % 2 == 0), ("impare", buc % 2 == 1)):
        rez[nume] = {"simboluri": int(m.sum()), "delta_procente": float(100 * (b[m].sum() - a[m].sum()) / a[m].sum())}
    rez["zgomot_procente"] = abs(rez["pare"]["delta_procente"] - rez["impare"]["delta_procente"])
    rez["delta_procente_pozitii"] = float(100 * (b.sum() - a.sum()) / a.sum())
    return rez


def n1(model: Any, piesa: Any | None) -> float:
    """EC-1 N1 (conv_bpb). Fără piesă sau oprită: exact `examen_ec1.conv_bpb`; pornită: log p ale răspunsurilor
    (`a2.logp_raspuns`, ca la S229) + amestecul piesei."""
    from unelte import a2_memoria_numarata as a2
    from unelte.examen_ec1 import SET, citeste_jsonl, conv_bpb

    perechi = citeste_jsonl(RADACINA / SET)
    if piesa is None or not piesa.pornita:
        return float(conv_bpb(model if piesa is None else Adaptor(model, piesa), perechi)["conv_bpb"])
    biti = octeti = 0.0
    for p in perechi:
        ids, lp, o = a2.logp_raspuns(model, p)
        biti += float(piesa.biti_pozitii(lp, ids, np.arange(len(ids) - len(lp), len(ids))).sum())
        octeti += o
    return biti / octeti


def completeaza(model: Any, piesa: Any, inceput: str, max_simboluri: int) -> str:
    """`a2b.completeaza_rand_mem` cu piesa: oprită = argmax pe logits (exact bucla EC-1); pornită = argmax pe amestec."""
    import torch

    from unelte.examen_ec1 import gata_randul

    ctx = model.setari["context"]
    simboluri = model.tok.codifica(inceput or " ")
    noi: list[int] = []
    with torch.no_grad():
        for _ in range(max_simboluri):
            toate = simboluri + noi
            idx = torch.tensor([toate[-ctx:]], dtype=torch.long, device=model.dispozitiv)
            logits = model.retea(idx, None)[0, -1]
            if not piesa.pornita:
                noi.append(int(logits.argmax().item()))
            else:
                p = torch.softmax(logits.float().double(), dim=-1).numpy()
                noi.append(int(np.argmax(piesa.amesteca(p, toate))))
            if gata_randul(model.tok.decodeaza(noi)):
                break
    return model.tok.decodeaza(noi)


def n2_n4(model: Any, piesa: Any) -> dict[str, Any]:
    from module.model_conversatie import intrebarea
    from unelte import examen_chat, examen_formulari
    from unelte.examen_ec1 import EXAMEN_CHAT, EXAMEN_FORMULARI, SIMBOLURI_CHAT

    rez = {}
    for cheie, unealta, cale in (("N2", examen_chat, EXAMEN_CHAT), ("N4", examen_formulari, EXAMEN_FORMULARI)):
        examen = json.loads((RADACINA / cale).read_text(encoding="utf-8"))
        rasp = {p["id"]: unealta.taie(completeaza(model, piesa, intrebarea(p["intrebare"]), SIMBOLURI_CHAT))
                for p in examen["perechi"]}
        nota = unealta.noteaza(examen, rasp)
        parti = {}
        for nume, rest in (("pare", 0), ("impare", 1)):
            sub = {**examen, "perechi": [p for i, p in enumerate(examen["perechi"]) if i % 2 == rest]}
            parti[nume] = unealta.noteaza(sub, rasp)["total"]
        rez[cheie] = {"total": nota["total"], "total_din": nota.get("total_din"), "pare": parti["pare"],
                      "impare": parti["impare"], "raspunsuri": rasp}
    return rez


def genereaza(model: Any, piesa: Any, inceputuri: np.ndarray, temperatura: float | None, samanta: int | None,
              n: int = 96, lot: int = 100) -> tuple[np.ndarray, dict[str, Any]]:
    """`a2b.genereaza` cu piesa în locul tabelului (aceleași trageri). Măsoară timpul piesei pe pas."""
    from unelte import a2b_memoria_generare as a2b

    B = len(inceputuri)
    rez = np.zeros((B, n), dtype=np.int64)
    sec_piesa, pasi_piesa = 0.0, 0
    for j0 in range(0, B, lot):
        secv = np.asarray(inceputuri[j0:j0 + lot], dtype=np.int64)
        rng = [np.random.default_rng([samanta, j0 + r]) for r in range(len(secv))] if temperatura else None
        for _ in range(n):
            logits, p = a2b.p_model_ultim(model, secv)
            urm = np.zeros(len(secv), dtype=np.int64)
            for r in range(len(secv)):
                u = float(rng[r].random()) if rng else None
                if not piesa.pornita and temperatura is None:
                    urm[r] = int(logits[r].argmax().item())
                    continue
                t = time.perf_counter()
                pm = piesa.amesteca(p[r], secv[r])
                sec_piesa += time.perf_counter() - t
                pasi_piesa += 1
                urm[r] = a2b.alege(pm, temperatura, u)
            secv = np.concatenate([secv, urm[:, None]], axis=1)
        rez[j0:j0 + lot] = secv[:, -n:]
    return rez, {"pasi_piesa": pasi_piesa, "ms_piesa_pe_pas": 1000 * sec_piesa / pasi_piesa if pasi_piesa else None}


def cauta_lungimi(raspunsuri: dict[str, np.ndarray], lucru: Path, procese: int = 8) -> dict[str, list[int]]:
    """Cea mai lungă bucată văzută, pentru fiecare răspuns — exact căutarea S234 (`a2b.cauta`)."""
    import pickle
    from multiprocessing import Pool

    from unelte import a2b_memoria_generare as a2b
    from unelte import pachet_os as po

    fe = po.citeste_ferestre(RADACINA / PACHET / "ferestre.bin")
    inc_fe = np.sort(fe["inceputuri"][:VAZUTE])
    toate = [r for x in raspunsuri.values() for r in x]
    cer = a2b.cereri_hash(toate)
    with open(lucru / "cereri.pkl", "wb") as f:
        pickle.dump(cer, f)
    np.save(lucru / "inceputuri_fe.npy", inc_fe)
    index = json.loads((RADACINA / SIR / "index.json").read_text(encoding="utf-8"))
    sarcini = [(str(RADACINA / SIR), int(bu["inceput"]), int(bu["inceput"]) + int(bu["simboluri"]),
                str(lucru / "inceputuri_fe.npy"), LUNGIME, str(lucru / "cereri.pkl")) for bu in index["bucati"]]
    with Pool(procese) as pool:
        gas = a2b.aduna_cautari(list(pool.imap_unordered(a2b._lucrator_cauta, sarcini)))
    return {n: [int(a2b.cea_mai_lunga(r, gas, inc_fe, LUNGIME)) for r in x] for n, x in raspunsuri.items()}


class Pasi:
    def __init__(self, dosar: Path) -> None:
        self.d = dosar
        dosar.mkdir(parents=True, exist_ok=True)

    def are(self, n: str) -> bool:
        return (self.d / f"{n}.json").exists()

    def scrie(self, n: str, x: Any) -> None:
        (self.d / f"{n}.json").write_bytes(json.dumps(x, ensure_ascii=False, indent=1, default=float).encode("utf-8"))

    def citeste(self, n: str) -> Any:
        return json.loads((self.d / f"{n}.json").read_text(encoding="utf-8"))


def ruleaza(iesire: Path) -> int:
    import torch

    from module.date_bucati import DateBucati
    from unelte import a2_memoria_numarata as a2
    from unelte import a2b_memoria_generare as a2b
    from unelte import laborator_trepte as lt
    from unelte.martori_date import incarca

    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu rulez a doua oară")
    pasi = Pasi(iesire.parent / (iesire.stem + "_pasi"))
    T0 = time.time()
    torch.set_num_threads(max(1, (os.cpu_count() or 2) - 2))
    assert not torch.cuda.is_available(), "placa e vizibilă"

    # 0. sumele modelului
    c = config()
    sha_kgr = a2.sha256(RADACINA / c["setari"]["cale"])
    sha_pt = a2.sha256(RADACINA / MODEL_PT)
    if sha_kgr != SHA_KGR or sha_pt != SHA_PT:
        raise SystemExit(f"sumele modelului: kgr {sha_kgr}, pt {sha_pt} — nu cele cerute: nimic făcut")
    spune("model ✓", sha_kgr[:8], sha_pt[:8])
    model = incarca(RADACINA / MODEL_PT, "cpu")
    model.retea.eval()
    date = DateBucati(lt.BUCATI, lt.VALIDARE, lt.TOKENIZER)

    # 1. piesele: implicită (fără tabel), cu tabel (B, din configurare) și cu tabel la λ = 0
    implicita = piesa_din_config(doar_cale=True)  # doar modelul: tot restul implicit (λ = 0, fără tabel)
    assert implicita.tabel is None and implicita.lam == 0.0
    t = time.perf_counter()
    B = piesa_din_config()
    sec_incarcare = time.perf_counter() - t
    lam0 = B.cu_lam(0.0)
    assert B.pornita and not lam0.pornita and not implicita.pornita
    pasi.scrie("incarcare", {"secunde_constructor": sec_incarcare, "secunde_tabel": B.tabel.secunde_incarcare,
                             "suma": B.tabel.suma, "octeti": B.tabel.octeti, "lam": B.lam, "alfa": B.alfa,
                             "ordin": B.ordin})
    spune(f"tabelul încărcat și verificat în {sec_incarcare:.1f} s ({B.tabel.octeti / 1e9:.2f} GB, {B.tabel.suma[:12]}…)")

    # 2. notele pe text: modelul singur, piesa implicită, piesa cu λ = 0, B
    for nume, m in (("A_model", model), ("A_implicita", Adaptor(model, implicita)), ("A_lam0", Adaptor(model, lam0))):
        if not pasi.are(nume):
            r = note_text(m, date)["note"]
            r["N1"] = n1(model, None if m is model else m.piesa)
            pasi.scrie(nume, r)
            spune(nume, r)
    if not pasi.are("B"):
        ad = Adaptor(model, B)
        r = note_text(ad, date)
        t = time.time()
        r["note"]["N1"] = n1(model, B)
        r["note"]["secunde_N1"] = round(time.time() - t, 1)
        jum = {k: jumatati(v) for k, v in r["pozitii"].items()}
        pasi.scrie("B", {"note": r["note"], "jumatati": jum})
        spune("B", r["note"])

    # 3. N2 / N4 la scris (A = oprită, B = λ 0,07)
    for nume, piesa in (("ec1_A", implicita), ("ec1_B", B)):
        if not pasi.are(nume):
            t = time.time()
            pasi.scrie(nume, {**n2_n4(model, piesa), "secunde": round(time.time() - t, 1)})
            spune(nume, {k: pasi.citeste(nume)[k]["total"] for k in ("N2", "N4")})

    # 4. scrisul S234: aceleași 200 de începuturi
    rom = a2.texte_romana()
    sec_rom = [np.asarray(model.tok.codifica(x), dtype=np.int64) for x in rom.values()]
    alese = a2b.alege_ferestre(sec_rom, a2b.NR_INCEPUTURI)
    inc, adev = a2b.ferestre_din(sec_rom, alese)
    sha_inc = hashlib.sha256(inc.tobytes() + adev.tobytes()).hexdigest()
    s234_inc = json.loads((RADACINA / S234 / "inceputuri.json").read_text(encoding="utf-8"))
    if sha_inc != s234_inc["sha_proba"]:
        raise SystemExit(f"începuturile nu sunt cele din S234 ({sha_inc} ≠ {s234_inc['sha_proba']})")
    np.savez(pasi.d / "ids_romana.npz", *sec_rom)
    gen: dict[str, np.ndarray] = {}
    for nume, vechi, temp, sam in BRATE_SCRIS:
        if not pasi.are(f"scris_{nume}"):
            t = time.time()
            r, meta = genereaza(model, lam0 if nume.startswith("lam0") else B, inc, temp, sam)
            np.save(pasi.d / f"scris_{nume}.npy", r)
            v = np.load(RADACINA / S234 / f"{vechi}.npy")
            pasi.scrie(f"scris_{nume}", {**meta, "secunde": round(time.time() - t, 1), "fata_de": vechi,
                                         "identic": bool(np.array_equal(r, v)),
                                         "raspunsuri_diferite": int((r != v).any(axis=1).sum())})
            spune(f"scris {nume}:", pasi.citeste(f"scris_{nume}"))
        gen[nume] = np.load(pasi.d / f"scris_{nume}.npy")

    # 5. L-3: dacă brațele B nu sunt identice cu S234, refac căutarea pentru ele
    s234 = json.loads((RADACINA / "lucru/a2/s234.json").read_text(encoding="utf-8"))
    M: dict[str, Any] = {}
    for nume, vechi, _, _ in BRATE_SCRIS[1:]:
        if pasi.citeste(f"scris_{nume}")["identic"]:
            M[nume] = {**s234["masuri"][vechi], "din": f"S234 {vechi} (identic simbol cu simbol)"}
    lipsa = [n for n, _, _, _ in BRATE_SCRIS[1:] if n not in M]
    if lipsa:
        if not pasi.are("lungimi"):
            t = time.time()
            pasi.scrie("lungimi", {"lungimi": cauta_lungimi({n: gen[n] for n in lipsa}, pasi.d),
                                   "secunde": round(time.time() - t, 1)})
        lung = pasi.citeste("lungimi")["lungimi"]
        for n in lipsa:
            M[n] = {**a2b.masuri(gen[n], adev, np.array(lung[n])), "din": "căutare nouă"}

    def medie(*x: dict[str, Any]) -> dict[str, float]:
        return {m: float(np.mean([d[m] for d in x])) for m in ("a1", "a2", "b", "c")}
    mo = s234["masuri"]
    l3 = {"argmax": a2b.judeca(medie(mo["oprit_argmax"]), medie(M["B_argmax"]), s234["zgomot"]["argmax"]),
          "t08": a2b.judeca(medie(mo["oprit_t08_s1"], mo["oprit_t08_s2"]), medie(M["B_t08_s1"], M["B_t08_s2"]),
                            s234["zgomot"]["t08"])}

    # 6. L-4a: memoria, într-un proces separat
    if not pasi.are("ram"):
        subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__)), "ram", "--iesire",
                        str(pasi.d / "ram.json"), "--ids", str(pasi.d / "ids_romana.npz")], check=True)
    ram = pasi.citeste("ram")

    # 7. judecata
    A, Ai, A0, Bn = (pasi.citeste(n) for n in ("A_model", "A_implicita", "A_lam0", "B"))
    chei = ["romana", "examen_bpb", "cod", "numere", "fabule", "europarl", "N1"]
    l0 = {k: {"model": A[k], "implicita": Ai[k], "lam0": A0[k], "S228": S228_NOTE.get(k),
              "la_bit": A[k] == Ai[k] == A0[k]} for k in chei}
    ec1A, ec1B = pasi.citeste("ec1_A"), pasi.citeste("ec1_B")
    scris0 = pasi.citeste("scris_lam0_argmax")["identic"]
    L0 = all(v["la_bit"] for v in l0.values()) and scris0
    L1 = {"romana": Bn["note"]["romana"], "N1": Bn["note"]["N1"],
          "romana_ok": abs(Bn["note"]["romana"] - 1.109182) <= 0.000005, "N1_ok": abs(Bn["note"]["N1"] - 0.2174) <= 0.0001}
    l2: dict[str, Any] = {}
    for k in ("examen_bpb", "cod", "numere", "fabule", "europarl"):
        d = 100 * (Bn["note"][k] - A[k]) / A[k]
        zg = Bn["jumatati"][k]["zgomot_procente"]
        l2[k] = {"A": A[k], "B": Bn["note"][k], "delta_procente": d, "zgomot_procente": zg, "trece": d <= 2 * zg}
    for k in ("N2", "N4"):
        d = ec1B[k]["total"] - ec1A[k]["total"]
        zg = abs((ec1B[k]["pare"] - ec1A[k]["pare"]) - (ec1B[k]["impare"] - ec1A[k]["impare"]))
        l2[k] = {"A": ec1A[k]["total"], "B": ec1B[k]["total"], "B_minus_A": d, "zgomot": zg, "trece": d >= -2 * zg}
    inc_ = pasi.citeste("incarcare")
    ms = pasi.citeste("scris_B_argmax")["ms_piesa_pe_pas"]
    l4 = {"ram_gb": ram["crestere_varf_gb"], "ram_ok": ram["crestere_varf_gb"] <= 2.0,
          "incarcare_secunde": inc_["secunde_constructor"], "incarcare_ok": inc_["secunde_constructor"] <= 120,
          "ms_pe_simbol": ms, "ms_ok": ms <= 0.1, "octeti_disc": inc_["octeti"]}
    trec = {"L-0": L0, "L-1": L1["romana_ok"] and L1["N1_ok"], "L-2": all(v["trece"] for v in l2.values()),
            "L-3": all(v["verdict"] == "memoria nu strică" for v in l3.values()),
            "L-4": l4["ram_ok"] and l4["incarcare_ok"] and l4["ms_ok"]}
    rez = {"ce_este": "S240: A / B-ul piesei memoria numărată (module/memorie_numarata.py), doar procesor",
           "config": c, "sha_kgr": sha_kgr, "sha_pt": sha_pt, "sha_pt_dupa": a2.sha256(RADACINA / MODEL_PT),
           "sha_tabel_dupa_json": json.loads((RADACINA / c["setari"]["cale_tabel"] / "tabel.json").read_text(
               encoding="utf-8"))["suma_tabelului"],
           "L0": {"note": l0, "scris_lam0_identic_oprit_argmax": scris0}, "L1": L1, "L2": l2,
           "L3": {"masuri": M, "verdicte": l3, "scris": {n: pasi.citeste(f"scris_{n}") for n, *_ in BRATE_SCRIS}},
           "L4": l4, "ram": ram, "incarcare": inc_, "B_jumatati": Bn["jumatati"], "B_note": Bn["note"],
           "ec1": {k: {x: {y: v[x][y] for y in ("total", "total_din", "pare", "impare")} for x in ("N2", "N4")}
                   for k, v in (("A", ec1A), ("B", ec1B))},
           "trec": trec, "verdict": "gata de pornit" if all(trec.values()) else
           "nu se pornește (" + ", ".join(k for k, v in trec.items() if not v) + ")",
           "secunde_total": round(time.time() - T0, 1)}
    iesire.write_bytes(json.dumps(rez, ensure_ascii=False, indent=1, default=float).encode("utf-8"))
    spune("scris", iesire, "—", rez["verdict"], json.dumps(trec))
    return 0


def ram(iesire: Path, ids: Path) -> int:
    """L-4a: vârful memoriei de lucru a unui proces care doar încarcă tabelul, notează B pe română și scrie 2.000 de pași."""
    import psutil

    pr = psutil.Process()
    baza = pr.memory_info().wset
    t = time.perf_counter()
    B = piesa_din_config()
    sec = time.perf_counter() - t
    dupa_incarcare = pr.memory_info()
    z = np.load(ids)
    sec_rom = [z[k] for k in z.files]
    t = time.perf_counter()
    nq = 0
    for s in sec_rom:
        q = B.q_pozitii(s, np.arange(1, len(s)))
        nq += len(q)
    sec_q = time.perf_counter() - t
    t = time.perf_counter()
    s = sec_rom[0]
    for p in range(32, 32 + 2000):
        B.q_dens(s[:p])
    ms = 1000 * (time.perf_counter() - t) / 2000
    mi = pr.memory_info()
    rez = {"wset_baza_gb": baza / 1e9, "wset_dupa_incarcare_gb": dupa_incarcare.wset / 1e9,
           "varf_wset_gb": mi.peak_wset / 1e9, "crestere_varf_gb": (mi.peak_wset - baza) / 1e9,
           "secunde_incarcare": sec, "pozitii_romana": nq, "secunde_q_romana": sec_q, "ms_q_dens_2000": ms}
    iesire.write_bytes(json.dumps(rez, ensure_ascii=False, indent=1).encode("utf-8"))
    print(json.dumps(rez, ensure_ascii=False), flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comanda", required=True)
    r = sub.add_parser("ruleaza")
    r.add_argument("--iesire", required=True)
    m = sub.add_parser("ram")
    m.add_argument("--iesire", required=True)
    m.add_argument("--ids", required=True)
    a = ap.parse_args(argv)
    if a.comanda == "ram":
        return ram(Path(a.iesire), Path(a.ids))
    return ruleaza(Path(a.iesire))


if __name__ == "__main__":
    raise SystemExit(main())
