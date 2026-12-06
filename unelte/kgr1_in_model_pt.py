"""S165 (C-183 A0, L10): un model al laboratorului (`<iesire>/model.pt`, ModelTrepte / ModelDate) ↔ KGR1 F32, dus-întors
bit cu bit, ca un model antrenat în OS (în KGR1) să fie notat în Windows cu ACELEAȘI comenzi (martori_date.py,
examenele) — fără nimic schimbat în examene.

KGR1 e formatul din `unelte/exporta_greutati.py` (importat, neschimbat; descrierea: docs/format_greutati.md). Pe lângă
cheile obișnuite (arhitectura, mărimile, `tokenizer.bpe` …), fișierul are patru chei în plus, ca `model.pt` să iasă
exact la fel înapoi:
- `kronos.setari` — dicționarul `setari` din model.pt (JSON);
- `kronos.vocabular` — lista `vocabular` din model.pt (JSON);
- `kronos.ordine` — ordinea cheilor din `stare` (cu tot cu `cap.weight`, care în KGR1 nu se scrie: e legat de
  `emb_token.weight`);
- `kronos.metadata` — `stare._metadata` (versiunile straturilor PyTorch), dacă există.

    python -X utf8 unelte/kgr1_in_model_pt.py in-kgr1 --model lucru/laborator/S160_A_t38/model.pt --iesire x.kgr
    python -X utf8 unelte/kgr1_in_model_pt.py in-model-pt --kgr x.kgr --iesire lucru/os/rulare_1/model.pt
Nu scrie peste un fișier care există.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

from unelte import exporta_greutati as eg  # noqa: E402

CAP, EMB = "cap.weight", "emb_token.weight"


def chei_kgr1(salvat: dict[str, Any], sursa: str = "") -> dict[str, Any]:
    """Cheile-valori KGR1 (ca `exporta_greutati.chei_model`, fel f32) + cele patru `kronos.*` pentru drumul înapoi."""
    s, stare = salvat["setari"], salvat["stare"]
    tok = salvat.get("tokenizer")
    metadata = getattr(stare, "_metadata", None)
    return {
        "arhitectura": "kronos_gpt",
        "fel": "f32",
        "sursa": sursa,
        "n_straturi": int(s["n_straturi"]),
        "n_capete": int(s["n_capete"]),
        "n_emb": int(s["n_emb"]),
        "context": int(s["context"]),
        "vocabular": int(stare[EMB].shape[0]),
        "ln_eps": 1e-5,
        "cap_legat": 1,
        "tokenizer.bpe": json.dumps(tok["bpe"], ensure_ascii=False) if tok else "",
        "kronos.setari": json.dumps(s, ensure_ascii=False),
        "kronos.vocabular": json.dumps(salvat["vocabular"], ensure_ascii=False),
        "kronos.ordine": json.dumps(list(stare.keys()), ensure_ascii=False),
        "kronos.metadata": json.dumps(metadata, ensure_ascii=False) if metadata is not None else "",
    }


def tensori_kgr1(stare: dict[str, Any]) -> dict[str, np.ndarray]:
    """Tensorii F32, în ordinea din `stare`, fără `cap.weight` (legat de `emb_token.weight`)."""
    if CAP in stare and not (stare[CAP].data_ptr() == stare[EMB].data_ptr() or bool((stare[CAP] == stare[EMB]).all())):
        raise ValueError("cap.weight nu e legat de emb_token.weight: KGR1 de acum nu știe asta")
    tensori: dict[str, np.ndarray] = {}
    for nume, t in stare.items():
        if nume == CAP:
            continue
        if str(t.dtype) != "torch.float32":
            raise ValueError(f"{nume}: {t.dtype}; KGR1 F32 duce doar float32 fără pierdere")
        tensori[nume] = t.detach().cpu().numpy()
    return tensori


def salvat_in_kgr1(salvat: dict[str, Any], cale: str | Path, sursa: str = "") -> int:
    return eg.scrie(cale, chei_kgr1(salvat, sursa), tensori_kgr1(salvat["stare"]))


def kgr1_in_salvat(cale: str | Path) -> dict[str, Any]:
    """Dicționarul pe care `ModelGPT.salveaza` l-ar fi scris (setari, vocabular, stare, tokenizer), din KGR1 F32."""
    import torch

    chei, tensori = eg.citeste(cale)
    if chei.get("fel") != "f32":
        raise ValueError(f"{cale}: felul {chei.get('fel')}; drumul înapoi e exact doar din F32")
    for k in ("kronos.setari", "kronos.vocabular", "kronos.ordine"):
        if k not in chei:
            raise ValueError(f"{cale}: lipsește cheia {k} (fișierul nu e scris de kgr1_in_model_pt / pachet_os)")
    stare: OrderedDict[str, Any] = OrderedDict()
    for nume in json.loads(chei["kronos.ordine"]):
        if nume == CAP:
            # legat: alt obiect tensor pe ACEEAȘI memorie (ca `state_dict()`), deci torch.save scrie la fel
            stare[nume] = stare[EMB].detach() if EMB in stare else None
            continue
        t = tensori[nume]
        if isinstance(t, eg.TensorQ8):
            raise ValueError(f"{nume}: Q8_0 în fișier F32")
        stare[nume] = torch.from_numpy(np.array(t, dtype=np.float32, copy=True))
    if CAP in stare and stare[CAP] is None:
        stare[CAP] = stare[EMB].detach()
    if chei.get("kronos.metadata"):
        meta = json.loads(chei["kronos.metadata"])
        stare._metadata = OrderedDict((k, v) for k, v in meta.items())  # type: ignore[attr-defined]
    salvat: dict[str, Any] = {"setari": json.loads(chei["kronos.setari"]),
                              "vocabular": json.loads(chei["kronos.vocabular"]), "stare": stare}
    if chei.get("tokenizer.bpe"):
        salvat["tokenizer"] = {"tip": "bpe", "bpe": json.loads(chei["tokenizer.bpe"])}
    return salvat


def model_pt_in_kgr1(model_pt: str | Path, iesire: str | Path, sursa: str = "") -> int:
    import torch

    iesire = Path(iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    salvat = torch.load(model_pt, map_location="cpu", weights_only=True)
    return salvat_in_kgr1(salvat, iesire, sursa or Path(model_pt).as_posix())


def kgr1_in_model_pt(kgr: str | Path, iesire: str | Path) -> str:
    import torch

    iesire = Path(iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    iesire.parent.mkdir(parents=True, exist_ok=True)
    torch.save(kgr1_in_salvat(kgr), iesire)
    return str(iesire)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="comanda", required=True)
    a1 = sub.add_parser("in-kgr1", help="model.pt → KGR1 F32")
    a1.add_argument("--model", required=True)
    a1.add_argument("--iesire", required=True)
    a2 = sub.add_parser("in-model-pt", help="KGR1 F32 → model.pt")
    a2.add_argument("--kgr", required=True)
    a2.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    if a.comanda == "in-kgr1":
        octeti = model_pt_in_kgr1(a.model, a.iesire)
        print(json.dumps({"model": a.model, "iesire": a.iesire, "octeti": octeti}, ensure_ascii=False))
    else:
        print(json.dumps({"kgr": a.kgr, "iesire": kgr1_in_model_pt(a.kgr, a.iesire)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
