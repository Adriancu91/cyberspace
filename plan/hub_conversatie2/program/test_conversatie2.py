"""Testele programelor din `conversatie-2/program/` (doar Python standard): python -m unittest test_conversatie2"""

from __future__ import annotations

import bz2
import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aduna  # noqa: E402
import extrage  # noqa: E402
import suprapunere  # noqa: E402
from comun import bucati_cuvinte, bucati_litere, pliaza, prompt_intrebare  # noqa: E402

GAZDE = {"exemplu.ro"}


class _Raspuns(io.BytesIO):
    def __init__(self, date: bytes, url: str):
        super().__init__(date)
        self._url = url

    def geturl(self):
        return self._url

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


class TestComun(unittest.TestCase):
    def test_pliaza_si_bucati(self):
        self.assertEqual(pliaza("Ştiaţi că  Brâncuşi?"), "stiati ca brancusi")
        self.assertIn("unu doi trei patru cinci sase", bucati_cuvinte("Unu, doi, trei, patru, cinci, șase, șapte"))
        self.assertTrue(all(len(b) == 50 for b in bucati_litere("a" * 120)))

    def test_prompt(self):
        self.assertEqual(prompt_intrebare("Ce?", "T"), "Text: T\nÎntrebare: Ce?\nRăspuns:")
        self.assertEqual(prompt_intrebare("Ce?"), "Întrebare: Ce?\nRăspuns:")


class TestAduna(unittest.TestCase):
    def test_gazda_si_schema(self):
        with self.assertRaises(aduna.Refuz):
            aduna.verifica_adresa("https://alt.ro/x", GAZDE)
        with self.assertRaises(aduna.Refuz):
            aduna.verifica_adresa("http://exemplu.ro/x", GAZDE)
        aduna.verifica_adresa("https://exemplu.ro/x", GAZDE)

    def test_redirectionare_refuzata(self):
        h = aduna._DoarAceeasiGazda(GAZDE)
        with self.assertRaises(aduna.Refuz):
            h.redirect_request(None, None, 302, "", {}, "https://alt.ro/y")

    def test_raspuns_final_pe_alta_gazda_si_plafon(self):
        with tempfile.TemporaryDirectory() as d:
            t = Path(d) / "f.part"
            with self.assertRaises(aduna.Refuz):
                aduna.descarca("https://exemplu.ro/a", t, GAZDE, 100,
                               deschide=lambda req, timeout: _Raspuns(b"x", "https://alt.ro/a"))
            with self.assertRaises(aduna.Refuz):
                aduna.descarca("https://exemplu.ro/a", t, GAZDE, 10,
                               deschide=lambda req, timeout: _Raspuns(b"y" * 11, "https://exemplu.ro/a"))
            n, h, _ = aduna.descarca("https://exemplu.ro/a", t, GAZDE, 10,
                                     deschide=lambda req, timeout: _Raspuns(b"abc", "https://exemplu.ro/a"))
            self.assertEqual((n, h[:8]), (3, "ba7816bf"))

    def test_judeca(self):
        s = {"sha256": "aa", "octeti": 3, "se_schimba": True}
        self.assertEqual(aduna.judeca(s, 3, "aa", "", False), "bun")
        self.assertEqual(aduna.judeca(s, 3, "bb", "", False), "respins")
        self.assertEqual(aduna.judeca(s, 3, "bb", "", True), "alta_decat_lista")
        self.assertEqual(aduna.judeca({"sha256": "aa", "octeti": 3}, 3, "bb", "", True), "respins")
        self.assertEqual(aduna.judeca({"sha256": None, "sha1_publicat": "c1"}, 9, "x", "c1", False), "bun")

    def test_lista_reala(self):
        l = aduna.citeste_lista()
        for s in l["surse"]:
            aduna.verifica_adresa(s["url"], set(l["gazde_permise"]))
            self.assertTrue(s["sha256"] and len(s["sha256"]) == 64, s["id"])
            self.assertTrue(s["licenta"] and s["licenta_la_sursa"], s["id"])


class TestExtrage(unittest.TestCase):
    def test_xquad(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.json"
            p.write_text(json.dumps({"data": [{"title": "T", "paragraphs": [{"context": "Ana are mere.", "qas": [
                {"id": "q1", "question": "Ce are Ana?", "answers": [{"text": "mere", "answer_start": 8}]}]}]}]}), "utf-8")
            r = list(extrage.xquad(p))
            self.assertEqual(r[0]["prompt"], "Text: Ana are mere.\nÎntrebare: Ce are Ana?\nRăspuns:")
            self.assertEqual((r[0]["raspuns"], r[0]["licenta"]), ("mere", "CC BY-SA 4.0"))

    def test_tatoeba(self):
        with tempfile.TemporaryDirectory() as d:
            p, l = Path(d) / "s.bz2", Path(d) / "l.bz2"
            p.write_bytes(bz2.compress("1\tron\tCe faci?\tana\tx\ty\n2\tron\tBine.\tion\tx\ty\n".encode()))
            l.write_bytes(bz2.compress(b"1\t99\n"))
            r = list(extrage.tatoeba(p, l))
            self.assertEqual([(x["autor"], x["are_traducere_eng"], x["intrebare"]) for x in r],
                             [("ana", True, True), ("ion", False, False)])

    def test_massive(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.tar.gz"
            rand = json.dumps({"id": "7", "utt": "pune o alarmă", "partition": "train", "scenario": "alarm",
                               "worker_id": "secret"}).encode() + b"\n"
            with tarfile.open(p, "w:gz") as t:
                ti = tarfile.TarInfo("1.1/data/ro-RO.jsonl")
                ti.size = len(rand)
                t.addfile(ti, io.BytesIO(rand))
            r = list(extrage.massive(p))
            self.assertEqual(r[0]["text"], "pune o alarmă")
            self.assertNotIn("worker_id", r[0])

    def test_wiki_dialog_fara_semnaturi(self):
        sec = ("Cum adaug o sursă la articolul despre râuri, să nu fie ștearsă? [[Utilizator:Ana|Ana]] "
               "([[Discuție utilizator:Ana|discuție]]) 3 martie 2020 14:05 (EET)\n"
               ":Folosești eticheta ref, ca în ghid, și pui sursa în ea. --[[Utilizator:Ion|Ion]] 3 martie 2020 15:00 (EET)\n"
               "::Mulțumesc mult, merge acum și nu mai e ștearsă! 10.0.0.1 3 martie 2020 16:00 (EET)")
        rep = extrage.replici_discutie(sec)
        self.assertEqual(len(rep), 3)
        tot = " ".join(rep)
        for interzis in ("Ana", "Ion", "Utilizator", "10.0.0.1", "14:05", "2020"):
            self.assertNotIn(interzis, tot)
        # o replică care pomenește un utilizator al paginii se lasă deoparte întreagă (aici replica fără semnătură
        # se lipește de cea care urmează, deci pleacă amândouă)
        rep2 = extrage.replici_discutie(sec + "\n:::Ion are dreptate aici, mersi. [[Utilizator:Ana|Ana]] 4 martie 2020 10:00 (EET)")
        self.assertEqual(rep2, rep[:2])

    def test_wiki_date_personale_si_alta_limba(self):
        sec = ("Salut, vreau să învăț și eu programare, îmi scrieți la ana.pop@exemplu.ro sau la 0722 123 456? "
               "[[Utilizator:X1|X1]] 1 mai 2021 10:00 (EEST)\n"
               ":Mi ne parolas la rumanan lingvon, sed mi skribas en Esperanto. [[Utilizator:Y2|Y2]] 1 mai 2021 11:00 (EEST)\n"
               ":Eu zic să înveți întâi matematica, apoi un limbaj simplu, cu răbdare. [[Utilizator:Z3|Z3]] 1 mai 2021 12:00 (EEST)")
        self.assertEqual(extrage.replici_discutie(sec), ["Eu zic să înveți întâi matematica, apoi un limbaj simplu, cu răbdare."])
        sec2 = ("Așa cum a spus @ mai sus, e bine să fie șters. [[Utilizator:Q1|Q1]] 1 mai 2021 10:00 (EEST)\n"
                ":Sunt de acord, dar nu azi. Discuție • Jurnale • Drepturi 2:31 (EET)\n")
        self.assertEqual(extrage.replici_discutie(sec2), ["Sunt de acord, dar nu azi."])

    def test_wiki_pagini_si_stiati(self):
        xml = ("<mediawiki><page><title>Wikipedia:Știați că/2020</title><ns>4</ns><revision><text>"
               "* ...că [[Brâncuși|Constantin Brâncuși]] a plecat pe jos la Paris?\n* text fără întrebare\n"
               "</text></revision></page><page><title>Brâncuși</title><ns>0</ns><revision><text>articol</text>"
               "</revision></page><page><title>Wikipedia:Cafenea/Arhivă</title><ns>4</ns><revision><text>"
               "== Ajutor ==\nCum fac un tabel nou în pagină, să se vadă bine? [[Utilizator:A|A]] 1 mai 2021 10:00 (EEST)\n"
               ":Vezi pagina de ajutor pentru tabele, este acolo și un exemplu. [[Utilizator:B|B]] 1 mai 2021 11:00 (EEST)\n"
               "</text></revision></page></mediawiki>")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "w.xml.bz2"
            p.write_bytes(bz2.compress(xml.encode()))
            dialog, stiati, titluri = extrage.wiki(p)
            self.assertEqual(len(titluri), 2)
            self.assertEqual([s["text"] for s in stiati], ["...că Constantin Brâncuși a plecat pe jos la Paris?"])
            self.assertEqual(dialog[0]["replici"], ["Cum fac un tabel nou în pagină, să se vadă bine?", "Vezi pagina de ajutor pentru tabele, este acolo și un exemplu."])


class TestSuprapunere(unittest.TestCase):
    EC1 = {"texte_scurte": ["Ce populație are orașul Țărmure din județul Alba?", "Țărmure are 258 locuitori."],
           "texte_lungi": ["Ciclul Calvin este o etapă din fotosinteză care cuprinde acele reacții chimice de conversie."],
           "subiecte": ["Țărmure"], "titluri": ["Venezuela", "Aceasta", "Golful Mexic"]}

    def test_masuri(self):
        surse = {"s": [
            {"id": "a", "text": "Spune-mi: ce populație are orașul Țărmure din județul Alba?"},      # 6 cuvinte + subiect
            {"id": "b", "text": "Știm că ciclul Calvin este o etapă din fotosinteză care cuprinde acele reacții."},  # 50 lit.
            {"id": "c", "text": "Am fost în Venezuela anul trecut."},                                  # titlu
            {"id": "d", "text": "Aceasta este casa mea. Venezuela e departe."},                        # nimic (început)
            {"id": "e", "text": "Ploaia cade încet peste dealurile din Golful Mexic."},                # titlu, 2 cuvinte
        ]}
        r = suprapunere.masoara(self.EC1, surse)["surse"]["s"]
        self.assertEqual(r["id_scoase"], ["a", "b", "c", "e"])
        self.assertEqual((r["cu_6_cuvinte"], r["cu_50_litere"], r["cu_titlu_deoparte"]), (2, 1, 2))
        self.assertEqual(r["cu_titlu_deoparte_pliat_orice_loc"], 3)

    def test_formula_comuna_nu_se_numara(self):
        ec1 = dict(self.EC1, texte_scurte=["care este numele lui cel mai bun"], texte_lungi=[], subiecte=[], titluri=[])
        surse = {"s": [{"id": str(i), "text": f"Care este numele lui cel mai bun prieten {i}?"} for i in range(25)]}
        r = suprapunere.masoara(ec1, surse)["surse"]["s"]
        self.assertEqual((r["formule_neluate_in_seama"], r["scoase"]), (2, 0))


if __name__ == "__main__":
    unittest.main()
