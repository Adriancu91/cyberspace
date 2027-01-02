"""S277 pașii 3, 3b, 4: scurgerile pe textul NOU al nopții 3 (ca la S259: CM-1, R4 zero, validările; EC-1 ca la S227),
de_scos.tsv, verificarea după scoatere, apoi simbolurile rafturilor (ca la S260 a). Doar procesor
(CUDA_VISIBLE_DEVICES=-1), fără rețea. Uneltele doar folosite, neschimbate. Tipărește doar numere și sume.
Jurnal: lucru/noaptea_3/s277.json. Refuză a doua rulare (dacă are „gata”/„oprit”). La capăt scrie LIBER.
"""
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import traceback

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
RAD = pathlib.Path(r"C:\Kronos\cyberspace")
PY = str(RAD / ".venv" / "Scripts" / "python.exe")
BIB = pathlib.Path(r"C:\Kronos\biblioteca\noaptea_3_20270102")
PASI12 = RAD / "lucru" / "cascada" / "S277" / "pasi12.json"
OUT = RAD / "lucru" / "noaptea_3"
TXT = OUT / "text"
FILT = OUT / "filtrat"
JUR = OUT / "jurnale"
TEXT_SIMB = OUT / "text_simboluri"
LOG = OUT / "s277.json"
LAB = pathlib.Path(r"C:\Kronos\cyber-test\laborator-ocupat.txt")
CM_DEST = pathlib.Path(r"D:\kronos\examene_cm1")
CM_ITEMI = CM_DEST / "itemi_cm.jsonl"
CM_SHA = "014b2278a4d7d1cb4106ac1d50aec3500b72f083176d56ec7754925a533cda1a"
CM_ID = CM_DEST / "id_scoase_din_antrenare.txt"
R4_DEST = pathlib.Path(r"D:\kronos\examene_r4")
R4_SHA = "9fb6a1105fe6b7179ccb67ac1d7d4c6d4294acdbc9a9df644818ea909b4666f5"
CM_PROG = RAD / "plan" / "hub_cm1" / "program"
R4_ZERO = RAD / "plan" / "r4" / "zero"
TOK = RAD / "date" / "ws" / "bpe_16384.json"
TOK_SHA = "2fcb9937a02ae3fb23723399d8fb2fdbecad96b697e0c626109d53232974b546"
IES_SIMB = RAD / "lucru" / "bucati" / "linia_noua"
SEP = "<|endoftext|>"
ENV = dict(os.environ, CUDA_VISIBLE_DEVICES="-1", PYTHONIOENCODING="utf-8")
VALIDARI = {  # ca la S259
    "romana_wikipedia": "date/ws/curat/wikipedia_ro/validare.txt",
    "romana_web": "date/ws/curat/fineweb2_ro/validare.txt",
    "romana_carti": "date/ws/curat/wikisource_ro/validare.txt",
    "traducere": "date/ws/curat/europarl_en_ro/validare.txt",
}
VALIDARI.update({f"{k}_curat": str(pathlib.Path(v).with_name("validare_curata.txt").as_posix()) for k, v in list(VALIDARI.items())})
CARACTERE_VAL = 100_000
EC1 = RAD / "lucru" / "conv2" / "validari_a.json"   # ca la S227 pasul 5a: R1 ascuns + EC-1 ținut deoparte, --caractere 0
DATA_WIKI = "2026-12-01"  # ca la S259 pentru copiile Wikimedia ale liniei noi (doar scrisă, nu mută tăietura, zero-1.1)
CHAT_DATE = RAD / "lucru" / "chat_statie" / "dialog" / "2027-01-02_noaptea2_a51a464f-date.txt"

sys.path.insert(0, str(R4_ZERO))
sys.path.insert(0, str(CM_PROG))
sys.path.insert(0, str(RAD))
from scurgeri_zero import formule_comune  # noqa: E402
from scurgeri import amprente, normal, texte_examen  # noqa: E402
import scurgeri_cm  # noqa: E402
from unelte.scurgeri_examen import texte_validare  # noqa: E402
from unelte.bucati_din_text import scrie as scrie_bucati  # noqa: E402

for d in (OUT, TXT, FILT, JUR, TEXT_SIMB):
    d.mkdir(parents=True, exist_ok=True)
jurnal = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
if jurnal.get("gata") or jurnal.get("oprit"):
    print("s277.json are deja gata/oprit: nu rulez a doua oară", flush=True)
    sys.exit(4)
jurnal.setdefault("pasi", {})
jurnal["pornit"] = time.strftime("%Y-%m-%dT%H:%M:%S")


def scrie_jurnal():
    LOG.write_text(json.dumps(jurnal, ensure_ascii=False, indent=1), encoding="utf-8")


def spune(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


class Oprit(Exception):
    pass


def opreste(pas, motiv):
    jurnal["oprit"] = {"pas": pas, "motiv": motiv}
    raise Oprit(f"{pas}: {motiv}")


def cuvinte(t):
    return len(t.split())


def dialog_bucati(cale):
    """Forma Dialog: bucățile despărțite de un rând gol (o pereche / o discuție = un document)."""
    t = pathlib.Path(cale).read_bytes().decode("utf-8").lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return [b.strip("\n") for b in re.split(r"\n[ \t]*\n", t) if b.strip()]


def documente(f):
    """(nr, id, title, text) pentru fiecare document al unui raft."""
    if f["fel_fisier"] == "dialog":
        for k, t in enumerate(dialog_bucati(f["cale"])):
            yield k, "", "", t
        return
    with open(f["cale"], encoding="utf-8") as fi:
        for k, linie in enumerate(fi):
            if not linie.strip():
                continue
            o = json.loads(linie)
            yield k, str(o.get("id", "")), str(o.get("title", "")), o.get("text") or ""


def ruleaza(nume, arg, cwd):
    f = open(JUR / f"{nume}.log", "w", encoding="utf-8")
    spune(f"pornesc {nume}")
    return subprocess.Popen([PY, "-X", "utf8", *arg], cwd=str(cwd), env=ENV, stdout=f, stderr=subprocess.STDOUT), f


def asteapta(nume, pr):
    p, f = pr
    cod = p.wait()
    f.close()
    coada = (JUR / f"{nume}.log").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-8:]
    spune(f"{nume} cod {cod}")
    return cod, coada


try:
    t_tot = time.time()
    liber_c = shutil.disk_usage("C:\\").free / 2**30
    jurnal["c_liber_gib_inainte"] = round(liber_c, 2)
    if liber_c < 8:
        opreste("0", f"C: are doar {liber_c:.1f} GiB liberi (< 8)")
    p12 = json.loads(PASI12.read_text(encoding="utf-8"))
    if not p12.get("gata") or p12.get("oprit"):
        opreste("0", "pașii 1–2c nu sunt gata")
    if sha(TOK) != TOK_SHA:
        opreste("0", "tokenizerul nu e cel de la W2 / S260 a")
    c2 = p12["pasi"]["2c"]
    rafturi = [
        {"raft": "wikipedia-ro-domenii", "cale": BIB / "wikipedia-ro-domenii" / "articole.jsonl", "fel_fisier": "jsonl",
         "fel": "wiki", "data": DATA_WIKI, "sha": p12["pasi"]["2b"]["sha256"]},
        {"raft": "prieteni-whatsapp-v3", "cale": BIB / "prieteni-whatsapp-v3" / "prieteni.jsonl", "fel_fisier": "jsonl",
         "fel": "direct", "sha": "0d0b98d24096d65e02a7bbf45de7664410e83b57369b631b89f9b1541c8e3e27"},
    ]
    if c2.get("copie") and not c2.get("oprit"):
        rafturi.append({"raft": "chat-adrian-corectat", "cale": pathlib.Path(c2["copie"]), "fel_fisier": "dialog",
                        "fel": "direct", "sha": c2["copie_sha256"]})
    else:
        jurnal["chat_adrian_sarit"] = c2.get("oprit", "fără copie")
    # chat-kronos (`-date`): o copie înghețată a fișierului de acum (chatul îl rescrie)
    ck = BIB / "chat-kronos" / CHAT_DATE.name
    ck.parent.mkdir(parents=True, exist_ok=True)
    if not ck.exists():
        shutil.copyfile(CHAT_DATE, ck)
    jurnal["chat_kronos_copie"] = {"din": str(CHAT_DATE), "copie": str(ck), "octeti": ck.stat().st_size, "sha256": sha(ck),
                                   "ora_copiei": time.strftime("%Y-%m-%dT%H:%M:%S")}
    rafturi.append({"raft": "chat-kronos", "cale": ck, "fel_fisier": "dialog", "fel": "direct", "sha": sha(ck)})
    for f in rafturi:
        s = sha(f["cale"])
        if s != f["sha"]:
            opreste("0", f"{f['raft']}: suma s-a schimbat de la pașii 1–2c")

    # ---------- copii text pentru unelte (documentele lipite cu SEP, ca la S259) ----------
    surse = []
    for f in rafturi:
        ctxt = TXT / f"{f['raft']}.txt"
        n_doc = n_cuv = 0
        extra = {}
        with ctxt.open("w", encoding="utf-8", newline="\n") as g:
            prim = True
            for _k, _i, _t, t in documente(f):
                if not prim:
                    g.write(SEP)
                g.write(t)
                prim = False
                n_doc += 1
                n_cuv += cuvinte(t)
        if f["raft"] == "wikipedia-ro-domenii":
            in_w2 = ciot = 0
            with open(f["cale"], encoding="utf-8") as fi:
                for linie in fi:
                    if linie.strip():
                        o = json.loads(linie)
                        in_w2 += bool(o.get("in_w2"))
                        ciot += bool(o.get("ciot"))
            extra = {"in_w2_adevarat": in_w2, "ciot_adevarat": ciot}
        f["text"] = ctxt
        f["unelte"] = ctxt if f["fel_fisier"] == "dialog" else f["cale"]
        f["documente"], f["cuvinte"] = n_doc, n_cuv
        surse.append({"cale": str(f["unelte"]), "fel": f["fel"], **({"data": f["data"]} if f.get("data") else {}),
                      "raft": f["raft"], "din": str(f["cale"]), "sha256_din": f["sha"]})
        jurnal["pasi"].setdefault("3_rafturi", {})[f["raft"]] = {"documente": n_doc, "cuvinte": n_cuv,
                                                               "text_sha256": sha(ctxt), **extra}
        spune(f"  {f['raft']}: {n_doc} documente, {n_cuv} cuvinte")
    SZ = OUT / "surse_zero.json"
    SZ.write_text(json.dumps({"versiune_regula": "zero-1.1", "scris": time.strftime("%Y-%m-%dT%H:%M"), "surse": surse},
                             ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    scrie_jurnal()

    # ---------- sumele examenelor + testele R4 ----------
    if sha(CM_ITEMI) != CM_SHA:
        opreste("3", "suma itemi_cm.jsonl diferită")
    if sha(R4_DEST / "itemi_r4.jsonl") != R4_SHA:
        opreste("3", "suma itemi_r4.jsonl diferită")
    r = subprocess.run([PY, "-X", "utf8", "-m", "unittest", "test_scurgeri_zero"], cwd=str(R4_ZERO), env=ENV,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ran = [x for x in r.stderr.splitlines() if x.startswith("Ran ")]
    jurnal["pasi"]["3_teste_r4"] = {"cod": r.returncode, "ran": ran}
    if r.returncode != 0 or not ran or not ran[0].startswith("Ran 13 "):
        opreste("3", f"test_scurgeri_zero cod {r.returncode}, {ran}")
    for v, cale in VALIDARI.items():
        if not (RAD / cale).is_file():
            opreste("3", f"lipsește validarea {v}: {cale}")
    ec1_val = json.loads(EC1.read_text(encoding="utf-8"))
    for v, cale in ec1_val.items():
        if not (RAD / cale).is_file():
            opreste("3", f"lipsește {v}: {cale}")
    jurnal["pasi"]["3_ec1_fisiere"] = {v: sha(RAD / c) for v, c in ec1_val.items()}

    # ---------- uneltele, în paralel ----------
    t0 = time.time()
    VJ = OUT / "validari.json"
    VJ.write_text(json.dumps(VALIDARI, ensure_ascii=False, indent=1), encoding="utf-8")
    CM_OUT, R4_OUT = OUT / "scurgeri_cm_noaptea_3.json", OUT / "scurgeri_zero_noaptea_3.json"
    texte = [str(f["text"]) for f in rafturi]
    procese = {
        "cm": ruleaza("cm", ["scurgeri_cm.py", "--itemi", str(CM_ITEMI), "--surse", str(SZ), "--iesire", str(CM_OUT)], CM_PROG),
        "r4": ruleaza("r4", ["scurgeri_zero.py", "--dest", str(R4_DEST), "--surse", str(SZ), "--iesire", str(R4_OUT)], R4_ZERO),
        "val": ruleaza("val", ["unelte/scurgeri_examen.py", "--validari", str(VJ), "--caractere", str(CARACTERE_VAL),
                               "--director-lucru", str(OUT / "val"), "--antrenare", *texte], RAD),
        "ec1": ruleaza("ec1", ["unelte/scurgeri_examen.py", "--validari", str(EC1), "--caractere", "0",
                               "--director-lucru", str(OUT / "ec1"), "--antrenare", *texte], RAD),
    }

    # ---------- căutarea pe documente (ca la S259), în același timp ----------
    itemi_r4 = scurgeri_cm.citeste_jsonl(R4_DEST / "itemi_r4.jsonl")
    intr, pas, _m = texte_examen(itemi_r4)
    r4_comune = formule_comune(intr)
    r4_tot = np.unique(np.concatenate([np.unique(amprente(normal(t))) for t in list(intr.values()) + list(pas.values())]))
    itemi_cm = scurgeri_cm.citeste_jsonl(CM_ITEMI)
    proprii, parag, _ap = scurgeri_cm.texte(itemi_cm)
    cate = {}
    for t in proprii.values():
        for x in np.unique(amprente(normal(t))).tolist():
            cate[x] = cate.get(x, 0) + 1
    cm_comune = {x for x, n in cate.items() if n >= scurgeri_cm.PRAG_COMUNA}
    cm_tot = np.unique(np.concatenate([np.unique(amprente(normal(t))) for t in list(proprii.values()) + list(parag.values())]))
    val_set = {}
    for v, cale in VALIDARI.items():
        tx = texte_validare(RAD / cale, CARACTERE_VAL)
        val_set[v] = np.unique(np.concatenate([amprente(t) for t in tx if len(t) >= 50]))
    for v, cale in ec1_val.items():
        tx = texte_validare(RAD / cale, 0)
        val_set[v] = np.unique(np.concatenate([amprente(t) for t in tx if len(t) >= 50]))
    r4_proprii = np.setdiff1d(r4_tot, np.array(sorted(r4_comune), dtype=np.uint64))
    cm_proprii = np.setdiff1d(cm_tot, np.array(sorted(cm_comune), dtype=np.uint64))
    ids644 = [x.strip() for x in CM_ID.read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    nume644 = set(ids644) | {i.split(":", 1)[-1].split("#", 1)[0] for i in ids644}
    gasit_r4, gasit_cm, gasit_val = set(), set(), {v: set() for v in val_set}
    de_scos, pe_raft = {}, {}

    def lot(f, docs):
        raw = "\x00".join(d[3] for d in docs)
        nor = "\x00".join(normal(d[3]) for d in docs)
        st_raw = np.cumsum([0] + [len(d[3]) + 1 for d in docs[:-1]])
        st_nor = np.cumsum([0] + [len(normal(d[3])) + 1 for d in docs[:-1]])
        hn, hr = amprente(nor), amprente(raw)
        loviri = {}

        def marcheaza(h, st, tot, proprii_arr, gasit, eticheta):
            idx = np.nonzero(np.isin(h, tot))[0]
            if not len(idx):
                return
            x = h[idx]
            gasit.update(int(v) for v in np.unique(x))
            bun = np.isin(x, proprii_arr)
            for jj in np.unique(np.searchsorted(st, idx[bun], "right") - 1).tolist():
                loviri.setdefault(int(jj), set()).add(eticheta)

        marcheaza(hn, st_nor, r4_tot, r4_proprii, gasit_r4, "r4")
        marcheaza(hn, st_nor, cm_tot, cm_proprii, gasit_cm, "cm")
        for v, s in val_set.items():
            marcheaza(hr, st_raw, s, s, gasit_val[v], "val:" + v)
        for k, d in enumerate(docs):
            if d[1] in nume644 or d[2] in nume644:
                loviri.setdefault(k, set()).add("id644")
        for jj, mot in loviri.items():
            d = docs[jj]
            e = de_scos.setdefault((f["raft"], d[0]), {"raft": f["raft"], "cale": str(f["cale"]), "nr": d[0], "id": d[1],
                                                       "cuvinte": cuvinte(d[3]), "motive": set()})
            e["motive"] |= mot

    t1 = time.time()
    for f in rafturi:
        docs, marime, n = [], 0, 0
        for d in documente(f):
            docs.append(d)
            marime += len(d[3])
            n += 1
            if marime >= 20_000_000:
                lot(f, docs)
                docs, marime = [], 0
        if docs:
            lot(f, docs)
        ies = [e for e in de_scos.values() if e["raft"] == f["raft"]]
        pe_raft[f["raft"]] = {"documente": n, "ies_documente": len(ies), "ies_cuvinte": sum(e["cuvinte"] for e in ies)}
        spune(f"  căutare pe documente {f['raft']}: {n} doc., ies {len(ies)} ({time.time() - t1:.0f} s)")
    jurnal["cautare_documente"] = {"secunde": round(time.time() - t1), "pe_raft": pe_raft,
                                   "gasite_r4": len(gasit_r4), "gasite_r4_proprii": len(set(gasit_r4) - r4_comune),
                                   "gasite_cm": len(gasit_cm), "gasite_cm_proprii": len(set(gasit_cm) - cm_comune),
                                   "gasite_val": {v: len(s) for v, s in gasit_val.items()},
                                   "id644_in_rafturi": sum(1 for e in de_scos.values() if "id644" in e["motive"])}
    scrie_jurnal()

    rez = {}
    for nume, pr in procese.items():
        cod, coada = asteapta(nume, pr)
        rez[nume] = {"cod": cod, "coada": coada}
    jurnal["pasi"]["3_unelte"] = {**rez, "secunde": round(time.time() - t0)}
    scrie_jurnal()
    for nume in procese:
        if rez[nume]["cod"] != 0:
            opreste("3", f"{nume} cod {rez[nume]['cod']}")
    cm = json.loads(CM_OUT.read_text(encoding="utf-8"))
    r4 = json.loads(R4_OUT.read_text(encoding="utf-8"))
    r4_unealta = set(int(x) for x in r4.get("amprente_gasite", []))
    cm_meu = scurgeri_cm.judeca_cm(itemi_cm, np.array(sorted(gasit_cm), dtype=np.uint64))
    jurnal["pasi"]["3_cm"] = {"sha": sha(CM_OUT), "excluse": len(cm["excluse"]), "pe_fel": cm["pe_fel"], "motive": cm["motive"],
                              "paragrafe_scoase": cm["paragrafe_scoase"], "ramase": cm["potriviri_ramase_in_ce_se_noteaza"],
                              "doar_comune": cm["atinse_doar_prin_formule_comune"],
                              "excluse_cautarea_mea": len(cm_meu["excluse"]),
                              "aceleasi_excluse": sorted(cm_meu["excluse"]) == sorted(cm["excluse"])}
    jurnal["pasi"]["3_r4"] = {"sha": sha(R4_OUT), "excluse": len(r4["excluse"]), "pe_parte": r4["pe_parte"],
                              "ani_scosi": r4["ani_scosi"], "motive": r4["motive"],
                              "ramase": r4["potriviri_ramase_in_ce_se_noteaza"], "amprente_gasite_unealta": len(r4_unealta),
                              "amprente_gasite_cautarea_mea": len(gasit_r4),
                              "doar_la_unealta": len(r4_unealta - gasit_r4), "doar_la_mine": len(gasit_r4 - r4_unealta)}
    for cheie in ("val", "ec1"):
        vfis = sorted((OUT / cheie / "scurgeri_examen").glob("scurgeri_*.json"))[-1]
        val = json.loads(vfis.read_text(encoding="utf-8"))
        jurnal["pasi"]["3_" + cheie] = {
            "fisier": str(vfis), "sha": sha(vfis),
            "pe_validare": {v: {k: x.get(k) for k in ("texte", "bucati", "bucati_gasite", "litere_acoperite",
                                                      "texte_aproape_copiate")} for v, x in val["validari"].items()},
            "texte_cu_bucati": {v: sum(1 for a in x.get("acoperire_pe_text", []) if a > 0) for v, x in val["validari"].items()}}
    jurnal["pasi"]["3_pe_raft_validari"] = {}
    for e in de_scos.values():
        for m in e["motive"]:
            if m.startswith("val:"):
                d = jurnal["pasi"]["3_pe_raft_validari"].setdefault(m[4:], {})
                d[e["raft"]] = d.get(e["raft"], 0) + 1
    scrie_jurnal()

    # ---------- de_scos.tsv ----------
    DS = OUT / "de_scos.tsv"
    lista = sorted(de_scos.values(), key=lambda e: (e["raft"], e["nr"]))
    with DS.open("w", encoding="utf-8", newline="\n") as g:
        g.write("raft\tcale\tnr_document\tid\tcuvinte\tmotive\n")
        for e in lista:
            g.write(f"{e['raft']}\t{e['cale']}\t{e['nr']}\t{e['id']}\t{e['cuvinte']}\t{','.join(sorted(e['motive']))}\n")
    pe_motiv = {}
    for e in lista:
        for m in e["motive"]:
            pe_motiv[m] = pe_motiv.get(m, 0) + 1
    jurnal["pasi"]["3_de_scos"] = {"sha": sha(DS), "documente": len(lista), "cuvinte": sum(e["cuvinte"] for e in lista),
                                   "pe_raft": {k: v for k, v in pe_raft.items() if v["ies_documente"]}, "pe_motiv": pe_motiv}
    scrie_jurnal()
    spune(f"de_scos: {len(lista)} documente, {jurnal['pasi']['3_de_scos']['cuvinte']} cuvinte")

    # ---------- verificarea după scoatere (ca S259 pasul 8) ----------
    t0 = time.time()
    scoase = {}
    for e in lista:
        scoase.setdefault(e["raft"], set()).add(e["nr"])
    surse_dupa = []
    for f, s in zip(rafturi, surse):
        afara = scoase.get(f["raft"], set())
        nou = FILT / f"{f['raft']}.txt"
        with nou.open("w", encoding="utf-8", newline="\n") as g:
            g.write(SEP.join(d[3] for d in documente(f) if d[0] not in afara))
        surse_dupa.append({**s, "cale": str(nou)})
    SZD = OUT / "surse_zero_dupa_scoatere.json"
    SZD.write_text(json.dumps({"versiune_regula": "zero-1.1", "surse": surse_dupa}, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    CM2, R42 = OUT / "scurgeri_cm_dupa_scoatere.json", OUT / "scurgeri_zero_dupa_scoatere.json"
    p2 = {"cm_dupa": ruleaza("cm_dupa", ["scurgeri_cm.py", "--itemi", str(CM_ITEMI), "--surse", str(SZD), "--iesire", str(CM2)], CM_PROG),
          "r4_dupa": ruleaza("r4_dupa", ["scurgeri_zero.py", "--dest", str(R4_DEST), "--surse", str(SZD), "--iesire", str(R42)], R4_ZERO)}
    rez8 = {}
    for nume, pr in p2.items():
        cod, coada = asteapta(nume, pr)
        rez8[nume] = {"cod": cod, "coada": coada}
    if any(v["cod"] != 0 for v in rez8.values()):
        jurnal["pasi"]["3_dupa"] = rez8
        opreste("3", "o unealtă (după scoatere) a ieșit cu cod ≠ 0")
    cmd, r4d = json.loads(CM2.read_text(encoding="utf-8")), json.loads(R42.read_text(encoding="utf-8"))
    rez8.update({"cm_ramase": cmd["potriviri_ramase_in_ce_se_noteaza"], "cm_excluse": len(cmd["excluse"]),
                 "r4_ramase": r4d["potriviri_ramase_in_ce_se_noteaza"], "r4_excluse": len(r4d["excluse"]),
                 "sha_cm": sha(CM2), "sha_r4": sha(R42), "secunde": round(time.time() - t0)})
    jurnal["pasi"]["3_dupa"] = rez8
    scrie_jurnal()
    if rez8["cm_ramase"] != 0 or rez8["r4_ramase"] != 0:
        opreste("3", f"bucăți proprii rămase după scoatere: CM {rez8['cm_ramase']}, R4 {rez8['r4_ramase']}")

    # ---------- pasul 4: simbolurile (ca la S260 a) ----------
    jurnal["pasi"]["4"] = {}
    for f in rafturi:
        t0 = time.time()
        afara = scoase.get(f["raft"], set())
        dosar = IES_SIMB / f["raft"]
        if (dosar / "index.json").exists():
            opreste("4", f"{f['raft']}: există deja {dosar / 'index.json'}")
        txt = TEXT_SIMB / f"{f['raft']}.txt"
        n = {"documente": 0, "goale": 0, "scoase": 0, "cuvinte": 0}
        with txt.open("w", encoding="utf-8", newline="\n") as g:
            for k, _i, _t, t in documente(f):
                if k in afara:
                    n["scoase"] += 1
                    continue
                if not t.strip():
                    n["goale"] += 1
                    continue
                n["documente"] += 1
                n["cuvinte"] += cuvinte(t)
                g.write(t.rstrip("\n") + "\n" + SEP + "\n")
        rz = scrie_bucati(txt, TOK, dosar, minim_liber_gb=15.0)
        if not rz.get("terminat"):
            jurnal["pasi"]["4"][f["raft"]] = {**n, "unealta": rz}
            opreste("4", f"{f['raft']}: unealta s-a oprit: {rz.get('oprit')}")
        idx = json.loads((dosar / "index.json").read_text(encoding="utf-8"))
        jurnal["pasi"]["4"][f["raft"]] = {**n, "text_lucru_octeti": txt.stat().st_size, "text_lucru_sha256": sha(txt),
                                          "dosar": str(dosar.relative_to(RAD)).replace("\\", "/"),
                                          "simboluri": idx["simboluri_total"], "sha256_tot": idx["sha256_tot"],
                                          "bucati": len(idx["bucati"]), "index_sha256": sha(dosar / "index.json"),
                                          "secunde": round(time.time() - t0, 1)}
        scrie_jurnal()
        spune(f"{f['raft']}: {n['documente']} doc, {n['scoase']} scoase, {idx['simboluri_total']} simboluri")
    jurnal["simboluri_total"] = sum(v["simboluri"] for v in jurnal["pasi"]["4"].values())
    jurnal["c_liber_gib_dupa"] = round(shutil.disk_usage("C:\\").free / 2**30, 2)
    jurnal["secunde_total"] = round(time.time() - t_tot)
    jurnal["gata"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    spune("GATA", jurnal["simboluri_total"], "simboluri")
except Oprit as e:
    spune("OPRIT", e)
except Exception:
    jurnal["oprit"] = {"pas": "?", "motiv": "excepție", "urma": traceback.format_exc()[-2000:]}
    spune("EXCEPȚIE", traceback.format_exc())
finally:
    jurnal["incheiat"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    scrie_jurnal()
    LAB.write_text(f"LIBER (executant, {time.strftime('%d %b %Y %H:%M')}; S277 incheiata, doar procesor, placa neatinsa)\n",
                   encoding="utf-8")
    sys.exit(0 if jurnal.get("gata") else 1)
