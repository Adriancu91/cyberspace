//! `--cod pastrat` (nota centrului 25 dec 13:03, cererea bibliotecii; `../COD.md`): codul din `<syntaxhighlight>` /
//! `<source>` / `<pre>` / `code=` rămâne literă cu literă, `<code>` între `. Articolele sunt inventate de noi; așteptările
//! scrise înaintea rulării.

use pachet_kronos::plin::{desface_plin, desface_plin_opt, Desfacut, Formule, Optiuni, GOL};

fn cod(w: &str) -> Desfacut {
    desface_plin_opt(w, Optiuni { formule: Formule::Gol, cod: true })
}

#[test]
fn fara_optiune_ca_azi() {
    for w in [
        "Comanda <source lang=\"latex\" enclose=\"none\">\\documentclass{article}</source> începe documentul.",
        "<pre>\n* x\n</pre>\nScrieți <code>ls</code>. {{LaTeX/LaTeX|code=\\~{}}}",
    ] {
        assert_eq!(desface_plin_opt(w, Optiuni::default()), desface_plin(w));
        assert!(!desface_plin(w).text.contains('`'));
    }
}

#[test]
fn source_in_rand() {
    let d = cod("Comanda <source lang=\"latex\" enclose=\"none\">\\documentclass{article}</source> începe documentul.");
    assert_eq!(d.text, "Comanda `\\documentclass{article}` începe documentul.");
    assert_eq!((d.cod_bloc, d.cod_rand, d.cod_sabloane, d.goluri), (0, 1, 0, 0));
    let d = cod("Funcția <syntaxhighlight lang=\"c\" inline>printf(\"%d\", x)</syntaxhighlight> scrie.");
    assert_eq!(d.text, "Funcția `printf(\"%d\", x)` scrie.");
}

#[test]
fn bloc_cu_limba_litera_cu_litera() {
    let w = "Exemplu:\n<syntaxhighlight lang=\"python\">\ndef f(x):\n    return {'a': [x]}  # ''nu'' e italic\n</syntaxhighlight>\nGata.";
    let d = cod(w);
    assert_eq!(d.text, "Exemplu:\n\n```python\ndef f(x):\n    return {'a': [x]}  # ''nu'' e italic\n```\n\nGata.");
    assert_eq!((d.cod_bloc, d.cod_rand), (1, 0));
    let w = "<source lang=\"html\">\n<!-- comentariu -->\n== nu e titlu ==\n{{nu e șablon}} [[nu e legătură]] &amp;\n</source>";
    assert_eq!(cod(w).text, "```html\n<!-- comentariu -->\n== nu e titlu ==\n{{nu e șablon}} [[nu e legătură]] &amp;\n```");
}

#[test]
fn pre_fara_nowiki() {
    let d = cod("<pre>\n* nu e listă\n<nowiki>[[x]]</nowiki>\n</pre>");
    assert_eq!(d.text, "```\n* nu e listă\n[[x]]\n```");
    assert_eq!(d.cod_bloc, 1);
}

#[test]
fn code_intre_semne() {
    assert_eq!(cod("Scrieți <code> ls -l </code> în terminal.").text, "Scrieți `ls -l` în terminal.");
    assert_eq!(cod("Rulați<code>echo `date`</code>.").text, "Rulați`` echo `date` ``.");
    // conținutul lui `<code>` e wikitext, ca la MediaWiki
    assert_eq!(cod("Fișierul <code>[[Ana|ana.txt]]</code>.").text, "Fișierul `ana.txt`.");
}

#[test]
fn sablon_cu_code() {
    let d = cod("Comanda {{LaTeX/LaTeX|code=\\~{}}} pune o tildă.");
    assert_eq!(d.text, "Comanda `\\~{}` pune o tildă.");
    assert_eq!((d.goluri, d.cod_sabloane, d.cod_rand), (0, 1, 1));
    // fără opțiune: golul de azi
    assert_eq!(desface_plin("Comanda {{LaTeX/LaTeX|code=\\~{}}} pune o tildă.").goluri, 1);
    let d = cod("Exemplu:\n{{LaTeX/Utilizare|code=\n\\begin{document}\nSalut\n\\end{document}\n}}\nApoi.");
    assert_eq!(d.text, "Exemplu:\n\n```\n\\begin{document}\nSalut\n\\end{document}\n```\n\nApoi.");
    assert_eq!((d.cod_bloc, d.cod_sabloane), (1, 1));
    // `render=` (ce iese după tipărire) nu se ia
    assert_eq!(cod("{{LaTeX/Exemplu|code=a  b|render=a b}}").text, "`a b`");
    assert_eq!(cod("Vezi {{X|code=a{{!}}b}} aici.").text, "Vezi `a|b` aici.");
    // alt șablon în cod: nu ghicim, rămâne felul de azi
    let d = cod("Vezi {{X|code={{Y}}}} aici.");
    assert_eq!((d.text.as_str(), d.goluri), (alloc_fmt(GOL).as_str(), 1));
}

fn alloc_fmt(g: &str) -> String {
    format!("Vezi {} aici.", g)
}

#[test]
fn in_celula_de_tabel() {
    let d = cod("{|\n| <source lang=\"latex\" enclose=\"none\">a|b</source>\n| explicație\n|}");
    assert_eq!(d.text, "`a|b` | explicație");
}

#[test]
fn comentariu_si_nowiki_neatinse() {
    let w = "A<!-- <source>x</source> -->B <nowiki><source>y</source></nowiki>.";
    assert_eq!(cod(w).text, desface_plin(w).text);
    assert_eq!(cod(w).cod_bloc + cod(w).cod_rand, 0);
}

#[test]
fn in_rand_pe_mai_multe_randuri_singur_e_bloc() {
    let w = "Text.\n\n<source lang=\"latex\" enclose=\"none\">\n\\a\n\\b\n</source>\n\nMai departe.";
    assert_eq!(cod(w).text, "Text.\n\n```latex\n\\a\n\\b\n```\n\nMai departe.");
}
