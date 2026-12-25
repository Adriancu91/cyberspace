//! Proba desfacerii wikitext-ului (runda a zecea, `../WIKITEXT.md`): cazuri scrise de mână, cu textul așteptat scris
//! înainte de rulare (după regulile din WIKITEXT.md §1), și articolele din fluxurile de probă (`tests/aur/wikitext/`):
//! fără resturi de semne, aceeași ieșire la fiecare rulare, sumele fixate (`desfacute_*.tsv`, ca o schimbare de regulă
//! să se vadă).

use pachet_kronos::bz2;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::wikitext::desface;
use pachet_kronos::xml_wiki::Pagini;
use std::fs;
use std::path::Path;

fn aur() -> &'static Path {
    Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/wikitext"))
}

#[test]
fn cazuri_scrise_de_mana() {
    let cazuri: &[(&str, &str)] = &[
        // 1–4 formatarea și legăturile
        ("'''Exametrul''' este o ''unitate''.", "Exametrul este o unitate."),
        ("'''''Ambele'''''", "Ambele"),
        ("L'''aur''' și d'Alembert", "Laur și d'Alembert"),
        ("[[Lungime]] și [[Unitate de măsură|unitate]] și [[Scriitor]]i", "Lungime și unitate și Scriitori"),
        // 5–9 legături speciale
        ("[[Fișier:A.jpg|miniatura|O [[poză]] cu [[x|y]]]]Text", "Text"),
        ("Înainte [[File:B.png|thumb]] după", "Înainte  după"),
        ("[[:Categorie:Fizică|categoria fizică]] și [[:Format:X]]", "categoria fizică și Format:X"),
        ("Text\n[[Categorie:Unități de măsură|Exa]]\n[[Categorie:Lungime]]", "Text\nUnități de măsură\nLungime"),
        ("Text [[en:Exametre]] [[Wikipedia:Verificabilitate]] [[wikt:casă|casă]]", "Text  Wikipedia:Verificabilitate casă"),
        // 10–11 legături nevalide
        ("[[neînchisă și text", "[[neînchisă și text"),
        ("[[Țintă|]]", "Țintă"),
        // 12–15 externe
        ("[https://exemplu.ro Un site] și [http://x.ro]", "Un site și"),
        ("Adresa https://exemplu.ro rămâne", "Adresa https://exemplu.ro rămâne"),
        ("[//exemplu.ro/a  text  dublu]", "text  dublu"),
        ("[nu e legătură] [mailto:a@b.ro scrie]", "[nu e legătură] scrie"),
        // 16–20 șabloane și tabele
        ("A {{citare|x={{imbricat|y}}|z}} B", "A  B"),
        ("{{Infocaseta\n|nume=X\n}}\nPrimul paragraf.", "Primul paragraf."),
        ("Înainte\n{| class=\"wikitable\"\n|-\n| a || b\n|-\n| {{x|{{y}}}}\n|}\nDupă", "Înainte\n\nDupă"),
        ("{{{parametru|implicit}}} rest", "rest"),
        ("Un {{șablon neînchis\nși text", "Un {{șablon neînchis\nși text"),
        // 21–24 note și etichete scoase
        ("Fraza.<ref>Sursa, p. 3.</ref> Mai departe.", "Fraza. Mai departe."),
        ("Fraza.<ref name=\"a\" /> Alta.<ref name=b>x</ref>", "Fraza. Alta."),
        ("== Note ==\n<references />\n\n== Bibliografie ==\n* Carte", "Note\n\nBibliografie \n Carte"),
        ("Formula <math>E=mc^2</math> e scurtă.<!-- ascuns -->", "Formula  e scurtă."),
        // 25–28 titluri și liste
        ("Intro.\n\n== Istorie ==\nText.", "Intro.\n\nIstorie \nText."),
        ("===Iunie===\n* [[8 iunie]]: ceva", "Iunie\n 8 iunie: ceva"),
        ("== Goală ==\n{{articol principal|X}}\n== Plină ==\nDa.", "Goală\n\nPlină \nDa."),
        ("# unu\n## doi\n: indent\n; termen", "unu\n doi\n indent\n termen"), // capetele textului: pasul 12
        // 29–33 HTML, entități, magice, nowiki
        ("10<sup>18</sup> m<br />și <small>mic</small>", "1018 mși mic"),
        ("A&nbsp;B &ndash; C &#537; &#x219; &necunoscut;", "A\u{A0}B – C ș ș &necunoscut;"),
        ("__NOTOC__Text __TOC__ aici", "Text  aici"),
        ("<nowiki>[[nu]] {{nu}} ''nu''</nowiki> da", "[[nu]] {{nu}} ''nu'' da"),
        ("<pre>\n== nu e titlu ==\n</pre>", "== nu e titlu =="),
        // 34–36 rânduri goale și capete
        ("\n\n  A\n\n\n\nB  \n   \nC\n\n", "A\n\nB  \n\nC"),
        ("----\nText", "Text"),
        ("<gallery>\nA.jpg|x\n</gallery>\nRest", "Rest"),
    ];
    let mut gresite = Vec::new();
    for (k, (w, asteptat)) in cazuri.iter().enumerate() {
        let r = desface(w);
        if r != *asteptat {
            gresite.push(format!("caz {}: {:?}\n  așteptat {:?}\n  ieșit    {:?}", k + 1, w, asteptat, r));
        }
    }
    assert!(gresite.is_empty(), "\n{}", gresite.join("\n"));
    assert_eq!(cazuri.len(), 36);
}

fn articole(flux: &str) -> Vec<(String, String, String)> {
    let a = fs::read(aur().join(format!("{}.bz2", flux))).unwrap();
    let x = bz2::dezarhiveaza(&a).unwrap();
    let mut c = Pagini::nou();
    c.adauga(&x);
    let mut v = Vec::new();
    while let Some(p) = c.urmatoarea() {
        let p = p.unwrap();
        if p.e_articol() {
            v.push((p.id, p.titlu, p.text));
        }
    }
    v
}

#[test]
fn articolele_fara_resturi_si_fixate() {
    let semne = ["{{", "}}", "[[", "]]", "<ref", "</ref", "{|", "'''", "__TOC__", "__NOTOC__", "<!--", "<br", "<math",
                 "<gallery", "&nbsp;"];
    let mut n = 0;
    for f in ["s_721546425", "s_859237686"] {
        let fixat = fs::read_to_string(aur().join(format!("desfacute_{}.tsv", f))).unwrap();
        let mut r = fixat.lines();
        for (id, titlu, w) in articole(f) {
            let t = desface(&w);
            for s in semne {
                assert!(!t.contains(s), "{} {}: a rămas {:?}", id, titlu, s);
            }
            assert_eq!(t, desface(&w));
            assert_eq!(r.next().unwrap(), format!("{}\t{}\t{}", id, t.len(), sha256_hex(t.as_bytes())), "{}", titlu);
            n += 1;
        }
        assert!(r.next().is_none());
    }
    assert_eq!(n, 85);
}
