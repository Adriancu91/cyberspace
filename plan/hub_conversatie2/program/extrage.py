"""Scoate din fișierele aduse (`aduna.py`) înregistrări JSONL, fără să adauge niciun cuvânt (agentul `examene`, pasul 8).

    python extrage.py --dest <dosarul lui aduna.py> --iesire <dosar> [--doar xquad_ro,...] [--titluri-wiki]

Doar Python standard. Fiecare înregistrare păstrează textul omului așa cum e (doar ș/ț și capetele de rând
normalizate) + sursa, licența, id-ul de la sursă și, unde licența o cere, autorul. Promptul pentru XQuAD e doar
așezarea în formatul Kronos (`Text: …⏎Întrebare: …⏎Răspuns:`), întrebarea și răspunsul sunt ale traducătorilor.

Ieșiri (câte una pe sursă): xquad_ro.jsonl, tatoeba_ron.jsonl, massive_ro.jsonl, wiki_dialog.jsonl, wiki_stiati.jsonl.
Numele de utilizator Wikipedia, semnăturile, adresele IP și orele din semnături se scot din wiki_dialog.
"""

from __future__ import annotations

import argparse
import bz2
import html
import csv
import io
import json
import re
import sys
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import normalizeaza, prompt_intrebare, scrie_jsonl  # noqa: E402

csv.field_size_limit(1 << 30)

# ---------- XQuAD ro ----------

def xquad(cale: Path) -> Iterator[dict]:
    d = json.loads(Path(cale).read_text("utf-8"))
    for art in d["data"]:
        for i, par in enumerate(art["paragraphs"]):
            ctx = normalizeaza(par["context"])
            for qa in par["qas"]:
                rasp = [normalizeaza(a["text"]) for a in qa["answers"]]
                yield {"id": "xquad_ro:" + qa["id"], "fel": "text_fapt", "titlu_en": art["title"], "paragraf": i,
                       "prompt": prompt_intrebare(normalizeaza(qa["question"]), ctx), "raspuns": rasp[0],
                       "cheie": sorted(set(rasp)), "sursa": "XQuAD ro (google-deepmind/xquad)",
                       "licenta": "CC BY-SA 4.0"}

# ---------- Tatoeba ----------

def tatoeba(cale_prop: Path, cale_leg: Path | None) -> Iterator[dict]:
    cu_eng = set()
    if cale_leg and Path(cale_leg).exists():
        with bz2.open(cale_leg, "rt", encoding="utf-8") as f:
            for rand in f:
                cu_eng.add(rand.split("\t", 1)[0])
    with bz2.open(cale_prop, "rt", encoding="utf-8") as f:
        for rand in f:
            c = rand.rstrip("\n").split("\t")
            if len(c) < 4 or c[1] != "ron":
                continue
            yield {"id": "tatoeba:" + c[0], "fel": "propozitie", "text": normalizeaza(c[2]),
                   "autor": c[3], "are_traducere_eng": c[0] in cu_eng, "intrebare": c[2].strip().endswith("?"),
                   "sursa": "Tatoeba", "licenta": "CC BY 2.0 FR"}

# ---------- MASSIVE ro-RO ----------

def massive(cale_tar: Path) -> Iterator[dict]:
    with tarfile.open(cale_tar, "r:gz") as t:
        m = next(x for x in t.getmembers() if x.name.endswith("/ro-RO.jsonl"))
        with t.extractfile(m) as f:
            for rand in io.TextIOWrapper(f, encoding="utf-8"):
                r = json.loads(rand)
                yield {"id": "massive_ro:" + str(r["id"]), "fel": "replica_utilizator", "text": normalizeaza(r["utt"]),
                       "parte": r["partition"], "scenariu": r["scenario"], "sursa": "MASSIVE 1.1 ro-RO",
                       "licenta": "CC BY 4.0"}

# ---------- Wikipedia RO (copia 20261201) ----------

def pagini(cale_bz2: Path, spatii: set[int]) -> Iterator[tuple[int, str, str]]:
    """(ns, titlu, wikitext) pentru paginile din spațiile cerute; citire în flux, fără să țină copia în memorie."""
    with bz2.open(cale_bz2, "rb") as f:
        ns = titlu = None
        for ev, el in ET.iterparse(f, events=("end",)):
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "title":
                titlu = el.text or ""
            elif tag == "ns":
                ns = int(el.text)
            elif tag == "text":
                if ns in spatii:
                    yield ns, titlu, el.text or ""
            elif tag == "page":
                el.clear()


RE_SEMN = re.compile(
    r"(?:-{1,2}\s*)?(?:\[\[(?:Utilizator|User|Discuție Utilizator|Discuție utilizator|User talk|Special:Contribuții)"
    r"[^\]]*\]\][^\n\[]{0,40}){1,3}(?:\(?\s*\d{1,2}\s+\w+\s+\d{4},?\s+\d{1,2}:\d{2}\s*(?:\((?:EET|EEST|UTC|CET)\))?\)?)?",
    re.IGNORECASE)
RE_ORA = re.compile(r"\d{1,2}:\d{2},?\s+\d{1,2}\s+\w+\s+\d{4}\s*\((?:EET|EEST|UTC|CET)\)|"
                    r"\d{1,2}\s+\w+\s+\d{4},?\s+\d{1,2}:\d{2}\s*\((?:EET|EEST|UTC|CET)\)")
RE_ORA_SINGURA = re.compile(r"\b\d{1,2}:\d{2}\s*\((?:EET|EEST|UTC|CET)\)")
RE_NAV_SEMN = re.compile(r"(?:Discuție|Discuţie|Contribuții|Jurnale|Drepturi|email)(?:\s*[•·|]\s*(?:Discuție|Contribuții|Jurnale|Drepturi|email))+", re.I)
RE_IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|\b[0-9a-f]{1,4}(?::[0-9a-f]{0,4}){4,7}\b", re.IGNORECASE)


def scoate_sabloane(t: str) -> str:
    for _ in range(6):
        t2 = re.sub(r"\{\{[^{}]*\}\}", "", t)
        if t2 == t:
            break
        t = t2
    return t


def curata_wiki(t: str) -> str:
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S | re.I)
    t = scoate_sabloane(t)
    t = re.sub(r"\[\[(?:Fișier|Imagine|File|Image|Categorie|Category):[^\]]*\]\]", "", t, flags=re.I)
    t = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", t)
    t = re.sub(r"\[?https?://\S+\]?", "", t)
    t = re.sub(r"'{2,}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return normalizeaza(t)


RE_NUME_UTILIZATOR = re.compile(
    r"\[\[(?:Utilizator|User|Discuție utilizator|Discuție Utilizator|User talk|Special:Contribuții)[:/]([^\]|/#]+)",
    re.IGNORECASE)


def nume_utilizatori(wikitext: str) -> set[str]:
    """Numele de utilizator din semnăturile unei pagini (≥ 3 litere)."""
    return {n.strip() for n in RE_NUME_UTILIZATOR.findall(wikitext) if len(n.strip()) >= 3}


RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*|\w+\s*\[?\(?(?:at|arond)\)?\]?\s*\w+\.(?:ro|com|net)", re.I)
RE_TELEFON = re.compile(r"(?:\+?40|0)\s*7\d{2}[\s.-]?\d{3}[\s.-]?\d{3}|\b\d{3}[\s.-]\d{3}[\s.-]\d{3,4}\b")
CUVINTE_RO = {"și", "este", "că", "să", "nu", "în", "pe", "cu", "care", "sunt", "mai", "sau", "dar", "un", "o", "am"}


def e_romana(text: str) -> bool:
    """Cel puțin două cuvinte-unealtă românești diferite (scoate replicile în esperanto, engleză etc.)."""
    return len(CUVINTE_RO & set(re.findall(r"\w+", text.lower()))) >= 2


def are_date_personale(text: str) -> bool:
    """E-mail, telefon sau „@” (chemarea unui utilizator pe nume, rămasă după scoaterea șablonului)."""
    return bool("@" in text or RE_EMAIL.search(text) or RE_TELEFON.search(text))


def are_nume(text: str, nume: set[str]) -> bool:
    return any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text) for n in nume)


def replici_discutie(sectiune: str, nume: set[str] | None = None) -> list[str]:
    """Împarte o secțiune de discuție după semnături; semnăturile, orele și IP-urile se scot. O replică în care
    apare numele unui utilizator din pagină (pomenit în text, nu în semnătură) se lasă deoparte întreagă."""
    nume = (nume or set()) | nume_utilizatori(sectiune)
    bucati = RE_SEMN.split(sectiune)
    replici = []
    for b in bucati:
        b = RE_IP.sub("", RE_ORA_SINGURA.sub("", RE_ORA.sub("", b)))
        b = RE_NAV_SEMN.sub("", b)
        c = html.unescape(curata_wiki(b)).replace("\xa0", " ")
        c = "\n".join(r.lstrip(":*# ").strip() for r in c.split("\n")
                      if r.strip(":*# /").strip() and not re.fullmatch(r"\W*d:Q\d+\W*", r.strip(":*# ")))
        if len(c) >= 15 and e_romana(c) and not are_date_personale(c) and not are_nume(c, nume):
            replici.append(c)
    return replici


TITLURI_DIALOG = re.compile(r"^Wikipedia:(Cafenea|Cafeneaua|Oracol|Întrebări)", re.I)
TITLURI_STIATI = re.compile(r"^(Wikipedia|Format):.*Știați", re.I)


def wiki(cale_bz2: Path, doar_titluri: bool = False) -> tuple[list[dict], list[dict], list[str]]:
    dialog, stiati, titluri = [], [], []
    for ns, titlu, text in pagini(cale_bz2, {4, 10}):
        if TITLURI_DIALOG.match(titlu) or TITLURI_STIATI.match(titlu):
            titluri.append(titlu)
            if doar_titluri:
                continue
        else:
            continue
        if TITLURI_DIALOG.match(titlu):
            sectiuni = re.split(r"\n==+\s*([^=\n]+?)\s*==+\s*\n", "\n" + text)
            nume = nume_utilizatori(text)
            parte = "oracol" if "oracol" in titlu.lower() else ("intrebari" if "întrebări" in titlu.lower() else "cafenea")
            for k in range(1, len(sectiuni) - 1, 2):
                rep = replici_discutie(sectiuni[k + 1], nume)
                if len(rep) >= 2:
                    m_an = re.search(r"(?<!\d)(20\d\d)(?!\d)", titlu)
                    dialog.append({"id": f"rowiki:{titlu}#{k // 2}", "fel": "dialog_wiki", "parte": parte, "titlu": titlu,
                                   "an": int(m_an.group(1)) if m_an else None,
                                   "sectiune": normalizeaza(sectiuni[k]), "replici": rep,
                                   "sursa": "Wikipedia RO, copia 20261201", "licenta": "CC BY-SA 4.0 / GFDL"})
        else:
            for j, rand in enumerate(text.split("\n")):
                r = rand.strip()
                if r.startswith(("*", "#")) and ("că " in r[:20] or "...că" in r[:12] or "… că" in r[:12]):
                    c = curata_wiki(r.lstrip("*# "))
                    if len(c) >= 20 and c.endswith("?"):
                        stiati.append({"id": f"rowiki:{titlu}:{j}", "fel": "stiati_ca", "titlu": titlu, "text": c,
                                       "sursa": "Wikipedia RO, copia 20261201", "licenta": "CC BY-SA 4.0 / GFDL"})
    return dialog, stiati, titluri


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dest", type=Path, required=True)
    p.add_argument("--iesire", type=Path, required=True)
    p.add_argument("--doar", default="xquad_ro,tatoeba_ron,massive_ro,rowiki")
    p.add_argument("--titluri-wiki", action="store_true", help="doar lista titlurilor wiki potrivite")
    a = p.parse_args(argv)
    doar = set(a.doar.split(","))
    a.iesire.mkdir(parents=True, exist_ok=True)
    n = {}
    if "xquad_ro" in doar:
        n["xquad_ro"] = scrie_jsonl(a.iesire / "xquad_ro.jsonl", xquad(a.dest / "xquad.ro.json"))
    if "tatoeba_ron" in doar:
        n["tatoeba_ron"] = scrie_jsonl(a.iesire / "tatoeba_ron.jsonl",
                                       tatoeba(a.dest / "ron_sentences_detailed.tsv.bz2", a.dest / "ron-eng_links.tsv.bz2"))
    if "massive_ro" in doar:
        n["massive_ro"] = scrie_jsonl(a.iesire / "massive_ro.jsonl", massive(a.dest / "amazon-massive-dataset-1.1.tar.gz"))
    if "rowiki" in doar:
        dialog, stiati, titluri = wiki(a.dest / "rowiki-20261201-pages-articles.xml.bz2", a.titluri_wiki)
        (a.iesire / "wiki_titluri.txt").write_text("\n".join(titluri) + "\n", "utf-8")
        if not a.titluri_wiki:
            for parte in ("oracol", "cafenea", "intrebari"):
                n["wiki_" + parte] = scrie_jsonl(a.iesire / f"wiki_{parte}.jsonl",
                                                 (d for d in dialog if d["parte"] == parte))
            n["wiki_stiati"] = scrie_jsonl(a.iesire / "wiki_stiati.jsonl", stiati)
        n["wiki_titluri"] = len(titluri)
    print(json.dumps(n, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
