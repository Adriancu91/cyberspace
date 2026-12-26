"""Face itemii R4 din fișierele aduse de `aduce.py` (pe mașina unde stau fișierele; nimic nu intră în hub).

    python construieste.py --dest D:/kronos/examene_r4 [--extractor propriu] [--al-doilea pdftotext]
    python construieste.py --dest D:/kronos/examene_r4 --grupuri-scoase raport_construire_TUF.json   # 1.10

`--grupuri-scoase` (1.10, pentru o mașină fără `pdftotext`, de ex. workstation-ul): în loc să ruleze din nou al doilea
cititor, scoate exact grupurile pe care paza le-a scos la rularea cu `--al-doilea` de pe altă mașină (lista
`verificare_al_doilea_cititor.scoase_nepotrivire` din `raport_construire.json` de acolo). Cititorul propriu e doar
Python standard, deci pe aceleași PDF-uri dă aceleași itemi: suma lui `itemi_r4.jsonl` trebuie să iasă la fel ca acolo
(altfel stop). Tăierea și regula de comparare nu se schimbă.

Intră: `MANIFEST_R4_SURSE.json` + PDF-urile din `--dest/fisiere/`. Iese, tot în `--dest`:
- `text/<sha256>.txt` — textul fiecărui PDF (cu numele extractorului în `raport_construire.json`);
- `itemi_r4.jsonl` — itemii, câte un rând pe variantă (la alegere) sau pe document (la biți);
- `raport_construire.json` — pe fiecare fișier: câți itemi au intrat, câți nu și de ce;
- `previzualizare.txt` — primii itemi, ca un om să vadă dacă tăierea e bună;
- `MANIFEST.json` + `SHA256SUMS` — sumele, ca `noteaza.py` să refuze orice fișier schimbat.

Părțile (fixate în `PREINREGISTRARE.md`, înainte de orice cifră):
- **R4-EN-MAT**: EN VIII matematică, Subiectele I și II — itemi cu variantele a)–d) din subiect; varianta corectă =
  litera din barem. Se notează alegerea (biți pe variantă, ca la RAT-1).
- **R4-EN-RO**: EN VIII română — doar itemii cu variantele a)–d) din subiect (scrise „a)” sau, de la 1.7, „a.”) și o
  singură literă la acel item în barem (de la 1.8 și litera fără semn, dacă itemul din barem nu are nimic altceva;
  de la 1.9 și litera singură scrisă după „răspuns … corect:”, dacă e singura literă a–d din acel item);
  promptul are în față textul (textele) de la începutul subiectului.
- **R4-BAC-MAT** (informativ): Bac E.c, Subiectul I — biți pe octet pe rezolvarea din barem (fără punctaje),
  cu enunțul în față.
- **R4-BAC-RO** (informativ): Bac E.a, Subiectul I — biți pe octet pe textul dat spre citire.
Un item intră **doar dacă** tăierea e curată (regulile din `taie_variante` și `litera_din_barem`); altfel se scrie de ce
nu a intrat. Nimic nu e completat, ghicit sau rescris: textul e cel din PDF, normalizat (ș/ț, spații).
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (DATA_REGULII, TEMEI, alta_proba_e_c, cheie_pereche, normalizeaza, prompt_alegere, scrie_jsonl,  # noqa: E402
                   iesire_utf8, sha256_fisier)
from pdftext import _SYMBOL, PdfNecitit, text_pdf  # noqa: E402

VERSIUNE = "1.11"
ITEMI = "itemi_r4.jsonl"
MANIFEST_SURSE = "MANIFEST_R4_SURSE.json"
LITERE = "abcd"

# ---------------------------------------------------------------- tăierea textului
_SUBIECT = re.compile(r"(?im)^\s*SUBIECTUL\s+(?:(?:al\s+)?(I{1,3})(?:-lea)?|(I))\b\.?")
_SUBSOL = re.compile(r"(?i)^(?:pagina\s+\d+\s+din\s+\d+|probă\s+scrisă.*|evaluarea\s+națională.*|examenul\s+de\s+"
                     r"bacalaureat.*|ministerul\s+educației.*|centrul\s+național.*|test(?:ul)?\s+\d+|varianta\s+\d+|"
                     r"model|\d+\s*/\s*\d+|•\s*toate\s+subiectele.*|•\s*timpul\s+de\s+lucru.*|•\s*se\s+acordă.*)$")
_ITEM = re.compile(r"(?m)^\s*(?:\(?\d+\s*p(?:uncte)?\)?\s+)?(\d{1,2})\.\s+(?=\S)")
_VARIANTA = re.compile(r"(?<![0-9A-Za-zĂÂÎȘȚăâîșț])([a-d])\)\s*")
# 1.7, DOAR la română (EN VIII): variantele sunt scrise „a. b. c. d.” (raportul din 24 dec 03:05: 4 itemi pe fișier,
# 0 cu „a)”). Litera, punctul, apoi un spațiu sau capăt de rând; nu după o literă, o cifră sau alt punct.
_VARIANTA_PUNCT = re.compile(r"(?<![0-9A-Za-zĂÂÎȘȚăâîșț.])([a-d])\.(?:[ \t]+|\n\s*|$)")
_PUNCTAJ = re.compile(r"(?<![0-9A-Za-z])\d+\s*p(?:uncte)?\b\.?")
# 1.8, DOAR la română: baremul poate scrie litera singură („c”, „c 2p”, „c –”) sau după un cuvânt de legătură
# („varianta c”, „răspuns corect: c”, „litera c”). Tot itemul din barem (fără punctaje) trebuie să fie EXACT asta —
# nimic altceva în rând —, deci tot „exact o literă la acel item” (`PREINREGISTRARE.md` §3). Literele mari nu.
_LITERA_DOAR = re.compile(r"(?:(?i:varianta(?:\s+corect[ăa])?|r[ăa]spuns(?:ul)?(?:\s+corect)?|litera)\s*[:\-–—]?\s*)?"
                          r"([a-d])\s*[).]?\s*[.;,–—-]?")
_LITERA_SINGURA = re.compile(r"(?<![0-9A-Za-zĂÂÎȘȚăâîșț])([a-d])(?![0-9A-Za-zĂÂÎȘȚăâîșț])")
# 1.8: un semn de control (U+0000–U+001F, fără tab și capăt de rând; U+007F) nu e text. Raportul 1.7 (24 dec 04:16):
# `pdftotext` scrie U+0001–U+0004 în 2 grupuri Bac, cititorul propriu nu (1.7). Se scot din textul AMBILOR cititori,
# înainte de orice tăiere și comparare — singura schimbare a textului; nicio pereche de semne „egale”.
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f]")
# 1.9: semnele fontului Symbol scrise în zona privată (U+F020–U+F0FF = 0xF000 + codul din fontul Symbol, cum le scrie
# Word în /ToUnicode). Raportul 1.8 (24 dec 04:48): 17 itemi EN matematică scoși pentru „semne necitite” — U+F0B0 (34),
# U+F0A2 (12), U+F0D7 (3), U+F05B (1) și 6 bucăți de paranteze mari (U+F0E6–E8, U+F0F9–FB). Lista EXACTĂ a perechilor:
# U+F000 + cod → `_SYMBOL[cod]` (tabelul fontului Symbol din `pdftext.py`, 1.7), DOAR când rezultatul nu e tot în zona
# privată (bucățile de paranteze mari rămân necitite, deci itemul tot nu intră). Se face în textul AMBILOR cititori,
# înainte de orice tăiere și comparare (ca semnele de control); paza celor doi cititori rămâne neschimbată.
PUA_SYMBOL = {0xF000 + cod: v for cod, v in _SYMBOL.items()
              if 0x20 <= cod <= 0xFF and not all("\ue000" <= ch <= "\uf8ff" for ch in v)}


def curata(text: str) -> str:
    text = _CONTROL.sub("", text).translate(PUA_SYMBOL)
    rand = [r for r in normalizeaza(text).split("\n") if r != "\f" and not _SUBSOL.match(r)]
    return "\n".join(rand)


def semne_symbol_traduse(text: str) -> int:
    """Doar pentru raport (1.9): câte semne din zona privată au fost traduse după `PUA_SYMBOL`."""
    return sum(1 for ch in text if ord(ch) in PUA_SYMBOL)


def _toate_sectiunile(text: str) -> list[tuple[str, str]]:
    poz = [(m.start(), m.end(), (m.group(1) or m.group(2)).upper()) for m in _SUBIECT.finditer(text)]
    return [(nume, text[b: poz[k + 1][0] if k + 1 < len(poz) else len(text)]) for k, (_a, b, nume) in enumerate(poz)]


def sectiuni(text: str) -> dict[str, str]:
    """„I” / „II” / „III” → textul acelei secțiuni (de la titlu până la titlul următor).

    Un titlu poate apărea de mai multe ori (în subsol, sau într-un rând de instrucțiuni ca „SUBIECTUL I și SUBIECTUL
    al II-lea: se punctează doar rezultatul …”, cum au baremele EN). Se ia **prima apariție după care vin itemi
    numerotați** (1., 2., …); dacă nicio apariție nu are itemi, prima (1.7: înainte se lua mereu prima, iar la baremele
    EN matematică Subiectul I ieșea gol — „niciun item numerotat în barem” la 19 itemi)."""
    rez: dict[str, str] = {}
    cu_itemi: set[str] = set()
    for nume, bucata in _toate_sectiunile(text):
        if nume in cu_itemi:
            continue
        if itemi_numerotati(bucata)[1]:
            rez[nume] = bucata
            cu_itemi.add(nume)
        elif nume not in rez:
            rez[nume] = bucata
    return rez


def titluri(text: str) -> Counter:
    """Doar pentru raport (1.7): de câte ori apare titlul fiecărui Subiect și câte apariții au itemi după ele."""
    c: Counter = Counter()
    for nume, bucata in _toate_sectiunile(text):
        c[f"titlul Subiectul {nume}"] += 1
        if itemi_numerotati(bucata)[1]:
            c[f"titlul Subiectul {nume}, cu itemi după el"] += 1
    return c


def itemi_numerotati(sect: str) -> tuple[str, list[tuple[int, str]]]:
    """(textul de dinaintea primului item, [(număr, textul itemului)]), doar dacă numerele cresc din 1 câte 1."""
    m = list(_ITEM.finditer(sect))
    ales, astept = [], 1
    for x in m:
        if int(x.group(1)) == astept:
            ales.append(x)
            astept += 1
    if not ales:
        return sect, []
    inainte = sect[: ales[0].start()]
    rez = []
    for k, x in enumerate(ales):
        sf = ales[k + 1].start() if k + 1 < len(ales) else len(sect)
        rez.append((int(x.group(1)), sect[x.end(): sf]))
    return inainte, rez


def _un_rand(t: str) -> str:
    return " ".join(_PUNCTAJ.sub(" ", t).split())


def taie_variante(item: str, tipar: re.Pattern = _VARIANTA) -> tuple[str, list[str]] | str:
    """(enunț, [a, b, c, d]) sau motivul pentru care itemul nu intră. `tipar`: „a)” (implicit) sau „a.” (română)."""
    m = list(tipar.finditer(item))
    if not m:
        return "fără variante a)–d)"
    # ultima apariție a fiecărei litere, în ordine a < b < c < d
    ultima = {}
    for x in m:
        ultima[x.group(1)] = x
    if set(ultima) != set(LITERE):
        return "nu are toate cele patru variante"
    poz = [ultima[c] for c in LITERE]
    if any(poz[k].start() >= poz[k + 1].start() for k in range(3)):
        return "variantele nu sunt în ordine"
    if sum(1 for x in m if x.start() < poz[0].start() and x.group(1) in LITERE) > 0:
        return "litere a)–d) și în enunț (tăiere nesigură)"
    enunt = _un_rand(item[: poz[0].start()])
    var = [_un_rand(item[poz[k].end(): poz[k + 1].start() if k < 3 else len(item)]) for k in range(4)]
    if len(enunt) < 10:
        return "enunț prea scurt (probabil formulă sau desen)"
    for v in var:
        if not v or not re.search(r"[0-9A-Za-zĂÂÎȘȚăâîșț]", v):
            return "variantă goală (probabil formulă sau desen)"
        if len(v) > 300:
            return "variantă prea lungă (tăiere nesigură)"
        if "\ufffd" in v or re.search(r"[\ue000-\uf8ff]", v):
            return "semne necitite în variantă"
    if "\ufffd" in enunt or re.search(r"[\ue000-\uf8ff]", enunt):
        return "semne necitite în enunț"
    if len({v.lower() for v in var}) < 4:
        return "variante identice după tăiere"
    return enunt, var


def _litere(t: str, tipare: tuple) -> set[str]:
    return {x.group(1) for tp in tipare for x in tp.finditer(t)}


def litera_doar(t: str) -> str | None:
    """1.8 (doar română): litera, dacă tot itemul din barem, fără punctaje, e doar litera (cu „varianta”, „răspuns
    corect”, „litera” în față, cel mult). Altfel None."""
    m = _LITERA_DOAR.fullmatch(_un_rand(t).strip())
    return m.group(1) if m else None


# 1.9, DOAR la română: raportul 1.8 (24 dec 04:48) arată, la toți cei 15 itemi tăiați, forma baremului fără literă cu
# semn: 21–80 de semne, cuvintele „răspuns” și „corect” și „:”, exact O literă a–d singură, nicio variantă scrisă întreg.
# Deci baremul scrie litera singură, dar cu alte cuvinte în jur („Pentru indicarea răspunsului corect: c”). Regula:
# litera e cea scrisă imediat după „răspuns… [cel mult 2 cuvinte] corect… [este]” + „:” / „–” (cel mult „varianta” / „litera”
# între ele), urmată de capăt sau de un semn de punctuație (nu de un cuvânt: „a treia” nu e litera „a”), și e SINGURA
# literă a–d singură din tot itemul din barem. Tot „exact o literă la acel item” (`PREINREGISTRARE.md` §3).
_DUPA_RASPUNS = re.compile(r"(?i:r[ăa]spuns\w*\s+(?:\w+\s+){0,2}?corect\w*(?:\s+(?:este|e))?)\s*[:\-–—]\s*(?:(?i:varianta|litera)\s+)?"
                           r"([a-d])(?=\s*(?:$|[).;,:–—\-(]))")


def litera_dupa_raspuns_corect(t: str) -> str | None:
    """1.9 (doar română): litera de după „răspuns … corect:”, dacă e singura literă a–d singură din item. Altfel None."""
    u = _un_rand(t)
    m = _DUPA_RASPUNS.findall(u)
    if len(m) != 1 or len(_LITERA_SINGURA.findall(u)) != 1:
        return None
    return m[0]


def litera_din_barem(sect_barem: str, numar: int, tipare: tuple = (_VARIANTA,), doar_litera: bool = False) -> str | None:
    """Litera de la itemul `numar` din barem, doar dacă e una singură (altfel None). La română (1.7) litera poate fi
    scrisă „c)” sau „c.” — tot una singură trebuie să fie, cu oricare din semne; de la 1.8 (`doar_litera`, română)
    și litera fără semn, dar numai când itemul din barem nu are nimic altceva (`litera_doar`)."""
    _ina, itemi = itemi_numerotati(sect_barem)
    for n, t in itemi:
        if n == numar:
            litere = _litere(t, tipare)
            if len(litere) == 1:
                return litere.pop()
            if not litere and doar_litera:
                return litera_doar(t) or litera_dupa_raspuns_corect(t)
            return None
    return None


def _fara_spatii(t: str) -> str:
    return re.sub(r"\s+", "", t.lower())


def forma_barem_fara_litera(tb: str, var: list[str]) -> Counter:
    """Doar pentru raport (1.8), doar numere: cum arată un item din barem la care nu s-a găsit litera — cât e de lung,
    câte litere a–d stau singure (ca un cuvânt), ce cuvinte de legătură are, câte variante din subiect apar întregi
    în el. Așa se vede, fără texte, cum scrie baremul răspunsul."""
    c: Counter = Counter()
    t = _un_rand(tb)
    n = len(t)
    c["barem fără literă: lungime " + ("≤ 3" if n <= 3 else "4–20" if n <= 20 else "21–80" if n <= 80 else
                                       "81–300" if n <= 300 else "> 300") + " semne"] += 1
    singure = len(_LITERA_SINGURA.findall(t))
    c[f"barem fără literă: {min(singure, 5)}{'+' if singure > 5 else ''} litere a–d singure"] += 1
    for nume, tipar in (("varianta", r"(?i)\bvarianta\b"), ("răspuns", r"(?i)\br[ăa]spuns"),
                        ("corect", r"(?i)\bcorect"), ("litera", r"(?i)\blitera\b"), ("„:”", r":"),
                        ("ghilimele", r"[„”\"«»]"), ("„/” sau „sau”", r"(?i)/|\bsau\b")):
        if re.search(tipar, t):
            c[f"barem fără literă: are {nume}"] += 1
    tf = _fara_spatii(t)
    k = sum(1 for v in var if len(_fara_spatii(v)) >= 3 and _fara_spatii(v) in tf)
    c[f"barem fără literă: conține întreg textul a {k} variante"] += 1
    # 1.9: unde stă litera singură față de cuvinte (doar numere): câte cuvinte sunt înainte de „răspuns”, dacă „:”
    # vine chiar înainte de literă, ce urmează după ea.
    m = re.search(r"(?i)r[ăa]spuns", t)
    if m:
        k = len(t[: m.start()].split())
        c[f"barem fără literă: {min(k, 4)}{'+' if k > 4 else ''} cuvinte înainte de „răspuns”"] += 1
    ls = list(_LITERA_SINGURA.finditer(t))
    if len(ls) == 1:
        x = ls[0]
        if re.search(r"[:\-–—]\s*(?:(?i:varianta|litera)\s+)?$", t[: x.start()]):
            c["barem fără literă: „:” / „–” chiar înainte de literă"] += 1
        dupa = t[x.end():].strip()
        fel = ("nimic" if not dupa else "un semn, apoi text" if re.match(r"[).;,:–—\-(]", dupa) and
               re.search(r"[A-Za-zĂÂÎȘȚăâîșț]", dupa) else "doar semne" if not re.search(r"[A-Za-zĂÂÎȘȚăâîșț]", dupa)
               else "un cuvânt direct")
        c[f"barem fără literă: după literă — {fel}"] += 1
    return c


def semne_necitite(t: str) -> Counter:
    """Doar pentru raport (1.8): numele semnelor necitite (U+FFFD și zona privată) dintr-un item."""
    return Counter(_nume_semn(ch) for ch in t if ch == "\ufffd" or "\ue000" <= ch <= "\uf8ff")


def de_ce_fara_litera(sect_barem: str, numar: int, tipare: tuple = (_VARIANTA,)) -> str:
    """Doar pentru raport (1.6): de ce `litera_din_barem` a dat None."""
    _ina, itemi = itemi_numerotati(sect_barem)
    for n, t in itemi:
        if n == numar:
            k = len(_litere(t, tipare))
            return "nicio literă a)–d) la item" if k == 0 else "mai multe litere la item"
    return "itemul nu e găsit în barem" if itemi else "niciun item numerotat în barem"


def fel_barem(t: str) -> list[str]:
    """Doar pentru raport (1.7): cum e scrisă litera la un item din barem (fără texte)."""
    rez = []
    if _VARIANTA.search(t):
        rez.append("„c)”")
    if _VARIANTA_PUNCT.search(t):
        rez.append("„c.”")
    if re.search(r"(?i)r[ăa]spuns(?:ul)?\s+corect", t):
        rez.append("„răspuns corect”")
    if not rez:
        rez.append("fără literă cu semn")
    return rez


# Semnele de variantă pe care le numărăm la raport (1.6), ca să se vadă fără texte cum sunt scrise variantele la
# română. NU schimbă tăierea: tăierea rămâne doar „a) b) c) d)”.
_SEMNE = {"a) b) c) d)": r"(?<![0-9A-Za-zĂÂÎȘȚăâîșț])%s\)",
          "A) B) C) D)": r"(?<![0-9A-Za-zĂÂÎȘȚăâîșț])%s\)",
          "a. b. c. d.": r"(?m)(?:^|\s)%s\.\s",
          "A. B. C. D.": r"(?m)(?:^|\s)%s\.\s",
          "(a) (b) (c) (d)": r"\(%s\)"}


def semne_variante(item: str) -> list[str]:
    """Ce feluri de semne de variantă are un item (toate patru literele, o dată fiecare cel puțin)."""
    rez = []
    for fel, tipar in _SEMNE.items():
        litere = "ABCD" if fel.startswith("A") else "abcd"
        if all(re.search(tipar % re.escape(c), item) for c in litere):
            rez.append(fel)
    if re.search(r"[□☐▢◻❑]", item):
        rez.append("căsuțe")
    if re.search(r"(?i)\badevărat\b", item) and re.search(r"(?i)\bfals\b", item):
        rez.append("adevărat / fals")
    return rez


def pasaj_romana(inainte: str) -> str:
    """Textul de citit din fața itemilor (fără rândurile de instrucțiuni și fără titlul părții A)."""
    rand = []
    for r in inainte.split("\n"):
        if re.match(r"(?i)^\s*(?:\(?\d+\s*(?:de\s+)?puncte\)?|citește|citiți|răspunde|scrie|notează|A\.|B\.)\s*",
                    r) and len(r) < 120:
            continue
        rand.append(r)
    return " ".join(" ".join(rand).split())


# ---------------------------------------------------------------- itemii
def itemi_alegere(doc_id: str, examen: str, subiect: str, barem: str, meta: dict, raport: dict) -> list[dict]:
    s_sub, s_bar = sectiuni(subiect), sectiuni(barem)
    ales_sect = ("I", "II") if examen == "R4-EN-MAT" else ("I", "II")
    rez = []
    for sect in ales_sect:
        if sect not in s_sub:
            raport["motive"][f"lipsește Subiectul {sect} în subiect"] += 1
            continue
        if sect not in s_bar:
            raport["motive"][f"lipsește Subiectul {sect} în barem"] += 1
            continue
        inainte, itemi = itemi_numerotati(s_sub[sect])
        raport["numarate"][f"itemi numerotați în Subiectul {sect}"] += len(itemi)
        _ib, itemi_b = itemi_numerotati(s_bar[sect])
        raport["numarate"][f"barem: itemi numerotați în Subiectul {sect}"] += len(itemi_b)
        pasaj = pasaj_romana(inainte) if examen == "R4-EN-RO" else ""
        tipare = (_VARIANTA, _VARIANTA_PUNCT) if examen == "R4-EN-RO" else (_VARIANTA,)
        for n, t in itemi:
            for fel in semne_variante(t):
                raport["numarate"][f"semne „{fel}” (Subiectul {sect})"] += 1
            tv = taie_variante(t)
            if examen == "R4-EN-RO" and tv == "fără variante a)–d)":
                tv = taie_variante(t, _VARIANTA_PUNCT)          # 1.7: la română variantele sunt „a. b. c. d.”
                if not isinstance(tv, str):
                    raport["numarate"]["română: variante tăiate după „a. b. c. d.”"] += 1
            if isinstance(tv, str):
                if tv.startswith("semne necitite"):
                    for nume, k in semne_necitite(t).items():
                        raport["numarate"][f"semn necitit {nume}"] += k
                if tv.startswith("litere a)–d) și în enunț"):
                    k = sum(len(tp.findall(t)) for tp in tipare)
                    raport["numarate"][f"tăiere nesigură: {k} semne de variantă în item"] += 1
                if examen == "R4-EN-MAT" or tv != "fără variante a)–d)":
                    raport["motive"][tv] += 1
                else:
                    raport["numarate"]["română: itemi fără a)–d) (nu sunt cu alegere)"] += 1
                continue
            for nb, tb in itemi_b:
                if nb == n:
                    for fel in fel_barem(tb):
                        raport["numarate"][f"barem: litera scrisă {fel}"] += 1
            lit = litera_din_barem(s_bar[sect], n, tipare, doar_litera=examen == "R4-EN-RO")
            if lit is None:
                raport["motive"]["litera din barem lipsește sau nu e una singură"] += 1
                raport["numarate"]["barem: " + de_ce_fara_litera(s_bar[sect], n, tipare)] += 1
                for nb, tb in itemi_b:
                    if nb == n:
                        raport["numarate"].update(forma_barem_fara_litera(tb, tv[1]))
                continue
            tb_n = next((tb for nb, tb in itemi_b if nb == n), "")
            if examen == "R4-EN-RO" and not _litere(tb_n, tipare):
                if litera_doar(tb_n):
                    raport["numarate"]["română: litera din barem fără semn (1.8)"] += 1
                else:
                    raport["numarate"]["română: litera după „răspuns … corect:” (1.9)"] += 1
            enunt, var = tv
            grup = f"{doc_id}-s{sect}-{n:02d}"
            prompt = prompt_alegere(pasaj, enunt)
            for k, v in enumerate(var):
                rez.append({"id": f"{grup}-v{k}", "examen": examen, "grup": grup, "conditie": "alegere",
                            "prompt": prompt, "raspuns": " " + v, "corect": LITERE[k] == lit,
                            "pasaj": bool(pasaj), **meta})
            raport["intrati"] += 1
    return rez


def _fara_punctaje(t: str) -> str:
    t = re.sub(r"(?im)^\s*\d+\s*p\s*$", "", t)
    t = _PUNCTAJ.sub(" ", t)
    return "\n".join(" ".join(r.split()) for r in t.split("\n") if r.strip())


def itemi_biti(doc_id: str, examen: str, subiect: str, barem: str, meta: dict, raport: dict) -> list[dict]:
    s_sub, s_bar = sectiuni(subiect), sectiuni(barem)
    if "I" not in s_sub:
        raport["motive"]["lipsește Subiectul I în subiect"] += 1
        return []
    if examen == "R4-BAC-MAT":
        if "I" not in s_bar:
            raport["motive"]["lipsește Subiectul I în barem"] += 1
            return []
        prompt = "Enunț:\n" + _fara_punctaje(s_sub["I"]) + "\nRezolvare:\n"
        raspuns = _fara_punctaje(s_bar["I"])
    else:
        inainte, _it = itemi_numerotati(s_sub["I"])
        prompt, raspuns = "Text:\n", pasaj_romana(inainte)
    if len(raspuns) < 200:
        raport["motive"]["text prea scurt după tăiere"] += 1
        return []
    raport["intrati"] += 1
    return [{"id": f"{doc_id}-sI-doc", "examen": examen, "grup": f"{doc_id}-sI", "conditie": "biti",
             "prompt": prompt, "raspuns": raspuns, "corect": None, "pasaj": examen == "R4-BAC-RO", **meta}]


def perechi(fisiere: list[dict]) -> tuple[list[tuple[dict, dict]], list[dict]]:
    grup: dict[tuple, dict] = defaultdict(dict)
    for f in fisiere:
        k = (f["examen"], f["proba"], f["sesiune"], f["an"], cheie_pereche(f["nume"]))
        if f["fel"] in grup[k]:
            grup[k][f["fel"] + "_dublu"] = f
        grup[k][f["fel"]] = f
    bune, singure = [], []
    for k, v in sorted(grup.items(), key=lambda x: str(x[0])):
        if "subiect" in v and "barem" in v:
            bune.append((v["subiect"], v["barem"]))
        else:
            singure.extend(x for x in v.values())
    return bune, singure


def examen_de(f: dict) -> str:
    return {("EN", "matematica"): "R4-EN-MAT", ("EN", "romana"): "R4-EN-RO",
            ("BAC", "matematica"): "R4-BAC-MAT", ("BAC", "romana"): "R4-BAC-RO"}[(f["examen"], f["proba"])]


def _itemi(dest: Path, man: dict, extractor: str, scrie_text: bool) -> tuple[list, list, list, list]:
    texte: dict[str, str] = {}
    folosit: dict[str, str] = {}
    traduse: dict[str, int] = {}
    rapoarte: list[dict] = []
    for f in man["fisiere"]:
        if alta_proba_e_c(f["nume"]):
            continue                    # Bac E.c istorie: nu e R4 (1.6); numărat în `construieste`
        cale = dest / f["fisier_local"]
        if sha256_fisier(cale) != f["sha256"]:
            raise SystemExit(f"REFUZ: {f['fisier_local']} nu are suma din manifest")
        try:
            t, cine = text_pdf(cale, extractor)
        except PdfNecitit as e:
            rapoarte.append({"fisier": f["nume"], "sha256": f["sha256"], "necitit": str(e)})
            continue
        if scrie_text:
            (dest / "text" / f"{f['sha256']}.txt").write_text(t, encoding="utf-8", newline="\n")
        texte[f["sha256"]] = curata(t)
        traduse[f["sha256"]] = semne_symbol_traduse(t)
        folosit[f["sha256"]] = cine
    bune, singure = perechi([f for f in man["fisiere"] if f["sha256"] in texte and not alta_proba_e_c(f["nume"])])
    itemi: list[dict] = []
    for sub, bar in bune:
        ex = examen_de(sub)
        doc_id = "r4-" + re.sub(r"[^a-z0-9]+", "-", f"{sub['examen']}-{sub['an']}-{sub['sesiune']}-"
                                                    f"{cheie_pereche(sub['nume'])}".lower()).strip("-")
        meta = {"an": sub["an"], "sesiune": sub["sesiune"], "url_subiect": sub["url"], "url_barem": bar["url"],
                "sha256_subiect": sub["sha256"], "sha256_barem": bar["sha256"], "temei": TEMEI}
        raport = {"subiect": sub["nume"], "barem": bar["nume"], "examen": ex, "intrati": 0, "motive": Counter(),
                  "numarate": Counter(), "extractor": folosit[sub["sha256"]]}
        raport["numarate"].update(titluri(texte[sub["sha256"]]))
        raport["numarate"].update({"barem: " + k: v for k, v in titluri(texte[bar["sha256"]]).items()})
        for cine_e, f_ in (("subiect", sub), ("barem", bar)):
            if traduse.get(f_["sha256"]):
                raport["numarate"][f"semne Symbol din zona privată traduse în {cine_e} (1.9)"] += traduse[f_["sha256"]]
        fn = itemi_alegere if ex in ("R4-EN-MAT", "R4-EN-RO") else itemi_biti
        itemi += fn(doc_id, ex, texte[sub["sha256"]], texte[bar["sha256"]], meta, raport)
        raport["motive"] = dict(raport["motive"])
        raport["numarate"] = dict(sorted(raport["numarate"].items()))
        rapoarte.append(raport)
    return itemi, rapoarte, bune, singure


def _amprenta_item(r: dict) -> str:
    """Ce trebuie să iasă la fel cu ambii cititori: textul fără spații, litere mici, și varianta corectă."""
    return re.sub(r"\s+", "", (r["prompt"] + "|" + r["raspuns"]).lower()) + f"|{r['corect']}"


def _fel_semn(c: str) -> str:
    if c.isdigit():
        return "cifre"
    if c.isascii() and c.isalpha():
        return "litere fără diacritice"
    if c.isalpha():
        return "litere cu diacritice sau alte alfabete"
    cat = unicodedata.category(c)
    if cat == "Sm" or c in "−·×÷√∞≤≥≠±":
        return "semne matematice"
    return "alte semne"


def _nume_semn(c: str) -> str:
    return f"U+{ord(c):04X} {unicodedata.name(c, '?')}"


def de_ce_nepotrivire(g1: list[dict], g2: list[dict]) -> dict:
    """Doar numere (și numele câtorva semne Unicode), niciun text: de ce un grup dă altfel la cei doi cititori (1.6)."""
    if not g2:
        return {"fel": "grupul lipsește la al doilea cititor"}
    d1 = {r["id"]: r for r in g1}
    d2 = {r["id"]: r for r in g2}
    if set(d1) != set(d2):
        return {"fel": "alt număr de variante la al doilea cititor", "variante_1": len(d1), "variante_2": len(d2)}
    parti = Counter()
    for k, r in d1.items():
        q = d2[k]
        if r["corect"] != q["corect"]:
            parti["varianta corectă"] += 1
        if re.sub(r"\s+", "", r["prompt"].lower()) != re.sub(r"\s+", "", q["prompt"].lower()):
            parti["enunț (sau textul de citit)"] += 1
        if re.sub(r"\s+", "", r["raspuns"].lower()) != re.sub(r"\s+", "", q["raspuns"].lower()):
            parti["variantă"] += 1
    t1 = re.sub(r"\s+", "", "".join(d1[k]["prompt"] + d1[k]["raspuns"] for k in sorted(d1)).lower())
    t2 = re.sub(r"\s+", "", "".join(d2[k]["prompt"] + d2[k]["raspuns"] for k in sorted(d2)).lower())
    c1, c2 = Counter(t1), Counter(t2)
    doar1, doar2 = c1 - c2, c2 - c1
    fel1, fel2 = Counter(), Counter()
    for c, n in doar1.items():
        fel1[_fel_semn(c)] += n
    for c, n in doar2.items():
        fel2[_fel_semn(c)] += n
    return {"fel": "aceleași semne, altă ordine" if not doar1 and not doar2 else "semne diferite",
            "unde": dict(sorted(parti.items())), "lungime_1": len(t1), "lungime_2": len(t2),
            "doar_la_primul": dict(sorted(fel1.items())), "doar_la_al_doilea": dict(sorted(fel2.items())),
            "semne_doar_la_primul": {_nume_semn(c): n for c, n in doar1.most_common(6)},
            "semne_doar_la_al_doilea": {_nume_semn(c): n for c, n in doar2.most_common(6)},
            **forma_diferentei(d1, d2, t1, t2)}


def forma_diferentei(d1: dict, d2: dict, t1: str, t2: str) -> dict:
    """Doar numere (1.7): cum arată locurile unde cei doi cititori nu dau la fel — câte bucăți, cât de mari, ce fel de
    semne sunt în ele, unde începe prima (în procente din lungime) și câte rânduri are textul la fiecare cititor.
    Așa se vede, fără texte, dacă e un exponent mutat, o fracție, un rând rupt în două sau o coloană."""
    sm = difflib.SequenceMatcher(None, t1, t2, autojunk=False)
    bucati = [op for op in sm.get_opcodes() if op[0] != "equal"]
    fel = Counter()
    for _tag, a1, a2, _b1, _b2 in bucati:
        for c in t1[a1:a2]:
            fel[_fel_semn(c)] += 1
    def randuri(d: dict) -> int:
        return sum(len([r for r in (d[k]["prompt"] + d[k]["raspuns"]).split("\n") if r.strip()]) for k in sorted(d))
    return {"bucati_diferite": len(bucati),
            "marimi_bucati": sorted((max(a2 - a1, b2 - b1) for _t, a1, a2, b1, b2 in bucati), reverse=True)[:10],
            "semne_in_bucati_la_primul": dict(sorted(fel.items())),
            "prima_diferenta_procent": round(100 * bucati[0][1] / max(len(t1), 1)) if bucati else None,
            "randuri_1": randuri(d1), "randuri_2": randuri(d2)}


def citeste_grupuri_scoase(raport: Path) -> dict:
    """1.10: lista grupurilor scoase de paza celor doi cititori la o rulare de pe altă mașină (`raport_construire.json`
    de acolo). Refuză (SystemExit) un raport fără verificarea celui de-al doilea cititor sau cu lista stricată."""
    try:
        r = json.loads(Path(raport).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"REFUZ: raportul {raport} nu se poate citi ({type(e).__name__})")
    v = r.get("verificare_al_doilea_cititor") if isinstance(r, dict) else None
    lista = v.get("scoase_nepotrivire") if isinstance(v, dict) else None
    if not isinstance(lista, list) or not all(isinstance(g, str) and g for g in lista) or len(set(lista)) != len(lista):
        raise SystemExit(f"REFUZ: {raport} nu are o listă bună „verificare_al_doilea_cititor.scoase_nepotrivire” "
                         "(trebuie un raport făcut cu --al-doilea)")
    return {"fisier": Path(raport).name, "sha256_raport": sha256_fisier(Path(raport)),
            "versiune_acolo": r.get("versiune"), "al_doilea_cititor_acolo": v.get("al_doilea_cititor"),
            "grupuri_acolo": v.get("grupuri"), "la_fel_acolo": v.get("la_fel"), "lista": sorted(lista)}


def construieste(dest: Path, extractor: str, al_doilea: str | None = None, grupuri_scoase: Path | None = None) -> dict:
    """`al_doilea`: un al doilea cititor PDF (pdftotext / pypdf). Dacă e dat, rămân doar grupurile la care ambii
    cititori dau același text (fără spații) și aceeași variantă corectă — paza împotriva tăierilor greșite.
    `grupuri_scoase` (1.10): în locul celui de-al doilea cititor, raportul unei rulări cu `--al-doilea` de pe altă
    mașină; se scot exact grupurile scoase acolo (vezi `citeste_grupuri_scoase`)."""
    if al_doilea and grupuri_scoase:
        raise SystemExit("REFUZ: --al-doilea și --grupuri-scoase nu merg împreună (alege una)")
    din_alt_raport = citeste_grupuri_scoase(grupuri_scoase) if grupuri_scoase else None
    man = json.loads((dest / MANIFEST_SURSE).read_text(encoding="utf-8"))
    (dest / "text").mkdir(exist_ok=True)
    itemi, rapoarte, bune, singure = _itemi(dest, man, extractor, True)
    verificare = None
    if al_doilea:
        itemi2, _r2, _b2, _s2 = _itemi(dest, man, al_doilea, False)
        a2 = {r["id"]: _amprenta_item(r) for r in itemi2}
        rau = {r["grup"] for r in itemi if a2.get(r["id"]) != _amprenta_item(r)}
        grupuri = {r["grup"] for r in itemi}
        pe_grup1: dict[str, list] = defaultdict(list)
        pe_grup2: dict[str, list] = defaultdict(list)
        for r in itemi:
            pe_grup1[r["grup"]].append(r)
        for r in itemi2:
            pe_grup2[r["grup"]].append(r)
        de_ce = {g: de_ce_nepotrivire(pe_grup1[g], pe_grup2.get(g, [])) for g in sorted(rau)}
        verificare = {"al_doilea_cititor": al_doilea, "grupuri": len(grupuri), "la_fel": len(grupuri - rau),
                      "scoase_nepotrivire": sorted(rau),
                      "de_ce_pe_scurt": dict(sorted(Counter(v["fel"] for v in de_ce.values()).items())),
                      "de_ce": de_ce,
                      "grupuri_doar_la_al_doilea": len({r["grup"] for r in itemi2} - grupuri)}
        itemi = [r for r in itemi if r["grup"] not in rau]
    elif din_alt_raport:
        grupuri = {r["grup"] for r in itemi}
        rau = set(din_alt_raport["lista"])
        negasite = sorted(rau - grupuri)
        verificare = {k: v for k, v in din_alt_raport.items() if k != "lista"}
        verificare.update({"al_doilea_cititor": None, "grupuri": len(grupuri), "pe_lista": len(rau),
                           "scoase_nepotrivire": sorted(rau & grupuri), "pe_lista_negasite": negasite,
                           "la_fel": len(grupuri - rau)})
        itemi = [r for r in itemi if r["grup"] not in rau]
    vazute = set()
    unice = []
    for r in itemi:                     # același item în două fișiere (de ex. și în .zip, și separat): o dată
        if r["id"] in vazute:
            continue
        vazute.add(r["id"])
        unice.append(r)
    scrie_jsonl(dest / ITEMI, unice)
    pe = Counter()
    for r in unice:
        pe[r["examen"]] += 1 if r["conditie"] == "biti" or r["id"].endswith("-v0") else 0
    with (dest / "previzualizare.txt").open("w", encoding="utf-8", newline="\n") as f:
        for r in unice[:200]:
            f.write(f"{r['id']}  corect={r['corect']}\n  PROMPT: {r['prompt'][-400:]}\n  RĂSPUNS: {r['raspuns'][:300]}\n\n")
    sume = {ITEMI: {"sha256": sha256_fisier(dest / ITEMI), "octeti": (dest / ITEMI).stat().st_size}}
    scoase_ec = sorted(f["nume"] for f in man["fisiere"] if alta_proba_e_c(f["nume"]))
    raport_tot = {"extractor_cerut": extractor, "versiune": VERSIUNE, "perechi": len(bune),
                  "scoase_bac_e_c_istorie": len(scoase_ec), "fara_pereche": [x["nume"] for x in singure],
                  "itemi_pe_parte": dict(pe), "verificare_al_doilea_cititor": verificare, "fisiere": rapoarte}
    (dest / "raport_construire.json").write_text(json.dumps(raport_tot, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8")
    manifest = {"nume": "R4", "data_regulii": DATA_REGULII, "sha256_manifest_surse": sha256_fisier(dest / MANIFEST_SURSE),
                "desfacute": sume, "extractor": extractor, "al_doilea_cititor": al_doilea,
                "itemi_pe_parte": dict(pe),
                "format_prompt": "alegere: «Text: …\\nÎntrebare: …\\nRăspuns:» (fără Text la matematică) + « varianta»; "
                                 "biți: prompt + text, biți doar pe răspuns",
                "regula_taiere": "promptul lung se taie din STÂNGA până încape în context; răspunsul întreg",
                "nu_intra_in_antrenare": ["tot ce e pe subiecte.edu.ro (EN, Bac, simulări, modele) și copiile lor "
                                          "(edupedu.ro, site-urile de știri, culegeri)", ITEMI],
                "regula": "doar examen (Adrian, 23 dec 2026 10:48)"}
    if din_alt_raport:      # 1.10: doar când e folosit (altfel MANIFEST.json rămâne ca în 1.9)
        manifest["grupuri_scoase_din"] = {k: v for k, v in din_alt_raport.items() if k != "lista"}
    (dest / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (dest / "SHA256SUMS").open("w", encoding="utf-8", newline="\n") as f:
        for nume in (ITEMI, MANIFEST_SURSE, "MANIFEST.json"):
            f.write(f"{sha256_fisier(dest / nume)}  {nume}\n")
    return raport_tot


def main() -> None:
    iesire_utf8()                                    # 1.11: UTF-8 și pe Windows
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True)
    p.add_argument("--extractor", default="propriu", choices=["propriu", "pdftotext", "pypdf", "auto"],
                   help="implicit «propriu» (doar Python standard, același text pe orice mașină)")
    paza = p.add_mutually_exclusive_group()
    paza.add_argument("--al-doilea", choices=["pdftotext", "pypdf", "propriu"],
                      help="al doilea cititor, pentru paza tăierii (vezi PREINREGISTRARE.md §3)")
    paza.add_argument("--grupuri-scoase", type=Path, metavar="RAPORT",
                      help="1.10: raport_construire.json al unei rulări cu --al-doilea (altă mașină); "
                           "se scot exact grupurile scoase acolo")
    a = p.parse_args()
    r = construieste(a.dest, a.extractor, a.al_doilea, a.grupuri_scoase)
    print(json.dumps({k: r[k] for k in ("perechi", "itemi_pe_parte")}, ensure_ascii=False))
    v = r.get("verificare_al_doilea_cititor") or {}
    if a.grupuri_scoase:
        print(f"grupuri: {v['grupuri']} (acolo {v['grupuri_acolo']}); scoase după listă: {len(v['scoase_nepotrivire'])} "
              f"din {v['pe_lista']}; rămân: {v['la_fel']} (acolo {v['la_fel_acolo']})")
        if v["pe_lista_negasite"] or v["grupuri"] != v["grupuri_acolo"] or v["la_fel"] != v["la_fel_acolo"]:
            print("ATENȚIE: grupurile nu sunt aceleași ca acolo — itemii nu vor avea aceeași sumă; stop, fără notare.")
    print(f"fără pereche: {len(r['fara_pereche'])}; detalii în raport_construire.json; uitați-vă în previzualizare.txt")
    print(open(a.dest / "SHA256SUMS", encoding="utf-8").read())


if __name__ == "__main__":
    main()
