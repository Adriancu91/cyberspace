"""Aduce subiectele și baremele oficiale R4 de pe pagina ministerului (subiecte.edu.ro) și scrie manifestul.

    python aduce.py --dest D:/kronos/examene_r4 [--ani 2024 2025 2026] [--pauza 2] [--max-fisier-mb 50] [--max-total-mb 3000]
                    [--viteza-max-kb 250]
    python aduce.py --dest D:/kronos/examene_r4 --verifica      # doar verifică sumele fișierelor deja aduse
    python aduce.py --dest D:/kronos/examene_r4 --compara MANIFEST_R4_SURSE.json   # aduce din nou și compară
                                                                # cu manifestul altei mașini (TUF → workstation)
    python aduce.py --dest D:/kronos/harta_r4 --harta [--adancime 1]   # DOAR harta: adresele și textele legăturilor,
                                                                # fără niciun fișier descărcat (centrul, 24 dec 00:12)
    python aduce.py --dest D:/kronos/lant_r4 --lant             # 1.12: DOAR strângerea de mână TLS (nicio cerere HTTP):
                                                                # se verifică certificatul? lanțul verificat → LANT_R4.pem
    ... --ca-fisier certificate.pem --ca-sha256 <suma>          # 1.12: certificate publice în plus, verificarea PORNITĂ

Ce face, pe rând (doar Python standard; nu instalează nimic):
1. citește `robots.txt` al gazdei și respectă ce cere; dacă interzice, se oprește fără să descarce nimic și scrie
   de ce. **Dacă nu există (HTTP 404 sau 410)** = fără restricții, cum spune standardul → continuă și scrie asta
   în jurnal și în manifest (hotărârea lui Adrian, 23 dec 2026 23:09). **Orice altă eroare** (alt cod HTTP, lipsa
   răspunsului, redirecționare spre altă gazdă) = oprire, nimic descărcat;
2. pornește de la `https://subiecte.edu.ro/<an>/` pentru fiecare an și merge pe legăturile paginilor **doar sub
   acea adresă** (cel mult `--pagini` pagini, adâncime 4), adunând legăturile spre .pdf și .zip;
3. păstrează doar ce trebuie (`comun.clasifica`): Evaluarea Națională clasa a VIII-a și Bacalaureatul, română și
   matematică, în limba română, subiecte + bareme (sesiunile: examen, simulare, modele);
4. le descarcă **o singură dată** (cu pauză între cereri), le desface pe cele .zip, și scrie pentru fiecare fișier:
   adresa, numele, anul, examenul, proba, sesiunea, felul (subiect / barem), octeții, SHA-256, data descărcării,
   pagina pe care a fost legătura și textul legăturii, temeiul („text oficial; licență neverificată; doar examen”);
5. pazele (centrul, 23 dec 20:22): **nicio redirecționare spre altă gazdă** (se refuză și se scrie în jurnal);
   **plafoane de mărime** — cel mult `--max-fisier-mb` (50 MB) pe un răspuns sau pe un fișier scos din .zip, și cel
   mult `--max-total-mb` (3 000 MB) descărcați și tot atât scriși pe disc; la plafonul total se oprește curat:
   nu mai cere nimic, scrie manifestul cu ce are (`oprit`) și iese cu codul 2; **o cerere la cel mult 2 secunde**;
   **limita de viteză** (centrul, 23 dec 22:02): cel mult `--viteza-max-kb` (implicit 250) kB pe secundă, în medie,
   pe fiecare răspuns (1 kB = 1.000 de octeți): citirea pe bucăți mici doarme cât trebuie ca media să nu treacă de limită;
6. scrie în manifest și **fiecare pagină încercată** (`pagini`: adresa și ce s-a întâmplat) și **fiecare legătură
   spre un fișier care n-a mers** (`legaturi_negasite`: adresa, `href` așa cum e scris în pagină, pagina, textul) —
   ca o rulare fără niciun fișier să arate singură unde e greșeala (centrul, 24 dec 00:12);
7. caută pe paginile citite rânduri despre drepturi („drept de autor”, „licență”, „copyright”, „reproducere”) și le
   scrie întocmai în manifest (`termeni_gasiti`), ca temeiul să fie citit la sursă, nu ghicit.

Fișierele rămân în `--dest`, pe mașina unde rulează (întâi TUF, de Laborator — Adrian, 23 dec 19:44; apoi
workstation-ul, unde sunt datele lui Kronos, cu `--compara`). **Nu intră în hub și nu intră în nicio antrenare.**
În hub poate intra doar `MANIFEST_R4_SURSE.json` (adrese și sume, fără texte).

**Modul `--harta`** (versiunea 1.4; prima rulare pe TUF, 23 dec 23:43, a adus 0 fișiere: paginile anilor 2024 / 2025
dau 404 și legăturile spre .zip ale anului 2026 dau 404). Nu descarcă **niciun fișier**: aceleași paze (robots.txt,
o singură gazdă, pauza, viteza, plafoanele), dar citește doar **pagina de pornire** (`/`) și paginile anilor (`/<an>/`)
— „nivelul 0” — și paginile **aceleiași gazde** legate de ele — „nivelul 1” (`--adancime 2` merge un nivel mai jos).
Pentru fiecare pagină scrie: adresa cerută, ce a răspuns serverul (codul, adresa finală, felul conținutului), titlul,
`<base href>` și `<meta refresh>` dacă există, și **toate legăturile**: `href` întocmai, adresa întreagă, textul
legăturii, gazda și felul (pagină / fișier / altă gazdă). **Nu cere niciodată** un .pdf sau un .zip și nici o pagină de
pe altă gazdă (le scrie doar ca adrese); o „pagină” care se dovedește a nu fi HTML (felul conținutului) se închide
fără să fie citită. Ieșirea: `HARTA_R4.json` în `--dest`, cel mult ~900 kB (legăturile repetate de pe mai multe pagini
se scriu o singură dată), ca Laboratorul să o pună în hub fără nicio prelucrare.

**Versiunea 1.5** (centrul, 24 dec 01:20, după `laborator-tuf/r4/HARTA_R4.json`). Harta a arătat de ce rularea din
23 dec a adus 0 fișiere: paginile de examen leagă dosare **fără bară la capăt** (`Subiecte_si_bareme`,
`modeledesubiecte`, `simulare_en_VIII`), iar căutarea desfăcea legăturile lor față de adresa cerută, nu față de
adresa la care a ajuns de fapt (după redirecționarea serverului spre `…/Subiecte_si_bareme/`). Așa
`EN_VIII_2026_Matematica.zip` ajungea la `…/evaluarenationala/EN_VIII_2026_Matematica.zip` (404) în loc de
`…/evaluarenationala/Subiecte_si_bareme/EN_VIII_2026_Matematica.zip`. Ce s-a schimbat:
- legăturile unei pagini se desfac față de **adresa finală** (cum face un browser), nu față de cea cerută;
- dacă o pagină pare un dosar fără bară la capăt (ultimul segment fără punct, fără `<base href>`) și o legătură a ei
  dă **404**, se încearcă **o singură dată** aceeași legătură citită ca în dosar (`…/Subiecte_si_bareme/<href>`):
  aceeași gazdă, același `href` scris în pagină, nimic inventat; în manifest: `citita_ca_dosar`;
- sub pagina anului se coboară **doar pe ramurile examenelor R4** (`RAMURI`: `evaluarenationala`, `bacalaureat`,
  `simulare`; nu olimpiade, nu EN II / IV / VI, nu titularizare; nici paginile `legislatie`) — rularea din 23 dec a
  citit 34 de pagini și a descărcat 96 MB de arhive de olimpiadă care apoi au fost respinse;
- o arhivă .zip pe care clasificarea nu o recunoaște se mai descarcă doar dacă stă pe una din aceste ramuri;
- adâncimea căutării: 5 (anul → examenul → „Subiecte și bareme” → sesiunea → proba); la `--harta`, `--adancime` până la 3;
- în `pagini` se scrie și adresa finală, când diferă de cea cerută.
**Versiunea 1.12** (centrul, 26 dec 07:07; S245 pe workstation, 26 dec 06:32: `CERTIFICATE_VERIFY_FAILED: unable to
get local issuer certificate` la `robots.txt`, nimic adus; pe TUF, cu Linux, același `https://subiecte.edu.ro/robots.txt`
a răspuns 404 — deci serverul trimite un lanț bun, iar pe Windows lipsește autoritatea rădăcină din ce încarcă Python:
Python ia din magazinul Windows doar certificatele aflate deja acolo, iar Windows le aduce pe celelalte abia când le
cere un program al lui, nu Python). Verificarea certificatului și a numelui gazdei **rămâne pornită, mereu** — nu
există nicio opțiune care s-o oprească. Ce e nou:
- `--ca-fisier F --ca-sha256 S`: certificate publice **în plus** față de magazinul sistemului (de ex. lista de
  autorități a Mozilla, aceeași pe care o folosește Linux, sau lanțul adus de pe TUF cu `--lant`). Fișierul se
  folosește doar dacă suma lui SHA-256 = `S` și dacă are **doar** blocuri `CERTIFICATE` (orice cheie sau alt bloc =
  oprire); altfel oprire înainte de orice cerere. Numele, suma și numărul certificatelor intră în jurnal și manifest;
- `--lant`: **o singură strângere de mână TLS** cu gazda (nicio cerere HTTP, nimic citit de pe site): scrie în
  `LANT_R4.json` versiunea Python / OpenSSL, câte autorități a încărcat magazinul, dacă certificatul s-a verificat
  (și eroarea, dacă nu), certificatul site-ului (subiect, emitent, valabil până) și, dacă s-a verificat, lanțul
  verificat (subiect, emitent, SHA-256 pentru fiecare); autoritățile din lanț (fără certificatul site-ului) le scrie
  în `LANT_R4.pem` — certificate publice, câțiva kB, se pot pune în hub. Pe TUF dă lanțul; pe workstation spune,
  înainte de pasul 4, dacă `--ca-fisier` rezolvă (cod 0 = verificat, 1 = nu).
**Versiunea 1.13** (centrul, 26 dec 12:50; S245 pe workstation, 26 dec 12:07: `63 la fel, 6 diferite sau lipsă`).
Cele 6 sunt PDF-urile `E_c_istorie_…` (Bac, proba profilului **uman**): în manifestul de pe TUF (adus cu 1.5, 24 dec
01:57) ele stau la „matematica”, fiindcă atunci clasificarea lua orice `E_c_` drept matematică. Greșeala era a lui
1.5; regula `comun.alta_proba_e_c` (1.6, 24 dec 02:38, cu test) le scoate, cum cere `PREINREGISTRARE.md` §1 (doar
română și matematică), iar `construieste.py` le sărea deja pe TUF (`scoase_bac_e_c_istorie: 6`), deci niciun item
R4 nu vine din ele. Ce e nou: la `--compara`, intrările **manifestului vechi** pe care aceeași regulă 1.6 le scoate se
numără și se scriu **pe nume**, separat, și nu mai sunt socotite „lipsă”. **Orice altă diferență rămâne oprire**
(cod 1), iar dacă un astfel de fișier ar apărea totuși în rularea de azi, se compară ca oricare altul.
Site-ul ține azi doar anul curent: `/2024/` și `/2025/` dau 404 (și pe http), `/2026/` merge doar pe http. Anii
rămân cei din `PREINREGISTRARE.md` (2024–2026); un an care lipsește se scrie în jurnal, nu se caută în altă parte.
"""

from __future__ import annotations

import argparse
import io
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import zipfile
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (ANI_IMPLICITI, GAZDA, TEMEI, alta_proba_e_c, clasifica, iesire_utf8, sha256_fisier,  # noqa: E402
                   sha256_octeti)

AGENT = "Kronos-examene-R4/1.5 (descarcare unica, doar examen; fara antrenare)"
MANIFEST = "MANIFEST_R4_SURSE.json"
HARTA = "HARTA_R4.json"
HARTA_MAX_OCTETI = 900_000      # să intre în hub (un fișier ≤ 1 MB, REGULI.md §3)
_TERMENI = re.compile(r"(?i)drept(?:ul|urile)? de autor|licen[țţt]|copyright|reproduc|condi[țţ]ii de utilizare")


MB = 1024 * 1024
PAUZA_MINIMA = 2.0          # regula dată Laboratorului: cel mult o cerere la 2 secunde
VITEZA_IMPLICITA_KB = 250   # centrul, 23 dec 22:02: o urcare mare a ocupat legătura TUF; și descărcarea are limită
ROBOTS_LIPSA = (404, 410)   # Adrian, 23 dec 23:09: fișierul de reguli lipsește = fără restricții; orice alt cod = oprire
ROBOTS_LIPSA_TEXT = "lipsește ({cod}): fără restricții, hotărârea lui Adrian 23 dec 23:09"
RAMURI = ("evaluarenationala", "bacalaureat", "simulare")   # ramurile de sub pagina anului (centrul, 24 dec 01:20)
SARITE = ("legislatie",)                                     # pagini fără subiecte, nu se citesc
ADANCIME_CAUTARE = 5


class RedirectionareRefuzata(Exception):
    """Serverul a trimis spre altă gazdă: nu se urmează."""


class PreaMare(Exception):
    """Un singur răspuns (sau un fișier din .zip) trece de plafonul pe fișier: se sare peste el."""


class PlafonTotal(Exception):
    """S-a atins plafonul total (descărcat sau scris pe disc): rularea se oprește curat."""


class NuEPagina(Exception):
    """În modul hartă: răspunsul nu e HTML (de ex. un fișier fără .pdf în nume) — se închide necitit."""


def nume_sigur(nume: str) -> str:
    """Aceeași curățare pentru orice nume scris pe disc (.pdf și .zip): doar litere latine, cifre, _ . -"""
    return re.sub(r"[^A-Za-z0-9_.-]", "_", nume) or "_"


def gazda_de(url: str) -> str:
    return urllib.parse.urlsplit(url).netloc.lower().removeprefix("www.")


class _DoarAceeasiGazda(urllib.request.HTTPRedirectHandler):
    def __init__(self, gazda: str, jurnal):
        self.gazda, self.jurnal = gazda, jurnal

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        newurl = urllib.parse.urljoin(req.full_url, newurl)
        if gazda_de(newurl) != self.gazda:
            self.jurnal(f"redirecționare refuzată (altă gazdă): {req.full_url} → {newurl}")
            raise RedirectionareRefuzata(f"{req.full_url} → {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Legaturi(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.legaturi: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []
        self.text: list[str] = []
        self.base: str | None = None        # <base href="…">: legăturile relative pornesc de acolo, nu de la pagină
        self.refresh: str | None = None     # <meta http-equiv="refresh" content="0; url=…">
        self.titlu: str = ""
        self._in_titlu = False

    def handle_starttag(self, tag, attrs):
        t, d = tag.lower(), dict(attrs)
        if t == "a":
            if d.get("href"):
                self._href = d["href"]
                self._text = []
        elif t in ("frame", "iframe") and d.get("src"):
            self.legaturi.append((d["src"], "(cadru)"))
        elif t == "base" and d.get("href") and self.base is None:
            self.base = d["href"].strip()
        elif t == "meta" and (d.get("http-equiv") or "").lower() == "refresh" and d.get("content"):
            m = re.search(r"(?i)url\s*=\s*['\"]?([^'\";]+)", d["content"])
            if m and self.refresh is None:
                self.refresh = m.group(1).strip()
                self.legaturi.append((self.refresh, "(meta refresh)"))
        elif t == "title":
            self._in_titlu = True

    def handle_endtag(self, tag):
        t = tag.lower()
        if t == "a" and self._href is not None:
            self.legaturi.append((self._href, " ".join("".join(self._text).split())))
            self._href = None
        elif t == "title":
            self._in_titlu = False

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)
        if self._in_titlu:
            self.titlu += data
        self.text.append(data)


def analiza(html: str, pagina: str) -> dict:
    """Pagina desfăcută: legăturile (href întocmai + adresa întreagă + text), base, refresh, titlu, textul."""
    p = Legaturi()
    p.feed(html)
    baza = urllib.parse.urljoin(pagina, p.base) if p.base else pagina
    dosar = None                       # pagina pare un dosar fără bară la capăt: a doua citire posibilă a legăturilor
    if not p.base:
        cale = urllib.parse.urlsplit(baza).path
        ultim = cale.rsplit("/", 1)[-1]
        if cale and not cale.endswith("/") and ultim and "." not in ultim:
            dosar = baza.split("#")[0].split("?")[0] + "/"
    leg = []
    for href, text in p.legaturi:
        h = href.strip()
        if not h or h.startswith(("mailto:", "javascript:", "#", "tel:")):
            continue
        x = {"href": h, "url": urllib.parse.urljoin(baza, h).split("#")[0], "text": text}
        if dosar:
            alt = urllib.parse.urljoin(dosar, h).split("#")[0]
            if alt != x["url"]:
                x["url_dosar"] = alt
        leg.append(x)
    return {"legaturi": leg, "base": p.base, "refresh": p.refresh, "titlu": " ".join(p.titlu.split()),
            "text": " ".join("".join(p.text).split())}


def legaturi_din(html: str, baza: str) -> tuple[list[tuple[str, str]], str]:
    a = analiza(html, baza)
    return [(x["url"], x["text"]) for x in a["legaturi"]], a["text"]


def sub_prefix(url: str, prefix: str) -> bool:
    u, p = urllib.parse.urlsplit(url), urllib.parse.urlsplit(prefix)
    gazda_u = u.netloc.lower().removeprefix("www.")
    gazda_p = p.netloc.lower().removeprefix("www.")
    return gazda_u == gazda_p and u.path.startswith(p.path)


def pe_ramura(url: str, start: str) -> bool:
    """Sub pagina anului (`start`), doar ramurile examenelor R4 (`RAMURI`) și fără paginile `SARITE`."""
    rest = urllib.parse.urlsplit(url).path[len(urllib.parse.urlsplit(start).path):]
    seg = [s for s in rest.split("/") if s]
    if not seg:
        return False
    if any(s.lower() in SARITE for s in seg):
        return False
    return seg[0].lower() in RAMURI


class Client:
    def __init__(self, pauza: float, baza: str = f"https://{GAZDA}", max_fisier: int = 50 * MB,
                 max_total: int = 3000 * MB, jurnal=print, viteza_max_kb: float = VITEZA_IMPLICITA_KB,
                 ceas=time.monotonic, dormi=time.sleep, ctx: ssl.SSLContext | None = None):
        if not viteza_max_kb or viteza_max_kb <= 0:
            raise ValueError("--viteza-max-kb trebuie să fie mai mare ca 0")
        self.viteza = viteza_max_kb * 1000.0      # octeți pe secundă
        self.bucata = max(1024, min(64 * 1024, int(self.viteza / 8)))   # ~8 bucăți pe secundă: fără rafale mari
        self.ceas, self.dormi = ceas, dormi
        self.pauza = max(pauza, PAUZA_MINIMA)
        self.ultima = 0.0
        self.cereri = 0
        self.max_fisier, self.max_total = max_fisier, max_total
        self.descarcat = 0          # octeți primiți, toate cererile
        self.scris = 0              # octeți scriși pe disc (prin `scrie`)
        self.jurnal = jurnal
        self.gazda = gazda_de(baza)
        manere = [_DoarAceeasiGazda(self.gazda, jurnal)]
        if ctx is not None:                         # 1.12: contextul cu verificarea pornită (+ --ca-fisier)
            manere.insert(0, urllib.request.HTTPSHandler(context=ctx))
        self.opener = urllib.request.build_opener(*manere)

    def scrie(self, tinta: Path, continut: bytes) -> None:
        """Scrie pe disc doar dacă plafonul total rămâne respectat."""
        if self.scris + len(continut) > self.max_total:
            raise PlafonTotal(f"scris pe disc {self.scris + len(continut)} > {self.max_total} octeți")
        tinta.write_bytes(continut)
        self.scris += len(continut)

    def _citeste(self, r, url: str) -> bytes:
        lung = r.headers.get("Content-Length")
        if lung and lung.isdigit() and int(lung) > self.max_fisier:
            raise PreaMare(f"{url}: anunțat {lung} > {self.max_fisier} octeți")
        buc, n = [], 0
        start = self.ceas()
        while True:
            b = r.read(self.bucata)
            if not b:
                break
            n += len(b)
            astept = n / self.viteza - (self.ceas() - start)    # cât trebuia să dureze până aici, la limită
            if astept > 0:
                self.dormi(astept)
            if n > self.max_fisier:
                raise PreaMare(f"{url}: peste {self.max_fisier} octeți")
            if self.descarcat + n > self.max_total:
                raise PlafonTotal(f"descărcat {self.descarcat + n} > {self.max_total} octeți")
            buc.append(b)
        self.descarcat += n
        return b"".join(buc)

    def ia(self, url: str, incercari: int = 3) -> bytes:
        return self.ia_info(url, incercari)[0]

    def ia_info(self, url: str, incercari: int = 3, doar_html: bool = False) -> tuple[bytes, dict]:
        """Ca `ia`, plus ce a spus serverul: codul, adresa finală, felul conținutului. Cu `doar_html`, un răspuns
        care nu e HTML (sau text) se închide fără să fie citit (`NuEPagina`) — modul hartă nu descarcă fișiere."""
        if gazda_de(url) != self.gazda:
            raise RedirectionareRefuzata(f"altă gazdă: {url}")
        for k in range(incercari):
            astept = self.pauza - (time.monotonic() - self.ultima)
            if astept > 0:
                time.sleep(astept)
            self.ultima = time.monotonic()
            self.cereri += 1
            try:
                req = urllib.request.Request(url, headers={"User-Agent": AGENT})
                with self.opener.open(req, timeout=60) as r:
                    if gazda_de(r.geturl()) != self.gazda:          # a doua pază, după ce s-a răspuns
                        raise RedirectionareRefuzata(f"{url} → {r.geturl()}")
                    fel = r.headers.get("Content-Type", "") or ""
                    info = {"cod": getattr(r, "status", None), "url_final": r.geturl(), "fel_continut": fel}
                    if doar_html and fel and not re.match(r"(?i)\s*(text/|application/xhtml)", fel):
                        raise NuEPagina(f"{url}: {fel}")
                    return self._citeste(r, url), info
            except urllib.error.HTTPError as e:
                if e.code in (403, 404, 410):
                    raise
                if k == incercari - 1:
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if k == incercari - 1:
                    raise
            time.sleep(5 * (k + 1))
        raise RuntimeError("nu se ajunge aici")


def e_fisier(url: str) -> str | None:
    p = urllib.parse.urlsplit(url).path.lower()
    for ext in (".pdf", ".zip"):
        if p.endswith(ext):
            return ext
    return None


def e_pagina(url: str) -> bool:
    p = urllib.parse.urlsplit(url).path.lower()
    return p.endswith("/") or p.endswith((".html", ".htm", ".php")) or "." not in p.rsplit("/", 1)[-1]


def cauta(client: Client, robots, ani, max_pagini: int, jurnal, baza: str = f"https://{GAZDA}",
          incercate: list | None = None) -> tuple[dict, list, list]:
    """Întoarce (fisiere: url → {pagina, text, href, alt}, termeni, pagini_citite). În `incercate` (dacă e dată) se
    adaugă fiecare pagină cerută: {"url", "stare"} (+ `url_final` când serverul a dus în altă parte)."""
    incercate = incercate if incercate is not None else []
    fisiere: dict[str, dict] = {}
    termeni: list[dict] = []
    citite: list[str] = []
    for an in ani:
        start = f"{baza}/{an}/"
        coada: list[tuple[str, int, str | None]] = [(start, 0, None)]
        vazute = {start}
        while coada and len(citite) < max_pagini:
            url, adanc, alt = coada.pop(0)
            if not robots.can_fetch(AGENT, url):
                jurnal(f"robots.txt nu dă voie: {url}")
                incercate.append({"url": url, "stare": "robots.txt nu dă voie"})
                continue
            try:
                html_b, info = client.ia_info(url)
            except PlafonTotal:
                raise
            except Exception as e:  # noqa: BLE001
                jurnal(f"pagina nu s-a citit: {url} ({type(e).__name__}: {e})")
                incercate.append({"url": url, "stare": f"{type(e).__name__}: {e}"})
                if adanc == 0 and url.startswith("https://"):
                    alt0 = "http://" + url[len("https://"):]          # anii vechi răspund uneori doar pe http
                    if alt0 not in vazute:
                        vazute.add(alt0)
                        coada.append((alt0, 0, None))
                elif alt and isinstance(e, urllib.error.HTTPError) and e.code == 404 and alt not in vazute:
                    vazute.add(alt)
                    jurnal(f"a doua citire a legăturii, ca în dosar: {alt}")
                    coada.append((alt, adanc, None))
                continue
            final = info.get("url_final") or url
            if gazda_de(final) != client.gazda:          # nu se ajunge aici (pazele din Client), dar fără îndoială
                continue
            vazute.add(final)
            citite.append(url)
            html = html_b.decode("utf-8", errors="replace")
            an_ = analiza(html, final)                       # față de adresa finală, ca un browser (1.5)
            text = an_["text"]
            rec = {"url": url, "stare": "citit", "legaturi": len(an_["legaturi"])}
            if final != url:
                rec["url_final"] = final
            if an_["base"]:
                rec["base"] = an_["base"]
            incercate.append(rec)
            for m in _TERMENI.finditer(text):
                a, b = max(0, m.start() - 160), min(len(text), m.end() + 160)
                termeni.append({"pagina": url, "text": text[a:b]})
            for x in an_["legaturi"]:
                leg, ttext, alt_l = x["url"], x["text"], x.get("url_dosar")
                if alt_l and not sub_prefix(alt_l, start):
                    alt_l = None
                ext = e_fisier(leg)
                if ext:
                    if sub_prefix(leg, f"{baza}/") and leg not in fisiere:
                        fisiere[leg] = {"pagina": url, "text_legatura": ttext, "ext": ext, "href": x["href"],
                                        **({"alt": alt_l} if alt_l and alt_l not in fisiere else {})}
                elif adanc < ADANCIME_CAUTARE and e_pagina(leg) and sub_prefix(leg, start) \
                        and pe_ramura(leg, start) and leg not in vazute:
                    vazute.add(leg)
                    coada.append((leg, adanc + 1, alt_l if alt_l and pe_ramura(alt_l, start) else None))
    return fisiere, termeni, citite


def _scurt(t: str, n: int = 200) -> str:
    return t if len(t) <= n else t[: n - 1] + "…"


def fel_legatura(url: str, gazda: str) -> str:
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https"):
        return "altceva"
    if gazda_de(url) != gazda:
        return "alta_gazda"
    if e_fisier(url):
        return "fisier"
    return "pagina" if e_pagina(url) else "altceva"


def harta(client: Client, robots, ani, baza: str, max_pagini: int, adancime: int, jurnal) -> dict:
    """Modul hartă: citește nivelul 0 (pornirea `/` și `/<an>/`) și paginile aceleiași gazde legate de el, până la
    `adancime`; scrie adresele și textele legăturilor. Nu cere niciun fișier și nicio altă gazdă."""
    porniri = [f"{baza}/"] + [f"{baza}/{an}/" for an in ani]
    coada = [(u, 0) for u in porniri]
    vazute = set(porniri)
    pagini: list[dict] = []
    gazde: dict[str, int] = {}
    fisiere_pe_gazda: dict[str, int] = {}
    deja: set[str] = set()                 # legături scrise deja (meniurile se repetă pe toate paginile)
    citite = 0
    while coada and len(pagini) < max_pagini:
        url, niv = coada.pop(0)
        rec: dict = {"url": url, "nivel": niv}
        pagini.append(rec)
        if not robots.can_fetch(AGENT, url):
            rec["stare"] = "robots.txt nu dă voie"
            jurnal(f"robots.txt nu dă voie: {url}")
            continue
        try:
            corp, info = client.ia_info(url, doar_html=True)
        except PlafonTotal:
            raise
        except NuEPagina as e:
            rec["stare"] = f"nu e pagină HTML, închis necitit ({e})"
            continue
        except urllib.error.HTTPError as e:
            rec["stare"] = f"HTTP {e.code}"
            jurnal(f"pagina nu s-a citit: {url} (HTTP {e.code})")
        except Exception as e:  # noqa: BLE001
            rec["stare"] = f"{type(e).__name__}: {e}"
            jurnal(f"pagina nu s-a citit: {url} ({type(e).__name__}: {e})")
        else:
            citite += 1
            an_ = analiza(corp.decode("utf-8", errors="replace"), info["url_final"])
            rec.update({"stare": f"citit (HTTP {info['cod']})", "url_final": info["url_final"],
                        "fel_continut": info["fel_continut"], "octeti": len(corp), "titlu": _scurt(an_["titlu"])})
            if an_["base"]:
                rec["base"] = an_["base"]
            if an_["refresh"]:
                rec["meta_refresh"] = an_["refresh"]
            leg, repetate = [], 0
            for x in an_["legaturi"]:
                fel = fel_legatura(x["url"], client.gazda)
                g = urllib.parse.urlsplit(x["url"]).netloc.lower()
                if x["url"] in deja:
                    repetate += 1
                    continue
                deja.add(x["url"])
                gazde[g] = gazde.get(g, 0) + 1
                if e_fisier(x["url"]):
                    fisiere_pe_gazda[g] = fisiere_pe_gazda.get(g, 0) + 1
                leg.append({"href": _scurt(x["href"], 300), "url": _scurt(x["url"], 300),
                            "text": _scurt(x["text"]), "fel": fel})
                if fel == "pagina" and niv < adancime and x["url"] not in vazute:
                    vazute.add(x["url"])
                    coada.append((x["url"], niv + 1))
            rec["legaturi"] = leg
            rec["legaturi_repetate"] = repetate
            continue
        if niv == 0 and url.startswith("https://"):            # ca la căutare: încearcă și pe http
            alt = "http://" + url[len("https://"):]
            if alt not in vazute:
                vazute.add(alt)
                coada.append((alt, 0))
    return {"pagini": pagini, "pagini_citite": citite, "nevizitate_in_coada": len(coada),
            "legaturi_pe_gazda": dict(sorted(gazde.items(), key=lambda kv: -kv[1])),
            "fisiere_pe_gazda": dict(sorted(fisiere_pe_gazda.items(), key=lambda kv: -kv[1]))}


def scrie_harta(dest: Path, h: dict) -> Path:
    """Scrie `HARTA_R4.json`; dacă trece de ~900 kB, taie din coada listelor de legături și spune cât a tăiat."""
    tinta = dest / HARTA
    taiate = 0
    cap = None
    while True:
        text = json.dumps({**h, "legaturi_taiate_pentru_marime": taiate}, ensure_ascii=False, indent=1) + "\n"
        if len(text.encode("utf-8")) <= HARTA_MAX_OCTETI:
            break
        cel_mult = max((len(p.get("legaturi", [])) for p in h["pagini"]), default=0)
        if cel_mult == 0:
            break
        cap = max(1, (cap or cel_mult) * 3 // 4)
        for p in h["pagini"]:
            if len(p.get("legaturi", [])) > cap:
                taiate += len(p["legaturi"]) - cap
                p["legaturi"] = p["legaturi"][:cap]
    tinta.write_text(text, encoding="utf-8")
    return tinta


LANT_JSON = "LANT_R4.json"
LANT_PEM = "LANT_R4.pem"
_BLOC_PEM = re.compile(r"-----BEGIN ([A-Z0-9 ]+)-----")


def context_tls(ca_fisier: Path | None, ca_sha256: str | None) -> tuple[ssl.SSLContext, dict]:
    """1.12: contextul TLS al programului. Verificarea certificatului și a numelui gazdei e PORNITĂ, mereu.
    `--ca-fisier` doar ADAUGĂ certificate publice de autorități, și doar dacă suma lor e cea dată."""
    ctx = ssl.create_default_context()
    info: dict = {"python": sys.version.split()[0], "openssl": ssl.OPENSSL_VERSION,
                  "magazin_sistem": ctx.cert_store_stats(), "ca_fisier": None}
    if (ca_fisier is None) != (not ca_sha256):
        raise SystemExit("OPRIT: --ca-fisier și --ca-sha256 merg doar împreună; nu cer nimic")
    if ca_fisier is not None:
        try:
            date_ = ca_fisier.read_bytes()
        except OSError as e:
            raise SystemExit(f"OPRIT: fișierul de certificate nu se poate citi ({e}); nu cer nimic") from e
        sha = sha256_octeti(date_)
        if sha != ca_sha256.strip().lower():
            raise SystemExit(f"OPRIT: suma fișierului de certificate {ca_fisier.name} = {sha}, nu {ca_sha256}; "
                             f"nu cer nimic")
        try:
            text = date_.decode("ascii")
        except UnicodeDecodeError as e:
            raise SystemExit("OPRIT: fișierul de certificate nu e PEM (text ASCII); nu cer nimic") from e
        blocuri = _BLOC_PEM.findall(text)
        if not blocuri or any(b != "CERTIFICATE" for b in blocuri):
            raise SystemExit(f"OPRIT: fișierul de certificate trebuie să aibă doar blocuri CERTIFICATE publice "
                             f"(găsite: {sorted(set(blocuri)) or 'niciunul'}); nu cer nimic")
        try:
            ctx.load_verify_locations(cadata=text)
        except ssl.SSLError as e:
            raise SystemExit(f"OPRIT: certificatele din {ca_fisier.name} nu se pot încărca ({e}); nu cer nimic") from e
        info["ca_fisier"] = {"nume": ca_fisier.name, "sha256": sha, "certificate": len(blocuri)}
        info["magazin_cu_ca_fisier"] = ctx.cert_store_stats()
    if ctx.verify_mode != ssl.CERT_REQUIRED or not ctx.check_hostname:     # paza: niciodată fără verificare
        raise SystemExit("OPRIT: verificarea certificatului nu e pornită; nu cer nimic")
    return ctx, info


def _nume_dn(dn) -> str:
    return ", ".join(f"{k}={v}" for rdn in (dn or ()) for k, v in rdn)


def lant(baza: str, ctx: ssl.SSLContext, info_tls: dict, dest: Path, jurnal) -> dict:
    """1.12, `--lant`: o singură strângere de mână TLS, fără nicio cerere HTTP; scrie LANT_R4.json (+ LANT_R4.pem)."""
    u = urllib.parse.urlsplit(baza)
    if u.scheme != "https" or not u.hostname:
        raise SystemExit("OPRIT: --lant merge doar pe https")
    gazda, port = u.hostname, u.port or 443
    rez: dict = {"nume": "R4 — strângerea de mână TLS cu subiecte.edu.ro (nicio cerere HTTP, nimic descărcat)",
                 "gazda": gazda, "port": port, "data": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 **info_tls, "verificat": False}
    try:
        with socket.create_connection((gazda, port), timeout=30) as s:
            with ctx.wrap_socket(s, server_hostname=gazda) as t:
                rez["verificat"] = True
                rez["tls"] = t.version()
                pc = t.getpeercert() or {}
                rez["certificatul_site"] = {"subiect": _nume_dn(pc.get("subject")),
                                            "emitent": _nume_dn(pc.get("issuer")),
                                            "valabil_pana": pc.get("notAfter")}
                f = getattr(getattr(t, "_sslobj", None), "get_verified_chain", None)   # Python ≥ 3.10
                certs = f() if f else None
                if not certs:
                    rez["lant_verificat"] = "nu se poate citi pe această versiune de Python"
                else:
                    enc_pem = getattr(ssl._ssl, "ENCODING_PEM", 1)   # noqa: SLF001
                    enc_der = getattr(ssl._ssl, "ENCODING_DER", 2)   # noqa: SLF001
                    rez["lant_verificat"] = [
                        {"subiect": _nume_dn(c.get_info().get("subject")),
                         "emitent": _nume_dn(c.get_info().get("issuer")),
                         "valabil_pana": c.get_info().get("notAfter"),
                         "sha256_der": sha256_octeti(c.public_bytes(enc_der))} for c in certs]
                    pem = "".join(c.public_bytes(enc_pem) for c in certs[1:])   # autoritățile, fără site
                    if pem:
                        (dest / LANT_PEM).write_text(pem, encoding="ascii", newline="\n")
                        rez["lant_pem"] = {"fisier": LANT_PEM, "certificate": len(certs) - 1,
                                           "sha256": sha256_fisier(dest / LANT_PEM)}
    except ssl.SSLCertVerificationError as e:
        rez["eroare"] = f"certificatul nu se verifică: {e.verify_message} (cod {e.verify_code})"
    except (OSError, ssl.SSLError) as e:
        rez["eroare"] = f"{type(e).__name__}: {e}"
    jurnal(f"TLS {gazda}:{port}: " + ("VERIFICAT" if rez["verificat"] else f"NU — {rez.get('eroare')}"))
    (dest / LANT_JSON).write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rez


def citeste_robots(client: Client, baza: str, jurnal):
    """robots.txt întâi: 404 / 410 = fără restricții (Adrian, 23 dec 23:09); orice altă eroare = oprire."""
    robots = urllib.robotparser.RobotFileParser()
    try:
        text_robots = client.ia(f"{baza}/robots.txt").decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code not in ROBOTS_LIPSA:
            raise SystemExit(f"OPRIT: robots.txt nu se poate citi (HTTP {e.code}); nu descarc nimic. Doar „nu există” "
                             f"(404 / 410) înseamnă fără restricții (Adrian, 23 dec 23:09); orice altă eroare = oprire.")
        stare_robots = ROBOTS_LIPSA_TEXT.format(cod=e.code)
        robots.parse([])
        robots.allow_all = True
        jurnal(f"robots.txt {stare_robots}")
        return robots, stare_robots
    except Exception as e:  # noqa: BLE001
        raise SystemExit(f"OPRIT: robots.txt nu se poate citi ({type(e).__name__}: {e}); nu descarc nimic")
    robots.parse(text_robots.splitlines())
    stare_robots = f"citit ({len(text_robots)} caractere)"
    jurnal(f"robots.txt {stare_robots}")
    return robots, stare_robots


def adauga(client: Client, intrari: list, dest: Path, continut: bytes, url: str, nume: str, membru: str | None,
           info: dict, cls: dict, acum: str) -> None:
    sha = sha256_octeti(continut)
    tinta = dest / "fisiere" / f"{sha[:16]}_{nume_sigur(nume)}"
    if not tinta.exists():
        client.scrie(tinta, continut)
    intrari.append({"url": url, "membru_zip": membru, "nume": nume, **cls, "octeti": len(continut), "sha256": sha,
                    "fisier_local": str(tinta.relative_to(dest)).replace("\\", "/"), "data_descarcarii": acum,
                    "pagina": info["pagina"], "text_legatura": info["text_legatura"], "temei": TEMEI})


def unul(client: Client, intrari: list, dest: Path, url: str, nume: str, info: dict, cls: dict | None, acum: str,
         jurnal) -> None:
    """Aduce un fișier (.pdf sau .zip) și îl scrie; PlafonTotal urcă mai sus, restul erorilor le prinde `main`."""
    continut = client.ia(url)
    if info["ext"] == ".pdf":
        adauga(client, intrari, dest, continut, url, nume, None, info, cls, acum)
        return
    try:
        z = zipfile.ZipFile(io.BytesIO(continut))
    except zipfile.BadZipFile:
        jurnal(f"zip stricat: {url}")
        return
    (dest / "fisiere" / "zip").mkdir(exist_ok=True)
    tz = dest / "fisiere" / "zip" / f"{sha256_octeti(continut)[:16]}_{nume_sigur(nume)}"
    if not tz.exists():
        client.scrie(tz, continut)
    for zi in z.infolist():
        m = zi.filename
        if not m.lower().endswith(".pdf"):
            continue
        mn = m.rsplit("/", 1)[-1]
        c2 = clasifica(url.rsplit("/", 1)[0] + "/" + m, mn)
        if c2 is None:
            info["respinse_zip"] = info.get("respinse_zip", 0) + 1
            continue
        if zi.file_size > client.max_fisier:
            jurnal(f"prea mare în zip, sărit: {url} :: {m} ({zi.file_size} octeți)")
            continue
        with z.open(zi) as f:                       # citit cu plafon, nu după ce spune arhiva
            date_ = f.read(client.max_fisier + 1)
        if len(date_) > client.max_fisier:
            jurnal(f"prea mare în zip, sărit: {url} :: {m}")
            continue
        adauga(client, intrari, dest, date_, url, mn, m, info, c2, acum)


def compara(fisiere_alt: list, intrari: list) -> dict:
    """1.13: manifestul altei rulări (TUF) față de cel de azi, pe (adresă, membru zip) → SHA-256.

    Intrările manifestului vechi pe care regula 1.6 (`comun.alta_proba_e_c`: Bac E.c istorie, nu e R4) le scoate și
    care **nu** sunt nici azi se numără separat, pe nume (`scoase_regula_1_6`). Tot restul se compară ca înainte:
    orice adresă lipsă de o parte sau cu altă sumă intră în `diferite_sau_lipsa` (→ cod 1)."""
    aici = {(f["url"], f.get("membru_zip")): f["sha256"] for f in intrari}
    alt: dict = {}
    scoase: list = []
    for f in fisiere_alt:
        k = (f["url"], f.get("membru_zip"))
        if alta_proba_e_c(f["nume"]) and k not in aici:
            scoase.append(f["nume"])
            continue
        alt[k] = f["sha256"]
    comune = set(alt) & set(aici)
    dif = sorted(str(k) for k in set(alt) | set(aici) if alt.get(k) != aici.get(k))
    return {"la_fel": len([k for k in comune if alt[k] == aici[k]]), "diferite_sau_lipsa": dif,
            "scoase_regula_1_6": sorted(scoase)}


def main() -> None:
    iesire_utf8()                                    # 1.11: UTF-8 și pe Windows
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True, help="dosarul local (în afara hub-ului și a datelor de antrenare)")
    p.add_argument("--ani", type=int, nargs="+", default=list(ANI_IMPLICITI))
    p.add_argument("--pauza", type=float, default=PAUZA_MINIMA, help="secunde între două cereri (cel puțin 2)")
    p.add_argument("--max-fisier-mb", type=float, default=50, help="cel mult atâția MB pe un fișier")
    p.add_argument("--max-total-mb", type=float, default=3000, help="cel mult atâția MB descărcați și scriși, în total")
    p.add_argument("--viteza-max-kb", type=float, default=VITEZA_IMPLICITA_KB,
                   help="cel mult atâția kB pe secundă, în medie, pe un răspuns (implicit 250)")
    p.add_argument("--pagini", type=int, default=None, help="cel mult atâtea pagini citite (implicit 300; la --harta 120)")
    p.add_argument("--verifica", action="store_true")
    p.add_argument("--harta", action="store_true",
                   help="doar harta legăturilor (pornirea, paginile anilor și primul nivel), fără niciun fișier descărcat")
    p.add_argument("--adancime", type=int, default=1, choices=(1, 2, 3),
                   help="la --harta: câte niveluri sub paginile de pornire (implicit 1)")
    p.add_argument("--lant", action="store_true",
                   help="1.12: doar strângerea de mână TLS (nicio cerere HTTP); scrie LANT_R4.json și LANT_R4.pem")
    p.add_argument("--ca-fisier", type=Path, default=None,
                   help="1.12: certificate publice de autorități, în plus față de sistem (doar cu --ca-sha256)")
    p.add_argument("--ca-sha256", default=None, help="1.12: suma SHA-256 a fișierului --ca-fisier")
    p.add_argument("--compara", type=Path, help="manifestul altei rulări: după aducere, aceleași adrese → aceleași sume?")
    p.add_argument("--baza", default=f"https://{GAZDA}", help=argparse.SUPPRESS)   # doar pentru teste
    a = p.parse_args()
    dest: Path = a.dest
    if a.verifica:
        man = json.loads((dest / MANIFEST).read_text(encoding="utf-8"))
        rele = [f["fisier_local"] for f in man["fisiere"]
                if not (dest / f["fisier_local"]).exists() or sha256_fisier(dest / f["fisier_local"]) != f["sha256"]]
        print(f"{len(man['fisiere']) - len(rele)} / {len(man['fisiere'])} ok" + (f"; RĂU: {rele[:10]}" if rele else ""))
        sys.exit(1 if rele else 0)
    ctx, info_tls = context_tls(a.ca_fisier, a.ca_sha256)    # 1.12: înainte de orice cerere
    if a.lant:
        dest.mkdir(parents=True, exist_ok=True)
        rez = lant(a.baza, ctx, info_tls, dest, print)
        print(f"LANT: {dest / LANT_JSON}" + (f"; {LANT_PEM}: {rez['lant_pem']['certificate']} certificate, SHA-256 "
                                            f"{rez['lant_pem']['sha256']}" if rez.get("lant_pem") else ""))
        sys.exit(0 if rez["verificat"] else 1)
    if a.harta:
        dest.mkdir(parents=True, exist_ok=True)
    else:
        (dest / "fisiere").mkdir(parents=True, exist_ok=True)
    jurnal_l: list[str] = []

    def jurnal(t: str) -> None:
        jurnal_l.append(t)
        print(t, flush=True)

    client = Client(a.pauza, a.baza, int(a.max_fisier_mb * MB), int(a.max_total_mb * MB), jurnal, a.viteza_max_kb,
                    ctx=ctx)
    if info_tls["ca_fisier"]:
        cf = info_tls["ca_fisier"]
        jurnal(f"certificate în plus: {cf['nume']} ({cf['certificate']} certificate, SHA-256 {cf['sha256']}); "
               f"verificarea certificatului pornită")
    jurnal(f"pauza {client.pauza:g} s; viteza cel mult {client.viteza / 1000:g} kB/s; "
           f"plafoane: {client.max_fisier} octeți pe fișier, {client.max_total} în total; "
           f"doar gazda {client.gazda}")
    robots, stare_robots = citeste_robots(client, a.baza, jurnal)
    if a.harta:
        acum = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        oprit = None
        try:
            h = harta(client, robots, a.ani, a.baza, a.pagini or 120, a.adancime, jurnal)
        except PlafonTotal as e:
            oprit = f"plafonul total atins ({e})"
            jurnal(f"OPRIT CURAT: {oprit}")
            h = {"pagini": []}
        h = {"nume": "R4 — harta legăturilor de pe subiecte.edu.ro (fără fișiere descărcate)", "gazda": client.gazda,
             "data": acum, "versiune_program": AGENT, "robots": stare_robots, "ani": a.ani, "adancime": a.adancime,
             "cereri": client.cereri, "octeti_descarcati": client.descarcat, "oprit": oprit, **h,
             "jurnal": jurnal_l[-200:],
             "regula": "doar adrese și textele legăturilor; niciun subiect sau barem descărcat; nicio altă gazdă cerută"}
        tinta = scrie_harta(dest, h)
        print(f"HARTA: {tinta} — {h.get('pagini_citite', 0)} pagini citite, {len(h['pagini'])} încercate, "
              f"{client.cereri} cereri, {tinta.stat().st_size} octeți, SHA-256 {sha256_fisier(tinta)}")
        for g, n in h.get("fisiere_pe_gazda", {}).items():
            print(f"  legături spre .pdf / .zip pe {g}: {n}")
        sys.exit(2 if oprit else 0)
    if not robots.can_fetch(AGENT, f"{a.baza}/{a.ani[0]}/"):
        raise SystemExit("OPRIT: robots.txt nu dă voie la paginile de subiecte; nu descarc nimic")
    acum = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    oprit = None
    incercate: list[dict] = []
    negasite: list[dict] = []
    try:
        fisiere, termeni, citite = cauta(client, robots, a.ani, a.pagini or 300, jurnal, a.baza, incercate)
    except PlafonTotal as e:
        oprit = f"plafonul total atins la căutarea paginilor ({e})"
        jurnal(f"OPRIT CURAT: {oprit}")
        fisiere, termeni, citite = {}, [], []
    jurnal(f"pagini citite: {len(citite)}; legături spre fișiere: {len(fisiere)}")
    intrari: list[dict] = []
    respinse = 0
    for url, info in sorted(fisiere.items()):
        if oprit:
            break
        nume = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        cls = clasifica(url, nume)
        if info["ext"] == ".pdf" and cls is None:
            respinse += 1
            continue
        if info["ext"] == ".zip" and cls is None and not (
                re.search(r"(?i)roman|matemat|e_[ac]_", nume)
                and any(sg.lower() in RAMURI for sg in urllib.parse.urlsplit(url).path.split("/"))):
            respinse += 1                                   # 1.5: arhivele de olimpiadă nu se mai descarcă
            continue
        if not robots.can_fetch(AGENT, url):
            jurnal(f"robots.txt nu dă voie: {url}")
            continue
        try:
            try:
                unul(client, intrari, dest, url, nume, info, cls, acum, jurnal)
            except urllib.error.HTTPError as e:
                alt = info.get("alt")
                if e.code != 404 or not alt or not robots.can_fetch(AGENT, alt):
                    raise
                jurnal(f"nu s-a găsit: {url} (404); a doua citire a legăturii, ca în dosar: {alt}")
                n0 = len(intrari)
                unul(client, intrari, dest, alt, nume, info, (clasifica(alt, nume) or cls), acum, jurnal)
                for f in intrari[n0:]:
                    f["citita_ca_dosar"] = True
                    f["href"] = info.get("href")
        except PlafonTotal as e:
            oprit = f"plafonul total atins la {url} ({e})"
            jurnal(f"OPRIT CURAT: {oprit}; nu mai cer nimic, scriu manifestul cu ce am")
        except Exception as e:  # noqa: BLE001
            jurnal(f"nu s-a descărcat: {url} ({type(e).__name__}: {e})")
            negasite.append({"url": url, "href": info.get("href"), "pagina": info["pagina"],
                             "text_legatura": info["text_legatura"], "eroare": f"{type(e).__name__}: {e}",
                             **({"incercat_si": info["alt"]} if info.get("alt") else {})})
        respinse += info.pop("respinse_zip", 0)
    man = {"nume": "R4 — subiectele oficiale EN VIII și Bacalaureat (doar examen)", "gazda": GAZDA,
           "data_descarcarii": acum, "robots": stare_robots, "ani": a.ani, "pagini_citite": len(citite), "cereri": client.cereri,
           "octeti_descarcati": client.descarcat, "octeti_scrisi": client.scris, "oprit": oprit,
           "plafoane": {"pe_fisier": client.max_fisier, "total": client.max_total, "pauza_s": client.pauza,
                        "viteza_max_octeti_pe_s": client.viteza},
           "tls": {"ca_fisier": info_tls["ca_fisier"], "verificare": "pornită (CERT_REQUIRED, numele gazdei)"},
           "respinse_la_clasificare": respinse, "termeni_gasiti": termeni[:50],
           "pagini": incercate[:400], "legaturi_negasite": negasite[:300], "jurnal": jurnal_l[-200:],
           "regula": "doar ca examen, niciodată ca text de învățare; textele nu intră în hub (Adrian, 23 dec 2026 10:48)",
           "fisiere": sorted(intrari, key=lambda f: (f["examen"], f["an"] or 0, f["sesiune"], f["proba"], f["nume"]))}
    (dest / MANIFEST).write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pe = {}
    for f in intrari:
        k = f"{f['examen']} {f['an']} {f['sesiune']} {f['proba']} {f['fel']}"
        pe[k] = pe.get(k, 0) + 1
    for k, v in sorted(pe.items()):
        print(f"  {k}: {v}")
    print(f"MANIFEST: {dest / MANIFEST} — {len(intrari)} fișiere, SHA-256 {sha256_fisier(dest / MANIFEST)}")
    if oprit:
        print(f"OPRIT CURAT: {oprit}")
        sys.exit(2)
    if a.compara:
        r = compara(json.loads(a.compara.read_text(encoding="utf-8"))["fisiere"], intrari)
        dif = r["diferite_sau_lipsa"]
        print(f"COMPARARE cu {a.compara.name}: {r['la_fel']} la fel, {len(dif)} diferite sau lipsă"
              + (f": {dif[:10]}" if dif else ""))
        sc = r["scoase_regula_1_6"]
        print(f"SCOASE din {a.compara.name} după regula 1.6 (Bac E.c istorie, nu e R4): {len(sc)}"
              + (f": {sc}" if sc else ""))
        sys.exit(1 if dif else 0)


if __name__ == "__main__":
    main()
