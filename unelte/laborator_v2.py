"""S138 (C-169 piciorul M): probele „Kronos v2” — exact rețeta S135 (0), de la zero, după ceas; singura diferență:
arhitectura (`module/model_v2.py`), `--proba 2` (ReLU² + fără deplasări + RMSNorm cu γ) sau `--proba 3` (= (2) + fără γ
în straturi, γ păstrat la norma finală).

Comun cu (0) (`unelte/laborator_trepte.py`, refolosit: `setari_model`, `paznic`, `examene`): 12 straturi, 12 capete,
n_emb 768, context 512, vocabular 16.384, capul legat, sămânța 1163 (loturile trase uniform din aceeași sămânță), doar W2
(`lucru/bucati/w2_amestec_be12`), lot 12 × 512 × adunare 8, AdamW (0,9/0,999, eps 1e-8, scăderea greutăților 0,1,
tăierea 1,0), bf16 cu autocast pe placă, vârf 6e-4 (încălzire 3 min, constantă, răcire liniară la 0 în minutele 45–60),
60 de minute pe ceas, încorporările din N(0; 0,02).

`progres.csv` = coloanele S135 + simboluri/s (de la rândul trecut). La sfârșit: modelul DOAR în `<iesire>/model.pt` (nu
în jurnal, nu în lucru/stocare/, nu în interfață, nu în export), apoi examenele (funcția `examene` din
`unelte/laborator_trepte.py`, neschimbată): română curat (judecătorul) + R1, `examen_bpb` (martorul). Paznicul: peste
7.000 MB sau 83 °C → oprește. Nu scrie peste o ieșire existentă.

(0′) nu are nevoie de unealta asta: `unelte/laborator_trepte.py --reteta 0 --minute 60 --samanta 1164 ...`.

    python -X utf8 unelte/laborator_v2.py --proba 2 --minute 60 --dispozitiv cuda      # → lucru/laborator/S138_2
    python -X utf8 unelte/laborator_v2.py --proba 3 --minute 60 --dispozitiv cuda      # → lucru/laborator/S138_3
    # proba pe procesor (model mic):
    python -X utf8 unelte/laborator_v2.py --proba 3 --minute 2 --dispozitiv cpu --straturi 2 --capete 2 --n-emb 64 \
        --lot 4 --adunare 1 --incalzire-minute 0.2 --racire-minute 0.5 --fara-examene --iesire lucru/cascada/S138_proba/p3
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
from unelte.laborator_portar import citeste_progres, viteza_intre  # noqa: E402

SAMANTA = lt.SAMANTA
COLOANE = lt.COLOANE + ["simboluri_pe_s"]


def cale_absoluta(cale: str) -> Path:
    p = Path(cale)
    return p if p.is_absolute() else RADACINA / p


def main(argv: list[str] | None = None) -> int:
    from module.model_v2 import PROBE

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--proba", choices=sorted(PROBE), required=True)
    p.add_argument("--minute", type=float, default=60.0)
    p.add_argument("--samanta", type=int, default=SAMANTA)
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--iesire", default=None, help="implicit lucru/laborator/S138_<proba>")
    p.add_argument("--straturi", type=int, default=12)
    p.add_argument("--capete", type=int, default=12)
    p.add_argument("--n-emb", type=int, default=768)
    p.add_argument("--context", type=int, default=512)
    p.add_argument("--lot", type=int, default=12)
    p.add_argument("--adunare", type=int, default=8)
    p.add_argument("--rata", type=float, default=lt.RATA_VARF)
    p.add_argument("--incalzire-minute", type=float, default=3.0)
    p.add_argument("--racire-minute", type=float, default=15.0)
    p.add_argument("--secunde-intre-randuri", type=float, default=60.0)
    p.add_argument("--fara-r1", action="store_true", help="fără R1 (doar la probe; la (2)/(3) R1 se măsoară)")
    p.add_argument("--fara-examene", action="store_true", help="fără examene (doar la probe)")
    p.add_argument("--memorie-max-gb", type=float, default=5.9)
    a = p.parse_args(argv)
    iesire = cale_absoluta(a.iesire or f"lucru/laborator/S138_{a.proba}")
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")

    import torch

    if a.dispozitiv == "cuda":
        if not torch.cuda.is_available():
            raise SystemExit("placa nu e disponibilă (CUDA)")
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.memorie_max_gb * 2**30 / total))

    from module.date_bucati import DateBucati
    from module.model_v2 import ModelV2
    from module.tokenizer_bpe import TokenizerBPE
    from unelte.banc_antrenare import versiuni

    a.reteta, a.k, a.minute_bucati = 0, 1, 0.0  # rețeta (0): setările comune identice cu S135 (0)
    setari = lt.setari_model(a)
    arhitectura = dict(PROBE[a.proba])
    model = ModelV2(**setari, **arhitectura)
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
    inainte = {"secunde": 0.0, "simboluri": 0}

    def la_fiecare(s: dict[str, Any]) -> str | None:
        smi = citeste() if pe_placa else None
        if smi:
            for k in placa_max:
                placa_max[k] = max(placa_max[k], smi[k])
        secunde = s["secunde"] - inainte["secunde"]
        viteza = (s["simboluri_vazute"] - inainte["simboluri"]) / secunde if secunde > 0 else float("nan")
        inainte.update(secunde=s["secunde"], simboluri=s["simboluri_vazute"])
        scriitor.writerow({"minut": round(s["secunde"] / 60, 2), "secunde": round(s["secunde"], 1), "faza": s["faza"],
                           "pasi": s["pasi"], "pasi_bucati": s["pasi_bucati"], "pasi_simboluri": s["pasi_simboluri"],
                           "simboluri_vazute": s["simboluri_vazute"], "eroare": round(s["pierdere"], 5),
                           "eroare_ultim_pas": round(s["pierdere_ultim_pas"], 5),
                           "norma_gradient": round(s["norma_gradient"], 4), "rata": f"{s['rata']:.3e}",
                           "memorie_mb": smi["memorie_mb"] if smi else "", "temperatura": smi["temperatura"] if smi else "",
                           "simboluri_pe_s": round(viteza, 1)})
        fisier_csv.flush()
        print(f"[{s['secunde'] / 60:6.2f} min] pași {s['pasi']:6d}  eroare {s['pierdere']:.4f}  {viteza:8.0f} simb/s  "
              f"{(smi or {}).get('memorie_mb', '-')} MB {(smi or {}).get('temperatura', '-')} °C", flush=True)
        return verifica(smi)

    if pe_placa:
        torch.cuda.reset_peak_memory_stats()
    smi_inainte = citeste() if pe_placa else None
    parametri = sum(t.numel() for t in retea.parameters())
    print(f"S138 ({a.proba}): {a.minute} min, {arhitectura}, {parametri:,} parametri, {a.dispozitiv}", flush=True)
    try:
        bucla = model.bucla(sir, a.minute * 60.0, samanta_loturi=a.samanta, la_fiecare=la_fiecare,
                            secunde_intre_semnale=a.secunde_intre_randuri)
    finally:
        fisier_csv.close()
    rezultat: dict[str, Any] = {
        "ce_este": f"S138 laboratorul, proba ({a.proba}): rețeta S135 (0) cu arhitectura Kronos v2 "
                   "(nu intră în jurnal/interfață/export)",
        "proba": a.proba, "arhitectura": arhitectura, "argumente": vars(a),
        "setari_model": {**setari, **arhitectura, "cale_tokenizer": lt.TOKENIZER}, "parametri": parametri,
        "date": {**date.descriere(), "director": lt.BUCATI,
                 "nota": "doar textul W2 (amestecul W2 tokenizat), fără conversații și fără hrană"},
        "placa_inainte": smi_inainte, "bucla": bucla, "placa_max_nvidia_smi": placa_max if pe_placa else None,
        "viteza_minutele_5_45": viteza_intre(citeste_progres(iesire / "progres.csv")),
    }
    if pe_placa:
        rezultat["memorie_pytorch"] = {"max_memory_allocated_mb": torch.cuda.max_memory_allocated() / 2**20,
                                       "max_memory_reserved_mb": torch.cuda.max_memory_reserved() / 2**20}
    rezultat["model"] = model.salveaza(str(iesire / "model"))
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
                      "pierdere_finala": bucla["pierdere_finala"], "oprit": bucla["oprit"],
                      "viteza_5_45": (rezultat["viteza_minutele_5_45"] or {}).get("simboluri_pe_s"),
                      "romana_bpb": (ex.get("romana") or {}).get("romana_bpb"),
                      "r1_instructiuni": (ex.get("romana") or {}).get("r1_instructiuni"),
                      "val_bpb": (ex.get("examen_bpb") or {}).get("val_bpb"),
                      "placa_max": placa_max if pe_placa else None}, ensure_ascii=False))
    return 2 if bucla["oprit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
