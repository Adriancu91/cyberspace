"""S144 B (C-169 piciorul II): DOAR examenele unui model salvat de `unelte/laborator_q8.py` (fără antrenare).

Încarcă `<dosar>/model.pt` în `module/model_q8.py` cu treapta și metoda produsului din fișier (cele de la antrenare;
`--treapta` trebuie să fie aceeași, altfel refuză) și rulează funcția `examene` din `unelte/laborator_trepte.py`,
neschimbată: română curat (judecătorul, cu R1), apoi `examen_bpb` (martorul). Scrie `<dosar>/examene.json` (refuză să
scrie peste el) și NU atinge `model.pt` (SHA-256 înainte = după, scris în fișier). Pe placă: paznicul obișnuit
(nvidia-smi înainte și după), plafonul de memorie al procesului `--memorie-max-gb` (implicit 5,9, ca la antrenare).

    python -X utf8 unelte/examene_q8.py --treapta 3 --dispozitiv cuda                       # S144_Q3/examene.json
    CUDA_VISIBLE_DEVICES=-1 python -X utf8 unelte/examene_q8.py --treapta 3 --dispozitiv cpu  # reîncercarea pe procesor
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte import laborator_trepte as lt  # noqa: E402


def cale_absoluta(cale: str) -> Path:
    p = Path(cale)
    return p if p.is_absolute() else RADACINA / p


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with cale.open("rb") as f:
        for bucata in iter(lambda: f.read(1 << 20), b""):
            h.update(bucata)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    from module.model_q8 import METODE

    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--treapta", type=int, choices=[1, 2, 3], required=True,
                   help="treapta cu care a fost antrenat modelul (se verifică în fișier)")
    p.add_argument("--dosar", default=None, help="implicit lucru/laborator/S144_Q<treapta>")
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--metoda-produs", choices=["din-model", *METODE], default="din-model",
                   help="implicit cea de la antrenare (din model.pt)")
    p.add_argument("--fara-r1", action="store_true", help="fără R1 (doar la probe)")
    p.add_argument("--memorie-max-gb", type=float, default=5.9)
    a = p.parse_args(argv)
    dosar = cale_absoluta(a.dosar or f"lucru/laborator/S144_Q{a.treapta}")
    fisier_model = dosar / "model.pt"
    iesire = dosar / "examene.json"
    if not fisier_model.exists():
        raise SystemExit(f"{fisier_model} nu există")
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")

    import torch

    pe_placa = a.dispozitiv == "cuda"
    if pe_placa:
        if not torch.cuda.is_available():
            raise SystemExit("placa nu e disponibilă (CUDA)")
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.memorie_max_gb * 2**30 / total))

    from module.date_bucati import DateBucati
    from module.model_q8 import ModelQ8
    from unelte.banc_antrenare import versiuni

    sha_inainte = sha256(fisier_model)
    model = ModelQ8(dispozitiv=a.dispozitiv, tokenizer="bpe", cale_tokenizer=str(cale_absoluta(lt.TOKENIZER)))
    model.incarca(str(fisier_model))
    if model.treapta != a.treapta:
        raise SystemExit(f"modelul are treapta_q8 = {model.treapta}, nu {a.treapta}")
    metoda_antrenare = model.setari["metoda_produs"]
    if a.metoda_produs != "din-model":
        model.setari["metoda_produs"] = a.metoda_produs
        model._construieste()  # aceleași greutăți, alt produs: reconstruiește blocurile și pune starea înapoi
        assert model.retea is not None
        model.retea.load_state_dict(torch.load(fisier_model, map_location=model.dispozitiv,
                                               weights_only=True)["stare"])
    assert model.retea is not None
    metoda = model.setari["metoda_produs"]
    assert all(b.metoda == metoda and b.treapta == a.treapta for b in model.retea.straturi)
    date = DateBucati(str(cale_absoluta(lt.BUCATI)), str(cale_absoluta(lt.VALIDARE)), str(cale_absoluta(lt.TOKENIZER)))

    citeste, verifica = lt.paznic()
    smi_inainte = citeste() if pe_placa else None
    if pe_placa:
        torch.cuda.reset_peak_memory_stats()
    print(f"examene Q{a.treapta}: {fisier_model.as_posix()} pe {a.dispozitiv}, produs {metoda} "
          f"(la antrenare: {metoda_antrenare})", flush=True)
    t = time.perf_counter()
    rezultate = lt.examene(model, date, cu_r1=not a.fara_r1)
    secunde = round(time.perf_counter() - t, 1)
    smi_dupa = citeste() if pe_placa else None
    sha_dupa = sha256(fisier_model)
    if sha_dupa != sha_inainte:
        raise SystemExit(f"model.pt s-a schimbat în timpul examenelor ({sha_inainte} → {sha_dupa})")
    rezultat: dict[str, Any] = {
        "ce_este": f"S144 B: doar examenele modelului Q{a.treapta} salvat (fără antrenare), cu `examene` din "
                   "unelte/laborator_trepte.py (română curat cu R1, apoi examen_bpb)",
        "model": fisier_model.relative_to(RADACINA).as_posix() if fisier_model.is_relative_to(RADACINA)
        else fisier_model.as_posix(),
        "model_sha256": sha_inainte, "model_neschimbat": True,
        "treapta_q8": a.treapta, "metoda_produs": metoda, "metoda_produs_la_antrenare": metoda_antrenare,
        "dispozitiv": a.dispozitiv, "cu_r1": not a.fara_r1, "secunde": secunde,
        "placa_inainte": smi_inainte, "placa_dupa": smi_dupa,
        "paznic_dupa": verifica(smi_dupa) if pe_placa else None,
        "examene": rezultate,
    }
    if pe_placa:
        rezultat["memorie_pytorch"] = {"max_memory_allocated_mb": torch.cuda.max_memory_allocated() / 2**20,
                                       "max_memory_reserved_mb": torch.cuda.max_memory_reserved() / 2**20}
    rezultat["versiuni"] = versiuni(torch.device(a.dispozitiv))
    with iesire.open("x", encoding="utf-8") as f:  # „x”: refuză și dacă a apărut între timp
        f.write(json.dumps(rezultat, ensure_ascii=False, indent=1))
    rom = rezultate.get("romana") or {}
    print(json.dumps({"iesire": iesire.as_posix(), "dispozitiv": a.dispozitiv, "metoda_produs": metoda,
                      "romana_bpb": rom.get("romana_bpb"), "r1_instructiuni": rom.get("r1_instructiuni"),
                      "val_bpb": (rezultate.get("examen_bpb") or {}).get("val_bpb"), "secunde": secunde,
                      "placa_dupa": smi_dupa}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
