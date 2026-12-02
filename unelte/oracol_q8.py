"""S144 B (pasul 5): oracolul pasului pe 8 biți pentru OS — primii 10 pași cu treapta Q3, lot 2 × 512, F32, procesor,
EXACT ca oracolul S141 (`docs/integrare_kronos/oracol_date_reale/`, `unelte/banc_antrenare.py`, neschimbat): pornind
din greutățile lui #513 (doar citite), aceleași ferestre din aceleași date reale (sămânța 1134), AdamW lr 5e-5
(0,9/0,999, eps 1e-8, scăderea 0,1), tăierea 1,0, rata constantă, dropout 0. Singura diferență: rețeaua e
`module/model_q8._GPTQ8` cu `treapta_q8` dată (cele 4 înmulțiri Linear din fiecare strat imitate pe întregi de 8 biți),
cu greutățile lui #513 copiate întocmai (`load_state_dict`, strict).

Verificarea de cinste: cu `--treapta 0` pierderile trebuie să fie EXACT cele din `S141_l2_f32/rezultat.json`.

Ieșire (dosarul `--iesire`, care NU trebuie să existe): `rezultat.json` (pierderea și norma la fiecare pas + SHA-256 al
greutăților după ultimul pas), `reteta.json`, `loturi.i64` (ca la S141). Nu salvează niciun model.

SHA-256 al greutăților: peste `retea.state_dict()` în ordinea cheilor (toate cheile, inclusiv `cap.weight`, care e
legată de `emb_token.weight`), fiecare tensor ca F32 little-endian, contiguu, lipite una după alta; plus câte un SHA pe
fiecare tensor.

`--atentie-f16` (S152, implicit oprită): ieșirea atenției trece prin `o = o.half().float()` imediat înainte de
`out_proj`, în fiecare strat; nimic altceva schimbat. Atenție: PyTorch rotunjește la f16 și gradientul care se întoarce
prin `.half().float()` (cele sub ~3e-8 devin 0), deci NU e o trecere „ca prin identitate”.

    CUDA_VISIBLE_DEVICES=-1 python -X utf8 unelte/oracol_q8.py --treapta 3 --iesire docs/integrare_kronos/oracol_q8/S144_Q3_l2_f32
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import torch

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from module.model_q8 import _BlocQ8, _GPTQ8  # noqa: E402
from unelte import banc_antrenare as banc  # noqa: E402


def sha_greutati(retea: torch.nn.Module) -> dict[str, Any]:
    """SHA-256 al tuturor greutăților (F32 little-endian, în ordinea `state_dict`) și câte unul pe tensor."""
    total = hashlib.sha256()
    pe_tensor = {}
    for nume, t in retea.state_dict().items():
        octeti = t.detach().cpu().float().contiguous().numpy().astype("<f4").tobytes()
        total.update(octeti)
        pe_tensor[nume] = hashlib.sha256(octeti).hexdigest()
    return {"sha256": total.hexdigest(), "pe_tensor": pe_tensor,
            "cum": "state_dict în ordinea cheilor (toate, inclusiv cap.weight legată), fiecare tensor F32 "
                   "little-endian contiguu, lipite"}


class _BlocQ8AtentieF16(_BlocQ8):
    """`_BlocQ8` cu ieșirea atenției rotunjită la f16 imediat înainte de `out_proj` (S152)."""

    def _lin(self, x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None, jurnal: Any = None) -> torch.Tensor:
        if w is self.atentie.out_proj.weight:
            x = x.half().float()
        return super()._lin(x, w, b, jurnal)


def retea_q8_din(retea: torch.nn.Module, treapta: int, metoda: str = "auto",
                 atentie_f16: bool = False) -> torch.nn.Module:
    """O rețea `_GPTQ8` cu aceleași dimensiuni ca `retea` (un `model_gpt._GPT` fără memorie) și greutățile ei copiate.
    `atentie_f16`: blocurile devin `_BlocQ8AtentieF16` (cere treapta ≥ 1; la treapta 0 blocul e cel de azi)."""
    if atentie_f16 and treapta == 0:
        raise ValueError("atentie_f16 cere treapta 1 | 2 | 3")

    if getattr(retea, "memorie", None) is not None:
        raise ValueError("rețeaua are memorie: nu se potrivește cu model_q8")
    bloc = retea.straturi[0]
    n_emb = retea.emb_token.weight.shape[1]
    q8 = _GPTQ8(vocab=retea.emb_token.weight.shape[0], n_straturi=len(retea.straturi),
                n_capete=bloc.atentie.num_heads, n_emb=n_emb, context=retea.context, dropout=0.0,
                treapta_q8=treapta, metoda_produs=metoda)
    q8.load_state_dict(retea.state_dict(), strict=True)
    if atentie_f16:
        for strat in q8.straturi:
            strat.__class__ = _BlocQ8AtentieF16  # aceleași module și greutăți; doar `_lin` e altul
    return q8.float()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--treapta", type=int, choices=[0, 1, 2, 3], required=True)
    p.add_argument("--metoda-produs", choices=["auto", "int_mm", "f32"], default="auto")
    p.add_argument("--pasi", type=int, default=10)
    p.add_argument("--lot", type=int, nargs=2, default=[2, 512], metavar=("B", "T"))
    p.add_argument("--samanta", type=int, default=banc.SAMANTA)
    p.add_argument("--experiment", type=int, default=banc.EXPERIMENT)
    p.add_argument("--bucati", default=banc.BUCATI)
    p.add_argument("--atentie-f16", action="store_true", help="ieșirea atenției .half().float() înainte de out_proj")
    p.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    if a.atentie_f16 and a.treapta == 0:
        p.error("--atentie-f16 cere --treapta 1 | 2 | 3")
    iesire = Path(a.iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    dispozitiv = torch.device("cpu")
    lot, context = a.lot

    from kronos.cai import gaseste_model
    from kronos.jurnal import Jurnal
    from module.date_bucati import DateBucati
    from unelte.modele_salvate import fisa_modelului, incarca_modelul
    from unelte.pas_de_aur import verifica_fara_dropout, verifica_optimizator_513

    fisa = fisa_modelului(Jurnal(RADACINA / "lucru"), a.experiment)
    cale_model = Path(gaseste_model(fisa["model_salvat"]))
    sha_inainte = banc.sha256(cale_model)
    model = incarca_modelul(fisa, "cpu")
    optimizator_citit = verifica_optimizator_513(model)
    baza = model.retea.float()
    verifica_fara_dropout(baza)
    retea = retea_q8_din(baza, a.treapta, a.metoda_produs, a.atentie_f16)
    sha_greutati_inainte = sha_greutati(retea)["sha256"]
    del model, baza
    date = DateBucati(str(RADACINA / a.bucati), str(RADACINA / banc.VALIDARE), str(RADACINA / banc.TOKENIZER))
    poz, perechi = banc.loturi(date, a.pasi, lot, context, a.samanta)
    torch.manual_seed(a.samanta)
    rezultat = banc.ruleaza(retea, perechi, "f32", dispozitiv)
    greutati = sha_greutati(retea)
    sha_dupa = banc.sha256(cale_model)
    rezultat = {"varianta": {"treapta_q8": a.treapta, "metoda_produs": a.metoda_produs, "lot": lot,
                             "context": context, "precizie": "f32", "dispozitiv": "cpu", "pasi_cerute": a.pasi,
                             "samanta": a.samanta},
                **rezultat,
                "greutati_inainte_sha256": sha_greutati_inainte,
                "greutati_dupa_ultimul_pas": greutati,
                "sha256_model": {"inainte": sha_inainte, "dupa": sha_dupa, "neschimbat": sha_inainte == sha_dupa}}
    reteta = {
        "ce_este": f"S144 B: oracolul pasului pe 8 biți (treapta Q{a.treapta}) pentru OS — rețeta oracolului S141 "
                   "(bancul S134), din #513, cu înmulțirile Linear din straturi imitate pe întregi de 8 biți",
        "model": {"experiment": fisa["id"], "fisier": cale_model.as_posix(), "sha256": sha_inainte,
                  "clasa_salvata": fisa["module"]["model"]["cale"], "retea_folosita": "module.model_q8:_GPTQ8",
                  "parametri": sum(t.numel() for t in retea.parameters())},
        "q8": {"treapta_q8": a.treapta, "metoda_produs": a.metoda_produs, "atentie_f16": a.atentie_f16,
               "ce_se_rotunjeste": "doar cele 4 înmulțiri Linear din fiecare strat (qkv, proiecția atenției, MLP sus, "
                                   "MLP jos); atenția (QK, AV), capul legat, normele, încorporările, deplasările și "
                                   "AdamW ca la bază"
                                   + ("; în plus (S152) ieșirea atenției: o = o.half().float() imediat înainte de "
                                      "out_proj (PyTorch rotunjește la f16 și gradientul care se întoarce prin ea)"
                                      if a.atentie_f16 else ""),
               "rotunjirea": "o scară pe rând, pe dimensiunea care NU se adună: s = max|rând|/127 (1 dacă rândul e "
                             "zero), q = round_half_even(x/s) tăiat la [−127, 127]; produsul întreg exact; × s_X × s_W",
               "treptele": "Q1 = înainte; Q2 = Q1 + dX = dY·W; Q3 = Q2 + dW = dYᵀ·X (scările pe coloana lui dY și a "
                           "lui X)", "modul": "module/model_q8.py"},
        "date": {**date.descriere(), "director": a.bucati},
        "loturi": {"cum": "ca la S141: g = torch.Generator().manual_seed(samanta); la fiecare pas pozitii = "
                          "torch.randint(len(sir) − context − 1, (lot,), generator=g)",
                   "samanta": a.samanta, "lot": lot, "context": context, "pasi": a.pasi},
        "pas": {**banc.RETETA, "precizie": "f32", "dropout": 0.0,
                "ordinea": "zero_grad → înainte → cross_entropy(logits.float(), media pe toate pozițiile) → înapoi → "
                           "clip_grad_norm_(1,0) (norma raportată = înainte de tăiere) → AdamW.step()",
                "optimizator_citit_din_model": optimizator_citit},
        "versiuni": banc.versiuni(dispozitiv),
        "salvat": "niciun model; nimic în jurnalul de experimente",
    }
    banc.scrie_iesire(iesire, poz, rezultat, reteta)
    print(json.dumps({"iesire": iesire.as_posix(), "treapta": a.treapta,
                      "pierderi": [round(x["pierdere"], 6) for x in rezultat["pasi"]],
                      "sha256_greutati_dupa": greutati["sha256"], "oprit": rezultat["oprit"],
                      "sha_neschimbat": sha_inainte == sha_dupa}, ensure_ascii=False))
    if sha_inainte != sha_dupa:
        print("EROARE: modelul s-a schimbat pe disc", file=sys.stderr)
        return 3
    return 2 if rezultat["oprit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
