import json

from unelte import goluri_wiki_w2 as g

TEXT = (
    "Orașul are o suprafață de , și  o populație de locuitori.\n"
    "Are 5.000 de locuitori ( % ) și ( ) ,, gata\n"
    "<|endoftext|>\n"
    "Un text curat, fără goluri, cu 3 km de drum.\n"
    "<|endoftext|>\n"
    "Satul are cu km² pădure și se află la , lângă râu.\n"
)


def test_numaratori_cunoscute():
    r = g.numara(TEXT)
    t = r["tipare"]
    assert r["texte"] == 3
    assert t["T1"]["potriviri"] == 1  # „și  o”
    assert t["T2"]["potriviri"] == 1  # „( % )”
    assert t["T3"]["potriviri"] == 1  # „( )”
    assert t["T4"]["potriviri"] == 1  # „suprafață de ,”
    # T5: „de ,” (rândul 1), „la ,” (textul 3)
    assert t["T5"]["potriviri"] == 2
    # T6: „de locuitori” fără cifră (da), „5.000 de locuitori” (nu), „cu km²” (da)
    assert t["T6"]["potriviri"] == 2
    assert t["T7"]["potriviri"] == 1  # „,,”
    assert t["T1"]["texte"] == 1 and t["T5"]["texte"] == 2 and t["T6"]["texte"] == 2
    assert r["texte_cu_oricare"] == 2
    assert abs(r["procent_texte_cu_oricare"] - 66.667) < 1e-3
    assert t["T5"]["la_1000_cuvinte"] == round(2 * 1000 / r["cuvinte"], 4)


def test_tiparele_nu_trec_peste_rand():
    r = g.numara("a ,\n, b\n(\n)\n")
    assert r["tipare"]["T7"]["potriviri"] == 0
    assert r["tipare"]["T3"]["potriviri"] == 0


def test_exemple_deterministe():
    a = g.numara(TEXT, samanta=2238, cate_exemple=2)
    b = g.numara(TEXT, samanta=2238, cate_exemple=2)
    assert a["exemple"] == b["exemple"] and len(a["exemple"]) == 2
    assert a["randuri_cu_tipar"] == 3


def test_cap_coada(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "date").mkdir()
    eng = "Once upon a time.\n<|endoftext|>\n"
    wiki = TEXT
    web = "Pe web e  un spațiu dublu.\n<|endoftext|>\n"
    tot = (eng + wiki + web).encode("utf-8")
    (tmp_path / "date" / "a.txt").write_bytes(tot)
    i0 = len(eng.encode()); i1 = i0 + len(wiki.encode()); i2 = len(tot)
    (tmp_path / "info.json").write_text(json.dumps({"octeti": len(tot)}), encoding="utf-8")
    harta = {"amestec": {"fisier": "date/a.txt"}, "surse": [
        {"sursa": "eng", "octet_inceput": 0, "octet_sfarsit": i0},
        {"sursa": "wikipedia_ro", "octet_inceput": i0, "octet_sfarsit": i1,
         "inceput_decodat": "Orașul are"},
        {"sursa": "fineweb2_ro", "octet_inceput": i1, "octet_sfarsit": i2}]}
    (tmp_path / "harta.json").write_text(json.dumps(harta), encoding="utf-8")
    arg = ["ruleaza", "--fisier", "date/a.txt", "--info", "info.json", "--harta", "harta.json",
           "--inceput", str(i0), "--sfarsit", str(i1), "--iesire", "iesire/r.json"]
    assert g.main(arg) == 0
    r = json.loads((tmp_path / "iesire" / "r.json").read_text(encoding="utf-8"))
    assert r["wiki"]["inceput_ca_in_harta"] is True
    assert r["wiki"]["tipare"]["T6"]["potriviri"] == 2
    assert r["web"]["tipare"]["T1"]["potriviri"] == 1
    assert len(r["wiki"]["exemple"]) == 3
    assert g.main(arg) == 2  # refuză a doua oară
