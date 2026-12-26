"""Testele programelor R4. Rulează de la zero, doar cu Python standard (+ numpy pentru scurgeri):

    python -m unittest test_r4 -v

Textele din teste sunt **probe de tăiere făcute de mână** („Enunț de probă …”, „alfa / beta …”), nu itemi de examen:
nu intră nicăieri în afară de aceste teste. Subiectele adevărate nu sunt în hub.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aduce  # noqa: E402
import construieste as cz  # noqa: E402
import noteaza  # noqa: E402
import pdftext  # noqa: E402
from comun import cheie_pereche, clasifica, sha256_fisier  # noqa: E402


def pdf_simplu(randuri: list[str], cu_tounicode: bool = True, flux_extra: bytes = b"", cu_pua: bool = False) -> bytes:
    """Un PDF de o pagină, scris de mână: font simplu, codurile 1–5 duse prin /ToUnicode la ă â î ș ț. Cu `cu_pua`
    (1.9), codul 6 („°” în rânduri) e dus prin /ToUnicode la U+F0B0, cum scrie Word semnul Symbol „°”."""
    speciale = {"ă": 1, "â": 2, "î": 3, "ș": 4, "ț": 5}
    if cu_pua:
        speciale["°"] = 6

    def cod(s: str) -> bytes:
        out = bytearray()
        for ch in s:
            if ch in speciale:
                out.append(speciale[ch])
            else:
                out += ch.encode("cp1252")
        return bytes(out).replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")

    flux = b"BT /F1 11 Tf 50 800 Td 14 TL\n"
    for k, r in enumerate(randuri):
        flux += (b"T* " if k else b"") + b"(" + cod(r) + b") Tj\n"
    flux += b"ET\n" + flux_extra
    comp = zlib.compress(flux)
    cmap = (b"/CIDInit /ProcSet findresource begin 12 dict begin begincmap\n1 begincodespacerange <00> <FF> "
            b"endcodespacerange\n" + (b"6" if cu_pua else b"5") + b" beginbfchar\n<01> <0103>\n<02> <00E2>\n<03> <00EE>\n"
            b"<04> <0219>\n<05> <021B>\n" + (b"<06> <F0B0>\n" if cu_pua else b"") +
            b"endbfchar\nendcmap CMapName currentdict /CMap defineresource pop end end\n")
    ob = [b"<< /Type /Catalog /Pages 2 0 R >>",
          b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
          b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
          b"/Resources << /Font << /F1 5 0 R /F2 5 0 R >> >> >>",
          b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(comp) + comp + b"\nendstream",
          b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding"
          + (b" /ToUnicode 6 0 R" if cu_tounicode else b"") + b" >>",
          b"<< /Length %d >>\nstream\n" % len(cmap) + cmap + b"endstream"]
    out = bytearray(b"%PDF-1.4\n")
    poz = []
    for i, o in enumerate(ob, 1):
        poz.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(ob) + 1)
    for p in poz:
        out += b"%010d 00000 n \n" % p
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(ob) + 1, x)
    return bytes(out)


SUBIECT_MAT = ["Probă scrisă de probă", "SUBIECTUL I", "Încercuiește litera corespunzătoare răspunsului corect.",
               "5p 1. Enunț de probă numărul unu, pentru cititor.", "a) alfa b) beta c) gama d) delta",
               "5p 2. Enunț de probă numărul doi, tot pentru cititor.", "a) 10 b) 20 c) 30 d) 40",
               "5p 3. Enunț de probă trei, cu variante goale.", "a) b) c) d)",
               "SUBIECTUL al II-lea", "5p 1. Enunț de probă din partea a doua.", "a) unu b) doi c) trei d) patru",
               "SUBIECTUL al III-lea", "1. Scrie rezolvarea completă.", "Pagina 1 din 3"]
BAREM_MAT = ["SUBIECTUL I", "1. c) 5p", "2. a) 5p", "3. b) 5p", "SUBIECTUL al II-lea", "1. d) 5p",
             "SUBIECTUL al III-lea", "1. ceva 2p"]


class TestPdf(unittest.TestCase):
    def test_citeste_pdf_propriu(self):
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_simplu(["Primul rând: ă â î ș ț.", "a) alfa b) beta"]))
            t, cine = pdftext.text_pdf(c, "propriu")
            self.assertEqual(cine, "propriu")
            self.assertIn("Primul rând: ă â î ș ț.", t)
            self.assertIn("a) alfa b) beta", t)

    def test_litera_pusa_in_gol_cu_alt_font(self):
        # ca LibreOffice / Word: „Educa” + gol + „iei” cu primul font, apoi „ț” pus în gol cu al doilea font
        extra = b"BT /F1 11 Tf 1 0 0 1 50 700 Tm [(Educa) -400 (iei)] TJ 1 0 0 1 78 700 Tm /F2 11 Tf <05> Tj ET\n"
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_simplu(["Rândul de sus."], flux_extra=extra))
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertEqual(t.split("\n"), ["Rândul de sus.", "Educației"])

    def test_fara_tounicode_cade_pe_cp1252(self):
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_simplu(["Text simplu (cu paranteze)."], cu_tounicode=False))
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertIn("Text simplu (cu paranteze).", t)

    def test_rc4(self):
        cheie = b"\x01\x02\x03\x04\x05"
        self.assertEqual(pdftext.rc4(cheie, pdftext.rc4(cheie, b"text de proba")), b"text de proba")

    @unittest.skipUnless(shutil.which("qpdf"), "qpdf lipsește (proba de criptare se face doar unde există)")
    def test_criptat_rc4_si_flux_de_obiecte(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.pdf", Path(d) / "b.pdf"
            a.write_bytes(pdf_simplu(["Rând criptat: ș ț."]))
            r = subprocess.run(["qpdf", "--allow-weak-crypto", "--object-streams=generate", "--encrypt", "", "x",
                                "128", "--use-aes=n", "--", str(a), str(b)], capture_output=True)
            if r.returncode != 0:
                self.skipTest("qpdf nu a putut cripta")
            t, _ = pdftext.text_pdf(b, "propriu")
            self.assertIn("Rând criptat: ș ț.", t)


class TestTaiere(unittest.TestCase):
    def test_variante(self):
        r = cz.taie_variante("Enunț de probă, destul de lung. a) alfa b) beta c) gama d) delta\n")
        self.assertEqual(r, ("Enunț de probă, destul de lung.", ["alfa", "beta", "gama", "delta"]))
        self.assertEqual(cz.taie_variante("Enunț de probă fără variante."), "fără variante a)–d)")
        self.assertEqual(cz.taie_variante("Enunț de probă lung. a) b) c) d)"),
                         "variantă goală (probabil formulă sau desen)")
        self.assertEqual(cz.taie_variante("Enunț de probă lung. a) x b) y c) x d) y"), "variante identice după tăiere")

    def test_sectiuni_si_barem(self):
        text = cz.curata("\n".join(BAREM_MAT))
        s = cz.sectiuni(text)
        self.assertEqual(sorted(s), ["I", "II", "III"])
        self.assertEqual(cz.litera_din_barem(s["I"], 1), "c")
        self.assertEqual(cz.litera_din_barem(s["II"], 1), "d")
        self.assertIsNone(cz.litera_din_barem(s["I"], 9))

    def test_subsol_scos(self):
        self.assertNotIn("Pagina 1 din 3", cz.curata("\n".join(SUBIECT_MAT)))


class TestClasificare(unittest.TestCase):
    def test_nume(self):
        u = "https://subiecte.edu.ro/2025/evaluarenationala/Subiecte_si_bareme/"
        c = clasifica(u + "ENVIII_Matematica_2025_bar_02_LRO.pdf", "ENVIII_Matematica_2025_bar_02_LRO.pdf")
        self.assertEqual(c, {"examen": "EN", "proba": "matematica", "sesiune": "examen", "fel": "barem", "an": 2025})
        self.assertIsNone(clasifica(u + "ENVIII_Matematica_2025_bar_02_LMA.pdf", "ENVIII_Matematica_2025_bar_02_LMA.pdf"))
        self.assertIsNone(clasifica(u + "ENVIII_Limba_materna_maghiara_2025.pdf", "ENVIII_Limba_materna_maghiara_2025.pdf"))
        b = "https://subiecte.edu.ro/2025/bacalaureat/Subiecte_si_bareme/"
        c = clasifica(b + "E_a_romana_real_tehn_2025_var_04.pdf", "E_a_romana_real_tehn_2025_var_04.pdf")
        self.assertEqual((c["examen"], c["proba"], c["fel"]), ("BAC", "romana", "subiect"))
        self.assertIsNone(clasifica(b + "E_d_fizica_2025_var_01.pdf", "E_d_fizica_2025_var_01.pdf"))
        self.assertIsNone(clasifica("https://subiecte.edu.ro/2025/evaluarenationala4/x.pdf", "Matematica_EN_IV.pdf"))

    def test_data_publicarii_si_sesiunea(self):
        import scurgeri
        u = "https://subiecte.edu.ro/2024/evaluarenationala/modeledesubiecte/"
        c = clasifica(u + "ENVIII_Matematica_2024_Model_LRO.pdf", "ENVIII_Matematica_2024_Model_LRO.pdf")
        self.assertEqual(c["sesiune"], "model")
        self.assertEqual(scurgeri.data_publicarii(2024, "model"), date(2023, 10, 1))      # înainte de apr 2024: iese
        self.assertEqual(scurgeri.data_publicarii(2024, "simulare"), date(2024, 3, 1))     # iese
        self.assertEqual(scurgeri.data_publicarii(2024, "examen"), date(2024, 6, 1))       # rămâne
        s = clasifica("https://subiecte.edu.ro/2026/simulare/simulare_bac_XII/E_c_matematica_M_st-nat_2026_var_01_LRO.pdf",
                      "E_c_matematica_M_st-nat_2026_var_01_LRO.pdf")
        self.assertEqual((s["examen"], s["sesiune"], s["proba"], s["an"]), ("BAC", "simulare", "matematica", 2026))

    def test_pereche(self):
        self.assertEqual(cheie_pereche("E_c_matematica_M_mate-info_2025_var_02_LRO.pdf"),
                         cheie_pereche("E_c_matematica_M_mate-info_2025_bar_02_LRO.pdf"))
        self.assertNotEqual(cheie_pereche("ENVIII_Matematica_2025_Test_02_LRO.pdf"),
                            cheie_pereche("ENVIII_Matematica_2025_Test_03_LRO.pdf"))

    def test_legaturi(self):
        html = '<a href="Subiecte/ENVIII_Matematica_2025_bar_02_LRO.pdf">Barem</a> <a href="../alt/">x</a>'
        leg, _ = aduce.legaturi_din(html, "https://subiecte.edu.ro/2025/evaluarenationala/")
        self.assertIn(("https://subiecte.edu.ro/2025/evaluarenationala/Subiecte/ENVIII_Matematica_2025_bar_02_LRO.pdf",
                       "Barem"), leg)
        self.assertTrue(aduce.sub_prefix("http://www.subiecte.edu.ro/2025/a/", "https://subiecte.edu.ro/2025/"))
        self.assertFalse(aduce.sub_prefix("https://subiecte.edu.ro/2024/a/", "https://subiecte.edu.ro/2025/"))


class TestCapLaCap(unittest.TestCase):
    def test_construieste_scurgeri_noteaza(self):
        import numpy as np
        import scurgeri
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            (dest / "fisiere").mkdir()
            fis = []
            for nume, rand, fel in (("ENVIII_Matematica_2025_Test_01_LRO.pdf", SUBIECT_MAT, "subiect"),
                                    ("ENVIII_Matematica_2025_bar_01_LRO.pdf", BAREM_MAT, "barem")):
                c = dest / "fisiere" / nume
                c.write_bytes(pdf_simplu(rand))
                fis.append({"url": "https://subiecte.edu.ro/2025/evaluarenationala/" + nume, "nume": nume,
                            "examen": "EN", "proba": "matematica", "sesiune": "examen", "fel": fel, "an": 2025,
                            "octeti": c.stat().st_size, "sha256": sha256_fisier(c),
                            "fisier_local": "fisiere/" + nume})
            (dest / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")
            r = cz.construieste(dest, "propriu")
            self.assertEqual(r["itemi_pe_parte"], {"R4-EN-MAT": 3})
            itemi = [json.loads(x) for x in (dest / "itemi_r4.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(itemi), 12)
            g1 = [x for x in itemi if x["grup"].endswith("sI-01")]
            self.assertEqual([x["corect"] for x in g1], [False, False, True, False])
            self.assertEqual(g1[2]["raspuns"], " gama")
            self.assertTrue(g1[0]["prompt"].startswith("Întrebare: Enunț de probă numărul unu"))
            motive = r["fisiere"][0]["motive"]
            self.assertEqual(motive.get("variantă goală (probabil formulă sau desen)"), 1)
            # scurgeri: o bucată din itemul 2 „găsită” → doar el iese
            grup2 = [x for x in itemi if x["grup"].endswith("sI-02")]
            intr, _p, _m = scurgeri.texte_examen(itemi)
            amp = scurgeri.amprente(scurgeri.normal(intr[grup2[0]["grup"]]))[:1]
            j = scurgeri.judeca(itemi, np.asarray(amp, dtype=np.uint64), date(2024, 4, 30))
            self.assertEqual(j["excluse"], [grup2[0]["grup"]])
            self.assertEqual(j["potriviri_ramase_in_ce_se_noteaza"], 0)
            j2 = scurgeri.judeca(itemi, np.zeros(0, np.uint64), date(2025, 7, 1))
            self.assertEqual(len(j2["excluse"]), 3)                 # publicat înainte de sursă → tot anul iese
            # notarea: modelul „preferă” varianta corectă la toate
            biti = {}
            for x in itemi:
                o = len(x["raspuns"].encode("utf-8"))
                biti[x["id"]] = {"id": x["id"], "biti": o * (1.0 if x["corect"] else 2.0), "octeti": o}
            n = noteaza.noteaza(itemi, biti, set(j["excluse"]))
            self.assertEqual(n["R4-EN-MAT"]["n"], 2)
            self.assertEqual(n["R4-EN-MAT"]["acc_norm"], 1.0)
            self.assertEqual(n["R4-EN"]["sansa"], 0.25)
            with self.assertRaises(SystemExit):
                noteaza.noteaza(itemi, {k: v for k, v in list(biti.items())[1:]}, set())


class _Server:
    """Un server local (127.0.0.1), pornit doar în teste: robots.txt, o pagină de an și fișiere de probă."""

    def __init__(self, rute: dict, tls=None):
        import http.server
        import threading
        rute_ = rute
        self.cereri: list[str] = []
        cereri_ = self.cereri

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                cereri_.append(self.path)
                r = rute_.get(self.path)
                if r is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                cod, antete, corp = r
                self.send_response(cod)
                for k, v in antete.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(corp)))
                self.end_headers()
                self.wfile.write(corp)

            def log_message(self, *a):
                pass

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        self.baza = f"http://127.0.0.1:{self.port}"
        if tls is not None:                     # 1.12: același server, pe https, cu un certificat de probă
            self.srv.socket = tls.wrap_socket(self.srv.socket, server_side=True)
            self.srv.handle_error = lambda *a: None     # `--lant` închide după strângerea de mână: fără zgomot
            self.baza = f"https://127.0.0.1:{self.port}"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def opreste(self):
        self.srv.shutdown()
        self.srv.server_close()


def _ruleaza_aduce(dest: Path, baza: str, *extra: str) -> subprocess.CompletedProcess:
    # 1.11: ieșirea copilului se citește în UTF-8 (pe Windows `text=True` ar citi-o în cp1252)
    return subprocess.run([sys.executable, "-I", str(Path(aduce.__file__)), "--dest", str(dest), "--ani", "2025",
                           "--baza", baza, "--pauza", "0", *extra], capture_output=True, encoding="utf-8", timeout=120)


# 1.11 (centrul, 25 dec 23:09; S245 pe Windows): consola / țeava Windows scrie în cp1252, iar `-I` ignoră PYTHONUTF8 și
# PYTHONIOENCODING. Ca s-o vedem și pe Linux, copilul își pune singur ieșirile în cp1252 strict (stderr cu
# backslashreplace, ca Python pe Windows) și abia apoi pornește programul, cu `-I`, exact ca pe workstation.
_CP1252 = ("import io, runpy, sys\n"
           "sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='cp1252', errors='strict', line_buffering=True)\n"
           "sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='cp1252', errors='backslashreplace',"
           " line_buffering=True)\n"
           "sys.argv = sys.argv[1:]\n"
           "runpy.run_path(sys.argv[0], run_name='__main__')\n")


def _ruleaza_cp1252(program: Path, *argumente: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-c", _CP1252, str(program), *argumente],
                          capture_output=True, timeout=120)


class TestPaze(unittest.TestCase):
    """Cele trei îndreptări ale centrului (23 dec 20:22): redirecționări, plafoane, numele .zip; pauza ≥ 2 s."""

    def test_redirectionare_spre_alta_gazda_refuzata(self):
        pdf = b"%PDF-1.4 proba"
        s = _Server({"/x.pdf": (200, {}, pdf),
                     "/aici.pdf": (302, {"Location": "/x.pdf"}, b""),
                     "/afara.pdf": (302, {"Location": "http://localhost:1/x.pdf"}, b"")})
        try:
            jur = []
            c = aduce.Client(0, s.baza, jurnal=jur.append)
            c.pauza = 0                                   # doar în test: fără așteptare
            self.assertEqual(c.ia(s.baza + "/aici.pdf"), pdf)        # aceeași gazdă: se urmează
            with self.assertRaises(aduce.RedirectionareRefuzata):
                c.ia(s.baza + "/afara.pdf")
            self.assertTrue(any("redirecționare refuzată" in j and "localhost:1" in j for j in jur))
            with self.assertRaises(aduce.RedirectionareRefuzata):
                c.ia("http://localhost:1/x.pdf")                     # nici cerută direct
            # cap la cap: robots.txt redirecționat afară → oprire, nimic descărcat
            s2 = _Server({"/robots.txt": (301, {"Location": "http://localhost:1/robots.txt"}, b"")})
            try:
                with tempfile.TemporaryDirectory() as d:
                    r = _ruleaza_aduce(Path(d), s2.baza)
                    self.assertNotEqual(r.returncode, 0)
                    self.assertIn("OPRIT: robots.txt nu se poate citi (RedirectionareRefuzata", r.stderr)
                    self.assertFalse((Path(d) / "MANIFEST_R4_SURSE.json").exists())
            finally:
                s2.opreste()
        finally:
            s.opreste()
        self.assertEqual(aduce.Client(0.5).pauza, 2.0)               # pauza: niciodată sub 2 s

    def test_plafoane_pe_fisier_si_total(self):
        import io as _io
        import zipfile as _zf
        mare = b"%PDF-1.4 " + b"x" * 3000
        mic1, mic2 = b"%PDF-1.4 " + b"a" * 600, b"%PDF-1.4 " + b"b" * 600
        zb = _io.BytesIO()
        with _zf.ZipFile(zb, "w") as z:
            z.writestr("Bac 2025/E_c_matematica_M_mate-info_2025_var_01_LRO.pdf", mic1)
        nume_zip = "Bac 2025 (matematică) ș#&.zip"
        import urllib.parse as up
        pagina = ('<a href="ENVIII_Matematica_2025_Test_01_LRO.pdf">1</a>'
                  '<a href="ENVIII_Matematica_2025_Test_02_LRO.pdf">2</a>'
                  '<a href="ENVIII_Matematica_2025_Test_03_LRO.pdf">3</a>'
                  f'<a href="{up.quote(nume_zip)}">zip</a>').encode()
        rute = {"/robots.txt": (200, {}, b"User-agent: *\nAllow: /\n"),
                "/2025/": (200, {"Content-Type": "text/html"}, pagina),
                "/2025/ENVIII_Matematica_2025_Test_01_LRO.pdf": (200, {}, mare),
                "/2025/ENVIII_Matematica_2025_Test_02_LRO.pdf": (200, {}, mic1),
                "/2025/ENVIII_Matematica_2025_Test_03_LRO.pdf": (200, {}, mic2),
                "/2025/" + up.quote(nume_zip): (200, {}, zb.getvalue())}
        s = _Server(rute)
        try:
            # (a) plafonul pe fișier: cel mare e sărit, celelalte vin; numele .zip curățat ca la PDF
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza, "--max-fisier-mb", str(2000 / aduce.MB))
                self.assertEqual(r.returncode, 0, r.stderr)
                man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                self.assertIsNone(man["oprit"])
                self.assertTrue(any("PreaMare" in j and "Test_01" in j for j in man["jurnal"]))
                self.assertEqual(len(man["fisiere"]), 3)                  # Test_02, Test_03, membrul din zip
                zipuri = [x.name for x in (Path(d) / "fisiere" / "zip").iterdir()]
                self.assertEqual(len(zipuri), 1)
                self.assertRegex(zipuri[0], r"^[0-9a-f]{16}_[A-Za-z0-9_.-]+\.zip$")
            # (b) plafonul total: oprire curată, manifest scris, codul 2
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza, "--max-total-mb", str(1500 / aduce.MB))
                self.assertEqual(r.returncode, 2, r.stderr)
                man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                self.assertIn("plafonul total", man["oprit"])
                self.assertLessEqual(man["octeti_scrisi"], 1500)
                self.assertLessEqual(man["octeti_descarcati"], 1500)
                scrise = sum(f.stat().st_size for f in (Path(d) / "fisiere").rglob("*") if f.is_file())
                self.assertLessEqual(scrise, 1500)
                self.assertIn("OPRIT CURAT", r.stdout)
        finally:
            s.opreste()


class TestViteza(unittest.TestCase):
    """Limita de viteză a centrului (23 dec 22:02): media pe un răspuns nu trece de `--viteza-max-kb`."""

    class _Rasp:
        def __init__(self, n):
            self.date, self.poz, self.headers = b"z" * n, 0, {}

        def read(self, k):
            b = self.date[self.poz:self.poz + k]
            self.poz += len(b)
            return b

    def test_media_sub_limita_cu_ceas_falsificat(self):
        t = [0.0]
        c = aduce.Client(0, max_fisier=50 * aduce.MB, viteza_max_kb=250,
                         ceas=lambda: t[0], dormi=lambda s: t.__setitem__(0, t[0] + s))
        r = self._Rasp(1_000_000)
        puncte = []
        citeste_orig = r.read

        def read(k):
            b = citeste_orig(k)
            puncte.append((r.poz, t[0]))
            return b
        r.read = read
        self.assertEqual(len(c._citeste(r, "u")), 1_000_000)
        self.assertGreaterEqual(t[0], 4.0 - 1e-9)                    # 1 MB la 250 kB/s = cel puțin 4 s
        self.assertLessEqual(c.bucata, 64 * 1024)
        # după somnul fiecărei bucăți (= momentul citirii următoare), media de până atunci ≤ limita
        for (n, _), (_, timp) in zip(puncte, puncte[1:]):
            self.assertLessEqual(n / timp, 250_000 * 1.0001)

    def test_pe_server_local_si_implicit(self):
        corp = b"%PDF-1.4 " + b"v" * 15_000
        s = _Server({"/v.pdf": (200, {}, corp)})
        try:
            c = aduce.Client(0, s.baza, viteza_max_kb=10)
            c.pauza = 0
            import time as _t
            t0 = _t.monotonic()
            self.assertEqual(c.ia(s.baza + "/v.pdf"), corp)
            self.assertGreaterEqual(_t.monotonic() - t0, 1.4)       # 15 kB la 10 kB/s ≈ 1,5 s
        finally:
            s.opreste()
        self.assertEqual(aduce.Client(2).viteza, 250_000)            # implicit 250 kB/s
        with self.assertRaises(ValueError):
            aduce.Client(2, viteza_max_kb=0)


class TestRobotsLipsa(unittest.TestCase):
    """Hotărârea lui Adrian (23 dec 23:09): robots.txt 404 / 410 = fără restricții; orice altceva rămâne oprire."""

    PDF = b"%PDF-1.4 proba robots"
    PAGINA = b'<a href="ENVIII_Matematica_2025_Test_01_LRO.pdf">1</a>'

    def _rute(self, robots=None):
        rute = {"/2025/": (200, {"Content-Type": "text/html"}, self.PAGINA),
                "/2025/ENVIII_Matematica_2025_Test_01_LRO.pdf": (200, {}, self.PDF)}
        if robots is not None:
            rute["/robots.txt"] = robots
        return rute

    def test_404_si_410_continua(self):
        for cod, robots in ((404, None), (410, (410, {}, b""))):    # fără rută: serverul de probă dă 404
            s = _Server(self._rute(robots))
            try:
                with tempfile.TemporaryDirectory() as d:
                    r = _ruleaza_aduce(Path(d), s.baza)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                    asteptat = f"lipsește ({cod}): fără restricții, hotărârea lui Adrian 23 dec 23:09"
                    self.assertEqual(man["robots"], asteptat)
                    self.assertIn(f"robots.txt {asteptat}", man["jurnal"])
                    self.assertEqual(len(man["fisiere"]), 1)
                    self.assertEqual(man["fisiere"][0]["sha256"], hashlib.sha256(self.PDF).hexdigest())
            finally:
                s.opreste()

    def test_500_oprit_si_interdictia_oprita(self):
        for robots, mesaj in (((500, {}, b"eroare"), "OPRIT: robots.txt nu se poate citi (HTTP 500)"),
                              ((403, {}, b""), "OPRIT: robots.txt nu se poate citi (HTTP 403)"),
                              ((200, {}, b"User-agent: *\nDisallow: /\n"), "OPRIT: robots.txt nu dă voie")):
            s = _Server(self._rute(robots))
            try:
                with tempfile.TemporaryDirectory() as d:
                    r = _ruleaza_aduce(Path(d), s.baza)
                    self.assertNotEqual(r.returncode, 0)
                    self.assertIn(mesaj, r.stderr)
                    self.assertFalse((Path(d) / "MANIFEST_R4_SURSE.json").exists())
                    self.assertEqual(list((Path(d) / "fisiere").iterdir()), [])     # nimic descărcat
            finally:
                s.opreste()

    def test_robots_citit_scris_in_manifest(self):
        s = _Server(self._rute((200, {}, b"User-agent: *\nAllow: /\n")))
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza)
                self.assertEqual(r.returncode, 0, r.stderr)
                man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                self.assertEqual(man["robots"], "citit (23 caractere)")
        finally:
            s.opreste()


class TestHarta(unittest.TestCase):
    """Centrul, 24 dec 00:12: rularea de pe TUF a adus 0 fișiere; modul `--harta` culege doar adresele și textele
    legăturilor (pornirea, paginile anilor, primul nivel), fără să descarce vreun fișier."""

    HTML = {"Content-Type": "text/html; charset=utf-8"}

    def test_base_href_si_meta_refresh(self):
        html = ('<html><head><title> Subiecte  2025 </title><base href="/2025/Subiecte/">'
                '<meta http-equiv="refresh" content="0; url=\'/2025/nou/\'"></head>'
                '<a href="E_a_romana_2025_bar_01_LRO.pdf">Barem</a><a href="mailto:x@y">m</a></html>')
        a = aduce.analiza(html, "https://subiecte.edu.ro/2025/")
        self.assertEqual(a["base"], "/2025/Subiecte/")
        self.assertEqual(a["titlu"], "Subiecte 2025")
        self.assertEqual(a["refresh"], "/2025/nou/")
        urls = {x["url"]: x for x in a["legaturi"]}
        self.assertIn("https://subiecte.edu.ro/2025/Subiecte/E_a_romana_2025_bar_01_LRO.pdf", urls)  # după <base>
        self.assertEqual(urls["https://subiecte.edu.ro/2025/Subiecte/E_a_romana_2025_bar_01_LRO.pdf"]["href"],
                         "E_a_romana_2025_bar_01_LRO.pdf")
        self.assertIn("https://subiecte.edu.ro/2025/nou/", urls)
        self.assertFalse(any(u.startswith("mailto:") for u in urls))

    def _rute(self):
        h = self.HTML
        return {
            "/": (200, h, b'<title>Acasa</title><a href="/2025/">Anul 2025</a> <a href="/despre">Despre</a> '
                          b'<a href="x.pdf">Un PDF</a> <a href="http://alta.example/2025/Bac.zip">Alt site</a> '
                          b'<a href="/fisier_fara_extensie">Descarca</a>'),
            "/2025/": (200, h, b'<a href="evaluarenationala/">EN VIII</a> <a href="/despre">Despre</a> '
                               b'<a href="ENVIII_Matematica_2025_Test_01_LRO.pdf">Test 1</a>'),
            "/2025/evaluarenationala/": (200, h, b'<a href="Subiecte/A.zip">Arhiva</a> <a href="adanc/">Mai jos</a>'),
            "/2025/evaluarenationala/adanc/": (200, h, b'<a href="B.pdf">B</a>'),
            "/despre": (200, h, b"<p>despre</p>"),
            "/fisier_fara_extensie": (200, {"Content-Type": "application/pdf"}, b"%PDF" + b"0" * 50000),
            "/x.pdf": (200, {}, b"%PDF-1.4"),
            "/2025/ENVIII_Matematica_2025_Test_01_LRO.pdf": (200, {}, b"%PDF-1.4"),
        }

    def test_harta_fara_fisiere(self):
        for adancime in ("1", "2"):
            s = _Server(self._rute())
            try:
                with tempfile.TemporaryDirectory() as d:
                    r = _ruleaza_aduce(Path(d), s.baza, "--harta", "--adancime", adancime)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    h = json.loads((Path(d) / "HARTA_R4.json").read_text(encoding="utf-8"))
                    self.assertFalse((Path(d) / "fisiere").exists())
                    self.assertFalse(any(c.endswith((".pdf", ".zip")) for c in s.cereri), s.cereri)   # niciun fișier
                    pag = {p["url"].replace(s.baza, ""): p for p in h["pagini"]}
                    self.assertEqual(pag["/"]["titlu"], "Acasa")
                    self.assertTrue(pag["/fisier_fara_extensie"]["stare"].startswith("nu e pagină HTML"))
                    self.assertLess(h["octeti_descarcati"], 50000)                     # corpul lui necitit
                    leg = {x["text"]: x for p in h["pagini"] for x in p.get("legaturi", [])}
                    self.assertEqual(leg["Alt site"]["fel"], "alta_gazda")
                    self.assertEqual(leg["Un PDF"]["fel"], "fisier")
                    self.assertEqual(leg["Arhiva"]["href"], "Subiecte/A.zip")
                    self.assertEqual(h["fisiere_pe_gazda"]["alta.example"], 1)
                    self.assertGreaterEqual(pag["/2025/"]["legaturi_repetate"], 1)    # „Despre” scris o dată
                    self.assertNotIn("/robots.txt", pag)
                    if adancime == "1":
                        self.assertNotIn("/2025/evaluarenationala/adanc/", s.cereri)
                        self.assertNotIn("B", leg)
                    else:
                        self.assertIn("/2025/evaluarenationala/adanc/", s.cereri)
                        self.assertEqual(leg["B"]["fel"], "fisier")
            finally:
                s.opreste()

    def test_harta_robots_500_oprita(self):
        rute = self._rute()
        rute["/robots.txt"] = (500, {}, b"eroare")
        s = _Server(rute)
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza, "--harta")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("OPRIT: robots.txt nu se poate citi (HTTP 500)", r.stderr)
                self.assertFalse((Path(d) / "HARTA_R4.json").exists())
                self.assertEqual(set(s.cereri), {"/robots.txt"})        # 500: 3 încercări, nimic altceva
        finally:
            s.opreste()

    def test_harta_taiata_sub_900_kb(self):
        h = {"pagini": [{"url": f"p{i}", "legaturi": [{"href": "h" * 250, "url": "u" * 250, "text": "t" * 150,
                                                         "fel": "pagina"} for _ in range(400)]} for i in range(20)]}
        with tempfile.TemporaryDirectory() as d:
            t = aduce.scrie_harta(Path(d), h)
            self.assertLessEqual(t.stat().st_size, aduce.HARTA_MAX_OCTETI)
            self.assertGreater(json.loads(t.read_text(encoding="utf-8"))["legaturi_taiate_pentru_marime"], 0)

    def test_manifest_scrie_paginile_si_legaturile_negasite(self):
        h = self.HTML
        s = _Server({"/2025/": (200, h, b'<a href="EN_VIII_2025_Matematica.zip">Matematica</a> '
                                       b'<a href="bacalaureat/lipsa/">x</a>')})      # 1.5: doar ramurile R4
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza)
                self.assertEqual(r.returncode, 0, r.stderr)
                man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                stari = {p["url"].replace(s.baza, ""): p["stare"] for p in man["pagini"]}
                self.assertEqual(stari["/2025/"], "citit")
                self.assertIn("404", stari["/2025/bacalaureat/lipsa/"])
                ng = man["legaturi_negasite"]
                self.assertEqual(len(ng), 1)
                self.assertEqual(ng[0]["href"], "EN_VIII_2025_Matematica.zip")
                self.assertEqual(ng[0]["text_legatura"], "Matematica")
                self.assertTrue(ng[0]["pagina"].endswith("/2025/"))
        finally:
            s.opreste()


def _zip_cu(*membri: tuple[str, bytes]) -> bytes:
    import io as _io
    import zipfile as _zf
    zb = _io.BytesIO()
    with _zf.ZipFile(zb, "w") as z:
        for n, c in membri:
            z.writestr(n, c)
    return zb.getvalue()


class TestCautare15(unittest.TestCase):
    """Versiunea 1.5 (centrul, 24 dec 01:20, după HARTA_R4.json): dosarele legate fără bară la capăt
    (`Subiecte_si_bareme`), adresa finală ca bază, a doua citire „ca în dosar” la 404 și doar ramurile R4."""

    HTML = {"Content-Type": "text/html; charset=utf-8"}
    PDF = b"%PDF-1.4 matematica 2025"

    def _man(self, d):
        return json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))

    def test_dosar_fara_bara_redirectionat_de_server(self):
        h = self.HTML
        z = _zip_cu(("EN_VIII_2025_Matematica_Test_01_LRO.pdf", self.PDF))
        s = _Server({
            "/2025/": (200, h, b'<a href="evaluarenationala/index.html">EN VIII</a>'),
            "/2025/evaluarenationala/index.html": (200, h, b'<a href="Subiecte_si_bareme">Subiecte si bareme</a>'),
            "/2025/evaluarenationala/Subiecte_si_bareme":
                (301, {"Location": "/2025/evaluarenationala/Subiecte_si_bareme/"}, b""),
            "/2025/evaluarenationala/Subiecte_si_bareme/": (200, h, b'<a href="EN_VIII_2025_Matematica.zip">Mate</a>'),
            "/2025/evaluarenationala/Subiecte_si_bareme/EN_VIII_2025_Matematica.zip": (200, {}, z),
            "/2025/evaluarenationala/EN_VIII_2025_Matematica.zip": (200, {}, b"NU: adresa gresita din 1.4"),
        })
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza)
                self.assertEqual(r.returncode, 0, r.stderr)
                man = self._man(d)
                self.assertEqual(len(man["fisiere"]), 1, man["jurnal"])
                f = man["fisiere"][0]
                self.assertTrue(f["url"].endswith("/2025/evaluarenationala/Subiecte_si_bareme/EN_VIII_2025_Matematica.zip"))
                self.assertEqual(f["sha256"], hashlib.sha256(self.PDF).hexdigest())
                self.assertNotIn("citita_ca_dosar", f)                      # bază corectă din prima
                self.assertNotIn("/2025/evaluarenationala/EN_VIII_2025_Matematica.zip", s.cereri)
                pag = {p["url"].replace(s.baza, ""): p for p in man["pagini"]}
                self.assertTrue(pag["/2025/evaluarenationala/Subiecte_si_bareme"]["url_final"].endswith(
                    "/Subiecte_si_bareme/"))
                self.assertEqual(man["legaturi_negasite"], [])
        finally:
            s.opreste()

    def test_dosar_fara_bara_fara_redirectionare_a_doua_citire(self):
        h = self.HTML
        z = _zip_cu(("E_c_matematica_M_mate-info_2025_bar_01_LRO.pdf", self.PDF))
        s = _Server({
            "/2025/": (200, h, b'<a href="bacalaureat/index.html">Bac</a>'),
            "/2025/bacalaureat/index.html": (200, h, b'<a href="Subiecte_si_bareme">Subiecte si bareme</a>'),
            # serverul dă pagina dosarului la adresa fără bară (fără redirecționare)
            "/2025/bacalaureat/Subiecte_si_bareme": (200, h, b'<a href="probescrise">Probe scrise</a> '
                                                              b'<a href="E_a_romana_2025_bar_01_LRO.pdf">Barem</a>'),
            "/2025/bacalaureat/Subiecte_si_bareme/probescrise": (200, h, b'<a href="E_c_2025.zip">E.c</a>'),
            "/2025/bacalaureat/Subiecte_si_bareme/probescrise/E_c_2025.zip": (200, {}, z),
            "/2025/bacalaureat/Subiecte_si_bareme/E_a_romana_2025_bar_01_LRO.pdf": (200, {}, b"%PDF-1.4 romana"),
        })
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza)
                self.assertEqual(r.returncode, 0, r.stderr)
                man = self._man(d)
                self.assertEqual(len(man["fisiere"]), 2, man["jurnal"])
                self.assertTrue(all(f["citita_ca_dosar"] for f in man["fisiere"]))
                urls = sorted(f["url"].replace(s.baza, "") for f in man["fisiere"])
                self.assertEqual(urls, ["/2025/bacalaureat/Subiecte_si_bareme/E_a_romana_2025_bar_01_LRO.pdf",
                                        "/2025/bacalaureat/Subiecte_si_bareme/probescrise/E_c_2025.zip"])
                self.assertTrue(any("a doua citire a legăturii, ca în dosar" in j for j in man["jurnal"]))
                # întâi adresa „ca browserul” (404), apoi o singură dată cea „ca în dosar”
                self.assertEqual(s.cereri.count("/2025/bacalaureat/E_a_romana_2025_bar_01_LRO.pdf"), 1)
                self.assertEqual(s.cereri.count("/2025/bacalaureat/probescrise"), 1)
                self.assertEqual(man["legaturi_negasite"], [])
        finally:
            s.opreste()

    def test_doar_ramurile_r4(self):
        h = self.HTML
        oj = _zip_cu(("OJ_2025_Matematica_clasa_a_VIII-a.pdf", b"%PDF-1.4 oj"))
        s = _Server({
            "/2025/": (200, h, b'<a href="olimpiade/index.html">Olimpiade</a> '
                               b'<a href="evaluarenationala4/index.html">EN IV</a> '
                               b'<a href="titularizare/index.html">Titularizare</a> '
                               b'<a href="bacalaureat/index.html">Bac</a> <a href="simulare/index.html">Simulare</a>'),
            "/2025/olimpiade/index.html": (200, h, b'<a href="OJ_2025_Matematica.zip">Mate</a>'),
            "/2025/olimpiade/OJ_2025_Matematica.zip": (200, {}, oj),
            "/2025/evaluarenationala4/index.html": (200, h, b'<a href="x.pdf">x</a>'),
            "/2025/titularizare/index.html": (200, h, b'<a href="y.pdf">y</a>'),
            "/2025/bacalaureat/index.html": (200, h, b'<a href="legislatie">Legislatie</a> '
                                                    b'<a href="/2025/Matematica_diverse.zip">alt</a>'),
            "/2025/simulare/index.html": (200, h, b'<a href="simulare_en_VIII">Simulare EN VIII</a>'),
            "/2025/simulare/simulare_en_VIII": (301, {"Location": "/2025/simulare/simulare_en_VIII/"}, b""),
            "/2025/simulare/simulare_en_VIII/": (200, h, b'<a href="EN_VIII_2025_Matematica_Simulare.zip">M</a>'),
            "/2025/simulare/simulare_en_VIII/EN_VIII_2025_Matematica_Simulare.zip":
                (200, {}, _zip_cu(("EN_VIII_2025_Matematica_Simulare_Test_LRO.pdf", self.PDF))),
            "/2025/Matematica_diverse.zip": (200, {}, oj),
        })
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_aduce(Path(d), s.baza)
                self.assertEqual(r.returncode, 0, r.stderr)
                man = self._man(d)
                for nu in ("/2025/olimpiade/index.html", "/2025/olimpiade/OJ_2025_Matematica.zip",
                           "/2025/evaluarenationala4/index.html", "/2025/titularizare/index.html",
                           "/2025/bacalaureat/legislatie", "/2025/Matematica_diverse.zip"):
                    self.assertNotIn(nu, s.cereri)
                self.assertEqual(len(man["fisiere"]), 1)
                self.assertEqual(man["fisiere"][0]["sesiune"], "simulare")
        finally:
            s.opreste()
        st = "https://subiecte.edu.ro/2026/"
        self.assertTrue(aduce.pe_ramura(st + "evaluarenationala/Subiecte_si_bareme", st))
        self.assertFalse(aduce.pe_ramura(st + "evaluarenationala2/index.html", st))
        self.assertFalse(aduce.pe_ramura(st + "bacalaureat/legislatie", st))
        self.assertFalse(aduce.pe_ramura(st, st))
        a = aduce.analiza('<a href="EN.zip">x</a>', "http://subiecte.edu.ro/2026/evaluarenationala/Subiecte_si_bareme")
        self.assertEqual(a["legaturi"][0]["url"], "http://subiecte.edu.ro/2026/evaluarenationala/EN.zip")
        self.assertEqual(a["legaturi"][0]["url_dosar"],
                         "http://subiecte.edu.ro/2026/evaluarenationala/Subiecte_si_bareme/EN.zip")
        a = aduce.analiza('<a href="EN.zip">x</a>', "http://subiecte.edu.ro/2026/evaluarenationala/index.html")
        self.assertNotIn("url_dosar", a["legaturi"][0])


def pdf_cu_forme(flux: bytes, forme: dict[str, bytes] | None = None, font_forma: bytes = b"Times-Italic") -> bytes:
    """Un PDF de o pagină, scris de mână, cu obiecte /Form (cum pune Word formulele MathType). Fontul paginii și cel al
    formelor au ACELAȘI nume (/F1) dar sunt fonturi diferite — ca în fișierele adevărate. Fontul paginii: Courier cu
    lățimile scrise (600), ca ambii cititori să socotească la fel unde se termină fiecare literă."""
    forme = forme or {}
    nume = sorted(forme)
    ob = {1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>"}
    xo = b" ".join(b"/%s %d 0 R" % (n.encode(), 10 + k) for k, n in enumerate(nume))
    ob[3] = (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R"
             b" >> /XObject << " + xo + b" >> >> >>")
    ob[4] = b"<< /Length %d >>\nstream\n" % len(flux) + flux + b"\nendstream"
    latimi = b"/FirstChar 32 /LastChar 255 /Widths [" + b" ".join([b"600"] * 224) + b"]"
    ob[5] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding " + latimi + b" >>"
    ob[6] = b"<< /Type /Font /Subtype /Type1 /BaseFont /" + font_forma + b" /Encoding /WinAnsiEncoding >>"
    for k, n in enumerate(nume):
        f = forme[n]
        ob[10 + k] = (b"<< /Type /XObject /Subtype /Form /BBox [0 0 60 14] /Resources << /Font << /F1 6 0 R >> >> "
                      b"/Length %d >>\nstream\n" % len(f)) + f + b"\nendstream"
    out = bytearray(b"%PDF-1.4\n")
    poz = {}
    for i in sorted(ob):
        poz[i] = len(out)
        out += b"%d 0 obj\n" % i + ob[i] + b"\nendobj\n"
    n = max(ob) + 1
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % n
    for i in range(1, n):
        out += (b"%010d 00000 n \n" % poz[i]) if i in poz else b"0000000000 65535 f \n"
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (n, x)
    return bytes(out)


def _rand(x: float, y: float, text: str, marime: float = 11) -> bytes:
    t = text.encode("cp1252").replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")
    return b"BT /F1 %g Tf 1 0 0 1 %g %g Tm (%s) Tj ET\n" % (marime, x, y, t)


def _subiect_cu_forme() -> bytes:
    """Subiectul I de probă: itemul 1 cu variantele în obiecte /Form, itemul 2 cu un exponent mic și ridicat."""
    f = _rand(50, 800, "SUBIECTUL I") + _rand(50, 780, "5p 1. Rezultatul calculului de proba este:")
    forme = {}
    for k, (x, v) in enumerate(zip((50, 170, 290, 410), ("12", "15", "18", "21"))):
        f += _rand(x, 760, "abcd"[k] + ")") + b"q 1 0 0 1 %d 758 cm /Fm%d Do Q\n" % (x + 14, k)
        forme[f"Fm{k}"] = b"BT /F1 11 Tf 1 0 0 1 2 2 Tm (" + v.encode() + b") Tj ET"
    f += _rand(50, 740, "5p 2. Valoarea expresiei x") + _rand(222, 744, "2", 7.5) + _rand(227, 740, " + 1 pentru x = 3 este:")
    f += _rand(50, 720, "a) 7 b) 10 c) 9 d) 16")
    f += _rand(50, 700, "SUBIECTUL al III-lea") + _rand(50, 680, "1. Scrie rezolvarea completa.")
    return pdf_cu_forme(f, forme)


class TestCititor16(unittest.TestCase):
    """Versiunea 1.6 (centrul, 24 dec 02:14: 22 din 36 de grupuri scoase la compararea cititorilor): obiectele /Form
    citite pe loc, exponenții pe rândul lor, Bac E.c istorie scos, numărătorii nepotrivirilor (fără texte)."""

    def test_formele_citite_pe_loc_cu_fontul_lor(self):
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(_subiect_cu_forme())
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertIn("a) 12 b) 15 c) 18 d) 21", t)          # 1.5 dădea „a) b) c) d)” + „12…21” la sfârșit
            self.assertEqual(t.count("12"), 1)

    def test_exponent_pe_randul_lui_si_fractia_separata(self):
        self.assertTrue(pdftext._acelasi_rand(740, 11, 744, 7.5))   # x² (Word: 7,5 pt ridicat 4 pt)
        self.assertTrue(pdftext._acelasi_rand(740, 11, 738, 7.5))   # indice
        self.assertFalse(pdftext._acelasi_rand(740, 11, 747, 11))   # numărătorul unei fracții
        self.assertFalse(pdftext._acelasi_rand(740, 11, 726, 11))   # rândul următor
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(_subiect_cu_forme())
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertIn("5p2.Valoareaexpresieix2+1pentrux=3este:", t.replace(" ", ""))

    def test_forma_care_se_cheama_pe_ea_insasi_nu_blocheaza(self):
        f = _rand(50, 800, "Inainte") + b"q 1 0 0 1 50 780 cm /Fm0 Do Q\n" + _rand(50, 760, "Dupa")
        forma = b"BT /F1 11 Tf 1 0 0 1 0 0 Tm (in forma) Tj ET /Fm0 Do"
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_cu_forme(f, {"Fm0": forma}))
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertEqual(t.split("\n"), ["Inainte", "in forma", "Dupa"])

    def test_bac_e_c_istorie_nu_e_matematica(self):
        b = "https://subiecte.edu.ro/2026/bacalaureat/Subiecte_si_bareme/"
        self.assertIsNone(clasifica(b + "E_c_istorie_2026_var_04_LRO.pdf", "E_c_istorie_2026_var_04_LRO.pdf"))
        c = clasifica(b + "E_c_matematica_M_st-nat_2026_var_04_LRO.pdf", "E_c_matematica_M_st-nat_2026_var_04_LRO.pdf")
        self.assertEqual(c["proba"], "matematica")
        self.assertIsNotNone(clasifica(b + "E_c_2026.zip", "E_c_2026.zip"))     # arhiva comună se aduce mai departe

    def _dosar(self, d: Path, subiect: bytes, cu_istorie: bool = False) -> None:
        (d / "fisiere").mkdir()
        barem = pdf_cu_forme(_rand(50, 800, "SUBIECTUL I") + _rand(50, 780, "1. c) 5p") + _rand(50, 760, "2. b) 5p")
                             + _rand(50, 740, "SUBIECTUL al III-lea") + _rand(50, 720, "1. ceva 2p"))
        fis = []
        perechi = [("ENVIII_Matematica_2026_Var_01_LRO.pdf", subiect, "EN", "subiect"),
                   ("ENVIII_Matematica_2026_Bar_01_LRO.pdf", barem, "EN", "barem")]
        if cu_istorie:
            perechi += [("E_c_istorie_2026_var_04_LRO.pdf", barem, "BAC", "subiect"),
                        ("E_c_istorie_2026_bar_04_LRO.pdf", barem, "BAC", "barem")]
        for nume, cont, ex, fel in perechi:
            c = d / "fisiere" / nume
            c.write_bytes(cont)
            fis.append({"url": "http://subiecte.edu.ro/2026/x/" + nume, "nume": nume, "examen": ex,
                        "proba": "matematica", "sesiune": "examen", "fel": fel, "an": 2026,
                        "octeti": c.stat().st_size, "sha256": sha256_fisier(c), "fisier_local": "fisiere/" + nume})
        (d / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext lipsește")
    def test_cap_la_cap_cei_doi_cititori_la_fel_si_istoria_scoasa(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            self._dosar(dest, _subiect_cu_forme(), cu_istorie=True)
            r = cz.construieste(dest, "propriu", "pdftotext")
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["grupuri"], v["la_fel"], v["scoase_nepotrivire"]), (2, 2, []))
            self.assertEqual(r["itemi_pe_parte"], {"R4-EN-MAT": 2})
            self.assertEqual(r["scoase_bac_e_c_istorie"], 2)
            self.assertEqual(r["versiune"], cz.VERSIUNE)
            num = r["fisiere"][0]["numarate"]
            self.assertEqual(num["itemi numerotați în Subiectul I"], 2)
            self.assertEqual(num["semne „a) b) c) d)” (Subiectul I)"], 2)

    def test_de_ce_nepotrivire_doar_numere(self):
        g = [{"id": "g-v0", "prompt": "Întrebare: Enunț de probă x2\nRăspuns:", "raspuns": " 12", "corect": True}]
        h = [{"id": "g-v0", "prompt": "Întrebare: Enunț de probă x\nRăspuns:", "raspuns": " 1−2", "corect": True}]
        r = cz.de_ce_nepotrivire(g, h)
        self.assertEqual(r["fel"], "semne diferite")
        self.assertEqual(r["unde"], {"enunț (sau textul de citit)": 1, "variantă": 1})
        self.assertEqual(r["doar_la_al_doilea"], {"semne matematice": 1})
        self.assertEqual(r["semne_doar_la_al_doilea"], {"U+2212 MINUS SIGN": 1})
        self.assertEqual(cz.de_ce_nepotrivire(g, [])["fel"], "grupul lipsește la al doilea cititor")
        inv = [{"id": "g-v0", "prompt": "Întrebare: Enunț de probă 2x\nRăspuns:", "raspuns": " 12", "corect": True}]
        self.assertEqual(cz.de_ce_nepotrivire(g, inv)["fel"], "aceleași semne, altă ordine")
        # nicio bucată de text de mai mult de un semn nu intră în diagnostic
        for val in r.values():
            if isinstance(val, dict):
                for k in val:
                    self.assertTrue(k.startswith("U+") or k in ("enunț (sau textul de citit)", "variantă",
                                    "varianta corectă") or k in ("cifre", "semne matematice", "alte semne",
                                    "litere fără diacritice", "litere cu diacritice sau alte alfabete"))

    def test_semne_variante_si_barem(self):
        self.assertEqual(cz.semne_variante("Text\nA. unu\nB. doi\nC. trei\nD. patru"), ["A. B. C. D."])
        self.assertEqual(cz.semne_variante("Ceva adevărat sau fals □"), ["căsuțe", "adevărat / fals"])
        text = cz.curata("\n".join(["SUBIECTUL I", "1. c) 5p", "2. a) sau b) 5p", "3. 5p"]))
        s = cz.sectiuni(text)["I"]
        self.assertEqual(cz.de_ce_fara_litera(s, 2), "mai multe litere la item")
        self.assertEqual(cz.de_ce_fara_litera(s, 3), "nicio literă a)–d) la item")
        self.assertEqual(cz.de_ce_fara_litera(s, 7), "itemul nu e găsit în barem")


def pdf_cu_symbol(flux: bytes) -> bytes:
    """Un PDF de o pagină, scris de mână: /F1 Courier (WinAnsi) și /F2 **Symbol fără /Encoding și fără /ToUnicode** —
    cum pune Word semnele −, π, ⋅, →, ≥ în formulele vechi. Lățimile scrise (600), ca ambii cititori să socotească la
    fel unde se termină fiecare literă."""
    latimi = b"/FirstChar 32 /LastChar 255 /Widths [" + b" ".join([b"600"] * 224) + b"]"
    ob = {1: b"<< /Type /Catalog /Pages 2 0 R >>", 2: b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
          3: b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R "
             b"/F2 6 0 R >> >> >>",
          4: b"<< /Length %d >>\nstream\n" % len(flux) + flux + b"\nendstream",
          5: b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding " + latimi + b" >>",
          6: b"<< /Type /Font /Subtype /Type1 /BaseFont /Symbol " + latimi + b" >>"}
    out = bytearray(b"%PDF-1.4\n")
    poz = {}
    for i in sorted(ob):
        poz[i] = len(out)
        out += b"%d 0 obj\n" % i + ob[i] + b"\nendobj\n"
    n = max(ob) + 1
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % n
    for i in range(1, n):
        out += b"%010d 00000 n \n" % poz[i]
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (n, x)
    return bytes(out)


# Probe de tăiere făcute de mână (nu itemi de examen): un barem EN cu rândul de instrucțiuni „SUBIECTUL I și
# SUBIECTUL al II-lea: …” înaintea tabelelor, și un subiect / barem de română cu variantele „a. b. c. d.”.
BAREM_CU_INSTRUCTIUNI = ["BAREM DE EVALUARE ȘI DE NOTARE", "SUBIECTUL I și SUBIECTUL al II-lea:",
                         "• Se punctează doar rezultatul, astfel: fie punctajul maxim, fie 0 puncte.",
                         "SUBIECTUL al III-lea", "• Pentru orice soluție corectă se acordă punctajul.",
                         "SUBIECTUL I (30 de puncte)", "1. c) 5p", "2. a) 5p", "3. b) 5p",
                         "SUBIECTUL al II-lea (30 de puncte)", "1. d) 5p",
                         "SUBIECTUL al III-lea (30 de puncte)", "1. ceva 2p"]
SUBIECT_RO = ["SUBIECTUL I (60 de puncte)", "Citește textul de probă de mai jos.",
              "Acesta este un text de probă pentru cititor,", "scris de mână doar pentru test, destul de lung.",
              "A.", "1. Alege varianta corectă pentru întrebarea de probă unu.",
              "a. prima variantă", "b. a doua variantă", "c. a treia variantă", "d. a patra variantă",
              "2. Alege varianta corectă pentru întrebarea de probă doi.",
              "a. alfa;", "b. beta;", "c. gama;", "d. delta.",
              "3. Scrie un enunț de probă fără variante.",
              "SUBIECTUL al II-lea (30 de puncte)", "Scrie o compunere de probă."]
BAREM_RO = ["SUBIECTUL I (60 de puncte)", "A.", "1. Răspuns corect: c. 2p", "2. b) 2p", "3. orice enunț 2p",
            "SUBIECTUL al II-lea (30 de puncte)", "Compunerea: 30p"]


class TestCititor17(unittest.TestCase):
    """Versiunea 1.7 (raportul din 24 dec 03:05: 38 de grupuri, 20 la fel; EN română 0 itemi): fontul Symbol fără
    /ToUnicode, semnele de control, titlul de Subiect repetat într-un rând de instrucțiuni, variantele „a. b. c. d.” la
    română, forma diferențelor dintre cititori (doar numere)."""

    def test_symbol_fara_tounicode(self):
        f = b"BT /F1 11 Tf 1 0 0 1 50 800 Tm (x ) Tj /F2 11 Tf <2D70D7AEB344A2> Tj /F1 11 Tf ( 1) Tj ET\n"
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_cu_symbol(f))
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertEqual(t.strip(), "x −π⋅→≥∆′ 1")                  # 1.6 dădea „x -p×®³D¢ 1”
            if shutil.which("pdftotext"):
                t2, _ = pdftext.text_pdf(c, "pdftotext")
                self.assertEqual(t2.split(), t.split())
        self.assertTrue(pdftext._e_symbol("ABCDEF+Symbol"))
        self.assertTrue(pdftext._e_symbol("SymbolMT"))
        self.assertFalse(pdftext._e_symbol("Times-Roman"))

    def test_semnele_de_control_nu_se_scriu(self):
        f = b"BT /F1 11 Tf 1 0 0 1 50 800 Tm (ab\x01\x01cd) Tj ET\n"
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "a.pdf"
            c.write_bytes(pdf_cu_symbol(f))
            t, _ = pdftext.text_pdf(c, "propriu")
            self.assertNotIn("\x01", t)
            self.assertEqual(t.replace(" ", "").strip(), "abcd")
        self.assertTrue(pdftext._semn_de_control("\x01"))
        self.assertFalse(pdftext._semn_de_control("a"))
        self.assertFalse(pdftext._semn_de_control(" "))

    def test_titlul_repetat_in_instructiuni(self):
        text = cz.curata("\n".join(BAREM_CU_INSTRUCTIUNI))
        s = cz.sectiuni(text)
        self.assertEqual(cz.litera_din_barem(s["I"], 1), "c")            # 1.6: None („niciun item numerotat”)
        self.assertEqual(cz.litera_din_barem(s["I"], 3), "b")
        self.assertEqual(cz.litera_din_barem(s["II"], 1), "d")
        t = cz.titluri(text)
        self.assertEqual(t["titlul Subiectul I"], 2)
        self.assertEqual(t["titlul Subiectul I, cu itemi după el"], 1)
        # fără itemi nicăieri: rămâne prima apariție, ca înainte
        self.assertIn("Se punctează", cz.sectiuni(cz.curata("SUBIECTUL I\nSe punctează\nSUBIECTUL I\nNimic"))["I"])
        # subiectul obișnuit (un singur titlu pe Subiect) nu se schimbă
        sub = cz.sectiuni(cz.curata("\n".join(SUBIECT_MAT)))
        self.assertEqual(len(cz.itemi_numerotati(sub["I"])[1]), 3)

    def test_romana_a_punct(self):
        r = cz.taie_variante("Alege varianta de probă.\na. prima variantă\nb. a doua\nc. a treia\nd. a patra\n",
                             cz._VARIANTA_PUNCT)
        self.assertEqual(r, ("Alege varianta de probă.", ["prima variantă", "a doua", "a treia", "a patra"]))
        # implicit (matematica) „a.” nu e variantă
        self.assertEqual(cz.taie_variante("Alege varianta de probă.\na. unu\nb. doi\nc. trei\nd. patru"),
                         "fără variante a)–d)")
        # litera urmată de punct în mijlocul unui cuvânt sau a unei prescurtări nu e variantă
        self.assertEqual(cz.taie_variante("Enunț de probă cu cuvântul etc. și ceva.", cz._VARIANTA_PUNCT),
                         "fără variante a)–d)")
        s = cz.sectiuni(cz.curata("\n".join(BAREM_RO)))["I"]
        ambele = (cz._VARIANTA, cz._VARIANTA_PUNCT)
        self.assertEqual(cz.litera_din_barem(s, 1, ambele), "c")
        self.assertEqual(cz.litera_din_barem(s, 2, ambele), "b")
        self.assertIsNone(cz.litera_din_barem(s, 1))                     # matematica: doar „c)”
        self.assertEqual(cz.fel_barem("Răspuns corect: c. 2p"), ["„c.”", "„răspuns corect”"])

    def test_forma_diferentei_doar_numere(self):
        g = [{"id": "g-v0", "prompt": "Enunț:\nx2 + 1\nRezolvare:\n", "raspuns": "rândul unu", "corect": None}]
        h = [{"id": "g-v0", "prompt": "Enunț:\n2\nx + 1\nRezolvare:\n", "raspuns": "rândul unu", "corect": None}]
        r = cz.de_ce_nepotrivire(g, h)
        self.assertEqual(r["fel"], "aceleași semne, altă ordine")
        self.assertEqual((r["randuri_1"], r["randuri_2"]), (4, 5))
        self.assertGreaterEqual(r["bucati_diferite"], 1)
        self.assertTrue(all(isinstance(x, int) for x in r["marimi_bucati"]))
        self.assertIsInstance(r["prima_diferenta_procent"], int)
        self.assertTrue(set(r["semne_in_bucati_la_primul"]) <= {"cifre", "semne matematice", "alte semne",
                                                               "litere fără diacritice",
                                                               "litere cu diacritice sau alte alfabete"})

    def _dosar_ro(self, d: Path) -> None:
        (d / "fisiere").mkdir()
        fis = []
        for nume, randuri, fel in (("EN_VIII_2026_Limba_si_literatura_romana_var_03.pdf", SUBIECT_RO, "subiect"),
                                   ("EN_VIII_2026_Limba_si_literatura_romana_bar_03.pdf", BAREM_RO, "barem")):
            fara = str.maketrans("șțăȘȚĂ", "staSTA")              # fontul de probă e WinAnsi (fără ș, ț, ă)
            fl = b"".join(_rand(50, 800 - 18 * k, r.translate(fara)) for k, r in enumerate(randuri))
            c = d / "fisiere" / nume
            c.write_bytes(pdf_cu_forme(fl))
            fis.append({"url": "http://subiecte.edu.ro/2026/x/" + nume, "nume": nume, "examen": "EN",
                        "proba": "romana", "sesiune": "examen", "fel": fel, "an": 2026,
                        "octeti": c.stat().st_size, "sha256": sha256_fisier(c), "fisier_local": "fisiere/" + nume})
        (d / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext lipsește")
    def test_cap_la_cap_romana_cu_ambii_cititori(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            self._dosar_ro(dest)
            r = cz.construieste(dest, "propriu", "pdftotext")
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["grupuri"], v["la_fel"], v["scoase_nepotrivire"]), (2, 2, []))
            self.assertEqual(r["itemi_pe_parte"], {"R4-EN-RO": 2})
            num = r["fisiere"][0]["numarate"]
            self.assertEqual(num["română: variante tăiate după „a. b. c. d.”"], 2)
            self.assertEqual(num["barem: litera scrisă „c.”"], 1)
            itemi = [json.loads(x) for x in (dest / cz.ITEMI).read_text(encoding="utf-8").splitlines()]
            corecte = {x["grup"]: x["raspuns"] for x in itemi if x["corect"]}
            self.assertEqual(sorted(corecte.values()), [" a treia varianta", " beta;"])
            self.assertTrue(all(x["pasaj"] and x["prompt"].startswith("Text: ") for x in itemi))



BAREM_RO_18 = ["SUBIECTUL I (60 de puncte)", "A.", "1. c 2p", "2. varianta b 2p", "3. orice enunț 2p",
               "SUBIECTUL al II-lea (30 de puncte)", "Compunerea: 30p"]


class TestCititor18(unittest.TestCase):
    """Versiunea 1.8 (raportul din 24 dec 04:16: 57 de grupuri, 37 la fel; EN română tot 0 — „barem: litera scrisă
    fără literă cu semn” 3 / 3 pe fișier): la română, litera singură în barem; semnele de control scoase la ambii
    cititori; numărătorii noi (doar numere și nume de semne)."""

    def test_litera_doar(self):
        for t, l in (("c 2p", "c"), ("varianta c", "c"), ("Răspuns corect: d", "d"), ("c – 2 puncte", "c"),
                     ("răspunsul corect: b.", "b"), ("litera a", "a")):
            self.assertEqual(cz.litera_doar(t), l, t)
        for t in ("a fost", "orice enunț", "C", "a, b", "c și d", "Se acordă 2p pentru răspunsul c", ""):
            self.assertIsNone(cz.litera_doar(t), t)

    def test_litera_din_barem_doar_la_romana(self):
        s = cz.sectiuni(cz.curata("\n".join(BAREM_RO_18)))["I"]
        ambele = (cz._VARIANTA, cz._VARIANTA_PUNCT)
        self.assertEqual(cz.litera_din_barem(s, 1, ambele, doar_litera=True), "c")
        self.assertEqual(cz.litera_din_barem(s, 2, ambele, doar_litera=True), "b")
        self.assertIsNone(cz.litera_din_barem(s, 3, ambele, doar_litera=True))
        self.assertIsNone(cz.litera_din_barem(s, 1, ambele))               # fără `doar_litera`: ca în 1.7
        self.assertIsNone(cz.litera_din_barem(s, 1))                       # matematica: neschimbată
        # o literă cu semn rămâne cum era, chiar dacă rândul mai are text
        s2 = cz.sectiuni(cz.curata("\n".join(BAREM_RO)))["I"]
        self.assertEqual(cz.litera_din_barem(s2, 1, ambele, doar_litera=True), "c")

    def test_semne_de_control_scoase(self):
        self.assertEqual(cz.curata("a\x02b\x03 c\x7f"), "ab c")
        self.assertEqual(cz.curata("rând\tunu\nrând doi"), "rând unu\nrând doi")

    def test_numaratori_doar_numere(self):
        c = cz.forma_barem_fara_litera("Se acordă 2p pentru „tristețe”", ["bucurie", "tristețe", "frică", "furie"])
        self.assertEqual(c["barem fără literă: conține întreg textul a 1 variante"], 1)
        self.assertEqual(c["barem fără literă: are ghilimele"], 1)
        self.assertEqual(c["barem fără literă: lungime 21–80 semne"], 1)
        self.assertTrue(all(k.startswith("barem fără literă: ") and isinstance(v, int) for k, v in c.items()))
        self.assertNotIn("tristețe", " ".join(c))
        self.assertEqual(cz.semne_necitite("x\uf8ebq\ufffd"),
                         {"U+F8EB ?": 1, "U+FFFD REPLACEMENT CHARACTER": 1})

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext lipsește")
    def test_cap_la_cap_romana_litera_singura(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            (dest / "fisiere").mkdir()
            fis = []
            for nume, randuri, fel in (("EN_VIII_2026_Limba_si_literatura_romana_var_03.pdf", SUBIECT_RO, "subiect"),
                                       ("EN_VIII_2026_Limba_si_literatura_romana_bar_03.pdf", BAREM_RO_18, "barem")):
                fara = str.maketrans("șțăȘȚĂ", "staSTA")
                fl = b"".join(_rand(50, 800 - 18 * k, r.translate(fara)) for k, r in enumerate(randuri))
                c = dest / "fisiere" / nume
                c.write_bytes(pdf_cu_forme(fl))
                fis.append({"url": "http://subiecte.edu.ro/2026/x/" + nume, "nume": nume, "examen": "EN",
                            "proba": "romana", "sesiune": "examen", "fel": fel, "an": 2026,
                            "octeti": c.stat().st_size, "sha256": sha256_fisier(c), "fisier_local": "fisiere/" + nume})
            (dest / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")
            r = cz.construieste(dest, "propriu", "pdftotext")
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["grupuri"], v["la_fel"], v["scoase_nepotrivire"]), (2, 2, []))
            self.assertEqual(r["itemi_pe_parte"], {"R4-EN-RO": 2})
            self.assertEqual(r["fisiere"][0]["numarate"]["română: litera din barem fără semn (1.8)"], 2)
            itemi = [json.loads(x) for x in (dest / cz.ITEMI).read_text(encoding="utf-8").splitlines()]
            corecte = sorted(x["raspuns"] for x in itemi if x["corect"])
            self.assertEqual(corecte, [" a treia varianta", " beta;"])


BAREM_RO_19 = ["SUBIECTUL I (60 de puncte)", "A.", "1. Pentru indicarea răspunsului corect: c 2p",
               "2. Se acordă 2p pentru răspunsul corect – varianta b (2 p)", "3. răspuns corect: varianta a treia 2p",
               "SUBIECTUL al II-lea (30 de puncte)", "Compunerea: 30p"]


class TestCititor19(unittest.TestCase):
    """Versiunea 1.9 (raportul din 24 dec 04:48: 57 de grupuri, 38 la fel; EN română tot 0 — forma baremului: 21–80 de
    semne, „răspuns”, „corect”, „:”, o singură literă a–d): la română, litera de după „răspuns … corect:”, dacă e
    singura literă din item; semnele Symbol din zona privată (U+F0xx) citite după tabelul Symbol, la ambii cititori."""

    def test_litera_dupa_raspuns_corect(self):
        for t, l in (("Pentru indicarea răspunsului corect: c", "c"), ("Se acordă 2p pentru răspunsul corect: b (2 p)", "b"),
                     ("răspuns corect – varianta d", "d"), ("Răspuns corect: c. Se acordă 2 p.", "c"),
                     ("răspunsul corect este: a", "a"), ("indicarea răspunsului corect: litera b;", "b")):
            self.assertEqual(cz.litera_dupa_raspuns_corect(t), l, t)
        for t in ("răspuns corect: a sau b", "răspunsul corect: c, nu a", "răspuns corect: varianta a treia",
                  "Răspuns corect c", "răspuns corect: C", "orice răspuns: c", "răspuns corect: c și d", ""):
            self.assertIsNone(cz.litera_dupa_raspuns_corect(t), t)

    def test_litera_din_barem_19(self):
        s = cz.sectiuni(cz.curata("\n".join(BAREM_RO_19)))["I"]
        ambele = (cz._VARIANTA, cz._VARIANTA_PUNCT)
        self.assertEqual(cz.litera_din_barem(s, 1, ambele, doar_litera=True), "c")
        self.assertEqual(cz.litera_din_barem(s, 2, ambele, doar_litera=True), "b")
        self.assertIsNone(cz.litera_din_barem(s, 3, ambele, doar_litera=True))   # „a treia” nu e litera „a”
        self.assertIsNone(cz.litera_din_barem(s, 1, ambele))                     # fără `doar_litera`: ca în 1.7
        self.assertIsNone(cz.litera_din_barem(s, 1))                             # matematica: neschimbată
        # 1.8 rămâne cum era
        s18 = cz.sectiuni(cz.curata("\n".join(BAREM_RO_18)))["I"]
        self.assertEqual(cz.litera_din_barem(s18, 1, ambele, doar_litera=True), "c")

    def test_symbol_din_zona_privata(self):
        self.assertEqual(cz.curata("unghiul de 30\uf0b0, x\uf0a2, 2\uf0d73, \uf05b1"), "unghiul de 30°, x′, 2⋅3, [1")
        self.assertEqual(cz.PUA_SYMBOL[0xF02D], "\u2212")
        # bucățile de paranteze mari rămân în zona privată (deci tot „semne necitite”)
        self.assertEqual(cz.curata("\uf0e6x\uf0f9"), "\uf0e6x\uf0f9")
        self.assertNotIn(0xF0E6, cz.PUA_SYMBOL)
        self.assertEqual(cz.semne_symbol_traduse("a\uf0b0\uf0e6\uf0a2"), 2)
        # doar U+F020–U+F0FF; restul zonei private rămâne neatins
        self.assertEqual(cz.curata("\ue0b0\uf1b0"), "\ue0b0\uf1b0")

    def test_symbol_pua_la_ambii_cititori(self):
        """Același PDF (semnul „°” scris ca U+F0B0 prin /ToUnicode): după `curata`, ambii cititori dau „°”."""
        randuri = ["SUBIECTUL I", "5p 1. Un unghi are 30° de probă, cât are suplementul lui?"]
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "p.pdf"
            c.write_bytes(pdf_simplu(randuri, cu_pua=True))
            t1, _ = cz.text_pdf(c, "propriu")
            self.assertIn("\uf0b0", t1)
            self.assertIn("30° de probă", cz.curata(t1))
            if shutil.which("pdftotext"):
                t2, _ = cz.text_pdf(c, "pdftotext")
                self.assertEqual(re.sub(r"\s+", "", cz.curata(t1)), re.sub(r"\s+", "", cz.curata(t2)))

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext lipsește")
    def test_cap_la_cap_romana_dupa_raspuns_corect(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            (dest / "fisiere").mkdir()
            fis = []
            for nume, randuri, fel in (("EN_VIII_2026_Limba_si_literatura_romana_var_03.pdf", SUBIECT_RO, "subiect"),
                                       ("EN_VIII_2026_Limba_si_literatura_romana_bar_03.pdf", BAREM_RO_19, "barem")):
                fara = str.maketrans("șțăȘȚĂ", "staSTA")
                fl = b"".join(_rand(50, 800 - 18 * k, r.translate(fara)) for k, r in enumerate(randuri))
                c = dest / "fisiere" / nume
                c.write_bytes(pdf_cu_forme(fl))
                fis.append({"url": "http://subiecte.edu.ro/2026/x/" + nume, "nume": nume, "examen": "EN",
                            "proba": "romana", "sesiune": "examen", "fel": fel, "an": 2026,
                            "octeti": c.stat().st_size, "sha256": sha256_fisier(c), "fisier_local": "fisiere/" + nume})
            (dest / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")
            r = cz.construieste(dest, "propriu", "pdftotext")
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["grupuri"], v["la_fel"], v["scoase_nepotrivire"]), (2, 2, []))
            self.assertEqual(r["itemi_pe_parte"], {"R4-EN-RO": 2})
            self.assertEqual(r["fisiere"][0]["numarate"]["română: litera după „răspuns … corect:” (1.9)"], 2)
            itemi = [json.loads(x) for x in (dest / cz.ITEMI).read_text(encoding="utf-8").splitlines()]
            corecte = sorted(x["raspuns"] for x in itemi if x["corect"])
            self.assertEqual(corecte, [" a treia varianta", " beta;"])

    def test_numaratori_19_doar_numere(self):
        c = cz.forma_barem_fara_litera("Pentru indicarea răspunsului corect: c. Se acordă", ["x1", "y1", "z1", "w1"])
        self.assertEqual(c["barem fără literă: 2 cuvinte înainte de „răspuns”"], 1)
        self.assertEqual(c["barem fără literă: „:” / „–” chiar înainte de literă"], 1)
        self.assertEqual(c["barem fără literă: după literă — un semn, apoi text"], 1)
        self.assertNotIn("indicarea", " ".join(c))


class TestGrupuriScoase110(unittest.TestCase):
    """Versiunea 1.10 (nota centrului 25 dec 16:30: R4 pe workstation, unde poate lipsi `pdftotext`): `--grupuri-scoase`
    scoate exact grupurile scoase de paza celor doi cititori pe altă mașină; tăierea neschimbată."""

    def _dosar(self, d: Path) -> Path:
        (d / "fisiere").mkdir()
        fis = []
        for nume, rand, fel in (("ENVIII_Matematica_2025_Test_01_LRO.pdf", SUBIECT_MAT, "subiect"),
                                ("ENVIII_Matematica_2025_bar_01_LRO.pdf", BAREM_MAT, "barem")):
            c = d / "fisiere" / nume
            c.write_bytes(pdf_simplu(rand))
            fis.append({"url": "https://subiecte.edu.ro/2025/evaluarenationala/" + nume, "nume": nume,
                        "examen": "EN", "proba": "matematica", "sesiune": "examen", "fel": fel, "an": 2025,
                        "octeti": c.stat().st_size, "sha256": sha256_fisier(c), "fisier_local": "fisiere/" + nume})
        (d / "MANIFEST_R4_SURSE.json").write_text(json.dumps({"fisiere": fis}), encoding="utf-8")
        return d

    def _raport(self, d: Path, lista, **extra) -> Path:
        v = {"al_doilea_cititor": "pdftotext", "grupuri": 3, "la_fel": 3 - len(lista), "scoase_nepotrivire": lista}
        v.update(extra)
        c = d / "raport_tuf.json"
        c.write_text(json.dumps({"versiune": "1.9", "verificare_al_doilea_cititor": v}), encoding="utf-8")
        return c

    def test_scoate_exact_grupurile_din_raport(self):
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            a, b = self._dosar(Path(d1)), self._dosar(Path(d2))
            cz.construieste(a, "propriu")
            toti = (a / cz.ITEMI).read_text(encoding="utf-8").splitlines()
            g2 = sorted({json.loads(x)["grup"] for x in toti if json.loads(x)["grup"].endswith("sI-02")})
            self.assertEqual(len(g2), 1)
            r = cz.construieste(b, "propriu", grupuri_scoase=self._raport(Path(d1), g2))
            fara = [x for x in toti if json.loads(x)["grup"] not in g2]
            self.assertEqual((b / cz.ITEMI).read_text(encoding="utf-8").splitlines(), fara)   # aceiași itemi, la octet
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["grupuri"], v["la_fel"], v["scoase_nepotrivire"], v["pe_lista_negasite"]), (3, 2, g2, []))
            self.assertEqual((v["al_doilea_cititor"], v["al_doilea_cititor_acolo"], v["versiune_acolo"]),
                             (None, "pdftotext", "1.9"))
            m = json.loads((b / "MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(m["grupuri_scoase_din"]["la_fel_acolo"], 2)
            self.assertNotIn("grupuri_scoase_din", json.loads((a / "MANIFEST.json").read_text(encoding="utf-8")))

    def test_grup_negasit_se_numara(self):
        with tempfile.TemporaryDirectory() as d:
            b = self._dosar(Path(d))
            r = cz.construieste(b, "propriu", grupuri_scoase=self._raport(Path(d), ["r4-alt-grup-sI-09"]))
            v = r["verificare_al_doilea_cititor"]
            self.assertEqual((v["la_fel"], v["scoase_nepotrivire"], v["pe_lista_negasite"]), (3, [], ["r4-alt-grup-sI-09"]))

    def test_refuzuri(self):
        with tempfile.TemporaryDirectory() as d:
            b = self._dosar(Path(d))
            fara = Path(d) / "fara.json"
            fara.write_text(json.dumps({"versiune": "1.9", "verificare_al_doilea_cititor": None}), encoding="utf-8")
            for rau in (fara, self._raport(Path(d), ["x", "x"]), self._raport(Path(d), "nu-e-lista"),
                        Path(d) / "lipsa.json"):
                with self.assertRaises(SystemExit):
                    cz.construieste(b, "propriu", grupuri_scoase=rau)
            with self.assertRaises(SystemExit):
                cz.construieste(b, "propriu", "pdftotext", self._raport(Path(d), []))
            self.assertFalse((b / cz.ITEMI).exists())          # nimic scris la refuz
            rez = subprocess.run([sys.executable, "-I", str(Path(cz.__file__)), "--dest", str(b), "--al-doilea",
                                  "pdftotext", "--grupuri-scoase", str(fara)], capture_output=True, encoding="utf-8")
            self.assertEqual(rez.returncode, 2)                # argparse: cele două nu merg împreună


class TestWindowsCp1252111(unittest.TestCase):
    """1.11 (centrul, 25 dec 23:09): pe Windows 11 teste au picat cu UnicodeEncodeError cp1252 („ț” din jurnalul lui
    `aduce.py`). Programele își scriu acum singure ieșirea în UTF-8 (`comun.iesire_utf8`), oricare ar fi consola."""

    def test_proba_e_adevarata(self):
        # contra-proba: fără îndreptare, un print cu „ț” chiar pică în copilul cp1252 — deci testele de mai jos dovedesc ceva
        with tempfile.TemporaryDirectory() as d:
            prog = Path(d) / "fara_indreptare.py"
            prog.write_text('print("ț")\n', encoding="utf-8")
            r = _ruleaza_cp1252(prog)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(b"UnicodeEncodeError", r.stderr)

    def test_aduce_in_cp1252(self):
        s = _Server(TestRobotsLipsa()._rute(None))            # robots.txt 404 → continuă; un PDF
        try:
            with tempfile.TemporaryDirectory() as d:
                r = _ruleaza_cp1252(Path(aduce.__file__), "--dest", d, "--ani", "2025", "--baza", s.baza,
                                    "--pauza", "0")
                self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
                iesire = r.stdout.decode("utf-8")              # UTF-8 curat, nu cp1252
                self.assertIn("lipsește (404): fără restricții", iesire)
                self.assertIn("MANIFEST:", iesire)
                man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
                self.assertEqual(len(man["fisiere"]), 1)
                r = _ruleaza_cp1252(Path(aduce.__file__), "--dest", d, "--verifica")
                self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
                self.assertEqual(r.stdout.decode("utf-8").strip(), "1 / 1 ok")
        finally:
            s.opreste()

    def test_ajutorul_tuturor_in_cp1252(self):
        # `--help` tipărește descrierea cu diacritice: fiecare program trebuie să treacă prin consola cp1252
        for prog in (aduce.__file__, cz.__file__, noteaza.__file__, Path(aduce.__file__).with_name("scurgeri.py")):
            r = _ruleaza_cp1252(Path(prog), "--help")
            self.assertEqual(r.returncode, 0, (prog, r.stderr.decode("utf-8", "replace")))
            self.assertTrue(r.stdout.decode("utf-8").startswith("usage:"), prog)

    def test_pdftext_in_cp1252(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.pdf"
            f.write_bytes(pdf_simplu(["Enunț de probă cu ă â î ș ț"]))
            r = _ruleaza_cp1252(Path(pdftext.__file__), str(f), "propriu")
            self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
            self.assertIn("Enunț de probă cu ă â î ș ț", r.stdout.decode("utf-8"))
            self.assertIn(b"[extractor: propriu]", r.stderr)

    def test_iesire_utf8_fara_reconfigure(self):
        # o ieșire fără `reconfigure` (de ex. StringIO sub un alt program) se lasă în pace, fără eroare
        import io
        from comun import iesire_utf8
        vechi = sys.stdout, sys.stderr
        try:
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            iesire_utf8()
            print("ț")
            self.assertEqual(sys.stdout.getvalue(), "ț\n")
        finally:
            sys.stdout, sys.stderr = vechi



def _openssl(*argumente: str, cwd: Path) -> None:
    subprocess.run(["openssl", *argumente], cwd=cwd, check=True, capture_output=True, timeout=60)


@unittest.skipUnless(shutil.which("openssl"), "openssl lipsește (certificatele de probă se fac doar unde există)")
class TestTls112(unittest.TestCase):
    """1.12 (centrul, 26 dec 07:07): pe workstation certificatul site-ului nu se verifica (lipsea autoritatea din ce
    încarcă Python). O autoritate de probă, făcută aici, ține locul autorității lipsă: fără ea = oprit, ca pe Windows;
    cu `--ca-fisier` (și suma lui) = merge, cu verificarea pornită. Cheile de probă trăiesc doar în dosarul temporar."""

    PDF = b"%PDF-1.4 proba tls"
    PAGINA = b'<a href="ENVIII_Matematica_2025_Test_01_LRO.pdf">1</a>'

    @classmethod
    def setUpClass(cls):
        import ssl
        cls._tmp = tempfile.TemporaryDirectory()
        d = cls.d = Path(cls._tmp.name)
        _openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", "ca.pem", "-days", "2",
                 "-subj", "/CN=Autoritate de proba R4", "-addext", "basicConstraints=critical,CA:TRUE",
                 "-addext", "keyUsage=critical,keyCertSign,cRLSign", cwd=d)
        _openssl("req", "-newkey", "rsa:2048", "-nodes", "-keyout", "site.key", "-out", "site.csr",
                 "-subj", "/CN=127.0.0.1", cwd=d)
        (d / "ext.cnf").write_text("subjectAltName=IP:127.0.0.1\nbasicConstraints=CA:FALSE\n", encoding="ascii")
        _openssl("x509", "-req", "-in", "site.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial",
                 "-out", "site.pem", "-days", "2", "-extfile", "ext.cnf", cwd=d)
        cls.ca = d / "ca.pem"
        cls.ca_sha = hashlib.sha256(cls.ca.read_bytes()).hexdigest()
        cls.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        cls.tls.load_cert_chain(d / "site.pem", d / "site.key")

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.s = _Server({"/2025/": (200, {"Content-Type": "text/html"}, self.PAGINA),
                          "/2025/ENVIII_Matematica_2025_Test_01_LRO.pdf": (200, {}, self.PDF)}, tls=self.tls)

    def tearDown(self):
        self.s.opreste()

    def test_fara_autoritate_oprit_ca_pe_workstation(self):
        with tempfile.TemporaryDirectory() as d:
            r = _ruleaza_aduce(Path(d), self.s.baza)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("OPRIT: robots.txt nu se poate citi", r.stderr)
            self.assertIn("CERTIFICATE_VERIFY_FAILED", r.stderr)
            self.assertFalse((Path(d) / "MANIFEST_R4_SURSE.json").exists())
            self.assertEqual(self.s.cereri, [])                 # nicio cerere HTTP n-a ajuns la server

    def test_cu_ca_fisier_merge_cu_verificarea_pornita(self):
        with tempfile.TemporaryDirectory() as d:
            r = _ruleaza_aduce(Path(d), self.s.baza, "--ca-fisier", str(self.ca), "--ca-sha256", self.ca_sha)
            self.assertEqual(r.returncode, 0, r.stderr)
            man = json.loads((Path(d) / "MANIFEST_R4_SURSE.json").read_text(encoding="utf-8"))
            self.assertEqual(man["tls"]["ca_fisier"], {"nume": "ca.pem", "sha256": self.ca_sha, "certificate": 1})
            self.assertTrue(man["tls"]["verificare"].startswith("pornită"))
            self.assertTrue(any(j.startswith("certificate în plus: ca.pem") for j in man["jurnal"]))
            self.assertEqual([f["sha256"] for f in man["fisiere"]], [hashlib.sha256(self.PDF).hexdigest()])

    def test_suma_gresita_cheia_sau_fara_suma_refuzate_inainte_de_orice_cerere(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            cu_cheie = d / "cu_cheie.pem"
            cu_cheie.write_bytes(self.ca.read_bytes() + (self.d / "ca.key").read_bytes())
            cazuri = ((("--ca-fisier", str(self.ca), "--ca-sha256", "0" * 64), "suma fișierului de certificate"),
                      (("--ca-fisier", str(cu_cheie), "--ca-sha256", hashlib.sha256(cu_cheie.read_bytes()).hexdigest()),
                       "doar blocuri CERTIFICATE"),
                      (("--ca-fisier", str(self.ca)), "merg doar împreună"),
                      (("--ca-sha256", self.ca_sha), "merg doar împreună"))
            for extra, mesaj in cazuri:
                r = _ruleaza_aduce(d / "dest", self.s.baza, *extra)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(mesaj, r.stderr)
            self.assertEqual(self.s.cereri, [])
            self.assertFalse((d / "dest" / "MANIFEST_R4_SURSE.json").exists())

    def test_lant_doar_strangerea_de_mana(self):
        import ssl
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            r = _ruleaza_aduce(d / "a", self.s.baza, "--lant")              # ca pe workstation: nu se verifică
            self.assertEqual(r.returncode, 1, r.stderr)
            rez = json.loads((d / "a" / "LANT_R4.json").read_text(encoding="utf-8"))
            self.assertFalse(rez["verificat"])
            self.assertIn("certificatul nu se verifică", rez["eroare"])
            self.assertFalse((d / "a" / "LANT_R4.pem").exists())
            r = _ruleaza_aduce(d / "b", self.s.baza, "--lant", "--ca-fisier", str(self.ca), "--ca-sha256", self.ca_sha)
            self.assertEqual(r.returncode, 0, r.stderr)                     # ca pe TUF: se verifică, lanțul iese
            rez = json.loads((d / "b" / "LANT_R4.json").read_text(encoding="utf-8"))
            self.assertTrue(rez["verificat"])
            self.assertIn("Autoritate de proba R4", rez["certificatul_site"]["emitent"])
            pem = (d / "b" / "LANT_R4.pem").read_text(encoding="ascii")
            self.assertEqual(pem.count("BEGIN CERTIFICATE"), 1)
            self.assertNotIn("PRIVATE", pem)
            self.assertEqual(hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest(),
                             hashlib.sha256(ssl.PEM_cert_to_DER_cert(self.ca.read_text(encoding="ascii"))).hexdigest())
            self.assertEqual(rez["lant_pem"]["sha256"], hashlib.sha256((d / "b" / "LANT_R4.pem").read_bytes()).hexdigest())
            r = _ruleaza_aduce(d / "c", self.s.baza, "--lant", "--ca-fisier", str(d / "b" / "LANT_R4.pem"),
                               "--ca-sha256", rez["lant_pem"]["sha256"])     # lanțul de pe o mașină, folosit pe alta
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(self.s.cereri, [])                 # --lant nu trimite nicio cerere HTTP


class TestFaraOcolire112(unittest.TestCase):
    """1.12: nicio cale de a opri verificarea certificatului; lista de autorități din hub e cea cu suma scrisă."""

    def test_codul_nu_opreste_verificarea(self):
        import ssl
        cod = Path(aduce.__file__).read_text(encoding="utf-8")
        for rau in ("CERT_NONE", "_create_unverified_context", "check_hostname = False", "check_hostname=False"):
            self.assertNotIn(rau, cod)
        ctx, info = aduce.context_tls(None, None)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)
        self.assertIsNone(info["ca_fisier"])

    def test_lista_mozilla_din_hub(self):
        dosar = Path(aduce.__file__).resolve().parent.parent / "EXAMEN" / "certificate"
        sume = dosar / "SHA256SUMS"
        if not sume.exists():
            self.skipTest("lista de autorități nu e lângă program (copie fără dosarul EXAMEN)")
        sha, nume = sume.read_text(encoding="ascii").split()[:2]
        ctx, info = aduce.context_tls(dosar / nume, sha)
        self.assertEqual(info["ca_fisier"]["sha256"], sha)
        self.assertGreaterEqual(info["ca_fisier"]["certificate"], 100)
        self.assertGreaterEqual(info["magazin_cu_ca_fisier"]["x509_ca"], 100)


class TestCompara113(unittest.TestCase):
    """Versiunea 1.13 (centrul, 26 dec 12:50): S245 pe workstation a dat `63 la fel, 6 diferite sau lipsă`; cele 6 sunt
    PDF-urile `E_c_istorie_…` pe care manifestul TUF (1.5) le pusese la „matematica” și pe care regula 1.6 le scoate.
    Se folosește manifestul adevărat din hub (doar adrese și sume, fără texte)."""

    REF = Path(__file__).resolve().parent.parent / "EXAMEN" / "MANIFEST_R4_SURSE.json"

    def _ref(self) -> list:
        return json.loads(self.REF.read_text(encoding="utf-8"))["fisiere"]

    def test_ca_pe_workstation_63_la_fel_6_scoase_pe_nume(self):
        ref = self._ref()
        self.assertEqual(len(ref), 69)
        azi = [f for f in ref if "istorie" not in f["nume"]]      # ce a adus 1.12 pe workstation
        r = aduce.compara(ref, azi)
        self.assertEqual((r["la_fel"], r["diferite_sau_lipsa"]), (63, []))
        self.assertEqual(len(r["scoase_regula_1_6"]), 6)
        self.assertTrue(all(n.startswith("E_c_istorie_2026_") for n in r["scoase_regula_1_6"]))
        self.assertEqual(sum(f["octeti"] for f in ref if f["nume"] in r["scoase_regula_1_6"]), 1024408)

    def test_orice_alta_lipsa_sau_suma_ramane_oprire(self):
        ref = self._ref()
        azi = [f for f in ref if "istorie" not in f["nume"]]
        mat = next(k for k, f in enumerate(azi) if "matematica" in f["nume"].lower())
        r = aduce.compara(ref, azi[:mat] + azi[mat + 1:])               # lipsește un fișier de matematică
        self.assertEqual(len(r["diferite_sau_lipsa"]), 1)
        alta = [dict(f) for f in azi]
        alta[0]["sha256"] = "0" * 64                                      # altă sumă
        self.assertEqual(len(aduce.compara(ref, alta)["diferite_sau_lipsa"]), 1)
        plus = azi + [dict(azi[0], url=azi[0]["url"] + "?x")]           # un fișier în plus azi
        self.assertEqual(len(aduce.compara(ref, plus)["diferite_sau_lipsa"]), 1)

    def test_istoria_adusa_si_azi_se_compara_ca_oricare(self):
        ref = self._ref()
        azi = [dict(f) for f in ref]
        ist = next(f for f in azi if "istorie" in f["nume"])
        ist["sha256"] = "1" * 64
        r = aduce.compara(ref, azi)
        self.assertEqual((r["la_fel"], len(r["diferite_sau_lipsa"]), r["scoase_regula_1_6"]), (68, 1, []))

    def test_construieste_la_fel_cu_sau_fara_istoria_in_manifest(self):
        sume = []
        for cu in (True, False):
            with tempfile.TemporaryDirectory() as d:
                dest = Path(d)
                TestCititor16._dosar(None, dest, _subiect_cu_forme(), cu_istorie=cu)
                r = cz.construieste(dest, "propriu")
                self.assertEqual(r["itemi_pe_parte"], {"R4-EN-MAT": 2})
                self.assertEqual(r["scoase_bac_e_c_istorie"], 2 if cu else 0)
                sume.append(sha256_fisier(dest / "itemi_r4.jsonl"))
        self.assertEqual(sume[0], sume[1])


if __name__ == "__main__":
    unittest.main()
