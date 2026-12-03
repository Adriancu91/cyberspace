"""S156 (C-176): proba mică „stările lui Adam în bf16” — pe procesor, nimic pe placă, nu schimbă antrenarea.

Întrebarea (Cyber-GPU): dacă m și v ale lui AdamW stau în bf16, se „blochează” v (actualizarea pe pas e sub treapta bf16)?

Modelul mic de procesor al laboratorului (`module/model_trepte.py`, ca proba din `laborator_trepte.py`): 2 straturi,
2 capete, n_emb 64, context 64, lot 4, adunare 1, vocabularul 16.384, datele W2 (`lucru/bucati/w2_amestec_be12`),
AdamW ca în laborator (0,9/0,999, eps 1e-8, scăderea greutăților 0,1, tăierea 1,0), rata de vârf 6e-4. 3 000 de pași,
rata pe pași în proporțiile ceasului laboratorului (3 / 15 din 60 de minute): încălzire 150, răcire în ultimii 750.

Rulările: (f) f32; (b) m și v rotunjite la bf16 după fiecare pas; (m) doar m în bf16; (f2) = (f) cu altă sămânță.
Rotunjirea: după `optimizer.step()`, starea se înlocuiește cu valoarea ei în bf16 (adusă înapoi în f32) — exact ce ar
ține un optimizator cu stările în bf16.

Se scrie: pierderea medie pe ultimii 200 de pași; la pașii 100 / 1 000 / 3 000, partea din elementele lui m și v
rămase EXACT neschimbate de pas (după rotunjire).

    set CUDA_VISIBLE_DEVICES=-1
    python -X utf8 unelte/proba_adam_bf16.py --iesire lucru/laborator/S156_adam_bf16
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import torch  # noqa: E402

BUCATI = "lucru/bucati/w2_amestec_be12"
VALIDARE = "date/tinystories_r2/validare.txt"
TOKENIZER = "date/ws/bpe_16384.json"
RATA_VARF = 6e-4
CHEI = {"m": "exp_avg", "v": "exp_avg_sq"}
RULARI = {  # numele → (stările în bf16, sămânța)
    "f": ((), 1163),
    "b": (("m", "v"), 1163),
    "m": (("m",), 1163),
    "f2": ((), 1164),
}
PASI_MASURATI = (100, 1000, 3000)


def rotunjeste_starile(optimizator: torch.optim.Optimizer, care: tuple[str, ...] | set[str]) -> None:
    """Înlocuiește stările cerute („m” = exp_avg, „v” = exp_avg_sq) cu valoarea lor în bf16 (înapoi în tipul lor).
    Celelalte stări (și `step`) rămân neatinse."""
    if not care:
        return
    necunoscute = set(care) - set(CHEI)
    if necunoscute:
        raise ValueError(f"stări necunoscute: {sorted(necunoscute)} (doar m, v)")
    with torch.no_grad():
        for stare in optimizator.state.values():
            for c in care:
                t = stare.get(CHEI[c])
                if t is not None:
                    t.copy_(t.to(torch.bfloat16).to(t.dtype))


def copie_stari(optimizator: torch.optim.Optimizer) -> dict[str, list[torch.Tensor]]:
    return {c: [s[k].detach().clone() for s in optimizator.state.values() if k in s] for c, k in CHEI.items()}


def parte_neschimbata(inainte: list[torch.Tensor], dupa: list[torch.Tensor]) -> float:
    """Partea din toate elementele care sunt exact egale înainte și după pas."""
    egale = sum(int((a == b).sum()) for a, b in zip(inainte, dupa))
    total = sum(a.numel() for a in inainte)
    return egale / total if total else float("nan")


def rata_pe_pasi(pas: int, pasi: int, incalzire: int, racire: int, varf: float = RATA_VARF) -> float:
    """pas numărat de la 0: încălzire liniară, constantă, răcire liniară la 0 în ultimii `racire` pași."""
    f = 1.0
    if incalzire > 0:
        f = min(f, (pas + 1) / incalzire)
    if racire > 0:
        f = min(f, (pasi - pas) / racire)
    return varf * max(0.0, f)


def o_rulare(nume: str, sir: Any, pasi: int, incalzire: int, racire: int, model_setari: dict[str, Any],
             ultimii: int = 200) -> dict[str, Any]:
    from module.model_trepte import ModelTrepte
    from module.tokenizer_bpe import TokenizerBPE

    in_bf16, samanta = RULARI[nume]
    model = ModelTrepte(**{**model_setari, "samanta": samanta})
    model.tok = TokenizerBPE.incarca(model.cale_tokenizer)
    model._pregateste_reteaua()
    assert model.retea is not None and model.optimizator is not None
    model.retea.train()
    ctx, lot = model.setari["context"], model.lot
    generator = torch.Generator(device="cpu").manual_seed(samanta)
    lungime = len(sir)
    pierderi: list[float] = []
    blocate: dict[str, dict[str, float]] = {}
    start = time.perf_counter()
    for pas in range(pasi):
        pozitii = torch.randint(lungime - ctx - 1, (lot,), generator=generator)
        fereastra = torch.stack([torch.as_tensor(sir[int(p): int(p) + ctx + 1]) for p in pozitii]).to(torch.long)
        numar = pas + 1
        masor = numar in PASI_MASURATI
        inainte = copie_stari(model.optimizator) if masor else None
        r = model.pas_optimizator([fereastra], "simboluri", rata_pe_pasi(pas, pasi, incalzire, racire))
        rotunjeste_starile(model.optimizator, in_bf16)
        if masor and inainte is not None:
            dupa = copie_stari(model.optimizator)
            if inainte["m"]:
                blocate[str(numar)] = {c: round(parte_neschimbata(inainte[c], dupa[c]), 6) for c in CHEI}
        pierderi.append(r["pierdere"])
        if not torch.isfinite(torch.tensor(r["pierdere"])):
            return {"nume": nume, "oprit": f"pierderea nu e finită la pasul {numar}", "pasi": numar}
        if numar % 500 == 0:
            print(f"  ({nume}) pas {numar}: pierderea medie pe ultimii 500 {sum(pierderi[-500:]) / 500:.4f}, "
                  f"{time.perf_counter() - start:.0f} s", flush=True)
    return {"nume": nume, "stari_bf16": list(in_bf16), "samanta": samanta, "pasi": pasi,
            "pierdere_ultimii_200": sum(pierderi[-ultimii:]) / len(pierderi[-ultimii:]),
            "pierdere_pe_500": [round(sum(pierderi[i:i + 500]) / len(pierderi[i:i + 500]), 5)
                                for i in range(0, pasi, 500)],
            "parte_neschimbata": blocate, "secunde": round(time.perf_counter() - start, 1), "oprit": None}


def verdict(rez: dict[str, dict[str, Any]], pas: str = "3000") -> dict[str, Any]:
    """C-176: „candidat” doar dacă |p(x) − p(f)| ≤ |p(f2) − p(f)| ȘI v blocat < 50 % la pasul 3 000; altfel „închis”."""
    pf = rez["f"]["pierdere_ultimii_200"]
    zgomot = abs(rez["f2"]["pierdere_ultimii_200"] - pf)
    o: dict[str, Any] = {"zgomot_f2_f": zgomot}
    for x in ("b", "m"):
        dif = abs(rez[x]["pierdere_ultimii_200"] - pf)
        v_blocat = rez[x]["parte_neschimbata"][pas]["v"]
        o[x] = {"dif_fata_de_f": dif, "in_zgomot": dif <= zgomot, "v_blocat_3000": v_blocat,
                "sub_50": v_blocat < 0.5,
                "verdict": "candidat" if dif <= zgomot and v_blocat < 0.5 else "închis"}
    return o


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--iesire", required=True)
    p.add_argument("--pasi", type=int, default=3000)
    p.add_argument("--incalzire", type=int, default=150)
    p.add_argument("--racire", type=int, default=750)
    p.add_argument("--rulari", nargs="+", default=list(RULARI), choices=list(RULARI))
    a = p.parse_args(argv)
    iesire = Path(a.iesire)
    if not iesire.is_absolute():
        iesire = RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    from module.date_bucati import DateBucati
    from module.model_trepte import ModelTrepte
    from module.tokenizer_bpe import TokenizerBPE
    from unelte.banc_antrenare import versiuni

    model_setari = {"n_straturi": 2, "n_capete": 2, "n_emb": 64, "context": 64, "lot": 4, "rata_invatare": RATA_VARF,
                    "dropout": 0.0, "tokenizer": "bpe", "cale_tokenizer": str(RADACINA / TOKENIZER),
                    "dispozitiv": "cpu", "adunare_loturi": 1, "abatere_incorporari": 0.02}
    date = DateBucati(str(RADACINA / BUCATI), str(RADACINA / VALIDARE), str(RADACINA / TOKENIZER))
    m0 = ModelTrepte(**{**model_setari, "samanta": 1163})
    m0.tok = TokenizerBPE.incarca(m0.cale_tokenizer)
    sir = m0._sirul(date)
    iesire.mkdir(parents=True)
    rez: dict[str, dict[str, Any]] = {}
    start = time.perf_counter()
    for nume in a.rulari:
        print(f"S156 rularea ({nume}): stări în bf16 {RULARI[nume][0] or '—'}, sămânța {RULARI[nume][1]}", flush=True)
        rez[nume] = o_rulare(nume, sir, a.pasi, a.incalzire, a.racire, model_setari)
        (iesire / f"rulare_{nume}.json").write_text(json.dumps(rez[nume], ensure_ascii=False, indent=1), encoding="utf-8")
    rezultat: dict[str, Any] = {
        "ce_este": "S156 (C-176): proba stărilor lui Adam în bf16, pe procesor (nu intră în jurnal/interfață/export)",
        "argumente": vars(a), "setari_model": {**model_setari, "cale_tokenizer": TOKENIZER},
        "date": {**date.descriere(), "director": BUCATI}, "rulari": rez,
        "secunde_total": round(time.perf_counter() - start, 1), "versiuni": versiuni(torch.device("cpu")),
    }
    if all(n in rez and not rez[n].get("oprit") for n in RULARI) and a.pasi >= 3000:
        rezultat["verdict"] = verdict(rez)
    (iesire / "rezultat.json").write_text(json.dumps(rezultat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({n: {"pierdere_ultimii_200": r.get("pierdere_ultimii_200"),
                          "parte_neschimbata": r.get("parte_neschimbata")} for n, r in rez.items()},
                     ensure_ascii=False, indent=1))
    print(json.dumps(rezultat.get("verdict"), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
