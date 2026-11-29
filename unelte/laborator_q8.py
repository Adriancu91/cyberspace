"""S144 (C-169 piciorul II): laboratorul „antrenare pe 8 biți” — rețeta S135 (0), de la zero, dar după PAȘI (nu după
ceas); singura diferență: înmulțirile Linear din straturi imitate pe întregi de 8 biți (`module/model_q8.py`),
`--treapta 1|2|3` (0 = pasul de azi, doar pentru probe).

Comun cu (0) (`unelte/laborator_trepte.py`, refolosit: `setari_model`, `paznic`, `examene`): 12 straturi, 12 capete,
n_emb 768, context 512, vocabular 16.384, capul legat, sămânța 1163 (aceleași trageri ale loturilor, în aceeași ordine),
doar W2 (`lucru/bucati/w2_amestec_be12`), lot 12 × 512 × adunare 8, AdamW (0,9/0,999, eps 1e-8, scăderea greutăților
0,1, tăierea 1,0), bf16 cu autocast pe placă, vârf 6e-4, încorporările din N(0; 0,02).

Rata după pași: `--pasi 2865` (= pașii lui (0)); încălzirea liniară până la pasul la care (0) era la minutul 3,
constantă, răcirea liniară la 0 de la pasul la care (0) era la minutul 45 până la `--pasi`. Pașii se iau din
`lucru/laborator/S135_0/progres.csv` (interpolare liniară între rândurile de la fiecare minut): 143 și 2.148.

`progres.csv` = coloanele S135 + simboluri/s + pași/minut (de la rândul trecut) + la fiecare 100 de pași partea de
valori tăiate la ±127 în qkv-ul stratului 1 (intrarea X și greutatea W; informativ). La sfârșit: modelul DOAR în
`<iesire>/model.pt`, apoi examenele (`examene` din `unelte/laborator_trepte.py`, neschimbată): română curat
(judecătorul) + R1, `examen_bpb` (martorul). Paznicul: peste 7.000 MB sau 83 °C → oprește. Nu scrie peste o ieșire.

    python -X utf8 unelte/laborator_q8.py --treapta 3 --dispozitiv cuda      # → lucru/laborator/S144_Q3
    # semnalul ieftin pe procesor (model mic, fără examenele mari, cu o validare mică):
    python -X utf8 unelte/laborator_q8.py --treapta 3 --pasi 600 --dispozitiv cpu --straturi 2 --capete 2 --n-emb 64 \
        --lot 4 --adunare 1 --fara-examene --validare-mica 20000 --iesire lucru/cascada/S144_proba/semnal_Q3
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte import laborator_trepte as lt  # noqa: E402

SAMANTA = lt.SAMANTA
PROGRES_BAZA = "lucru/laborator/S135_0/progres.csv"
PASI_BAZA = 2865
COLOANE = lt.COLOANE + ["simboluri_pe_s", "pasi_pe_minut", "taiate_x_qkv1", "taiate_w_qkv1"]


def cale_absoluta(cale: str) -> Path:
    p = Path(cale)
    return p if p.is_absolute() else RADACINA / p


def pasi_la_secunda(randuri: list[dict[str, str]], secunde: float) -> int:
    """Pașii lui (0) la `secunde` pe ceas, prin interpolare liniară între rândurile din progres.csv (cu (0 s, 0 pași))."""
    puncte = [(0.0, 0)] + [(float(r["secunde"]), int(r["pasi"])) for r in randuri]
    for (s0, p0), (s1, p1) in zip(puncte, puncte[1:]):
        if s0 <= secunde <= s1:
            return round(p0 + (p1 - p0) * (secunde - s0) / (s1 - s0)) if s1 > s0 else p1
    raise ValueError(f"{secunde} s în afara progresului (până la {puncte[-1][0]} s)")


def programul_bazei(cale: Path = RADACINA / PROGRES_BAZA) -> dict[str, int]:
    with cale.open(encoding="utf-8", newline="") as f:
        randuri = list(csv.DictReader(f))
    return {"incalzire_pasi": pasi_la_secunda(randuri, 180.0), "racire_de_la": pasi_la_secunda(randuri, 2700.0)}


def validare_mica(model: Any, date: Any, caractere: int) -> dict[str, Any]:
    """Semnalul ieftin: biții pe octet ai modelului pe primele `caractere` din textul de validare (informativ)."""
    import torch

    text = date.text_validare()[:caractere]
    with torch.no_grad():
        biti = model.biti_pentru(text)
    octeti = len(text.encode("utf-8"))
    return {"caractere": len(text), "octeti": octeti, "biti_pe_octet": biti / octeti}


def main(argv: list[str] | None = None) -> int:
    from module.model_q8 import METODE

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--treapta", type=int, choices=[0, 1, 2, 3], required=True)
    p.add_argument("--pasi", type=int, default=PASI_BAZA)
    p.add_argument("--incalzire-pasi", type=int, default=None, help="implicit: din progresul lui (0), minutul 3")
    p.add_argument("--racire-de-la", type=int, default=None, help="implicit: din progresul lui (0), minutul 45")
    p.add_argument("--samanta", type=int, default=SAMANTA)
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--metoda-produs", choices=list(METODE), default="auto")
    p.add_argument("--iesire", default=None, help="implicit lucru/laborator/S144_Q<treapta>")
    p.add_argument("--straturi", type=int, default=12)
    p.add_argument("--capete", type=int, default=12)
    p.add_argument("--n-emb", type=int, default=768)
    p.add_argument("--context", type=int, default=512)
    p.add_argument("--lot", type=int, default=12)
    p.add_argument("--adunare", type=int, default=8)
    p.add_argument("--rata", type=float, default=lt.RATA_VARF)
    p.add_argument("--secunde-intre-randuri", type=float, default=60.0)
    p.add_argument("--taiere-la-fiecare", type=int, default=100, help="pași între măsurările tăierii (0 = deloc)")
    p.add_argument("--fara-r1", action="store_true", help="fără R1 (doar la probe)")
    p.add_argument("--fara-examene", action="store_true", help="fără examene (doar la probe)")
    p.add_argument("--validare-mica", type=int, default=0, help="caractere de validare pentru semnalul ieftin (0 = nu)")
    p.add_argument("--memorie-max-gb", type=float, default=5.9)
    a = p.parse_args(argv)
    iesire = cale_absoluta(a.iesire or f"lucru/laborator/S144_Q{a.treapta}")
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    program = {"incalzire_pasi": a.incalzire_pasi, "racire_de_la": a.racire_de_la}
    if None in program.values():
        baza = programul_bazei()
        program = {k: (v if v is not None else baza[k]) for k, v in program.items()}
    program["racire_de_la"] = min(program["racire_de_la"], a.pasi)
    program["incalzire_pasi"] = min(program["incalzire_pasi"], program["racire_de_la"])

    import torch

    if a.dispozitiv == "cuda":
        if not torch.cuda.is_available():
            raise SystemExit("placa nu e disponibilă (CUDA)")
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.memorie_max_gb * 2**30 / total))

    from module.date_bucati import DateBucati
    from module.model_q8 import ModelQ8
    from module.tokenizer_bpe import TokenizerBPE
    from unelte.banc_antrenare import versiuni

    a.reteta, a.k, a.minute_bucati = 0, 1, 0.0  # rețeta (0): setările comune identice cu S135 (0)
    a.incalzire_minute = a.racire_minute = 0.0  # rata e după pași (bucla_pasi), nu după ceas
    setari = lt.setari_model(a)
    model = ModelQ8(**setari, treapta_q8=a.treapta, metoda_produs=a.metoda_produs)
    date = DateBucati(str(cale_absoluta(lt.BUCATI)), str(cale_absoluta(lt.VALIDARE)), str(cale_absoluta(lt.TOKENIZER)))
    model.tok = TokenizerBPE.incarca(model.cale_tokenizer)
    sir = model._sirul(date)
    model._pregateste_reteaua()
    assert model.retea is not None
    retea = model.retea
    iesire.mkdir(parents=True)
    citeste, verifica = lt.paznic()
    pe_placa = a.dispozitiv == "cuda"
    placa_max = {"memorie_mb": 0.0, "temperatura": 0.0}
    fisier_csv = (iesire / "progres.csv").open("w", newline="", encoding="utf-8")
    scriitor = csv.DictWriter(fisier_csv, fieldnames=COLOANE)
    scriitor.writeheader()
    inainte = {"secunde": 0.0, "simboluri": 0, "pasi": 0}
    strat1 = retea.straturi[0]
    taiere: dict[str, Any] = {"ultima": None, "toate": []}

    def la_pas(facuti: int) -> None:
        """Înainte de pas: pornește jurnalul tăierii la qkv-ul stratului 1 la fiecare `taiere_la_fiecare` pași."""
        if strat1.jurnal:  # completat la pasul trecut (pasul cu numărul `facuti`, numărat de la 1)
            taiere["ultima"] = {"pas": facuti, **strat1.jurnal}
            taiere["toate"].append(taiere["ultima"])
        strat1.jurnal = {} if a.treapta > 0 and a.taiere_la_fiecare and facuti % a.taiere_la_fiecare == 0 else None

    def la_fiecare(s: dict[str, Any]) -> str | None:
        smi = citeste() if pe_placa else None
        if smi:
            for k in placa_max:
                placa_max[k] = max(placa_max[k], smi[k])
        secunde = s["secunde"] - inainte["secunde"]
        viteza = (s["simboluri_vazute"] - inainte["simboluri"]) / secunde if secunde > 0 else float("nan")
        pe_minut = (s["pasi"] - inainte["pasi"]) * 60.0 / secunde if secunde > 0 else float("nan")
        inainte.update(secunde=s["secunde"], simboluri=s["simboluri_vazute"], pasi=s["pasi"])
        t = taiere["ultima"] or {}
        scriitor.writerow({"minut": round(s["secunde"] / 60, 2), "secunde": round(s["secunde"], 1), "faza": s["faza"],
                           "pasi": s["pasi"], "pasi_bucati": 0, "pasi_simboluri": s["pasi"],
                           "simboluri_vazute": s["simboluri_vazute"], "eroare": round(s["pierdere"], 5),
                           "eroare_ultim_pas": round(s["pierdere_ultim_pas"], 5),
                           "norma_gradient": round(s["norma_gradient"], 4), "rata": f"{s['rata']:.3e}",
                           "memorie_mb": smi["memorie_mb"] if smi else "", "temperatura": smi["temperatura"] if smi else "",
                           "simboluri_pe_s": round(viteza, 1), "pasi_pe_minut": round(pe_minut, 2),
                           "taiate_x_qkv1": f"{t['taiate_x']:.6f}" if t else "",
                           "taiate_w_qkv1": f"{t['taiate_w']:.6f}" if t else ""})
        fisier_csv.flush()
        print(f"[{s['secunde'] / 60:6.2f} min] pași {s['pasi']:6d}  eroare {s['pierdere']:.4f}  {pe_minut:6.1f} pași/min  "
              f"{(smi or {}).get('memorie_mb', '-')} MB {(smi or {}).get('temperatura', '-')} °C", flush=True)
        return verifica(smi)

    if pe_placa:
        torch.cuda.reset_peak_memory_stats()
    smi_inainte = citeste() if pe_placa else None
    parametri = sum(t.numel() for t in retea.parameters())
    print(f"S144 Q{a.treapta}: {a.pasi} pași, program {program}, {parametri:,} parametri, {a.dispozitiv}, "
          f"produs {a.metoda_produs}", flush=True)
    try:
        bucla = model.bucla_pasi(sir, a.pasi, program["incalzire_pasi"], program["racire_de_la"],
                                 samanta_loturi=a.samanta, la_fiecare=la_fiecare,
                                 secunde_intre_semnale=a.secunde_intre_randuri, la_pas=la_pas)
    finally:
        fisier_csv.close()
    la_pas(bucla["pasi"])  # închide ultima măsurare a tăierii
    strat1.jurnal = None
    rezultat: dict[str, Any] = {
        "ce_este": f"S144 laboratorul pe 8 biți, treapta Q{a.treapta}: rețeta S135 (0) după pași, cu înmulțirile Linear "
                   "din straturi imitate pe întregi de 8 biți (nu intră în jurnal/interfață/export)",
        "treapta": a.treapta, "program_rata": program, "argumente": vars(a),
        "setari_model": {**setari, "treapta_q8": a.treapta, "metoda_produs": a.metoda_produs,
                         "cale_tokenizer": lt.TOKENIZER},
        "parametri": parametri,
        "date": {**date.descriere(), "director": lt.BUCATI,
                 "nota": "doar textul W2 (amestecul W2 tokenizat), fără conversații și fără hrană"},
        "placa_inainte": smi_inainte, "bucla": bucla, "placa_max_nvidia_smi": placa_max if pe_placa else None,
        "taiere_qkv1": taiere["toate"],
    }
    if pe_placa:
        rezultat["memorie_pytorch"] = {"max_memory_allocated_mb": torch.cuda.max_memory_allocated() / 2**20,
                                       "max_memory_reserved_mb": torch.cuda.max_memory_reserved() / 2**20}
    rezultat["model"] = model.salveaza(str(iesire / "model"))
    if a.validare_mica and not bucla["oprit"]:
        rezultat["validare_mica"] = validare_mica(model, date, a.validare_mica)
    if bucla["oprit"]:
        rezultat["examene"] = None
        print(f"OPRIT: {bucla['oprit']}", file=sys.stderr)
    elif not a.fara_examene:
        if pe_placa:
            torch.cuda.empty_cache()
        rezultat["examene"] = lt.examene(model, date, cu_r1=not a.fara_r1)
        if pe_placa:
            smi = citeste()
            if smi:
                for k in placa_max:
                    placa_max[k] = max(placa_max[k], smi[k])
    rezultat["versiuni"] = versiuni(torch.device(a.dispozitiv))
    (iesire / "rezultat.json").write_text(json.dumps(rezultat, ensure_ascii=False, indent=1), encoding="utf-8")
    ex = rezultat.get("examene") or {}
    print(json.dumps({"iesire": iesire.as_posix(), "pasi": bucla["pasi"], "simboluri_vazute": bucla["simboluri_vazute"],
                      "secunde": bucla["secunde_bucla"], "pierdere_finala": bucla["pierdere_finala"],
                      "oprit": bucla["oprit"], "validare_mica": (rezultat.get("validare_mica") or {}).get("biti_pe_octet"),
                      "romana_bpb": (ex.get("romana") or {}).get("romana_bpb"),
                      "r1_instructiuni": (ex.get("romana") or {}).get("r1_instructiuni"),
                      "val_bpb": (ex.get("examen_bpb") or {}).get("val_bpb"),
                      "placa_max": placa_max if pe_placa else None}, ensure_ascii=False))
    return 2 if bucla["oprit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
