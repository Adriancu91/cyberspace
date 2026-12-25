//! Proba cititorului XML (runda a zecea): pe fluxurile Wikipedia, aceleași pagini (id, ns, redirecționare, text, titlu)
//! ca `xml.etree.ElementTree` din Python 3.12 (`../proba/valori_xml_wiki.py` → `tests/aur/wikitext/pagini_*.tsv`),
//! în aceeași ordine, citite pe bucăți mici (ca din dezarhivatorul bloc cu bloc); plus un caz scris de noi cu toate
//! entitățile și sfârșiturile de rând, cu valorile date de același cititor Python.

use pachet_kronos::bz2;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::xml_wiki::{self, Pagina, Pagini};
use std::fs;
use std::path::Path;

fn aur() -> &'static Path {
    Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/wikitext"))
}

fn pagini_din(xml: &[u8], bucata: usize) -> Vec<Pagina> {
    let mut c = Pagini::nou();
    let mut v = Vec::new();
    for b in xml.chunks(bucata) {
        c.adauga(b);
        while let Some(p) = c.urmatoarea() {
            v.push(p.unwrap());
        }
    }
    c.sfarsit().unwrap();
    v
}

fn compara(flux: &str, xml: &[u8]) -> usize {
    let asteptat = fs::read_to_string(aur().join(format!("pagini_{}.tsv", flux))).unwrap();
    for bucata in [997usize, 65_536, 1 << 30] {
        let p = pagini_din(xml, bucata);
        let mut n = 0;
        for (r, p) in asteptat.lines().zip(p.iter()) {
            let c: Vec<&str> = r.splitn(6, '\t').collect();
            assert_eq!(p.id, c[0]);
            assert_eq!(p.ns, c[1], "{}", p.id);
            assert_eq!(p.redirect.as_deref().unwrap_or("-"), c[2], "{}", p.id);
            assert_eq!(p.text.len().to_string(), c[3], "{}", p.id);
            assert_eq!(sha256_hex(p.text.as_bytes()), c[4], "{}", p.id);
            assert_eq!(p.titlu, c[5], "{}", p.id);
            n += 1;
        }
        assert_eq!(n, asteptat.lines().count());
        assert_eq!(p.len(), n, "{}", flux);
    }
    asteptat.lines().count()
}

#[test]
fn fluxurile_ca_elementtree() {
    let mut n = 0;
    for f in ["s_721546425", "s_859237686"] {
        let a = fs::read(aur().join(format!("{}.bz2", f))).unwrap();
        n += compara(f, &bz2::dezarhiveaza(&a).unwrap());
    }
    assert_eq!(n, 171);
}

/// Fluxul cel mare (913 KB, nu e în hub): `PACHET_FLUX_639=<cale s_639.bz2> cargo test --test xml_wiki -- --ignored`.
#[test]
#[ignore]
fn fluxul_639_ca_elementtree() {
    let a = fs::read(std::env::var("PACHET_FLUX_639").unwrap()).unwrap();
    assert_eq!(compara("s_639", &bz2::dezarhiveaza(&a).unwrap()), 100);
}

#[test]
fn entitati_si_randuri_ca_elementtree() {
    let x = "<mediawiki><siteinfo><sitename>x</sitename></siteinfo><page>\n <title>A &amp; B&#x219;i &#537;</title>\n <ns>0</ns>\n <id>12</id>\n <redirect title=\"Țintă\tcu &quot;tab&quot;\r\nși rând\" />\n <revision>\n <id>99</id>\n <text bytes=\"5\" xml:space=\"preserve\">l1\r\nl2\rl3 &lt;ref&gt; &apos;x&apos; &#13; &#128512;</text>\n </revision>\n</page><page><title>Gol</title><ns>4</ns><id>13</id><revision><id>1</id><text bytes=\"0\" /></revision></page></mediawiki>";
    let p = pagini_din(x.as_bytes(), 7);
    assert_eq!(p.len(), 2);
    assert_eq!(p[0].titlu, "A & B\u{219}i \u{219}");
    assert_eq!((p[0].ns.as_str(), p[0].id.as_str()), ("0", "12"));
    assert_eq!(p[0].redirect.as_deref(), Some("Țintă cu \"tab\" și rând"));
    assert_eq!(p[0].text, "l1\nl2\nl3 <ref> 'x' \r \u{1F600}");
    assert!(!p[0].e_articol());
    assert_eq!(p[1], Pagina { titlu: "Gol".into(), ns: "4".into(), id: "13".into(), redirect: None, text: String::new() });
    assert!(xml_wiki::decodeaza("&bogus;", false).is_err());
    let mut c = Pagini::nou();
    c.adauga(b"<page><title>x</title>");
    assert!(c.urmatoarea().is_none());
    assert!(c.sfarsit().is_err());
}
