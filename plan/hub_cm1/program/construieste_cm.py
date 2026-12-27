"""CM-1 — examenul mic de conversație în română (agentul `examene`, 27 dec 2026): construirea itemilor.

Doar Python standard, doar citire. Nu scrie niciun cuvânt: ia replicile oamenilor așa cum le-a scos
`examene/conversatie-2/program/extrage.py` (aceleași fișiere ca la S227, sumele verificate) și le așază în forma lui
Kronos `[Text: …⏎]Întrebare: …⏎Răspuns:`. Regula (scrisă înainte de orice cifră, `../PROPUNERE.md` §3):

- **CM-O (Oracolul Wikipediei RO):** toate firele din arhivele anilor **≥ 2023**; întrebarea = prima replică, răspunsul =
  a doua (un alt om). Fără firele scoase pentru EC-1 (`SUPRAPUNERE_EC1.json`).
- **CM-C (Cafeneaua Wikipediei RO):** dintre firele anilor **≥ 2023** (fără cele scoase pentru EC-1), primele **300**
  în ordinea `sha256(id + "cm1")`; întrebarea = prima replică, răspunsul = a doua.
- **CM-X (XQuAD ro):** paragrafele întregi, în ordinea `sha256(titlu_en + "#" + paragraf + "cm1")`, până se adună
  **≥ 300** de întrebări (fără cele scoase pentru EC-1); toate întrebările unui paragraf ales intră, ca textul lui să
  poată ieși întreg din antrenare.
- Replicile: capetele de rând → un spațiu (răspunsul lui Kronos se taie la primul rând nou); 10 … 2.000 de caractere
  fiecare, altfel firul nu intră (numărat).

    python construieste_cm.py --extrase <dosarul cu wiki_oracol.jsonl, wiki_cafenea.jsonl, xquad_ro.jsonl>
                              --suprapunere examene/conversatie-2/SUPRAPUNERE_EC1.json --iesire <dosar>

Scrie în `--iesire`: `itemi_cm.jsonl`, `id_scoase_din_antrenare.txt` (pentru `aduna_set --examene` și pentru amestecul
Kronos: tot ce trebuie ținut afară), `MANIFEST.json`, `numaratori.json` (doar numere, pentru hub), `SHA256SUMS`.
Refuză (cod 2, nimic scris) dacă suma unui fișier de intrare nu e cea din `SUPRAPUNERE_EC1.json`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

VERSIUNE = "cm-1.0"
SAMANTA = "cm1"
AN_MIN = 2023
N_CAFENEA = 300
N_XQUAD = 300
LUNG_MIN, LUNG_MAX = 10, 2000
INTRARI = {"oracol": "wiki_oracol.jsonl", "cafenea": "wiki_cafenea.jsonl", "xquad": "xquad_ro.jsonl"}
ITEMI = "itemi_cm.jsonl"
_SPATII = re.compile(r"\s+")
_ID_RAU = re.compile(r"[\t\n\r·|]")


def sha256_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with cale.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def citeste_jsonl(cale: Path) -> list[dict]:
    with cale.open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def scrie_jsonl(cale: Path, randuri: list[dict]) -> None:
    with cale.open("w", encoding="utf-8", newline="\n") as f:
        for r in randuri:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def un_rand(t: str) -> str:
    return _SPATII.sub(" ", t).strip()


def ordine(cheie: str) -> str:
    return hashlib.sha256((cheie + SAMANTA).encode("utf-8")).hexdigest()


def url_wiki(titlu: str) -> str:
    return "https://ro.wikipedia.org/wiki/" + titlu.replace(" ", "_")


def din_fir(r: dict, fel: str, num: dict) -> dict | None:
    rep = r.get("replici") or []
    if len(rep) < 2:
        num["prea_putine_replici"] += 1
        return None
    q, a = un_rand(rep[0]), un_rand(rep[1])
    if not (LUNG_MIN <= len(q) <= LUNG_MAX and LUNG_MIN <= len(a) <= LUNG_MAX):
        num["lungime_in_afara"] += 1
        return None
    return {"id": f"{fel}:{r['id']}", "id_sursa": r["id"], "fel": fel, "tip": "biti_raspuns",
            "prompt": f"Întrebare: {q}\nRăspuns:", "raspuns": " " + a, "cheie": [a], "an": r.get("an"),
            "sursa": r.get("sursa", "Wikipedia RO"), "url": url_wiki(r.get("titlu", "")),
            "licenta": r.get("licenta", "CC BY-SA 4.0 / GFDL"), "autor": "editorii Wikipediei RO (istoricul paginii)"}


def construieste(extrase: Path, suprapunere: dict) -> tuple[list[dict], list[str], dict]:
    scoase = {k: set(v.get("id_scoase", [])) for k, v in suprapunere.get("surse", {}).items()}
    num = {"prea_putine_replici": 0, "lungime_in_afara": 0}
    itemi: list[dict] = []
    afara: list[str] = []
    # CM-O
    o_cand = [r for r in citeste_jsonl(extrase / INTRARI["oracol"])
              if (r.get("an") or 0) >= AN_MIN and r["id"] not in scoase.get("wiki_oracol", set())]
    for r in sorted(o_cand, key=lambda r: r["id"]):
        it = din_fir(r, "cm_oracol", num)
        if it:
            itemi.append(it)
            afara.append(r["id"])
    num["oracol_candidati"] = len(o_cand)
    # CM-C
    c_cand = [r for r in citeste_jsonl(extrase / INTRARI["cafenea"])
              if (r.get("an") or 0) >= AN_MIN and r["id"] not in scoase.get("wiki_cafenea", set())]
    luate = 0
    for r in sorted(c_cand, key=lambda r: ordine(r["id"])):
        if luate >= N_CAFENEA:
            break
        it = din_fir(r, "cm_cafenea", num)
        if it:
            itemi.append(it)
            afara.append(r["id"])
            luate += 1
    num["cafenea_candidati"] = len(c_cand)
    # CM-X
    pe_paragraf: dict[str, list[dict]] = {}
    for r in citeste_jsonl(extrase / INTRARI["xquad"]):
        pe_paragraf.setdefault(f"{r['titlu_en']}#{r['paragraf']}", []).append(r)
    excl_x = scoase.get("xquad_ro", set())
    n_x, paragrafe = 0, 0
    for cheie in sorted(pe_paragraf, key=ordine):
        if n_x >= N_XQUAD:
            break
        paragrafe += 1
        for r in pe_paragraf[cheie]:
            afara.append(r["id"])                    # tot paragraful iese din antrenare, și întrebările EC-1
            if r["id"] in excl_x:
                continue
            itemi.append({"id": f"cm_xquad:{r['id']}", "id_sursa": r["id"], "fel": "cm_xquad",
                          "tip": "biti_raspuns", "prompt": r["prompt"], "raspuns": " " + r["raspuns"],
                          "cheie": r.get("cheie", [r["raspuns"]]), "paragraf": cheie,
                          "sursa": r.get("sursa", "XQuAD ro (google-deepmind/xquad)"),
                          "url": "https://github.com/google-deepmind/xquad",
                          "licenta": r.get("licenta", "CC BY-SA 4.0"), "autor": "XQuAD (Artetxe et al.), tradus de oameni"})
            n_x += 1
    num["xquad_paragrafe"] = paragrafe
    for i in afara:
        if not i or i.startswith("#") or _ID_RAU.search(i):
            raise ValueError(f"id nepotrivit pentru lista de scoatere: {i!r}")
    if len(set(i["id"] for i in itemi)) != len(itemi):
        raise ValueError("id-uri dublate în examen")
    return itemi, sorted(set(afara)), num


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--extrase", type=Path, required=True)
    p.add_argument("--suprapunere", type=Path, required=True)
    p.add_argument("--iesire", type=Path, required=True)
    a = p.parse_args(argv)
    sup = json.loads(a.suprapunere.read_text(encoding="utf-8"))
    asteptat = sup.get("iesiri_extrage_sha256", {})
    sume_intrare = {}
    for nume in INTRARI.values():
        s = sha256_fisier(a.extrase / nume)
        if asteptat.get(nume) != s:
            print(f"REFUZ: {nume} are altă sumă decât în SUPRAPUNERE_EC1.json ({s[:12]}…)", flush=True)
            return 2
        sume_intrare[nume] = s
    try:
        itemi, afara, num = construieste(a.extrase, sup)
    except ValueError as e:
        print(f"REFUZ: {e}", flush=True)
        return 2
    a.iesire.mkdir(parents=True, exist_ok=True)
    scrie_jsonl(a.iesire / ITEMI, itemi)
    (a.iesire / "id_scoase_din_antrenare.txt").write_text(
        "# CM-1: fire și întrebări ținute afară din orice antrenare (examen), unul pe rând\n" + "\n".join(afara) + "\n",
        encoding="utf-8", newline="\n")
    pe_fel: dict[str, int] = {}
    for it in itemi:
        pe_fel[it["fel"]] = pe_fel.get(it["fel"], 0) + 1
    numar = {"versiune": VERSIUNE, "itemi": len(itemi), "pe_fel": pe_fel, "tinute_afara": len(afara), **num}
    (a.iesire / "numaratori.json").write_text(json.dumps(numar, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    fis = {n: {"sha256": sha256_fisier(a.iesire / n), "octeti": (a.iesire / n).stat().st_size}
           for n in (ITEMI, "id_scoase_din_antrenare.txt")}
    man = {"examen": "CM-1", "versiune": VERSIUNE, "fisiere": fis, "intrari_sha256": sume_intrare, "samanta": SAMANTA,
           "regula": f"CM-O: Oracol, anii ≥ {AN_MIN}, toate; CM-C: Cafenea, anii ≥ {AN_MIN}, primele {N_CAFENEA} după "
                     f"sha256(id+'{SAMANTA}'); CM-X: paragrafe XQuAD ro întregi după sha256(cheie+'{SAMANTA}') până la "
                     f"≥ {N_XQUAD} întrebări; fără ce e scos pentru EC-1; replici {LUNG_MIN}–{LUNG_MAX} caractere",
           "format_prompt": "[Text: …⏎]Întrebare: …⏎Răspuns:", "regula_taiere": "răspunsul = a doua replică / "
           "răspunsul XQuAD, pe un singur rând", "nu_intra_in_antrenare": "id_scoase_din_antrenare.txt",
           "note": "nimic scris de un om al proiectului sau de un model: doar replici și întrebări publice, așezate"}
    (a.iesire / "MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sume = [f"{sha256_fisier(a.iesire / n)}  {n}" for n in (ITEMI, "id_scoase_din_antrenare.txt", "MANIFEST.json")]
    (a.iesire / "SHA256SUMS").write_text("\n".join(sume) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(numar, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
