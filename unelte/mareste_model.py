"""S221 (C-210 G-1a, 23 dec 2026): mărirea unui model al laboratorului (`model.pt`, ModelTrepte) de la 12 la 16 × 768,
FĂRĂ niciun pas de antrenare.

Regula („Spread”, ca nota Cyber-GPU C-210 G-1; codul e scris aici, nu copiat): straturile noi stau PRINTRE cele vechi,
împrăștiate uniform (`unelte/creste_model.py:planul`, după stratul vechi j vin ⌊(j+1)k/v⌋ − ⌊jk/v⌋ straturi noi). Un
strat nou e copia stratului vechi de dedesubt, cu ieșirea atenției (`atentie.out_proj`, greutate + bias) și a doua
liniară a MLP (`mlp.2`, greutate + bias) puse pe zero: blocul adună exact 0 la fluxul rezidual, deci rețeaua mărită dă
aceleași logit-uri ca cea veche (arhitectura e pre-LN, cu `ln` final). La 12 → 16: câte un strat nou după vechile 2, 5,
8 și 11.

Fișierul ieșit are exact forma lui `model.pt` (setari cu `n_straturi` nou, vocabular, stare, tokenizer), deci se notează
cu aceleași comenzi (`unelte/martori_date.py`, `unelte/examen_ec1.py noteaza --model`, examenele laboratorului) și se
poate scrie în KGR1 cu `unelte/kgr1_in_model_pt.py` — fără nimic schimbat în `kronos/` sau `module/`. Optimizatorul
nu există în `model.pt` (m și v noi = zero, contorul de pași îl ține cine antrenează).

    python -X utf8 unelte/mareste_model.py mareste --din lucru/os/S214_k19_noapte_bucati/model.pt --straturi 16 \
        --iesire lucru/marire/S221_16x768_spread.pt [--kgr lucru/marire/S221_16x768_spread.kgr]
    python -X utf8 unelte/mareste_model.py identic --vechi <model.pt> --nou <model_marit.pt> --json <ieșire.json>

Nu scrie peste un fișier care există. Sursa e doar citită (SHA înainte și după în fișa `.json`).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte.creste_model import NULE, creste_stare, planul  # noqa: E402

PRAG_IDENTIC = 1e-5  # |Δ| pe logit, pragul din S221 pasul 1
SECVENTE = 3
LUNGIME = 64


def sha256(cale: str | Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for bucata in iter(lambda: f.read(1 << 22), b""):
            h.update(bucata)
    return h.hexdigest()


def harta(vechi: int, nou: int) -> list[dict[str, Any]]:
    """De unde vine fiecare strat al modelului mărit: {strat, din, nou} (nou = copie cu ieșirile pe zero)."""
    return [{"strat": i, "din": j, "nou": e_nou} for i, (j, e_nou) in enumerate(planul(vechi, nou))]


def retea_goala(setari: dict[str, Any], vocab: int) -> Any:
    from module.model_gpt import _GPT

    return _GPT(vocab, setari["n_straturi"], setari["n_capete"], setari["n_emb"], setari["context"], setari["dropout"])


def mareste_salvat(salvat: dict[str, Any], straturi: int) -> dict[str, Any]:
    """Un `model.pt` încărcat (dicționar) → același dicționar pentru modelul cu `straturi` straturi (tensori noi)."""
    setari = salvat["setari"]
    vechi = int(setari["n_straturi"])
    if straturi <= vechi:
        raise ValueError(f"măresc doar: {vechi} → {straturi}")
    stare = salvat["stare"]
    noi = {**setari, "n_straturi": straturi}
    retea = retea_goala(noi, stare["emb_token.weight"].shape[0])
    retea.load_state_dict(creste_stare(stare, vechi, straturi))  # strict: cheile trebuie să fie exact cele ale rețelei
    rezultat = {k: v for k, v in salvat.items() if k not in ("setari", "stare")}
    return {"setari": noi, **rezultat, "stare": retea.state_dict()}


def mareste(din: str | Path, straturi: int, iesire: str | Path, kgr: str | Path | None = None) -> dict[str, Any]:
    import torch

    cale = Path(iesire)
    for c in (cale, cale.with_suffix(".json"), Path(kgr) if kgr else None):
        if c is not None and c.exists():
            raise FileExistsError(f"{c} există deja: nu scriu peste el")
    inainte = sha256(din)
    salvat = torch.load(din, map_location="cpu", weights_only=True)
    vechi = int(salvat["setari"]["n_straturi"])
    marit = mareste_salvat(salvat, straturi)
    cale.parent.mkdir(parents=True, exist_ok=True)
    torch.save(marit, cale)
    info: dict[str, Any] = {
        "din": str(din), "sha256_din": inainte, "straturi_vechi": vechi, "straturi": straturi,
        "setari": marit["setari"], "harta": harta(vechi, straturi), "puse_pe_zero": list(NULE),
        "iesire": str(cale), "sha256": sha256(cale), "octeti": cale.stat().st_size,
        "parametri_vechi": sum(t.numel() for k, t in salvat["stare"].items() if k != "cap.weight"),
        "parametri": sum(t.numel() for k, t in marit["stare"].items() if k != "cap.weight"),
    }
    if kgr:
        from unelte.kgr1_in_model_pt import model_pt_in_kgr1

        model_pt_in_kgr1(cale, kgr, sursa=f"mareste_model {vechi}->{straturi} din {Path(din).name}")
        info.update(kgr=str(kgr), sha256_kgr=sha256(kgr), octeti_kgr=Path(kgr).stat().st_size)
    info["sha256_din_dupa"] = sha256(din)
    cale.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return info


def logituri(salvat: dict[str, Any], secvente: Any) -> Any:
    import torch

    retea = retea_goala(salvat["setari"], salvat["stare"]["emb_token.weight"].shape[0])
    retea.load_state_dict(salvat["stare"])
    retea.eval()
    with torch.no_grad():
        return retea(secvente).double()


def identic(vechi: dict[str, Any], nou: dict[str, Any], secvente: int = SECVENTE, lungime: int = LUNGIME,
            samanta: int = 221) -> dict[str, Any]:
    """Logit-urile celor două rețele pe `secvente` șiruri de simboluri la întâmplare (procesor, fp32)."""
    import torch

    vocab = vechi["stare"]["emb_token.weight"].shape[0]
    lungime = min(lungime, int(vechi["setari"]["context"]))
    g = torch.Generator().manual_seed(samanta)
    x = torch.randint(0, vocab, (secvente, lungime), generator=g)
    a, b = logituri(vechi, x), logituri(nou, x)
    pe_secventa = [float((a[i] - b[i]).abs().max()) for i in range(secvente)]
    return {"secvente": secvente, "lungime": lungime, "samanta": samanta, "max_dif_pe_secventa": pe_secventa,
            "max_dif": max(pe_secventa), "prag": PRAG_IDENTIC, "identic": max(pe_secventa) <= PRAG_IDENTIC,
            "acelasi_simbol_ales": bool((a.argmax(-1) == b.argmax(-1)).all())}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="comanda", required=True)
    m = sub.add_parser("mareste", help="model.pt → model.pt cu mai multe straturi (+ .json cu harta)")
    m.add_argument("--din", required=True)
    m.add_argument("--straturi", type=int, required=True)
    m.add_argument("--iesire", required=True)
    m.add_argument("--kgr", help="scrie și KGR1 F32 (unelte/kgr1_in_model_pt.py)")
    i = sub.add_parser("identic", help="compară logit-urile a două model.pt pe șiruri la întâmplare")
    i.add_argument("--vechi", required=True)
    i.add_argument("--nou", required=True)
    i.add_argument("--json", required=True)
    i.add_argument("--secvente", type=int, default=SECVENTE)
    a = p.parse_args(argv)
    if a.comanda == "mareste":
        info = mareste(a.din, a.straturi, a.iesire, a.kgr)
        print(json.dumps({k: v for k, v in info.items() if k != "harta"}, ensure_ascii=False, indent=1))
        return 0
    import torch

    iesire = Path(a.json)
    if iesire.exists():
        raise FileExistsError(f"{iesire} există deja: nu scriu peste el")
    r = identic(torch.load(a.vechi, map_location="cpu", weights_only=True),
                torch.load(a.nou, map_location="cpu", weights_only=True), a.secvente)
    r.update(vechi=a.vechi, nou=a.nou)
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0 if r["identic"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
