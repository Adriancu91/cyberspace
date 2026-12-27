"""Testele CM-1 (Python standard; `scurgeri_cm` cere și numpy, ca R4):

    python -m unittest test_cm -v

Textele de aici sunt **probe făcute de mână** („replică de probă …”), nu itemi de examen și nu text de antrenare.
"""

from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import construieste_cm as cc  # noqa: E402
import noteaza_cm as nc  # noqa: E402
import scoate_din_set as sd  # noqa: E402
import scurgeri_cm as sc  # noqa: E402
from scurgeri import amprente, normal  # noqa: E402  (calea o pune scurgeri_cm)

FORMULA = "Formulă de probă care se repetă la mai multe replici, ca o salutare lungă"


def fir(id_, an, q, a, parte):
    return {"id": id_, "fel": "dialog_wiki", "parte": parte, "titlu": f"Wikipedia:{parte}/Arhivă/{an}", "an": an,
            "sectiune": "probă", "replici": [q, a, "mulțumesc, replică de probă"], "sursa": "probă",
            "licenta": "CC BY-SA 4.0 / GFDL"}


def xq(id_, titlu, par, q, r):
    return {"id": f"xquad_ro:{id_}", "fel": "text_fapt", "titlu_en": titlu, "paragraf": par,
            "prompt": f"Text: Paragraf de probă {titlu} {par}, cu litere destule ca să aibă amprente multe și "
                      f"diferite de celelalte paragrafe de probă din test.\nÎntrebare: {q}\nRăspuns:",
            "raspuns": r, "cheie": [r], "sursa": "probă", "licenta": "CC BY-SA 4.0"}


def scrie(cale: Path, randuri):
    with cale.open("w", encoding="utf-8") as f:
        for r in randuri:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def pregateste(d: Path) -> Path:
    e = d / "extrase"
    e.mkdir()
    scrie(e / "wiki_oracol.jsonl", [
        fir("o22", 2022, "Întrebare de probă din 2022, prea veche", "Răspuns de probă din 2022", "Oracol"),
        fir("o23", 2023, "Întrebare de probă din 2023 la oracol", "Răspuns de probă din 2023 la oracol", "Oracol"),
        fir("o24", 2024, "Întrebare de probă din 2024 la oracol", "Răspuns de probă din 2024 la oracol", "Oracol"),
        fir("o25", 2025, "Întrebare de probă scoasă pentru EC-1", "Răspuns de probă scos", "Oracol"),
        fir("o26", 2026, "scurtă", "Răspuns de probă cu întrebarea prea scurtă", "Oracol")])
    scrie(e / "wiki_cafenea.jsonl", [fir(f"c{k}", 2023 + k % 3, f"Cerere de probă numărul {k} la cafenea",
                                         f"Răspuns de probă numărul {k}\npe două rânduri", "Cafenea")
                                     for k in range(6)])
    scrie(e / "xquad_ro.jsonl", [xq(f"{t}{p}{q}", t, p, f"Întrebare de probă {t}{p}{q}?", f"răspuns {t}{p}{q}")
                                 for t in "AB" for p in (0, 1) for q in (0, 1)])
    sume = {n: hashlib.sha256((e / n).read_bytes()).hexdigest() for n in cc.INTRARI.values()}
    sup = {"surse": {"wiki_oracol": {"id_scoase": ["o25"]}, "xquad_ro": {"id_scoase": ["xquad_ro:A00", "xquad_ro:A10",
                                                                                     "xquad_ro:B00", "xquad_ro:B10"]}},
           "iesiri_extrage_sha256": sume}
    (d / "sup.json").write_text(json.dumps(sup), "utf-8")
    return e


def construieste(d: Path) -> tuple[int, str]:
    f = io.StringIO()
    with redirect_stdout(f):
        cod = cc.main(["--extrase", str(d / "extrase"), "--suprapunere", str(d / "sup.json"), "--iesire", str(d / "o")])
    return cod, f.getvalue()


class TestConstruieste(unittest.TestCase):
    def setUp(self):
        self._n = (cc.N_CAFENEA, cc.N_XQUAD)
        cc.N_CAFENEA, cc.N_XQUAD = 2, 2

    def tearDown(self):
        cc.N_CAFENEA, cc.N_XQUAD = self._n

    def test_regula(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            pregateste(d)
            cod, out = construieste(d)
            self.assertEqual(cod, 0, out)
            it = cc.citeste_jsonl(d / "o" / cc.ITEMI)
            o = [i["id_sursa"] for i in it if i["fel"] == "cm_oracol"]
            self.assertEqual(o, ["o23", "o24"])                     # ≥ 2023, fără EC-1, fără cea prea scurtă
            c = [i for i in it if i["fel"] == "cm_cafenea"]
            asteptat = sorted((f"c{k}" for k in range(6)), key=cc.ordine)[:2]
            self.assertEqual([i["id_sursa"] for i in c], asteptat)  # ordinea după sumă, nu de mână
            self.assertNotIn("\n", c[0]["raspuns"])                 # un singur rând, cuvintele neschimbate
            self.assertTrue(c[0]["raspuns"].startswith(" Răspuns de probă numărul"))
            x = [i for i in it if i["fel"] == "cm_xquad"]
            self.assertEqual(len({i["paragraf"] for i in x}), 2)    # paragrafe întregi până la ≥ 2 întrebări
            afara = (d / "o" / "id_scoase_din_antrenare.txt").read_text("utf-8").splitlines()[1:]
            for i in it:
                self.assertIn(i["id_sursa"], afara)
            self.assertEqual(sum(1 for a in afara if a.startswith("xquad_ro:")), 4)  # și întrebarea EC-1 a paragrafului
            num = json.loads((d / "o" / "numaratori.json").read_text("utf-8"))
            self.assertEqual(num["itemi"], len(it))
            self.assertFalse(any(isinstance(v, str) and "probă" in v for v in num.values()))

    def test_suma_gresita_refuza(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            e = pregateste(d)
            with (e / "xquad_ro.jsonl").open("a", encoding="utf-8") as f:
                f.write("\n")
            cod, out = construieste(d)
            self.assertEqual(cod, 2)
            self.assertIn("REFUZ", out)
            self.assertFalse((d / "o").exists())

    def test_la_fel_de_doua_ori(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            pregateste(d)
            construieste(d)
            s1 = (d / "o" / "SHA256SUMS").read_text("utf-8")
            construieste(d)
            self.assertEqual(s1, (d / "o" / "SHA256SUMS").read_text("utf-8"))


def item(i, fel, q, a, par=None):
    prompt = (f"Text: {par}\n" if par else "") + f"Întrebare: {q}\nRăspuns:"
    return {"id": i, "fel": fel, "prompt": prompt, "raspuns": " " + a, "paragraf": ("P:" + par[:5]) if par else None}


def gasite_din(*t):
    return np.unique(np.concatenate([amprente(normal(x)) for x in t]))


class TestScurgeri(unittest.TestCase):
    def itemi(self):
        return [item(f"d{k}", "cm_cafenea", f"{FORMULA}. Cerere de probă {k} cu destule cuvinte proprii ale ei",
                     f"Răspuns de probă {k}") for k in range(3)]

    def test_formula_comuna_nu_scoate(self):
        r = sc.judeca_cm(self.itemi(), gasite_din(FORMULA))
        self.assertEqual(r["excluse"], [])
        self.assertEqual(r["atinse_doar_prin_formule_comune"], 3)
        self.assertEqual(r["potriviri_ramase_in_ce_se_noteaza"], 0)

    def test_bucata_proprie_scoate(self):
        it = self.itemi()
        r = sc.judeca_cm(it, gasite_din("Cerere de probă 1 cu destule cuvinte proprii ale ei"))
        self.assertEqual(r["excluse"], ["d1"])

    def test_paragraful_scoate_toate_intrebarile_lui(self):
        par = "Paragraf de probă lung, cu destule litere ca să aibă multe amprente, scris de mână pentru test"
        it = self.itemi() + [item("x1", "cm_xquad", "Întrebare de probă unu?", "unu", par),
                             item("x2", "cm_xquad", "Întrebare de probă doi?", "doi", par)]
        r = sc.judeca_cm(it, gasite_din(par))
        self.assertEqual(r["excluse"], ["x1", "x2"])
        self.assertEqual(r["paragrafe_scoase"], 1)


class TestNoteaza(unittest.TestCase):
    def date(self):
        it = [item("o1", "cm_oracol", "q o1", "aa"), item("c1", "cm_cafenea", "q c1", "bbbb"),
              item("x1", "cm_xquad", "q x1", "ă")]
        biti = {i["id"]: {"id": i["id"], "biti": 8.0, "octeti": len(i["raspuns"].encode("utf-8"))} for i in it}
        return it, biti

    def test_bpb_pe_octeti(self):
        it, biti = self.date()
        r = nc.noteaza(it, biti, set())
        self.assertAlmostEqual(r["parti"]["CM-D"]["bpb"], 16 / 8)   # (8 + 8) / (3 + 5)
        self.assertEqual(r["parti"]["CM-X"]["octeti"], 3)
        self.assertFalse(r["valabil"])                             # sub 150 / 150: doar scris

    def test_reuniunea_si_refuzuri(self):
        it, biti = self.date()
        r = nc.noteaza(it, {k: v for k, v in biti.items() if k != "c1"}, {"c1"})
        self.assertEqual(r["parti"]["CM-C"]["itemi"], 0)
        with self.assertRaises(nc.Refuz):
            nc.noteaza(it, {k: v for k, v in biti.items() if k != "c1"}, set())
        biti["o1"]["octeti"] = 99
        with self.assertRaises(nc.Refuz):
            nc.noteaza(it, biti, set())

    def test_main_refuza_scurgeri_nenule(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            it, biti = self.date()
            scrie(d / nc.ITEMI, it)
            (d / "SHA256SUMS").write_text(f"{nc.sha256(d / nc.ITEMI)}  {nc.ITEMI}\n", "utf-8")
            scrie(d / "biti.jsonl", biti.values())
            (d / "s1.json").write_text(json.dumps({"excluse": [], "potriviri_ramase_in_ce_se_noteaza": 0}), "utf-8")
            (d / "s2.json").write_text(json.dumps({"excluse": [], "potriviri_ramase_in_ce_se_noteaza": 1}), "utf-8")
            arg = ["--dosar", str(d), "--biti", str(d / "biti.jsonl"), "--iesire", str(d / "n.json"), "--excluse"]
            f = io.StringIO()
            with redirect_stdout(f):
                self.assertEqual(nc.main(arg + [str(d / "s1.json")]), 0)
                self.assertEqual(nc.main(arg + [str(d / "s1.json"), str(d / "s2.json")]), 2)
                (d / nc.ITEMI).write_text("", "utf-8")
                self.assertEqual(nc.main(arg + [str(d / "s1.json")]), 2)  # suma nu se mai potrivește


class TestScoateDinSet(unittest.TestCase):
    def test_normal_ca_la_r4(self):
        t = "Ţara  Şi\nŞcoala de PROBĂ"
        self.assertEqual(sd.normal(t), normal(t))

    def ruleaza(self, d: Path, set_):
        itemi = [item(f"d{k}", "cm_cafenea", f"{FORMULA}. Cerere de probă {k} cu destule cuvinte proprii ale ei",
                      f"Răspuns de probă {k}") for k in range(3)]
        scrie(d / "itemi.jsonl", itemi)
        scrie(d / "set.jsonl", set_)
        f = io.StringIO()
        with redirect_stdout(f):
            cod = sd.main(["--itemi", str(d / "itemi.jsonl"), "--set", str(d / "set.jsonl"),
                           "--ids-scoase", str(d / "ids.txt"), "--numaratori", str(d / "num.json")])
        return cod

    def test_scoate_doar_bucatile_proprii(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            cod = self.ruleaza(d, [
                {"id": "s1", "replici": ["salut", "Ştiu: cerere de probă 2 cu destule cuvinte proprii ale ei"]},
                {"id": "s2", "text": "În set: " + FORMULA + ", și nimic altceva din examen."},
                {"id": "s3", "text": "Altceva de probă, fără legătură."}])
            self.assertEqual(cod, 0)
            self.assertEqual((d / "ids.txt").read_text("utf-8").splitlines()[1:], ["s1"])
            self.assertEqual(json.loads((d / "num.json").read_text("utf-8"))["raman"], 2)

    def test_id_rau_refuza(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            cod = self.ruleaza(d, [{"id": "a|b", "text": "cerere de probă 1 cu destule cuvinte proprii ale ei"}])
            self.assertEqual(cod, 2)
            self.assertFalse((d / "ids.txt").exists())


if __name__ == "__main__":
    unittest.main()
