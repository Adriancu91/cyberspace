"""S274: numărarea semnelor de discurs pe texte mici, cunoscute (fără model, fără placă)."""
import json
import struct

import numpy as np

from unelte import semne_discurs as sd


def test_cu_si_fara_diacritice_litere_mari_mici():
    text = ("Domnule Președinte, doamnelor și domnilor! DOMNULE PRESEDINTE, doamnelor si domnilor. "
            "Stimati colegi, în numele Grupului PPE; in numele grupului ALDE.")
    n = sd.numara_text(text)
    assert n["domnule președinte"] == 2
    assert n["doamnelor și domnilor"] == 2
    assert n["stimați colegi"] == 1
    assert n["în numele grupului"] == 2
    assert sum(n.values()) == 7


def test_sedile_vechi_si_randuri_noi():
    text = "Comisia Europeană şi statele\nmembre; ţările"  # ş cu sedilă, rând nou între cuvinte
    n = sd.numara_text(text)
    assert n["comisia europeană"] == 1
    assert n["statele membre"] == 1


def test_inceput_de_cuvant_si_continuare():
    n = sd.numara_text("reconsiliul nu; consiliului da; raportorului da; Parlamentul European; Parlamentului European")
    assert n["consiliul"] == 1
    assert n["raportorul"] == 1
    assert n["parlamentul european"] == 1
    assert n["parlamentului european"] == 1


def test_fara_semne():
    assert sum(sd.numara_text("Capitala Franței este Parisul.").values()) == 0
    assert not sd.are_semn("Capitala Franței este Parisul.")


def test_incepe_cu_semn_primele_80():
    assert sd.incepe_cu_semn("Domnule președinte, vă mulțumesc.")
    lung = "x" * 90 + " domnule președinte"
    assert not sd.incepe_cu_semn(lung)
    assert sd.are_semn(lung)
    assert sd.numara_raspunsuri(["Domnule președinte", lung, "Paris"]) == \
        {"raspunsuri": 3, "incep_cu_semn": 1, "au_semn_oriunde": 2}


def test_lista_fixa():
    assert len(sd.SEMNE_FIXE) == 12 and sd.SEMNE[:12] == sd.SEMNE_FIXE
    assert sd.ADAUGATE_DUPA_CITIRE == ("parlamentului european",)


def _pachet(tmp_path, texte, ferestre, lungime):
    """Un pachet mic: un simbol = o literă (octeții literei), două surse."""
    litere = sorted(set("".join(texte)))
    octeti = [c.encode("utf-8") for c in litere]
    cod = {c: i for i, c in enumerate(litere)}
    sir = [cod[c] for t in texte for c in t]
    np.array(sir, dtype="<i2").tofile(tmp_path / "bucata_00000.bin")
    surse, a = [], 0
    for i, t in enumerate(texte):
        surse.append({"nume": f"s{i}", "inceput": a, "sfarsit": a + len(t)})
        a += len(t)
    (tmp_path / "index.json").write_text(json.dumps({"bucati": [
        {"fisier": "bucata_00000.bin", "inceput": 0, "simboluri": len(sir)}]}), encoding="utf-8")
    (tmp_path / "reteta.json").write_text(json.dumps({"surse": surse, "setari_model": {"cale_tokenizer": "x"}}),
                                          encoding="utf-8")
    nume = [s["nume"] for s in surse]
    cap = b"KFE1" + struct.pack("<IQIIIII", 1, len(ferestre), 1, 1, lungime - 1, 1, len(nume))
    for n in nume:
        cap += struct.pack("<I", len(n.encode())) + n.encode()
    inc = np.array([f[0] for f in ferestre], dtype="<i8").tobytes()
    grp = np.array([f[1] for f in ferestre], dtype=np.uint8).tobytes()
    (tmp_path / "ferestre.bin").write_bytes(cap + inc + grp)
    return octeti


def test_rafturi_pe_un_pachet_mic(tmp_path, monkeypatch):
    t0 = "bla bla domnule președinte bla statele membre bla bla bla"
    t1 = "nimic de discurs aici, doar text obișnuit de citit acum"
    octeti = _pachet(tmp_path, [t0, t1], [(0, 0), (30, 0), (len(t0), 1), (len(t0) + 5, 1), (0, 0)], 20)

    class Tok:
        _octeti = octeti

    import module.tokenizer_bpe as tb
    monkeypatch.setattr(tb.TokenizerBPE, "incarca", classmethod(lambda cls, cale: Tok()))
    monkeypatch.setattr(sd, "PESTE", 4)
    rez = sd.rafturi(tmp_path, pasi=4, lungime=20, jurnal=lambda _: None)
    r0, r1 = rez["rafturi"]
    assert r0["semne"] == 2 and r0["pe_semn"]["domnule președinte"] == 1 and r0["pe_semn"]["statele membre"] == 1
    assert r0["ferestre_vazute"] == 2  # a cincea fereastră e după cei 4 pași
    # fereastra [0, 20) prinde „domnule președinte” (începe la 8), fereastra [30, 50) prinde „statele membre” (31)
    assert r0["ferestre_cu_semn"] == 2 and r0["semne_vazute"] == 2
    assert r1["semne"] == 0 and r1["ferestre_cu_semn"] == 0 and r1["ferestre_vazute"] == 2
    assert rez["suma"]["semne"] == 2 and rez["suma"]["simboluri"] == len(t0) + len(t1)
    assert r0["procent_ferestre"] == 50.0


def test_rafturi_bucati_mici_nu_pierd_semne(tmp_path, monkeypatch):
    t0 = ("domnule președinte " * 7) + "și statele membre"
    octeti = _pachet(tmp_path, [t0], [(0, 0)], 10)

    class Tok:
        _octeti = octeti

    import module.tokenizer_bpe as tb
    monkeypatch.setattr(tb.TokenizerBPE, "incarca", classmethod(lambda cls, cale: Tok()))
    monkeypatch.setattr(sd, "PESTE", 32)
    dec = sd.Decodor(octeti)
    index = json.loads((tmp_path / "index.json").read_text(encoding="utf-8"))
    for pas in (5, 7, 11, 1000):
        poz, fel = sd.semne_in_sursa(tmp_path, index["bucati"], 0, len(t0), dec, pas=pas)
        assert len(poz) == 8, pas
        assert sorted(poz.tolist()) == [i * 19 for i in range(7)] + [t0.index("statele")]
