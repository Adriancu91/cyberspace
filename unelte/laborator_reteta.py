"""S146 (C-170 K3): laboratorul „rețeta” — rețeta S135 (0) după ceas, cu setări de rețetă și CURBA NOTEI.

Rețeta e cea din `unelte/laborator_trepte.py --reteta 0` (importată, neschimbată): de la zero, sămânța 1163, W2
(`lucru/bucati/w2_amestec_be12`), aceleași trageri ale loturilor, AdamW 0,9/0,999, eps 1e-8, scăderea greutăților 0,1,
tăierea 1,0, bf16 cu autocast pe placă. Setările noi:
- `--minute` (implicit 60), `--adunare` (8), `--rata` (6e-4);
- `--incalzire-minute` / `--racire-minute`: implicit SCALATE cu durata — încălzire 5 %, răcire liniară la 0 pe ultimele
  25 % (la 60 min exact 3 / 15, ca S135 (0));
- `--beta2` (0,999) și `--scadere` (0,1), pentru R2 — implicit ca azi;
- `--memorie-max-gb` (5,9), `--fara-r1`, `--fara-examene`, `--iesire`.
Cu toate implicite și `--minute 60`, setările modelului și pasul sunt ale lui S135 (0) (teste).

**Curba notei:** o felie fixă de română curată — din fiecare din cele trei validări ale judecătorului
(`module/examen_romana.py`, amprentele verificate) primele `--caractere-felie` litere (implicit 100.000, exact textul
judecătorului; pe placă ~1,3 s), nota = biți totali ÷ octeți totali — măsurată la minutul 0, la fiecare
`--minute-curba` (5) minute de antrenare și la sfârșit. **Ceasul antrenării se oprește cât se măsoară**: minutele din
`curba.csv` (minut, pași, simboluri, nota pe felie) sunt minute de antrenare, iar rata după ceas le folosește tot pe ele.
Ținta pe felie = nota feliei pe S135 (0) de la final (implicit `romana_bpb` din `lucru/laborator/S135_0/rezultat.json`,
care e aceeași măsurare când felia are 100.000 de litere); `rezultat.json` scrie „minutele până la țintă” (prima trecere
a curbei la sau sub ea, interpolat liniar) sau „n-a ajuns”.

Bucla e scrisă aici (nu în `module/model_trepte.py`, care nu se schimbă) cu aceleași piese: aceleași trageri din
generatorul cu sămânța loturilor, `pas_optimizator(loturi, "simboluri", rata)` și `rata_dupa_ceas`; doar ceasul e al
antrenării. Modelul DOAR în `<iesire>/model.pt` (nu în jurnal, interfață sau export). Paznicul: peste 7.000 MB sau 83 °C
→ oprește; NaN → oprește.

    python -X utf8 unelte/laborator_reteta.py --minute 15 --fara-r1 --dispozitiv cuda --iesire lucru/laborator/S146_0_15
    # proba pe procesor (model mic):
    python -X utf8 unelte/laborator_reteta.py --minute 2 --minute-curba 0.5 --dispozitiv cpu --straturi 2 --capete 2 \
        --n-emb 64 --lot 4 --adunare 1 --caractere-felie 2000 --fara-examene --iesire lucru/cascada/S146_proba/proba_2min
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Callable

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte import laborator_trepte as lt  # noqa: E402

PARTE_INCALZIRE = 0.05
PARTE_RACIRE = 0.25
REZULTAT_S135_0 = "lucru/laborator/S135_0/rezultat.json"
CARACTERE_JUDECATOR = 100_000
COLOANE_CURBA = ["minut", "pasi", "simboluri", "nota_felie", "secunde_masurare", "secunde_ceas"]
# None = validările judecătorului (module/examen_romana.py); testele pun aici fișiere mici, cu amprentele lor
VALIDARI_FELIE: dict[str, str] | None = None
AMPRENTE_FELIE: dict[str, str] | None = None


# --- argumentele și setările ---------------------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--minute", type=float, default=60.0)
    p.add_argument("--adunare", type=int, default=8)
    p.add_argument("--rata", type=float, default=lt.RATA_VARF)
    p.add_argument("--incalzire-minute", type=float, default=None, help=f"implicit {PARTE_INCALZIRE:.0%} din --minute")
    p.add_argument("--racire-minute", type=float, default=None, help=f"implicit {PARTE_RACIRE:.0%} din --minute")
    p.add_argument("--beta2", type=float, default=0.999)
    p.add_argument("--scadere", type=float, default=0.1, help="scăderea greutăților AdamW")
    p.add_argument("--samanta", type=int, default=lt.SAMANTA)
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--iesire", required=True)
    p.add_argument("--straturi", type=int, default=12)
    p.add_argument("--capete", type=int, default=12)
    p.add_argument("--n-emb", type=int, default=768)
    p.add_argument("--context", type=int, default=512)
    p.add_argument("--lot", type=int, default=12)
    p.add_argument("--secunde-intre-randuri", type=float, default=60.0)
    p.add_argument("--minute-curba", type=float, default=5.0, help="la câte minute de antrenare se măsoară felia")
    p.add_argument("--caractere-felie", type=int, default=CARACTERE_JUDECATOR)
    p.add_argument("--tinta-felie", type=float, default=None,
                   help=f"implicit: romana_bpb din {REZULTAT_S135_0} (doar când felia are {CARACTERE_JUDECATOR} litere)")
    p.add_argument("--fara-r1", action="store_true")
    p.add_argument("--fara-examene", action="store_true")
    p.add_argument("--memorie-max-gb", type=float, default=5.9,
                   help="pe placă: plafonul PyTorch (set_per_process_memory_fraction); nvidia-smi rămâne sub 7.000 MB")
    return p


def argumente(argv: list[str] | None = None) -> argparse.Namespace:
    """Argumentele, cu încălzirea și răcirea scalate cu durata când lipsesc."""
    a = parser().parse_args(argv)
    if a.incalzire_minute is None:
        a.incalzire_minute = PARTE_INCALZIRE * a.minute
    if a.racire_minute is None:
        a.racire_minute = PARTE_RACIRE * a.minute
    if a.minute <= 0 or a.minute_curba <= 0 or a.adunare < 1 or a.rata <= 0:
        raise SystemExit("--minute, --minute-curba și --rata pozitive; --adunare cel puțin 1")
    if a.incalzire_minute < 0 or a.racire_minute < 0 or a.incalzire_minute + a.racire_minute > a.minute:
        raise SystemExit("încălzirea și răcirea: nenegative și împreună cel mult --minute")
    if not 0.0 < a.beta2 < 1.0 or a.scadere < 0:
        raise SystemExit("--beta2 în (0; 1), --scadere nenegativă")
    return a


def setari_model(a: argparse.Namespace) -> dict[str, Any]:
    """Setările modelului = cele ale rețetei (0) din laborator_trepte (K = 1, fără bucăți)."""
    ns = argparse.Namespace(**{**vars(a), "reteta": 0, "k": 1, "minute_bucati": 0.0})
    return lt.setari_model(ns)


def aplica_optimizatorul(model: Any, beta2: float, scadere: float) -> None:
    """AdamW-ul modelului e creat cu 0,9/0,999 și 0,1; aici doar beta2 și scăderea (implicit aceleași valori)."""
    for grup in model.optimizator.param_groups:
        grup["betas"] = (grup["betas"][0], beta2)
        grup["weight_decay"] = scadere


# --- felia de română -----------------------------------------------------------------------------------------------

class Felie:
    """Textul fix al curbei: din fiecare validare a judecătorului primele `caractere` litere (aceeași tăiere)."""

    def __init__(self, caractere: int, validari: dict[str, str] | None = None,
                 amprente: dict[str, str] | None = None, radacina: str = "") -> None:
        from module.examen_romana import ExamenRomana
        from unelte.validari_text import inceput_de_text

        examen = ExamenRomana(caractere=caractere, validari=validari, amprente=amprente, radacina=radacina)
        self.amprente_surse = examen.verifica_amprentele()
        self.caractere = caractere
        self.texte = {nume: inceput_de_text(examen._cale(cale), caractere) for nume, cale in examen.validari.items()}
        self.surse = dict(examen.validari)
        self.octeti = sum(len(t.encode("utf-8")) for t in self.texte.values())
        h = hashlib.sha256()
        for nume in sorted(self.texte):
            h.update(nume.encode("utf-8") + b"\0" + self.texte[nume].encode("utf-8") + b"\0")
        self.sha256 = h.hexdigest()

    def descriere(self) -> dict[str, Any]:
        return {"caractere": self.caractere, "octeti": self.octeti, "sha256": self.sha256, "surse": self.surse,
                "amprente_surse": self.amprente_surse,
                "nota": "nota = biți totali ÷ octeți totali, ca romana_bpb din module/examen_romana.py"}

    def noteaza(self, model: Any) -> float:
        import torch

        biti = 0.0
        with torch.no_grad():
            for text in self.texte.values():
                biti += float(model.biti_pentru(text))
        return biti / self.octeti if self.octeti else float("inf")


def tinta_implicita(caractere: int) -> dict[str, Any]:
    """Nota feliei pe S135 (0) de la final: cu 100.000 de litere felia e textul judecătorului → romana_bpb al lui."""
    cale = RADACINA / REZULTAT_S135_0
    if caractere != CARACTERE_JUDECATOR or not cale.exists():
        return {"valoare": None, "sursa": "lipsește (felie diferită de judecător sau S135 (0) lipsă): calibrăm din R0"}
    r = json.loads(cale.read_text(encoding="utf-8"))
    return {"valoare": float(r["examene"]["romana"]["romana_bpb"]), "sursa": f"{REZULTAT_S135_0}: examene.romana.romana_bpb"}


def minute_pana_la_tinta(curba: list[dict[str, Any]], tinta: float | None) -> float | None:
    """Prima trecere a curbei la sau sub țintă, interpolată liniar între punctul de dinainte și cel de după."""
    if tinta is None:
        return None
    for i, punct in enumerate(curba):
        if punct["nota_felie"] <= tinta:
            if i == 0:
                return float(punct["minut"])
            p0 = curba[i - 1]
            dy = p0["nota_felie"] - punct["nota_felie"]
            f = (p0["nota_felie"] - tinta) / dy if dy > 0 else 1.0
            return float(p0["minut"] + f * (punct["minut"] - p0["minut"]))
    return None


# --- bucla cu ceasul antrenării ------------------------------------------------------------------------------------

def bucla(model: Any, sir: Any, buget_secunde: float, samanta_loturi: int | None = None,
          la_fiecare: Callable[[dict[str, Any]], str | None] | None = None, secunde_intre_semnale: float = 60.0,
          masoara: Callable[[dict[str, Any]], None] | None = None, secunde_curba: float = 300.0,
          pasi_max: int = 0, ceas: Callable[[], float] = time.perf_counter) -> dict[str, Any]:
    """Faza pe simboluri a lui ModelTrepte.bucla (aceleași trageri, același pas, aceeași rată după ceas), dar cu
    ceasul ANTRENĂRII: timpul în care `masoara(stare)` lucrează (la 0, la fiecare `secunde_curba` și la sfârșit) nu
    se socotește. `la_fiecare` (progresul + paznicul) la fiecare `secunde_intre_semnale` de antrenare."""
    import torch

    assert model.retea is not None and model.optimizator is not None
    ctx = model.setari["context"]
    lungime = len(sir)
    if lungime <= ctx + 1:
        raise ValueError("textul de antrenare e mai scurt decât contextul")
    generator = torch.Generator(device="cpu").manual_seed(model.samanta if samanta_loturi is None else samanta_loturi)
    pauza = 0.0
    start = ceas()

    def antrenare() -> float:
        return ceas() - start - pauza

    pasi = simboluri = 0
    pierderi_recente: list[float] = []
    ultim: dict[str, float] = {"pierdere": float("nan"), "norma_gradient": float("nan")}
    rata = model.rata_invatare
    oprit = None
    masurari = 0

    def stare(secunde: float) -> dict[str, Any]:
        return {"secunde": secunde, "faza": "simboluri", "pasi": pasi, "rata": rata, "pasi_bucati": 0,
                "pasi_simboluri": pasi, "simboluri_vazute": simboluri,
                "pierdere": (sum(pierderi_recente) / len(pierderi_recente)) if pierderi_recente else float("nan"),
                "pierdere_ultim_pas": ultim["pierdere"], "norma_gradient": ultim["norma_gradient"]}

    def masurare(secunde: float) -> None:
        nonlocal pauza, masurari
        if masoara is None:
            return
        t0 = ceas()
        model.optimizator.zero_grad(set_to_none=True)  # pasul următor le pune oricum la zero; aici eliberează memoria
        masoara(stare(secunde))
        model.retea.train()
        pauza += ceas() - t0
        masurari += 1

    model.retea.train()
    masurare(0.0)
    urmatoarea_curba = secunde_curba
    urmatorul_semnal = secunde_intre_semnale
    while True:
        acum = antrenare()
        if acum >= buget_secunde or (pasi_max and pasi >= pasi_max):
            break
        loturi = []
        for _ in range(model.adunare_loturi):
            pozitii = torch.randint(lungime - ctx - 1, (model.lot,), generator=generator)
            loturi.append(torch.stack([torch.as_tensor(sir[int(p) : int(p) + ctx + 1]) for p in pozitii])
                          .to(model.dispozitiv, torch.long))
        rata = model.rata_dupa_ceas(acum, buget_secunde)
        ultim = model.pas_optimizator(loturi, "simboluri", rata)
        pasi += 1
        simboluri += model.adunare_loturi * model.lot * ctx
        pierderi_recente.append(ultim["pierdere"])
        if not math.isfinite(ultim["pierdere"]):
            oprit = f"pierderea nu e un număr finit la pasul {pasi}"
            if la_fiecare is not None:
                la_fiecare(stare(antrenare()))
            break
        dupa = antrenare()
        if la_fiecare is not None and dupa >= urmatorul_semnal:
            motiv = la_fiecare(stare(dupa))
            pierderi_recente = []
            if secunde_intre_semnale > 0:
                while urmatorul_semnal <= dupa:
                    urmatorul_semnal += secunde_intre_semnale
            if motiv:
                oprit = motiv
                break
        if dupa >= urmatoarea_curba and dupa < buget_secunde:
            masurare(dupa)
            urmatoarea_curba = (math.floor(dupa / secunde_curba) + 1) * secunde_curba
    secunde = antrenare()
    if oprit is None:
        if la_fiecare is not None and pierderi_recente:
            la_fiecare(stare(secunde))
        masurare(secunde)
    return {"pasi": pasi, "secunde_antrenare": round(secunde, 2), "secunde_pauza_masurare": round(pauza, 2),
            "secunde_ceas": round(ceas() - start, 2), "masurari": masurari, "simboluri_vazute": simboluri,
            "pierdere_finala": ultim["pierdere"], "rata_la_final": rata, "oprit": oprit}


# --- unealta -------------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    a = argumente(argv)
    iesire = Path(a.iesire)
    if not iesire.is_absolute():
        iesire = RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")

    import torch

    if a.dispozitiv == "cuda":
        if not torch.cuda.is_available():
            raise SystemExit("placa nu e disponibilă (CUDA)")
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.memorie_max_gb * 2**30 / total))

    from module.date_bucati import DateBucati
    from module.model_trepte import ModelTrepte
    from module.tokenizer_bpe import TokenizerBPE
    from unelte.banc_antrenare import versiuni

    felie = Felie(a.caractere_felie, VALIDARI_FELIE, AMPRENTE_FELIE)
    tinta = {"valoare": a.tinta_felie, "sursa": "--tinta-felie"} if a.tinta_felie is not None else \
        tinta_implicita(a.caractere_felie)
    setari = setari_model(a)
    model = ModelTrepte(**setari)
    date = DateBucati(str(RADACINA / lt.BUCATI), str(RADACINA / lt.VALIDARE), str(RADACINA / lt.TOKENIZER))
    model.tok = TokenizerBPE.incarca(model.cale_tokenizer)
    sir = model._sirul(date)
    model._pregateste_reteaua()
    assert model.retea is not None
    aplica_optimizatorul(model, a.beta2, a.scadere)
    iesire.mkdir(parents=True)
    citeste, verifica = lt.paznic()
    pe_placa = a.dispozitiv == "cuda"
    placa_max = {"memorie_mb": 0.0, "temperatura": 0.0}
    fisier_csv = (iesire / "progres.csv").open("w", newline="", encoding="utf-8")
    scriitor = csv.DictWriter(fisier_csv, fieldnames=lt.COLOANE)
    scriitor.writeheader()
    fisier_curba = (iesire / "curba.csv").open("w", newline="", encoding="utf-8")
    scriitor_curba = csv.DictWriter(fisier_curba, fieldnames=COLOANE_CURBA)
    scriitor_curba.writeheader()
    curba: list[dict[str, Any]] = []
    t_start = time.perf_counter()

    def placa_acum() -> dict[str, float] | None:
        smi = citeste() if pe_placa else None
        if smi:
            for k in placa_max:
                placa_max[k] = max(placa_max[k], smi[k])
        return smi

    def la_fiecare(s: dict[str, Any]) -> str | None:
        smi = placa_acum()
        scriitor.writerow({"minut": round(s["secunde"] / 60, 2), "secunde": round(s["secunde"], 1), "faza": s["faza"],
                           "pasi": s["pasi"], "pasi_bucati": 0, "pasi_simboluri": s["pasi_simboluri"],
                           "simboluri_vazute": s["simboluri_vazute"], "eroare": round(s["pierdere"], 5),
                           "eroare_ultim_pas": round(s["pierdere_ultim_pas"], 5),
                           "norma_gradient": round(s["norma_gradient"], 4), "rata": f"{s['rata']:.3e}",
                           "memorie_mb": smi["memorie_mb"] if smi else "", "temperatura": smi["temperatura"] if smi else ""})
        fisier_csv.flush()
        print(f"[{s['secunde'] / 60:6.2f} min] pași {s['pasi']:6d}  eroare {s['pierdere']:.4f}  "
              f"{(smi or {}).get('memorie_mb', '-')} MB {(smi or {}).get('temperatura', '-')} °C", flush=True)
        return verifica(smi)

    def masoara(s: dict[str, Any]) -> None:
        t0 = time.perf_counter()
        nota = felie.noteaza(model)
        punct = {"minut": round(s["secunde"] / 60, 3), "pasi": s["pasi"], "simboluri": s["simboluri_vazute"],
                 "nota_felie": round(nota, 6), "secunde_masurare": round(time.perf_counter() - t0, 2),
                 "secunde_ceas": round(time.perf_counter() - t_start, 1)}
        curba.append(punct)
        scriitor_curba.writerow(punct)
        fisier_curba.flush()
        placa_acum()
        print(f"  curba: minutul {punct['minut']:.2f} (antrenare)  nota pe felie {nota:.4f}  "
              f"({punct['secunde_masurare']} s)", flush=True)

    if pe_placa:
        torch.cuda.reset_peak_memory_stats()
    smi_inainte = citeste() if pe_placa else None
    print(f"S146 rețeta: {a.minute} min, adunare {a.adunare}, rata {a.rata:g}, încălzire {a.incalzire_minute:g} min, "
          f"răcire {a.racire_minute:g} min, beta2 {a.beta2:g}, scădere {a.scadere:g}, "
          f"{sum(t.numel() for t in model.retea.parameters()):,} parametri, {a.dispozitiv}; felia {felie.caractere} "
          f"litere × {len(felie.texte)} ({felie.octeti} octeți, SHA {felie.sha256[:12]}…), ținta {tinta['valoare']}",
          flush=True)
    try:
        rez_bucla = bucla(model, sir, a.minute * 60.0, samanta_loturi=a.samanta, la_fiecare=la_fiecare,
                          secunde_intre_semnale=a.secunde_intre_randuri, masoara=masoara,
                          secunde_curba=a.minute_curba * 60.0)
    finally:
        fisier_csv.close()
        fisier_curba.close()
    minute_tinta = minute_pana_la_tinta(curba, tinta["valoare"])
    rezultat: dict[str, Any] = {
        "ce_este": "S146 laboratorul rețetei: o antrenare de la zero, după ceasul antrenării, cu curba notei "
                   "(nu intră în jurnal/interfață/export)",
        "argumente": vars(a), "setari_model": {**setari, "cale_tokenizer": lt.TOKENIZER},
        "optimizator": {"betas": [0.9, a.beta2], "eps": 1e-8, "scadere_greutati": a.scadere, "taiere": 1.0},
        "parametri": sum(t.numel() for t in model.retea.parameters()),
        "date": {**date.descriere(), "director": lt.BUCATI, "nota": "doar textul W2 (amestecul W2 tokenizat)"},
        "felie": felie.descriere(), "tinta_felie": tinta, "curba": curba,
        "minute_pana_la_tinta": minute_tinta if minute_tinta is not None else "n-a ajuns",
        "nota_felie_la_final": curba[-1]["nota_felie"] if curba else None,
        "placa_inainte": smi_inainte, "bucla": rez_bucla, "placa_max_nvidia_smi": placa_max if pe_placa else None,
    }
    if pe_placa:
        rezultat["memorie_pytorch"] = {"max_memory_allocated_mb": torch.cuda.max_memory_allocated() / 2**20,
                                       "max_memory_reserved_mb": torch.cuda.max_memory_reserved() / 2**20}
    rezultat["model"] = model.salveaza(str(iesire / "model"))
    if rez_bucla["oprit"]:
        rezultat["examene"] = None
        print(f"OPRIT: {rez_bucla['oprit']}", file=sys.stderr)
    elif not a.fara_examene:
        if pe_placa:
            torch.cuda.empty_cache()
        rezultat["examene"] = lt.examene(model, date, cu_r1=not a.fara_r1)
        placa_acum()
    rezultat["versiuni"] = versiuni(torch.device(a.dispozitiv))
    (iesire / "rezultat.json").write_text(json.dumps(rezultat, ensure_ascii=False, indent=1), encoding="utf-8")
    ex = rezultat.get("examene") or {}
    print(json.dumps({"iesire": iesire.as_posix(), "pasi": rez_bucla["pasi"],
                      "simboluri_vazute": rez_bucla["simboluri_vazute"], "pierdere_finala": rez_bucla["pierdere_finala"],
                      "oprit": rez_bucla["oprit"], "nota_felie_la_final": rezultat["nota_felie_la_final"],
                      "minute_pana_la_tinta": rezultat["minute_pana_la_tinta"],
                      "romana_bpb": (ex.get("romana") or {}).get("romana_bpb"),
                      "val_bpb": (ex.get("examen_bpb") or {}).get("val_bpb"), "placa_max": placa_max if pe_placa else None},
                     ensure_ascii=False))
    return 2 if rez_bucla["oprit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
