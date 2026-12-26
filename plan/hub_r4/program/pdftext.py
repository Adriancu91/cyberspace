"""Scoate textul dintr-un PDF, doar cu Python standard (fără nimic de instalat). Pentru subiectele R4.

    python pdftext.py fisier.pdf            # scrie textul pe ecran

Ordinea în care încearcă (prima care merge câștigă; numele ei se scrie în manifest, ca textul să fie repetabil):
1. `pdftotext -layout -enc UTF-8` (Poppler), dacă e deja pe mașină;
2. biblioteca `pypdf`, dacă e deja instalată;
3. cititorul de aici (`citeste_pdf`): obiecte și fluxuri comprimate (Flate), fluxuri de obiecte, fonturi cu
   /ToUnicode (și Identity-H), WinAnsi + /Differences, criptarea RC4 fără parolă de deschidere (R2–R4).
   AES nu știe: atunci spune „criptat AES” și fișierul nu intră (se scrie de ce).
Nu instalează nimic. Nu schimbă fișierul.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path


class PdfNecitit(Exception):
    pass


# ---------------------------------------------------------------- jetoane PDF
_ALB = b" \t\r\n\f\x00"
_DELIM = b"()<>[]{}/%"


class Ref:
    __slots__ = ("n",)

    def __init__(self, n: int):
        self.n = n

    def __repr__(self) -> str:
        return f"Ref({self.n})"


class Nume(str):
    pass


class Op(str):
    pass


class Sir(bytes):
    pass


def _sir_literal(d: bytes, i: int) -> tuple[bytes, int]:
    out = bytearray()
    adanc = 1
    i += 1
    while i < len(d):
        c = d[i]
        if c == 0x5C:  # backslash
            i += 1
            if i >= len(d):
                break
            c = d[i]
            esc = {0x6E: 10, 0x72: 13, 0x74: 9, 0x62: 8, 0x66: 12, 0x28: 0x28, 0x29: 0x29, 0x5C: 0x5C}
            if c in esc:
                out.append(esc[c])
                i += 1
            elif 0x30 <= c <= 0x37:
                j = i
                while j < len(d) and j < i + 3 and 0x30 <= d[j] <= 0x37:
                    j += 1
                out.append(int(d[i:j], 8) & 0xFF)
                i = j
            elif c == 0x0D:
                i += 2 if d[i + 1: i + 2] == b"\n" else 1
            elif c == 0x0A:
                i += 1
            else:
                out.append(c)
                i += 1
            continue
        if c == 0x28:
            adanc += 1
        elif c == 0x29:
            adanc -= 1
            if adanc == 0:
                return bytes(out), i + 1
        out.append(c)
        i += 1
    return bytes(out), i


def jetoane(d: bytes, i: int = 0, stop: int | None = None):
    """Generator de (jeton, poziția de după)."""
    n = len(d) if stop is None else stop
    while i < n:
        c = d[i]
        if c in _ALB:
            i += 1
            continue
        if c == 0x25:  # % comentariu
            while i < n and d[i] not in b"\r\n":
                i += 1
            continue
        if c == 0x2F:  # /Nume
            j = i + 1
            while j < n and d[j] not in _ALB and d[j] not in _DELIM:
                j += 1
            raw = d[i + 1: j]
            raw = re.sub(rb"#([0-9A-Fa-f]{2})", lambda m: bytes([int(m.group(1), 16)]), raw)
            yield Nume(raw.decode("latin-1")), j
            i = j
            continue
        if c == 0x28:
            s, i = _sir_literal(d, i)
            yield Sir(s), i
            continue
        if c == 0x3C:
            if d[i + 1: i + 2] == b"<":
                yield Op("<<"), i + 2
                i += 2
                continue
            j = d.find(b">", i)
            if j < 0:
                j = n
            hx = re.sub(rb"[^0-9A-Fa-f]", b"", d[i + 1: j])
            if len(hx) % 2:
                hx += b"0"
            yield Sir(bytes.fromhex(hx.decode())), j + 1
            i = j + 1
            continue
        if c == 0x3E and d[i + 1: i + 2] == b">":
            yield Op(">>"), i + 2
            i += 2
            continue
        if c in b"[]{}":
            yield Op(chr(c)), i + 1
            i += 1
            continue
        j = i
        while j < n and d[j] not in _ALB and d[j] not in _DELIM:
            j += 1
        if j == i:
            i += 1
            continue
        w = d[i:j]
        try:
            yield (float(w) if (b"." in w) else int(w)), j
        except ValueError:
            yield Op(w.decode("latin-1")), j
        i = j


def obiect(d: bytes, i: int, stop: int | None = None):
    """Citește un obiect PDF (cu dicționare, liste și referințe `n g R`). Întoarce (obiect, poziție)."""
    gen = jetoane(d, i, stop)
    stiva: list = []
    rezultat = None
    for tok, poz in gen:
        if isinstance(tok, Op):
            if tok in ("<<", "["):
                stiva.append([tok])
                continue
            if tok in (">>", "]"):
                if not stiva:
                    return None, poz
                cadru = stiva.pop()
                elem = cadru[1:]
                if tok == "]":
                    val: object = elem
                else:
                    val = {}
                    for k in range(0, len(elem) - 1, 2):
                        if isinstance(elem[k], Nume):
                            val[str(elem[k])] = elem[k + 1]
                if stiva:
                    stiva[-1].append(val)
                    continue
                return val, poz
            if tok == "R" and stiva and len(stiva[-1]) >= 3 and isinstance(stiva[-1][-1], int) \
                    and isinstance(stiva[-1][-2], int):
                g = stiva[-1].pop()
                nr = stiva[-1].pop()
                del g
                stiva[-1].append(Ref(nr))
                continue
            if tok in ("true", "false", "null"):
                tok = {"true": True, "false": False, "null": None}[tok]
            elif not stiva:
                return tok, poz
        if not stiva:
            # număr simplu: poate fi începutul unei referințe „n g R”
            if isinstance(tok, int):
                rest = list(_privire(d, poz, 2, stop))
                if len(rest) == 2 and isinstance(rest[0][0], int) and rest[1][0] == "R":
                    return Ref(tok), rest[1][1]
            return tok, poz
        stiva[-1].append(tok)
    return rezultat, len(d)


def _privire(d: bytes, i: int, k: int, stop):
    for nr, x in enumerate(jetoane(d, i, stop)):
        if nr >= k:
            return
        yield x


# ---------------------------------------------------------------- criptarea (RC4)
_PAD = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")


def rc4(cheie: bytes, date: bytes) -> bytes:
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + cheie[i % len(cheie)]) & 0xFF
        s[i], s[j] = s[j], s[i]
    out = bytearray(len(date))
    i = j = 0
    for k, b in enumerate(date):
        i = (i + 1) & 0xFF
        j = (j + s[i]) & 0xFF
        s[i], s[j] = s[j], s[i]
        out[k] = b ^ s[(s[i] + s[j]) & 0xFF]
    return bytes(out)


# ---------------------------------------------------------------- documentul
class Document:
    def __init__(self, d: bytes):
        self.d = d
        self.obiecte: dict[int, object] = {}
        self.fluxuri: dict[int, bytes] = {}
        self.cheie: bytes | None = None
        self._indexeaza()
        self._criptare()
        self._fluxuri_de_obiecte()

    def _indexeaza(self) -> None:
        d = self.d
        for m in re.finditer(rb"(?<![0-9])(\d{1,7})\s+(\d{1,5})\s+obj\b", d):
            nr = int(m.group(1))
            try:
                val, poz = obiect(d, m.end())
            except Exception:  # noqa: BLE001 — un obiect stricat nu oprește restul
                continue
            k = d.find(b"stream", poz, poz + 40)
            if isinstance(val, dict) and k >= 0 and d[poz:k].strip() == b"":
                start = k + 6
                if d[start: start + 2] == b"\r\n":
                    start += 2
                elif d[start: start + 1] in (b"\n", b"\r"):
                    start += 1
                lung = val.get("Length")
                sf = None
                if isinstance(lung, int) and d[start + lung: start + lung + 30].lstrip().startswith(b"endstream"):
                    sf = start + lung
                if sf is None:
                    sf = d.find(b"endstream", start)
                    if sf < 0:
                        continue
                    while sf > start and d[sf - 1: sf] in (b"\n", b"\r"):
                        sf -= 1
                self.fluxuri[nr] = d[start:sf]
            self.obiecte[nr] = val

    def _fluxuri_de_obiecte(self) -> None:
        for nr, val in list(self.obiecte.items()):
            if isinstance(val, dict) and val.get("Type") == "ObjStm":
                try:
                    date = self.flux(nr, decriptat=True)
                except PdfNecitit:
                    continue
                n, first = int(val.get("N", 0)), int(val.get("First", 0))
                antet = [t for t, _ in _privire(date, 0, 2 * n, first)]
                for k in range(0, len(antet) - 1, 2):
                    onr, off = antet[k], antet[k + 1]
                    if isinstance(onr, int) and isinstance(off, int) and onr not in self.obiecte:
                        try:
                            self.obiecte[onr], _ = obiect(date, first + off)
                        except Exception:  # noqa: BLE001
                            pass

    def _criptare(self) -> None:
        enc_ref = None
        for m in re.finditer(rb"/Encrypt\s+(\d+)\s+\d+\s+R", self.d):
            enc_ref = int(m.group(1))
        if enc_ref is None:
            return
        enc = self.obiecte.get(enc_ref)
        if not isinstance(enc, dict):
            raise PdfNecitit("criptat (dicționar /Encrypt negăsit)")
        v, r = int(enc.get("V", 0)), int(enc.get("R", 0))
        if v >= 4:
            cf = enc.get("CF", {})
            metode = {str(x.get("CFM")) for x in cf.values() if isinstance(x, dict)} if isinstance(cf, dict) else set()
            if metode & {"AESV2", "AESV3"}:
                raise PdfNecitit("criptat AES (cititorul propriu știe doar RC4)")
        if v >= 5:
            raise PdfNecitit("criptat AES-256")
        m = re.search(rb"/ID\s*\[\s*(<[0-9A-Fa-f]*>|\((?:[^()\\]|\\.)*\))", self.d)
        if not m:
            raise PdfNecitit("criptat fără /ID")
        id0, _ = obiect(self.d, m.start(1))
        o = bytes(enc["O"])
        p = int(enc["P"]) & 0xFFFFFFFF
        lung = int(enc.get("Length", 40)) // 8 if v >= 2 else 5
        h = hashlib.md5(_PAD + o + p.to_bytes(4, "little") + bytes(id0))
        if r >= 4 and enc.get("EncryptMetadata") is False:
            h.update(b"\xff\xff\xff\xff")
        cheie = h.digest()
        if r >= 3:
            for _ in range(50):
                cheie = hashlib.md5(cheie[:lung]).digest()
        self.cheie = cheie[:lung]
        self.enc_ref = enc_ref
        # verificarea parolei goale de deschidere
        u = bytes(enc["U"])
        if r == 2:
            ok = rc4(self.cheie, _PAD) == u
        else:
            x = rc4(self.cheie, hashlib.md5(_PAD + bytes(id0)).digest())
            for i in range(1, 20):
                x = rc4(bytes(b ^ i for b in self.cheie), x)
            ok = x == u[:16]
        if not ok:
            raise PdfNecitit("criptat cu parolă de deschidere")
        # șirurile din obiecte sunt și ele criptate: le decriptăm la cerere (în `sir`)

    def cheie_obiect(self, nr: int, gen: int = 0) -> bytes:
        k = self.cheie + nr.to_bytes(3, "little") + gen.to_bytes(2, "little")
        return hashlib.md5(k).digest()[: min(len(self.cheie) + 5, 16)]

    def sir(self, s, nr: int | None) -> bytes:
        b = bytes(s)
        if self.cheie is not None and nr is not None and nr != getattr(self, "enc_ref", None):
            return rc4(self.cheie_obiect(nr), b)
        return b

    def rezolva(self, x):
        vazute = 0
        while isinstance(x, Ref) and vazute < 20:
            x = self.obiecte.get(x.n)
            vazute += 1
        return x

    def flux(self, nr: int, decriptat: bool = True) -> bytes:
        if nr not in self.fluxuri:
            raise PdfNecitit(f"fluxul {nr} lipsește")
        date = self.fluxuri[nr]
        if decriptat and self.cheie is not None:
            date = rc4(self.cheie_obiect(nr), date)
        dic = self.obiecte.get(nr, {})
        filtre = self.rezolva(dic.get("Filter"))
        if filtre is None:
            filtre = []
        elif not isinstance(filtre, list):
            filtre = [filtre]
        for f in filtre:
            f = self.rezolva(f)
            if f in ("FlateDecode", "Fl"):
                try:
                    date = zlib.decompress(date)
                except zlib.error:
                    date = zlib.decompressobj().decompress(date)
                parm = self.rezolva(dic.get("DecodeParms"))
                if isinstance(parm, list):
                    parm = self.rezolva(parm[0]) if parm else None
                if isinstance(parm, dict) and int(parm.get("Predictor", 1)) >= 10:
                    date = _png_predictor(date, int(parm.get("Columns", 1)))
            elif f in ("ASCIIHexDecode", "AHx"):
                hx = re.sub(rb"[^0-9A-Fa-f]", b"", date.split(b">")[0])
                date = bytes.fromhex((hx + b"0" * (len(hx) % 2)).decode())
            else:
                raise PdfNecitit(f"filtru necunoscut {f}")
        return date

    # ------------------------------------------------------------ paginile
    def pagini(self) -> list[dict]:
        rad = None
        for nr, val in self.obiecte.items():
            if isinstance(val, dict) and val.get("Type") == "Catalog":
                rad = self.rezolva(val.get("Pages"))
                break
        rez: list[dict] = []

        def mergi(nod, mostenit, adanc=0):
            nod = self.rezolva(nod)
            if not isinstance(nod, dict) or adanc > 50:
                return
            res = nod.get("Resources", mostenit)
            if nod.get("Type") == "Pages" or "Kids" in nod:
                for k in self.rezolva(nod.get("Kids")) or []:
                    mergi(k, res, adanc + 1)
            else:
                rez.append({**nod, "Resources": res})

        if rad is not None:
            mergi(rad, None)
        if not rez:  # fără arbore: paginile în ordinea din fișier
            rez = [v for v in self.obiecte.values() if isinstance(v, dict) and v.get("Type") == "Page"]
        return rez


def _png_predictor(date: bytes, col: int) -> bytes:
    rand = col + 1
    out = bytearray()
    prev = bytearray(col)
    for k in range(0, len(date), rand):
        tip, linie = date[k], bytearray(date[k + 1: k + rand])
        for i in range(len(linie)):
            a = linie[i - 1] if i else 0
            b = prev[i] if i < len(prev) else 0
            c = prev[i - 1] if i and i - 1 < len(prev) else 0
            if tip == 1:
                linie[i] = (linie[i] + a) & 0xFF
            elif tip == 2:
                linie[i] = (linie[i] + b) & 0xFF
            elif tip == 3:
                linie[i] = (linie[i] + (a + b) // 2) & 0xFF
            elif tip == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                linie[i] = (linie[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 0xFF
        out += linie
        prev = linie
    return bytes(out)


# ---------------------------------------------------------------- fonturile
_GLIFE = {"scommaaccent": "ș", "Scommaaccent": "Ș", "tcommaaccent": "ț", "Tcommaaccent": "Ț",
          "scedilla": "ş", "Scedilla": "Ş", "tcedilla": "ţ", "Tcedilla": "Ţ", "abreve": "ă", "Abreve": "Ă",
          "acircumflex": "â", "Acircumflex": "Â", "icircumflex": "î", "Icircumflex": "Î", "space": " ",
          "quotedblbase": "„", "quotedblright": "”", "quotedblleft": "“", "endash": "–", "emdash": "—",
          "hyphen": "-", "period": ".", "comma": ",", "colon": ":", "semicolon": ";", "parenleft": "(",
          "parenright": ")", "minus": "−", "multiply": "×", "divide": "÷", "degree": "°", "bullet": "•",
          "ellipsis": "…", "quoteright": "’", "quoteleft": "‘", "quotesingle": "'", "equal": "=", "plus": "+",
          "slash": "/", "percent": "%", "question": "?", "exclam": "!", "quotedbl": "\""}
_CIFRE = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def _glifa(nume: str) -> str | None:
    if nume in _GLIFE:
        return _GLIFE[nume]
    if len(nume) == 1:
        return nume
    if nume in _CIFRE:
        return str(_CIFRE.index(nume))
    m = re.fullmatch(r"uni([0-9A-Fa-f]{4})+", nume)
    if m:
        return "".join(chr(int(nume[k: k + 4], 16)) for k in range(3, len(nume), 4))
    m = re.fullmatch(r"u([0-9A-Fa-f]{4,6})", nume)
    if m:
        return chr(int(m.group(1), 16))
    return None

# Codificarea proprie a fontului Symbol (Adobe, „Symbol Encoding”, anexa D a specificației PDF; valorile Unicode după
# lista de glife Adobe, prima valoare — ca la pdftotext). 1.7: la rularea din 24 dec 03:05, 10 grupuri se despărțeau
# fiindcă un font Symbol fără /ToUnicode era citit ca WinAnsi: „-” în loc de „−”, „p” în loc de „π”, „×” în loc de „⋅”,
# „®” în loc de „→”, „³” în loc de „≥”, „D” în loc de „∆”, „¢” în loc de „′”.
_SYMBOL = {0x20: " ", 0x21: "!", 0x22: "\u2200", 0x23: "#", 0x24: "\u2203", 0x25: "%", 0x26: "&", 0x27: "\u220b",
           0x28: "(", 0x29: ")", 0x2A: "\u2217", 0x2B: "+", 0x2C: ",", 0x2D: "\u2212", 0x2E: ".", 0x2F: "/",
           0x3A: ":", 0x3B: ";", 0x3C: "<", 0x3D: "=", 0x3E: ">", 0x3F: "?", 0x40: "\u2245", 0x5B: "[",
           0x5C: "\u2234", 0x5D: "]", 0x5E: "\u22a5", 0x5F: "_", 0x60: "\uf8e5", 0x7B: "{", 0x7C: "|", 0x7D: "}",
           0x7E: "\u223c"}
_SYMBOL.update({0x30 + k: str(k) for k in range(10)})
_SYMBOL.update(zip(range(0x41, 0x5B), "\u0391\u0392\u03a7\u2206\u0395\u03a6\u0393\u0397\u0399\u03d1\u039a\u039b\u039c\u039d"
                                      "\u039f\u03a0\u0398\u03a1\u03a3\u03a4\u03a5\u03c2\u2126\u039e\u03a8\u0396"))
_SYMBOL.update(zip(range(0x61, 0x7B), "\u03b1\u03b2\u03c7\u03b4\u03b5\u03c6\u03b3\u03b7\u03b9\u03d5\u03ba\u03bb\u00b5\u03bd"
                                      "\u03bf\u03c0\u03b8\u03c1\u03c3\u03c4\u03c5\u03d6\u03c9\u03be\u03c8\u03b6"))
_SYMBOL.update(zip(range(0xA0, 0xF0), "\u20ac\u03d2\u2032\u2264\u2044\u221e\u0192\u2663\u2666\u2665\u2660\u2194\u2190\u2191"
                                      "\u2192\u2193\u00b0\u00b1\u2033\u2265\u00d7\u221d\u2202\u2022\u00f7\u2260\u2261\u2248"
                                      "\u2026\uf8e6\uf8e7\u21b5\u2135\u2111\u211c\u2118\u2297\u2295\u2205\u2229\u222a\u2283"
                                      "\u2287\u2284\u2282\u2286\u2208\u2209\u2220\u2207\uf6da\uf6d9\uf6db\u220f\u221a\u22c5"
                                      "\u00ac\u2227\u2228\u21d4\u21d0\u21d1\u21d2\u21d3\u25ca\u2329\uf8e8\uf8e9\uf8ea\u2211"
                                      "\uf8eb\uf8ec\uf8ed\uf8ee\uf8ef\uf8f0\uf8f1\uf8f2\uf8f3\uf8f4"))
_SYMBOL.update(zip(range(0xF1, 0xFF), "\u232a\u222b\u2320\uf8f5\u2321\uf8f6\uf8f7\uf8f8\uf8f9\uf8fa\uf8fb\uf8fc\uf8fd\uf8fe"))


def _e_symbol(nume: object) -> bool:
    """Fontul Symbol (și copiile lui încorporate, „ABCDEF+Symbol”, „SymbolMT”)."""
    return isinstance(nume, str) and bool(re.fullmatch(r"(?:[A-Z]{6}\+)?Symbol(?:MT)?(?:,.*|-.*)?", str(nume)))


def _semn_de_control(t: str) -> bool:
    """Un cod care iese ca semn de control (U+0000–U+001F, U+007F) nu e literă: pdftotext nu-l scrie (1.7)."""
    return bool(t) and all((ord(c) < 0x20 and c not in "\t\n\f\r") or ord(c) == 0x7F for c in t)


class Font:
    def __init__(self, doc: Document, dic: dict, nr: int | None):
        self.doi_octeti = False
        self.harta: dict[int, str] = {}
        self.baza: dict[int, str] = {}
        sub = doc.rezolva(dic.get("Subtype"))
        enc = doc.rezolva(dic.get("Encoding"))
        self.latimi: dict[int, float] = {}
        self.latime_implicita = 500.0
        if sub == "Type0":
            self.doi_octeti = True
            desc = doc.rezolva(dic.get("DescendantFonts"))
            d0 = doc.rezolva(desc[0]) if isinstance(desc, list) and desc else None
            if isinstance(d0, dict):
                self.latime_implicita = float(doc.rezolva(d0.get("DW")) or 1000)
                w = doc.rezolva(d0.get("W")) or []
                k = 0
                while k < len(w):
                    a = doc.rezolva(w[k])
                    b = doc.rezolva(w[k + 1]) if k + 1 < len(w) else None
                    if isinstance(b, list):
                        for j, x in enumerate(b):
                            x = doc.rezolva(x)
                            if isinstance(x, (int, float)):
                                self.latimi[int(a) + j] = float(x)
                        k += 2
                    elif k + 2 < len(w):
                        c = doc.rezolva(w[k + 2])
                        if isinstance(a, int) and isinstance(b, int) and isinstance(c, (int, float)) and b - a < 70000:
                            for j in range(a, b + 1):
                                self.latimi[j] = float(c)
                        k += 3
                    else:
                        break
        else:
            first = doc.rezolva(dic.get("FirstChar"))
            w = doc.rezolva(dic.get("Widths"))
            if isinstance(first, int) and isinstance(w, list):
                for j, x in enumerate(w):
                    x = doc.rezolva(x)
                    if isinstance(x, (int, float)):
                        self.latimi[first + j] = float(x)
            fd = doc.rezolva(dic.get("FontDescriptor"))
            if isinstance(fd, dict) and isinstance(doc.rezolva(fd.get("MissingWidth")), (int, float)) \
                    and doc.rezolva(fd.get("MissingWidth")):
                self.latime_implicita = float(doc.rezolva(fd.get("MissingWidth")))
            elif self.latimi:
                v = sorted(self.latimi.values())
                self.latime_implicita = v[len(v) // 2]
        if sub != "Type0" and _e_symbol(doc.rezolva(dic.get("BaseFont"))) and (
                enc is None or (isinstance(enc, dict) and enc.get("BaseEncoding") is None)):
            self.baza.update(_SYMBOL)       # 1.7: codificarea proprie a fontului Symbol (Differences o pot schimba)
        if isinstance(enc, dict):
            dif = doc.rezolva(enc.get("Differences")) or []
            cod = 0
            for x in dif:
                if isinstance(x, int):
                    cod = x
                elif isinstance(x, Nume):
                    g = _glifa(str(x))
                    if g is not None:
                        self.baza[cod] = g
                    cod += 1
        tu = dic.get("ToUnicode")
        if isinstance(tu, Ref) and tu.n in doc.fluxuri:
            try:
                self._cmap(doc.flux(tu.n))
            except (PdfNecitit, zlib.error):
                pass

    def _cmap(self, d: bytes) -> None:
        def u16(b: bytes) -> str:
            try:
                return b.decode("utf-16-be")
            except UnicodeDecodeError:
                return ""
        for bloc in re.findall(rb"beginbfchar(.*?)endbfchar", d, re.S):
            hx = re.findall(rb"<([0-9A-Fa-f]*)>", bloc)
            for k in range(0, len(hx) - 1, 2):
                if len(hx[k]) >= 4:
                    self.doi_octeti = self.doi_octeti or len(hx[k]) >= 4
                self.harta[int(hx[k] or b"0", 16)] = u16(bytes.fromhex(hx[k + 1].decode()))
        for bloc in re.findall(rb"beginbfrange(.*?)endbfrange", d, re.S):
            for m in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]*>|\[[^\]]*\])", bloc):
                a, b = int(m.group(1), 16), int(m.group(2), 16)
                if len(m.group(1)) >= 4:
                    self.doi_octeti = True
                dst = m.group(3)
                if dst.startswith(b"["):
                    for k, hx in enumerate(re.findall(rb"<([0-9A-Fa-f]*)>", dst)):
                        self.harta[a + k] = u16(bytes.fromhex(hx.decode()))
                else:
                    baza = bytes.fromhex(dst[1:-1].decode())
                    if b - a > 65535 or not baza:
                        continue
                    for k in range(b - a + 1):
                        v = int.from_bytes(baza, "big") + k
                        self.harta[a + k] = u16(v.to_bytes(len(baza), "big"))

    def coduri(self, s: bytes) -> list[int]:
        if self.doi_octeti:
            return [(s[k] << 8) | s[k + 1] for k in range(0, len(s) - 1, 2)]
        return list(s)

    def latime(self, cod: int) -> float:
        return self.latimi.get(cod, self.latime_implicita)

    def un_cod(self, c: int) -> str:
        if self.doi_octeti:
            return self.harta.get(c, "")
        if c in self.harta:
            return self.harta[c]
        if c in self.baza:
            return self.baza[c]
        return bytes([c & 0xFF]).decode("cp1252", errors="replace")

    def decodeaza(self, s: bytes) -> str:
        out = []
        if self.doi_octeti:
            for k in range(0, len(s) - 1, 2):
                c = (s[k] << 8) | s[k + 1]
                out.append(self.harta.get(c, ""))
            return "".join(out)
        for c in s:
            if c in self.harta:
                out.append(self.harta[c])
            elif c in self.baza:
                out.append(self.baza[c])
            else:
                out.append(bytes([c]).decode("cp1252", errors="replace"))
        return "".join(out)


# ---------------------------------------------------------------- textul paginilor
_IMAGINI_IN_FLUX = re.compile(rb"(?<![A-Za-z])BI\b.*?\bID\b.*?\bEI\b", re.S)
ADANCIME_FORME = 8          # obiecte /Form în obiecte /Form: cel mult atâtea niveluri (și fără cercuri)


def _fonturi(doc: Document, res: dict, cache: dict) -> dict[str, "Font"]:
    """Fonturile unei resurse (pagină sau obiect /Form). Fiecare resursă are numele ei: /F1 din pagină și /F1 dintr-un
    obiect /Form pot fi fonturi diferite (1.6: înainte se amestecau)."""
    rez: dict[str, Font] = {}
    for nume, ref in (doc.rezolva(res.get("Font")) or {}).items() if isinstance(res, dict) else []:
        cheie = ref.n if isinstance(ref, Ref) else None
        if cheie is not None and cheie in cache:
            rez[nume] = cache[cheie]
            continue
        fd = doc.rezolva(ref)
        if isinstance(fd, dict):
            rez[nume] = Font(doc, fd, cheie)
            if cheie is not None:
                cache[cheie] = rez[nume]
    return rez


def _text_pagina(doc: Document, pag: dict) -> str:
    res = doc.rezolva(pag.get("Resources")) or {}
    cont = pag.get("Contents")
    cont_l = doc.rezolva(cont)
    refs = cont_l if isinstance(cont_l, list) else [cont]
    date = b""
    for r in refs:
        if isinstance(r, Ref) and r.n in doc.fluxuri:
            date += doc.flux(r.n) + b"\n"
    bucati: list[list] = []
    # Obiectele /Form (de ex. formulele din Word / MathType) se citesc ACOLO UNDE LE CHEAMĂ pagina (operatorul Do),
    # cu matricea lor și cu fonturile lor (1.6). Înainte (1.5) textul lor se lipea la sfârșitul paginii, așa că
    # variantele cu formule ieșeau goale („a) b) c) d)”) și cele două cititoare nu se potriveau.
    _interpreteaza(_IMAGINI_IN_FLUX.sub(b" ", date), res, doc, [1.0, 0, 0, 1.0, 0, 0], bucati, set(), {})
    return _aseaza(bucati)


def _inm(m, n):
    """Produsul a două matrice PDF [a b c d e f]: m × n."""
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return [a * A + b * C, a * B + b * D, c * A + d * C, c * B + d * D, e * A + f * C + E, e * B + f * D + F]


def _interpreteaza(date: bytes, res: dict, doc: Document, ctm: list, bucati: list[list], in_lucru: set,
                   cache: dict, adanc: int = 0) -> None:
    """Bucăți de text cu locul lor pe pagină (adăugate în `bucati`: [x0, y, x1, mărime, text]); `Do` pe un obiect
    /Form îl citește pe loc, cu matricea lui înmulțită cu cea curentă (ca pdftotext)."""
    fonturi = _fonturi(doc, res, cache)
    stiva: list = []
    font: Font | None = None
    marime, tc, tw, tz, tl, rise = 10.0, 0.0, 0.0, 1.0, 0.0, 0.0
    ctm = list(ctm)
    stari: list = []
    tm = [1.0, 0, 0, 1.0, 0, 0]
    tlm = list(tm)

    def pozitie() -> tuple[float, float, float]:
        m = _inm(_inm([marime * tz, 0, 0, marime, 0, rise], tm), ctm)
        return m[4], m[5], abs(m[3]) or abs(m[1]) or marime

    def arata(s: bytes) -> None:
        nonlocal tm
        coduri = font.coduri(s) if font else list(s)
        for c in coduri:
            text = font.un_cod(c) if font else bytes([c]).decode("cp1252", "replace")
            x, y, h = pozitie()
            w = (font.latime(c) if font else 500.0) / 1000.0
            dx = (w * marime + tc + (tw if c == 32 and not (font and font.doi_octeti) else 0.0)) * tz
            tm = _inm([1, 0, 0, 1, dx, 0], tm)
            x2, _y2, _h = pozitie()
            if text and not _semn_de_control(text):
                bucati.append([x, y, x2, h, text])

    def muta(m) -> None:
        nonlocal tm, tlm
        tlm = m
        tm = list(m)

    def _forma(nume: str) -> None:
        xo = doc.rezolva(res.get("XObject")) if isinstance(res, dict) else None
        ref = xo.get(nume) if isinstance(xo, dict) else None
        x = doc.rezolva(ref)
        if not (isinstance(ref, Ref) and isinstance(x, dict) and x.get("Subtype") == "Form"):
            return                                   # imagine sau lipsă: fără text
        if ref.n in in_lucru or adanc >= ADANCIME_FORME:
            return
        m = doc.rezolva(x.get("Matrix"))
        m = [float(doc.rezolva(v)) for v in m] if isinstance(m, list) and len(m) == 6 else [1.0, 0, 0, 1.0, 0, 0]
        r2 = doc.rezolva(x.get("Resources"))
        if not isinstance(r2, dict):
            r2 = res                                 # fără resurse proprii: le moștenește pe ale celui care-l cheamă
        in_lucru.add(ref.n)
        try:
            _interpreteaza(_IMAGINI_IN_FLUX.sub(b" ", doc.flux(ref.n)), r2, doc, _inm(m, ctm), bucati, in_lucru,
                           cache, adanc + 1)
        finally:
            in_lucru.discard(ref.n)

    for tok, _poz in jetoane(date):
        if not isinstance(tok, Op) or tok in ("[", "]", "<<", ">>"):
            if tok == "[":
                stiva.append("[")
            elif tok == "]":
                k = len(stiva) - 1
                while k >= 0 and not (type(stiva[k]) is str and stiva[k] == "["):
                    k -= 1
                lista = stiva[k + 1:] if k >= 0 else []
                del stiva[max(k, 0):]
                stiva.append(lista)
            else:
                stiva.append(tok)
            continue
        op = str(tok)
        nr = [v for v in stiva if isinstance(v, (int, float)) and not isinstance(v, bool)]
        try:
            if op == "Tf" and len(stiva) >= 2:
                font = fonturi.get(str(stiva[-2]))
                if isinstance(stiva[-1], (int, float)):
                    marime = float(stiva[-1])
            elif op == "Tj" and stiva and isinstance(stiva[-1], (bytes, Sir)):
                arata(stiva[-1])
            elif op in ("'", '"') and stiva and isinstance(stiva[-1], (bytes, Sir)):
                if op == '"' and len(nr) >= 2:
                    tw, tc = float(nr[-2]), float(nr[-1])
                muta(_inm([1, 0, 0, 1, 0, -tl], tlm))
                arata(stiva[-1])
            elif op == "TJ" and stiva and isinstance(stiva[-1], list):
                for el in stiva[-1]:
                    if isinstance(el, (bytes, Sir)):
                        arata(el)
                    elif isinstance(el, (int, float)):
                        tm = _inm([1, 0, 0, 1, -float(el) / 1000.0 * marime * tz, 0], tm)
            elif op in ("Td", "TD") and len(nr) >= 2:
                tx, ty = float(nr[-2]), float(nr[-1])
                if op == "TD":
                    tl = -ty
                muta(_inm([1, 0, 0, 1, tx, ty], tlm))
            elif op == "T*":
                muta(_inm([1, 0, 0, 1, 0, -tl], tlm))
            elif op == "Tm" and len(nr) >= 6:
                muta([float(v) for v in nr[-6:]])
            elif op == "BT":
                muta([1.0, 0, 0, 1.0, 0, 0])
            elif op == "TL" and nr:
                tl = float(nr[-1])
            elif op == "Tc" and nr:
                tc = float(nr[-1])
            elif op == "Tw" and nr:
                tw = float(nr[-1])
            elif op == "Tz" and nr:
                tz = float(nr[-1]) / 100.0
            elif op == "Ts" and nr:
                rise = float(nr[-1])
            elif op == "cm" and len(nr) >= 6:
                ctm = _inm([float(v) for v in nr[-6:]], ctm)
            elif op == "q":
                stari.append(list(ctm))
            elif op == "Q":
                if stari:
                    ctm = stari.pop()
            elif op == "Do" and stiva and isinstance(stiva[-1], Nume):
                _forma(str(stiva[-1]))
        except (TypeError, ValueError, IndexError, PdfNecitit, zlib.error):
            pass
        stiva.clear()


def _acelasi_rand(y_r: float, h_r: float, y: float, h: float) -> bool:
    """Două bucăți sunt pe același rând dacă înălțimile lor ([y, y + h]) se suprapun pe cel puțin jumătate din cea
    mai mică. La litere de aceeași mărime e regula de dinainte (linia de bază la cel mult o jumătate de literă);
    în plus, un exponent mic și ridicat (x², ca în Word) rămâne pe rândul lui, nu urcă pe un rând separat (1.6).
    O fracție (numărătorul cu o literă întreagă mai sus) rămâne pe rândul ei, ca la pdftotext."""
    h_r, h = max(h_r, 1.0), max(h, 1.0)
    supra = min(y_r + h_r, y + h) - max(y_r, y)
    return supra >= 0.5 * min(h_r, h)


def _aseaza(bucati: list[list]) -> str:
    """Literele (cu locul lor) → rânduri (`_acelasi_rand`); în rând, de la stânga la dreapta; un spațiu unde golul
    e mai mare de 0,15 din mărimea literei."""
    if not bucati:
        return ""
    bucati.sort(key=lambda b: (-round(b[1], 1), b[0]))
    randuri: list[list] = []
    for b in bucati:
        for r in randuri[-6:]:
            if _acelasi_rand(r[0], r[1], b[1], b[3]):
                r[2].append(b)
                if b[3] > r[1]:                 # rândul se ține după litera cea mai mare din el
                    r[0], r[1] = b[1], b[3]
                break
        else:
            randuri.append([b[1], b[3], [b]])
    randuri.sort(key=lambda r: -r[0])
    linii = []
    for _y, _h, bs in randuri:
        bs.sort(key=lambda b: b[0])
        t = ""
        x_ultim = None
        for b in bs:
            if b[4].isspace():
                if t and not t.endswith(" "):
                    t += " "
                x_ultim = b[2] if x_ultim is None else max(x_ultim, b[2])
                continue
            if x_ultim is not None and b[0] - x_ultim > 0.15 * b[3] and t and not t.endswith(" "):
                t += " "
            t += b[4]
            x_ultim = b[2] if x_ultim is None else max(x_ultim, b[2])
        if t.strip():
            linii.append(t.strip())
    return "\n".join(linii)


def citeste_pdf(cale: Path) -> str:
    d = cale.read_bytes()
    if not d.startswith(b"%PDF"):
        raise PdfNecitit("nu e PDF")
    doc = Document(d)
    pagini = doc.pagini()
    if not pagini:
        raise PdfNecitit("nicio pagină găsită")
    return "\f".join(_text_pagina(doc, p) for p in pagini)


def text_pdf(cale: Path, extractor: str = "auto") -> tuple[str, str]:
    """Întoarce (text, numele extractorului folosit). `extractor`: auto | pdftotext | pypdf | propriu."""
    incercari = ["pdftotext", "pypdf", "propriu"] if extractor == "auto" else [extractor]
    erori = []
    for e in incercari:
        try:
            if e == "pdftotext":
                exe = shutil.which("pdftotext")
                if not exe:
                    erori.append("pdftotext: lipsește")
                    continue
                r = subprocess.run([exe, "-layout", "-enc", "UTF-8", str(cale), "-"], capture_output=True,
                                   timeout=120)
                if r.returncode != 0:
                    erori.append(f"pdftotext: cod {r.returncode}")
                    continue
                return r.stdout.decode("utf-8", errors="replace"), "pdftotext"
            if e == "pypdf":
                try:
                    import pypdf  # type: ignore
                except ImportError:
                    erori.append("pypdf: lipsește")
                    continue
                cit = pypdf.PdfReader(str(cale))
                return "\f".join((p.extract_text() or "") for p in cit.pages), f"pypdf {pypdf.__version__}"
            if e == "propriu":
                return citeste_pdf(cale), "propriu"
        except PdfNecitit as ex:
            erori.append(f"{e}: {ex}")
        except Exception as ex:  # noqa: BLE001 — orice altă eroare: încercăm următorul
            erori.append(f"{e}: {type(ex).__name__}: {ex}")
    raise PdfNecitit("; ".join(erori))


if __name__ == "__main__":
    for _flux in (sys.stdout, sys.stderr):           # 1.11: UTF-8 și pe Windows (ca comun.iesire_utf8)
        try:
            _flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass
    ex = sys.argv[2] if len(sys.argv) > 2 else "auto"
    t, cine = text_pdf(Path(sys.argv[1]), ex)
    sys.stdout.write(t)
    sys.stderr.write(f"[extractor: {cine}]\n")
