# Copie neschimbată (S226, Î10) a lucru/cascada/S217_proba/pas.py, SHA-256 original 72fbc871778b3cfdb80eb8127f30539f917b6413360f7c3a42a4e71719785566 — veriga C4 a șirului conv_ec1_be12; se rulează din rădăcina repo-ului.
"""S217 (C-205, pasul 2b): datele de conversație curate pentru OS.

  amprente <fisier.json>   cele 21 de fișiere păzite, față de lucru/cascada/S211_proba/sha_dupa.json
  curata                   pașii 1, 2 și 4a (căutarea pe text) + codificarea din pasul 3 → lucru/cache/simboluri_conv_ec1_s217.pt
"""
import hashlib
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")

SURSA = Path("lucru/conversatie_chat6/antrenare.jsonl")
TINUT = Path("docs/conversatie/ec1/conv_tinut_deoparte.jsonl")
EXAMENE = ["docs/conversatie/examen_chat.json", "docs/conversatie/examen_calcule.json",
           "docs/conversatie/examen_formulari.json"]
R1 = Path("lucru/romana_raspunsuri/ascuns.jsonl")
EXCLUSE = Path("date/conversatie/surse_excluse.txt")
TOKENIZER = Path("date/ws/bpe_16384.json")
CACHE = Path("lucru/cache/simboluri_conv_ec1_s217.pt")
DOSAR = Path("lucru/conversatie_ec1_os")
N = 6


def sha(cale):
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def amprente(iesire):
    ref = json.load(open("lucru/cascada/S211_proba/sha_dupa.json", encoding="utf-8"))["fisiere"]
    acum = {c: {"sha256": sha(c), "octeti": os.path.getsize(c)} for c in ref}
    la_fel = sum(acum[c]["sha256"] == ref[c]["sha256"] for c in ref)
    json.dump({"fisiere": acum, "la_fel_ca_S211": la_fel, "din": len(ref)}, open(iesire, "w", encoding="utf-8"),
              indent=1)
    print("amprente", la_fel, "/", len(ref))


def cheie(p):
    return (p["prompt"], p["raspuns"].strip())


def curata():
    from unelte.genereaza_conversatie import bucati, texte_din_json
    from module.model_conversatie import raspunsul

    t0 = time.time()
    randuri = [r for r in SURSA.read_bytes().decode("utf-8").splitlines() if r.strip()]
    perechi = [json.loads(r) for r in randuri]
    tinut_randuri = [r for r in TINUT.read_bytes().decode("utf-8").splitlines() if r.strip()]
    tinut = [json.loads(r) for r in tinut_randuri]
    assert len(tinut) == 1500
    tinut_text = set(tinut_randuri)
    tinut_chei = {cheie(p) for p in tinut}
    tinut_siruri = [p["prompt"] + " " + p["raspuns"].strip() for p in tinut]

    # bucățile de 6 cuvinte (regula din unelte/genereaza_conversatie.bucati, ca la S127/S131: toate textele perechilor
    # examenelor; R1: doar întrebările)
    b_ex = {}
    for e in EXAMENE:
        s = set()
        for p in json.load(open(e, encoding="utf-8"))["perechi"]:
            for t in texte_din_json(p):
                s |= bucati(t, N)
        b_ex[Path(e).stem] = s
    r1 = [json.loads(x) for x in R1.read_text(encoding="utf-8").splitlines() if x.strip()]
    b_r1 = set()
    for p in r1:
        b_r1 |= bucati(p["intrebare"], N)
    b_r1_tot = set()  # doar informativ: tot ce e în R1 (text, întrebare, răspuns)
    for p in r1:
        for t in texte_din_json(p):
            b_r1_tot |= bucati(t, N)

    # sursele excluse (traduceri.jsonl): textele lor lungi, căutate exact în câmpurile perechilor
    excluse = [x.strip() for x in EXCLUSE.read_text(encoding="utf-8").splitlines() if x.strip()]
    texte_excluse = set()
    for nume in excluse:
        cale = Path("date/conversatie") / nume
        for x in cale.read_text(encoding="utf-8").splitlines():
            if x.strip():
                for t in texte_din_json(json.loads(x)):
                    if len(t.strip()) >= 20:
                        texte_excluse.add(t.strip())

    motive = Counter()
    pastrate, pastrate_randuri = [], []
    memo = {}
    for r, p in zip(randuri, perechi):
        k = cheie(p)
        if k not in memo:
            m = None
            if r in tinut_text:
                m = "copie_identica_din_cele_1500"
            elif k in tinut_chei:
                m = "aceeasi_intrebare_si_raspuns_ca_una_din_cele_1500"
            elif any(s in (p["prompt"] + raspunsul(p["raspuns"])) for s in tinut_siruri):
                m = "contine_una_din_cele_1500_ca_bucata_de_text"
            else:
                bp = set()
                for c in ("intrebare", "raspuns", "text"):
                    bp |= bucati(p.get(c, "") or "", N)
                for nume, s in b_ex.items():
                    if bp & s:
                        m = f"bucata_de_6_din_{nume}"
                        break
                if m is None and bp & b_r1:
                    m = "bucata_de_6_din_intrebarile_R1"
                if m is None and any((p.get(c) or "").strip() in texte_excluse for c in ("intrebare", "raspuns", "text")):
                    m = "sursa_exclusa_traduceri"
                if m is None and "qwen" in r.lower():
                    m = "generat_de_qwen"
            memo[k] = (m, bool(bp & b_r1_tot) if m is None else False)
        m, _ = memo[k]
        if r in tinut_text and m != "copie_identica_din_cele_1500":
            m = "copie_identica_din_cele_1500"
        if m:
            motive[m] += 1
        else:
            pastrate.append(p)
            pastrate_randuri.append(r)
    info_r1_text = sum(1 for p in pastrate if memo[cheie(p)][1])

    # pasul 4a: căutarea pe text, înainte de codificare
    texte = [p["prompt"] + raspunsul(p["raspuns"]) for p in pastrate]
    sir = "".join(texte)
    gasite = {"rand_json_identic": sum(1 for r in pastrate_randuri if r in tinut_text),
              "cheie_identica": sum(1 for p in pastrate if cheie(p) in tinut_chei)}
    sub = []
    for p in tinut:
        if (p["prompt"] + " " + p["raspuns"].strip()) in sir:
            sub.append(p["id"])
    gasite["prompt_si_raspuns_ca_subsir"] = len(sub)
    gasite["exemple_subsir"] = sub[:10]
    print("cautare", json.dumps(gasite, ensure_ascii=False), flush=True)
    print("scoase", json.dumps(dict(motive), ensure_ascii=False), "pastrate", len(pastrate), flush=True)
    if gasite["rand_json_identic"] or gasite["cheie_identica"] or gasite["prompt_si_raspuns_ca_subsir"]:
        print("CAUTAREA PE TEXT A GASIT RANDURI DIN CELE 1500", file=sys.stderr)
        return 1

    # pasul 3: codificarea (forma filei Chat: prompt + „ răspuns⏎<|endoftext|>⏎”), fiecare text unic o dată
    import torch
    from module.tokenizer_bpe import TokenizerBPE

    tok = TokenizerBPE.incarca(TOKENIZER)
    cod = {}
    ids = []
    for t in texte:
        if t not in cod:
            cod[t] = tok.codifica(t)
        ids += cod[t]
    eot = tok.speciale["<|endoftext|>"]
    assert max(ids) < 32768 and tok.marime <= 32768
    tensor = torch.tensor(ids, dtype=torch.int16)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    if CACHE.exists():
        raise SystemExit(f"{CACHE} există deja")
    torch.save(tensor, CACHE)
    pe_fel = Counter(p["fel"] for p in pastrate)
    rezultat = {
        "sursa": {"fisier": str(SURSA).replace("\\", "/"), "sha256": sha(SURSA), "inregistrari": len(perechi)},
        "tinut_deoparte": {"fisier": str(TINUT).replace("\\", "/"), "sha256": sha(TINUT)},
        "scoase_pe_motiv": dict(motive), "scoase_total": sum(motive.values()),
        "pastrate": len(pastrate), "pastrate_unice": len(set(cheie(p) for p in pastrate)),
        "pastrate_pe_fel": dict(pe_fel.most_common()),
        "informativ_bucata_de_6_cu_textele_R1_ramase": info_r1_text,
        "cautare_pe_text_inainte_de_codificare": gasite,
        "simboluri": len(ids), "endoftext": int((tensor == eot).sum()), "id_endoftext": eot,
        "inregistrari_texte_unice": len(cod),
        "cache": {"fisier": str(CACHE).replace("\\", "/"), "sha256": sha(CACHE), "octeti": CACHE.stat().st_size},
        "sha256_sir_int16_le": hashlib.sha256(tensor.numpy().astype("<i2").tobytes()).hexdigest(),
        "tokenizer": {"fisier": str(TOKENIZER).replace("\\", "/"), "sha256": sha(TOKENIZER)},
        "examene_sha256": {e: sha(e) for e in EXAMENE} | {str(R1).replace("\\", "/"): sha(R1)},
        "regula_bucati": "unelte/genereaza_conversatie.bucati(text, 6): litere mici, fără diacritice și semne; o "
                         "înregistrare iese dacă are în intrebare/raspuns/text o bucată de 6 cuvinte la rând comună cu "
                         "orice text din perechile examen_chat/examen_calcule/examen_formulari sau cu întrebările R1",
        "forma": "câmpul prompt + module.model_conversatie.raspunsul(raspuns) = prompt + ' ' + raspuns.strip() + "
                 "'\\n<|endoftext|>\\n', codificat cu date/ws/bpe_16384.json, înregistrările în ordinea din fișier, "
                 "cu repetările lui",
        "secunde": round(time.time() - t0),
    }
    DOSAR.mkdir(parents=True, exist_ok=True)
    (DOSAR / "curatare.json").write_text(json.dumps(rezultat, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rezultat, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "amprente":
        amprente(sys.argv[2])
    elif sys.argv[1] == "sume":
        for c in sys.argv[2:]:
            print(c, os.path.getsize(c), sha(c))
    elif sys.argv[1] == "curata":
        raise SystemExit(curata())
