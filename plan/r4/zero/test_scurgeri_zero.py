"""Testele regulii de scurgeri pentru linia de la zero (doar Python standard + numpy, ca `scurgeri.py`):

    python -m unittest test_scurgeri_zero -v

Textele de aici sunt **probe făcute de mână** („Enunț de probă …”, „alfa / beta …”), nu itemi de examen.
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scurgeri_zero as sz  # noqa: E402
from scurgeri import amprente, judeca, normal  # noqa: E402  (calea o pune sz)

FORMULA = "Instrucțiune de probă care se repetă la fiecare item din această probă scrisă"


def grup(nume, enunt, pasaj=None, parte="R4-EN-RO", an=2026, sesiune="examen"):
    prompt = (f"Text: {pasaj}\n" if pasaj else "") + f"Întrebare: {enunt}\nRăspuns:"
    return [{"grup": nume, "examen": parte, "an": an, "sesiune": sesiune, "conditie": "alegere",
             "prompt": prompt, "raspuns": f" {v} {nume}", "corect": i == 0}
            for i, v in enumerate(("alfa", "beta", "gama", "delta"))]


def enunt(k):
    return f"{FORMULA}. Enunț de probă numărul {k} cu cuvinte proprii, diferite de ale celorlalte grupuri"


def examen():
    it = []
    for k in range(1, 5):
        it += grup(f"g{k}", enunt(k))
    it += grup("m1", "Alt enunț de probă pentru matematică, fără nimic găsit în date, doar ca să fie", parte="R4-EN-MAT")
    return it


def gasite_din(*texte):
    return np.unique(np.concatenate([amprente(normal(t)) for t in texte]))


class TestFormuleComune(unittest.TestCase):
    def test_formula_gasita_nu_scoate_nimic(self):
        it = examen()
        rez = sz.judeca_zero(it, gasite_din("în date: " + FORMULA + " și altceva"), None)
        self.assertEqual(rez["excluse"], [])
        self.assertEqual(rez["ani_scosi"], [])
        self.assertEqual(rez["pe_parte"]["R4-EN-RO"]["atinse_doar_prin_formule_comune"], 4)
        self.assertEqual(rez["potriviri_ramase_in_ce_se_noteaza"], 0)
        self.assertEqual(rez["atinse_doar_prin_formule_comune_ramase"], 4)

    def test_contraproba_regula_veche_scoate_anul(self):
        it = examen()
        vechi = judeca(it, gasite_din("în date: " + FORMULA + " și altceva"), date(2024, 4, 30))
        self.assertEqual(vechi["ani_scosi"], ["EN 2026"])          # de aici vine schimbarea
        self.assertEqual(len(vechi["excluse"]), 5)

    def test_comune_doar_din_examen_si_pragul_3(self):
        it = examen()[:8]                                           # doar g1, g2: formula e în 2 grupuri < 3
        intrebari = {"g1": enunt(1), "g2": enunt(2)}
        self.assertEqual(sz.formule_comune(intrebari), set())
        rez = sz.judeca_zero(it, gasite_din(FORMULA), None)
        self.assertEqual(sorted(rez["excluse"]), ["g1", "g2"])      # sub prag: bucata se socotește proprie
        self.assertEqual(rez["ani_scosi"], ["EN 2026"])


class TestBucatiProprii(unittest.TestCase):
    def test_un_item_propriu_iese_doar_el(self):
        rez = sz.judeca_zero(examen(), gasite_din(enunt(3)), None)
        self.assertEqual(rez["excluse"], ["g3"])
        self.assertEqual(rez["ani_scosi"], [])
        self.assertEqual(rez["potriviri_ramase_in_ce_se_noteaza"], 0)

    def test_doi_itemi_proprii_scot_anul(self):
        rez = sz.judeca_zero(examen(), gasite_din(enunt(1), enunt(2)), None)
        self.assertEqual(rez["ani_scosi"], ["EN 2026"])
        self.assertEqual(sorted(rez["excluse"]), ["g1", "g2", "g3", "g4", "m1"])
        self.assertEqual(rez["potriviri_ramase_in_ce_se_noteaza"], 0)

    def test_pasaj_peste_jumatate_iese(self):
        pasaj = "Pasaj de probă lung, scris de mână pentru test, cu destule litere ca să aibă multe amprente"
        it = examen() + grup("p1", "Enunț de probă cu pasaj, singular, fără formula comună a celorlalte", pasaj=pasaj)
        rez = sz.judeca_zero(it, gasite_din(pasaj), None)
        self.assertEqual(rez["excluse"], ["p1"])


class TestData(unittest.TestCase):
    def test_data_doar_de_la_web(self):
        cai, d, _r = sz.citeste_surse({"surse": [
            {"cale": "a.txt", "fel": "web", "data": "2024-04-30"},
            {"cale": "adrian.txt", "fel": "direct", "data": "2026-12-27"},
            {"cale": "carte.txt", "fel": "carte", "data": "2026-11-01"}]})
        self.assertEqual(d, date(2024, 4, 30))
        it = examen() + grup("s24", "Enunț de probă de la simularea din 2024, fără formula comună", an=2024,
                             sesiune="simulare") + grup("e24", "Enunț de probă de la examenul din 2024, singular",
                                                        an=2024)
        rez = sz.judeca_zero(it, np.zeros(0, np.uint64), d)
        self.assertEqual(rez["excluse"], ["s24"])                   # examenul 2024 (1 iunie) > 30 apr 2024 rămâne

    def test_fara_web_fara_data(self):
        _c, d, _r = sz.citeste_surse({"surse": [{"cale": "adrian.txt", "fel": "direct"}]})
        self.assertIsNone(d)
        self.assertEqual(sz.judeca_zero(examen(), np.zeros(0, np.uint64), d)["excluse"], [])

    def test_wiki_nu_muta_data(self):
        # zero-1.1: o copie Wikimedia din 1 dec 2026 nu scoate prin dată anul 2026; doar textul o poate face
        _c, d, r = sz.citeste_surse({"surse": [
            {"cale": "wikisource.jsonl", "fel": "wiki", "data": "2026-12-01"},
            {"cale": "wikipedia.txt", "fel": "wiki", "data": "2023-11-01"},
            {"cale": "adrian.txt", "fel": "direct"}]})
        self.assertIsNone(d)
        self.assertEqual([x["data"] for x in r], ["2026-12-01", "2023-11-01", None])
        it = examen() + grup("s26", "Enunț de probă de la simularea din 2026, fără formula comună", sesiune="simulare")
        self.assertEqual(sz.judeca_zero(it, np.zeros(0, np.uint64), d)["excluse"], [])
        # textul rămâne la fel de strict: o bucată proprie găsită în copia wiki scoate itemul
        self.assertEqual(sz.judeca_zero(it, gasite_din(enunt(2)), d)["excluse"], ["g2"])

    def test_contraproba_aceeasi_copie_ca_web_scoate_tot_2026(self):
        # de aici vine zero-1.1: aceeași copie trecută `web` scoate prin dată tot anul 2026 (examen și simulare)
        _c, d, _r = sz.citeste_surse({"surse": [{"cale": "wikisource.jsonl", "fel": "web", "data": "2026-12-01"}]})
        self.assertEqual(d, date(2026, 12, 1))
        it = examen() + grup("s26", "Enunț de probă de la simularea din 2026, fără formula comună", sesiune="simulare")
        rez = sz.judeca_zero(it, np.zeros(0, np.uint64), d)
        self.assertEqual(len(rez["excluse"]), 6)
        self.assertEqual(set(rez["motive"]), {"publicat înainte de cea mai nouă sursă culeasă de pe web"})

    def test_refuzuri(self):
        for o in ({}, {"surse": []}, {"surse": [{"cale": "a", "fel": "web"}]},
                  {"surse": [{"cale": "a", "fel": "alt"}]}, {"surse": [{"fel": "carte"}]},
                  {"surse": [{"cale": "a", "fel": "wiki"}]}):
            with self.assertRaises(sz.SurseGresite):
                sz.citeste_surse(o)


class TestCapLaCap(unittest.TestCase):
    def ruleaza(self, d: Path, surse: dict) -> tuple[int, str]:
        (d / "surse.json").write_text(json.dumps(surse), "utf-8")
        f = io.StringIO()
        with redirect_stdout(f):
            cod = sz.main(["--dest", str(d), "--surse", str(d / "surse.json"), "--iesire", str(d / "o.json")])
        return cod, f.getvalue()

    def test_main_si_cheile_pentru_noteaza(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            with (d / "itemi_r4.jsonl").open("w", encoding="utf-8") as f:
                for r in examen():
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            (d / "web.txt").write_text("Copie web de probă. " + FORMULA + ". " + enunt(4), "utf-8")
            (d / "adrian.txt").write_text("Întrebare: probă\nRăspuns: probă scrisă de mână", "utf-8")
            cod, out = self.ruleaza(d, {"surse": [{"cale": str(d / "web.txt"), "fel": "web", "data": "2024-04-30"},
                                                  {"cale": str(d / "adrian.txt"), "fel": "direct"}]})
            self.assertEqual(cod, 0, out)
            o = json.loads((d / "o.json").read_text("utf-8"))
            self.assertEqual(o["excluse"], ["g4"])
            self.assertEqual(o["potriviri_ramase_in_ce_se_noteaza"], 0)
            self.assertEqual(o["versiune"], "zero-1.1")
            self.assertIsNone(o["data_copii_wiki"])
            self.assertEqual([s["fel"] for s in o["surse"]], ["web", "direct"])

    def test_sursa_lipsa_opreste(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            cod, out = self.ruleaza(d, {"surse": [{"cale": str(d / "nu-e.txt"), "fel": "carte"}]})
            self.assertEqual(cod, 2)
            self.assertIn("OPRIT", out)
            cod, out = self.ruleaza(d, {"surse": [{"cale": str(d / "nu-e.txt"), "fel": "web"}]})
            self.assertEqual(cod, 2)
            self.assertFalse((d / "o.json").exists())


if __name__ == "__main__":
    unittest.main()
