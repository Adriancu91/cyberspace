"""Testele diagnosticului R4 (doar Python standard + numpy, ca `scurgeri.py`):

    python -m unittest test_diagnostic -v

Textele de aici sunt **probe făcute de mână** („Enunț de probă …”, „alfa / beta …”), nu itemi de examen.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagnostic_scurgeri as ds  # noqa: E402
from scurgeri import amprente, normal, texte_examen  # noqa: E402  (calea o pune ds)

FORMULA = "Instrucțiune de probă care se repetă la fiecare item din această probă scrisă"


def grup(nume: str, enunt: str, pasaj: str | None = None, parte: str = "R4-EN-RO", an: int = 2026) -> list[dict]:
    prompt = (f"Text: {pasaj}\n" if pasaj else "") + f"Întrebare: {enunt}\nRăspuns:"
    return [{"grup": nume, "examen": parte, "an": an, "sesiune": "examen", "conditie": "alegere",
             "prompt": prompt, "raspuns": f" {v} {nume}", "corect": i == 0}
            for i, v in enumerate(("alfa", "beta", "gama", "delta"))]


def itemi_proba() -> list[dict]:
    it = []
    for k in range(1, 4):
        it += grup(f"g{k}", f"{FORMULA}. Enunț de probă numărul {k} despre altceva decât celelalte")
    it += grup("g4", "Enunț de probă singular, fără instrucțiunea comună, cu cuvinte proprii lui",
               pasaj="Pasaj de probă lung, scris de mână pentru test, cu destule litere ca să aibă amprente multe")
    it += grup("g5", "Alt enunț de probă pentru matematică, fără nimic găsit în antrenare", parte="R4-EN-MAT")
    return it


def amp(text: str) -> np.ndarray:
    return np.unique(amprente(normal(text)))


class TestDiagnostic(unittest.TestCase):
    def test_formula_comuna_vs_continut(self):
        it = itemi_proba()
        intr, pas, _m = texte_examen(it)
        gasite = np.union1d(amp(FORMULA)[:5], amp(intr["g4"])[-3:])      # formula (în g1–g3) + o bucată proprie g4
        r = ds.diagnostic(it, gasite)
        ro = r["pe_parte"]["R4-EN-RO"]
        self.assertEqual(ro["grupuri"], 4)
        self.assertEqual(ro["atinse"], 4)
        self.assertEqual(ro["atinse_doar_prin_formule_comune"], 3)        # g1–g3; g4 are bucată proprie
        self.assertEqual(ro["amprente_gasite_pe_grup"]["4-10"], 3)
        self.assertEqual(ro["amprente_gasite_pe_grup"]["2-3"], 1)
        self.assertEqual(r["pe_parte"]["R4-EN-MAT"]["atinse"], 0)
        self.assertEqual(r["pe_an"]["EN 2026"], {"grupuri": 5, "atinse": 4, "atinse_doar_prin_formule_comune": 3})
        self.assertEqual(r["amprente_gasite_total"], 8)
        self.assertEqual(r["amprente_gasite_comune"], 5)
        self.assertEqual(ro["cu_pasaj"], 1)
        self.assertEqual(ro["acoperire_pasaj"]["0"], 1)
        ds.doar_numere(r)

    def test_pasaj_acoperit(self):
        it = itemi_proba()
        _i, pas, _m = texte_examen(it)
        r = ds.diagnostic(it, amp(pas["g4"]))
        self.assertEqual(r["pe_parte"]["R4-EN-RO"]["acoperire_pasaj"]["50% sau mai mult"], 1)
        self.assertEqual(r["pe_parte"]["R4-EN-RO"]["atinse"], 0)          # pasajul nu e în întrebare

    def test_trepte(self):
        self.assertEqual(ds._treapta(3, ds.TREPTE_N), "2-3")
        self.assertEqual(ds._treapta(11, ds.TREPTE_N), "11+")
        self.assertEqual(ds._treapta(0.05, ds.TREPTE_PARTE), "5-25%")
        self.assertEqual(ds._treapta(1.0, ds.TREPTE_PARTE), "50% sau mai mult")
        self.assertEqual(ds._treapta(0.0, ds.TREPTE_PASAJ), "0")
        self.assertEqual(ds._treapta(0.01, ds.TREPTE_PASAJ), "sub 10%")

    def test_doar_numere_refuza_text(self):
        with self.assertRaises(ValueError):
            ds.doar_numere({"pe_parte": {"R4-EN-RO": {"atinse": "Enunț de probă"}}})
        with self.assertRaises(ValueError):
            ds.doar_numere({"x" * 41: 1})
        ds.doar_numere({"versiune": "1.0", "a": {"b": 2, "c": 0.5}})

    def test_main_la_fel_si_diferit(self):
        it = itemi_proba()
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            (dest / "itemi_r4.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in it),
                                                 encoding="utf-8")
            gasite = amp(FORMULA)[:5]
            sj = {"pe_grup": {g: {"intrebare_gasite": 5, "din": 99} for g in ("g1", "g2", "g3")},
                  "amprente_gasite": [int(x) for x in gasite]}
            (dest / "s.json").write_text(json.dumps(sj), encoding="utf-8")
            self.assertEqual(ds.main(["--dest", d, "--scurgeri", str(dest / "s.json"), "--iesire",
                                      str(dest / "o.json")]), 0)
            o = json.loads((dest / "o.json").read_text(encoding="utf-8"))
            self.assertEqual(o["atinse_la_fel_ca_scurgeri"], 1)
            text = (dest / "o.json").read_text(encoding="utf-8")
            self.assertNotIn("probă", text)                                  # niciun text de item în ieșire
            self.assertNotIn("g1", text)                                     # niciun nume de grup
            sj["pe_grup"]["g4"] = {"intrebare_gasite": 1, "din": 99}         # scurgeri spune altceva → stop
            (dest / "s.json").write_text(json.dumps(sj), encoding="utf-8")
            self.assertEqual(ds.main(["--dest", d, "--scurgeri", str(dest / "s.json"), "--iesire",
                                      str(dest / "o.json")]), 1)


if __name__ == "__main__":
    unittest.main()
