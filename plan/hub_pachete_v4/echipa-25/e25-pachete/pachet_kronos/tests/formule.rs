//! Formulele la desfacerea plină (nota centrului 25 dec 03:41, `../FORMULE.md`): (a) `Formule::Gol` (implicit) lasă
//! `[…]` în locul formulei; (b) `Formule::Latex` lasă sursa între `\(` … `\)` / `\[` … `\]`. Articolele sunt inventate
//! de noi; așteptările scrise înaintea rulării.

use pachet_kronos::plin::{desface_plin, desface_plin_cu, desfacere_plin, Formule, DESFACERE_PLIN, GOL};
use pachet_kronos::wikitext;

#[test]
fn formula_in_rand_gol_implicit() {
    let w = "Fie un triunghi oarecare <math>ABC</math>. Atunci <math>a^2 = b^2 + c^2</math> doar dacă e drept.";
    let d = desface_plin(w);
    assert_eq!(d.text, "Fie un triunghi oarecare […]. Atunci […] doar dacă e drept.");
    assert_eq!((d.goluri, d.formule_math, d.formule_chem, d.formule_bloc), (2, 2, 0, 0));
    assert_eq!(d.nume_goluri, vec!["<math>".to_string(), "<math>".to_string()]);
    assert_eq!(d.goluri_in_tabel, vec![false, false]);
    // același lucru cu felul dat pe nume
    assert_eq!(desface_plin_cu(w, Formule::Gol), d);
}

#[test]
fn formula_pe_randul_ei_ramane_ca_gol() {
    // rândul cu doar `[…]` venit dintr-un șablon se scoate; cel venit dintr-o formulă rămâne (se vede golul)
    let w = "Legea se exprimă ca:\n:<math>F = m \\cdot a</math>\nunde F e forța.";
    let d = desface_plin(w);
    assert_eq!(d.text, "Legea se exprimă ca:\n[…]\nunde F e forța.");
    assert_eq!((d.goluri, d.formule_math, d.formule_bloc), (1, 1, 1));
}

#[test]
fn latex_in_rand_si_bloc() {
    let w = "Fie un triunghi oarecare <math>ABC</math>.\nLegea se exprimă ca:\n:<math>F = m \\cdot a</math>\nAici <math display=\"block\">x</math> e bloc.";
    let d = desface_plin_cu(w, Formule::Latex);
    assert_eq!(
        d.text,
        "Fie un triunghi oarecare \\(ABC\\).\nLegea se exprimă ca:\n\\[F = m \\cdot a\\]\nAici \\[x\\] e bloc."
    );
    assert_eq!((d.goluri, d.formule_math, d.formule_chem, d.formule_bloc), (0, 3, 0, 2));
}

#[test]
fn latex_pastreaza_semnele_ferite() {
    // acoladele, barele, apostrofurile, `<`, `&`, `[[`, `''` și spațiile multiple din formulă nu sunt atinse de pașii de după
    let w = "Avem <math>\\frac{a}{b} < |x|, f''(x) \\ne 0 \\quad [[y]]\n &  {{z}}</math> aici.";
    let d = desface_plin_cu(w, Formule::Latex);
    assert_eq!(d.text, "Avem \\(\\frac{a}{b} < |x|, f''(x) \\ne 0 \\quad [[y]] & {{z}}\\) aici.");
    assert_eq!(d.goluri, 0);
}

#[test]
fn chimie_ca_gol_si_ca_latex() {
    let w = "Apa are formula <chem>H2O</chem>, iar sarea <ce>NaCl</ce>.";
    let a = desface_plin(w);
    assert_eq!(a.text, "Apa are formula […], iar sarea […].");
    assert_eq!((a.goluri, a.formule_math, a.formule_chem), (2, 0, 2));
    assert_eq!(a.nume_goluri, vec!["<chem>".to_string(), "<chem>".to_string()]);
    let b = desface_plin_cu(w, Formule::Latex);
    assert_eq!(b.text, "Apa are formula \\(\\ce{H2O}\\), iar sarea \\(\\ce{NaCl}\\).");
    assert_eq!((b.formule_math, b.formule_chem), (0, 2));
}

#[test]
fn goale_singure_si_neinchise() {
    // `<math/>` și `<math></math>` dispar; una neînchisă: doar eticheta dispare, ca azi
    let w = "A <math/> b <math>  </math> c.";
    let d = desface_plin(w);
    assert_eq!(d.text, "A  b  c.");
    assert_eq!((d.goluri, d.formule_math), (0, 0));
    let w = "A <math>x b.";
    assert_eq!(desface_plin(w).text, desface_plin_cu(w, Formule::Latex).text);
}

#[test]
fn formula_in_sablon_scos_nu_e_numarata() {
    // o casetă pe rândul ei dispare cu tot cu formula din ea; nu rămâne niciun gol numărat
    let w = "{{Casetă necunoscută\n| ecuație = <math>E = mc^2</math>\n}}\nEnergia de repaus.";
    let d = desface_plin(w);
    assert_eq!(d.text, "Energia de repaus.");
    assert_eq!((d.goluri, d.formule_math), (0, 0));
    assert!(d.nume_goluri.is_empty());
}

#[test]
fn formula_in_celula_de_tabel() {
    let w = "{|\n! Mărime !! Formula\n|-\n| Forța || <math>F = ma</math>\n|}";
    assert_eq!(desface_plin(w).text, "Mărime | Formula\nForța | […]");
    assert_eq!(desface_plin_cu(w, Formule::Latex).text, "Mărime | Formula\nForța | \\(F = ma\\)");
}

#[test]
fn fara_formule_neschimbat_si_desface_de_azi_neatins() {
    // fără formule, cele două feluri dau același text; `wikitext::desface` (forma W2) scoate formula ca azi
    let w = "'''Cluj''' e un {{Necunoscut}} oraș cu {{formatnum:286598}} locuitori.\n== Istorie ==\nText.";
    assert_eq!(desface_plin(w), desface_plin_cu(w, Formule::Latex));
    assert_eq!(wikitext::desface("Formula <math>E=mc^2</math> e scurtă."), "Formula  e scurtă.");
    assert!(desface_plin(w).text.contains(GOL));
}

#[test]
fn numele_desfacerii_in_manifest() {
    assert_eq!(desfacere_plin(Formule::Gol), DESFACERE_PLIN);
    assert!(DESFACERE_PLIN.starts_with("pachet_kronos::plin v4") && DESFACERE_PLIN.ends_with("formule: gol)"));
    assert!(desfacere_plin(Formule::Latex).ends_with("formule: latex)"));
    assert_eq!(Formule::din("latex"), Some(Formule::Latex));
    assert_eq!(Formule::din("LaTeX"), None);
}
