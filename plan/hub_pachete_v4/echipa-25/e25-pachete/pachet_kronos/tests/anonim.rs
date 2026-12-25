//! Proba lui `pachet_kronos::anonim` (runda a șaisprezecea, `../ANONIM.md`): fraze și fire inventate de noi (niciun nume
//! adevărat). Fiecare caz arată că fraza rămâne românească după ce numele iese.

use pachet_kronos::anonim::{self, MARCA as M, MARCA_ADRESARE as A, SEMN_NUME};
use pachet_kronos::discutii::{self, Optiuni};

fn an(t: &str) -> (String, anonim::Contori) {
    let t = t.replace("{M}", &M.to_string()).replace("{A}", &A.to_string());
    anonim::anonimizeaza(&t)
}

#[test]
fn frazele_raman_romanesti() {
    let cazuri: &[(&str, &str)] = &[
        // (a) adresarea de la început
        ("{A} Nu cred că e corect.", "Nu cred că e corect."),
        ("{M}: ai dreptate, mulțumesc.", "Ai dreptate, mulțumesc."),
        ("{M}, {M}: vă rog să vă uitați.", "Vă rog să vă uitați."),
        ("{M}:\nAm verificat sursa.", "Am verificat sursa."),
        // (b) după un salut / o mulțumire
        ("Salut, {M}! Am o întrebare.", "Salut! Am o întrebare."),
        ("Mulțumesc {M} pentru lămurire.", "Mulțumesc pentru lămurire."),
        ("Bună ziua {M}, uite ce am găsit.", "Bună ziua, uite ce am găsit."),
        ("Mersi, {M}, pentru ajutor!", "Mersi pentru ajutor!"),
        ("Da, {M}, e corect.", "Da, e corect."),
        // (b') formula cu nume
        ("Stimate {M}, vă rog să citiți sursa.", "Vă rog să citiți sursa."),
        ("Cred că da. Dragă {M}, uită-te și aici.", "Cred că da. Uită-te și aici."),
        // (c) vocativul, paranteza, semnătura de la capăt, adresarea în frază
        ("Ai dreptate, {M}.", "Ai dreptate."),
        ("Cred, {M}, că e mai bine așa.", "Cred că e mai bine așa."),
        ("Vezi răspunsul de mai sus ({M}).", "Vezi răspunsul de mai sus."),
        ("Am făcut eu modificarea. — {M}", "Am făcut eu modificarea."),
        ("Dacă {A} vrea, poate să o refacă.", "Dacă vrea, poate să o refacă."),
        // (d) pomenirea în frază
        ("Sunt de acord cu {M}.", "Sunt de acord cu interlocutorul."),
        ("Propunerea lui {M} e bună.", "Propunerea interlocutorului e bună."),
        ("{M} are dreptate.", "Interlocutorul are dreptate."),
        ("Am vorbit despre asta cu {M} ieri.", "Am vorbit despre asta cu interlocutorul ieri."),
        ("Textul e scris de {M} (vezi istoricul).", "Textul e scris de interlocutor (vezi istoricul)."),
        ("L-am întrebat pe {M}.", "L-am întrebat pe interlocutor."),
        ("Așa e (cum zicea {M}).", "Așa e (cum zicea interlocutorul)."),
        ("Cum au spus {M} și {M}, sursa e veche.", "Cum au spus interlocutorii, sursa e veche."),
        ("I-am scris lui {M} și {M}.", "I-am scris interlocutorilor."),
        ("Nu știu. Lui {M} i-a plăcut.", "Nu știu. Interlocutorului i-a plăcut."),
        // (f) apoziția (adăugată după ce am văzut ieșirea pe cele 5 fluxuri, ANONIM.md §4)
        ("Observ că utilizatorul {M} a afirmat ceva valabil.", "Observ că utilizatorul a afirmat ceva valabil."),
        ("Puteți explica, d-le {M}, de unde ați înțeles?", "Puteți explica, d-le, de unde ați înțeles?"),
        // la început, urmat de virgulă: e o adresare către doi (am greșit întâi așteptarea, nu programul)
        ("{M} si {M}, pe baza informațiilor de la dvs.", "Pe baza informațiilor de la dvs."),
        ("Domnul {M} a spus altceva.", "Domnul a spus altceva."),
        // (g) resturi de semnătură și alte forme văzute pe arhiva întreagă (ANONIM.md §4, a treia rulare)
        ("Bună întrebare. {M} ({M})", "Bună întrebare."),
        ("{M} •", ""),
        ("Votez pentru. // {M} {M} {M} /", "Votez pentru."),
        ("Votez pentru. // {M}{M}{M}", "Votez pentru."),
        ("Dragă {M} Îți mulțumesc pentru răspuns.", "Îți mulțumesc pentru răspuns."),
        ("{M} Oare cine e acest autor?", "Oare cine e acest autor?"),
        ("De o oră, IP-ul {M} își face de cap.", "De o oră, IP-ul își face de cap."),
        ("Spune-mi, stimate domn {M}, dacă ai auzit.", "Spune-mi, stimate domn, dacă ai auzit."),
        ("(@ {M}: discuția nu e o ceartă.)", "(Discuția nu e o ceartă.)"),
        ("Vezi http://exemplu.ro/index.php?target={M}&ns=6 acolo.", "Vezi http://exemplu.ro/index.php?target=[NUME]&ns=6 acolo."),
        ("Sunt de acord cu\u{a0}{M}.", "Sunt de acord cu\u{a0}interlocutorul."), // spațiu de neîntrerupt (a picat pe arhiva întreagă)
        // fără semne: neschimbat
        ("Un text fără nume, cu „ghilimele”, ok.", "Un text fără nume, cu „ghilimele”, ok."),
    ];
    let mut gresite = Vec::new();
    for (c, a) in cazuri {
        let (o, k) = an(c);
        if o != *a || (k.ramase != 0 && !a.contains(SEMN_NUME)) {
            gresite.push(format!("{:?} → {:?} (așteptat {:?})", c, o, a));
        }
    }
    assert!(gresite.is_empty(), "{}", gresite.join("\n"));
}

#[test]
fn unde_nu_se_poate_ramane_semnul() {
    for (c, a) in [
        ("Pagina {M}-ului e veche.", "Pagina [NUME]-ului e veche."),
        ("Contribuțiile{M} sunt multe.", "Contribuțiile[NUME] sunt multe."),
    ] {
        let (o, k) = an(c);
        assert_eq!(o, a);
        assert_eq!(k.ramase, 1);
        assert!(o.contains(SEMN_NUME));
    }
}

#[test]
fn numaratorile_pe_reguli() {
    let (_, k) = an("{A} Salut, {M}! Cred, {M}, că {M} și {M} au dreptate. — {M}\nPagina {M}-ului.");
    assert_eq!(
        (k.adresari, k.dupa_salut, k.vocative, k.pomeniri, k.grupuri, k.ramase),
        (1, 1, 2, 2, 1, 1),
        "{:?}",
        k
    );
}

const SA: &str = "--[[Utilizator:Ana Testescu|Ana Testescu]] ([[Discuție utilizator:Ana Testescu|discuție]]) 9 decembrie 2021 17:09 (EET)";
const SB: &str = "[[Utilizator:Bogdan_Inventat|Bogdan]] 9 decembrie 2021 19:20 (EET)";
const SC: &str = "[[Utilizator:Corina Exemplu|Corina]] ([[Discuție utilizator:Corina Exemplu|d]]) 10 decembrie 2021 08:00 (EET)";

#[test]
fn un_fir_intreg_fara_nume() {
    let w = format!(
        "== Despre o sursă ==\nDe unde e citatul din articol? {SA}\n\
         :@[[Utilizator:Ana Testescu|Ana Testescu]] Din cartea din 1903, pagina 12. {SB}\n\
         ::{{{{ping|Bogdan Inventat}}}} Mulțumesc, Bogdan Inventat! Am găsit-o. {SA}\n\
         :::Sunt de acord cu Bogdan Inventat, dar și propunerea lui Ana Testescu e bună. Andrei a zis la fel. {SC}\n\
         ::::Salut Corina, Testescu-ul nu e un nume de familie bun. {SB}\n"
    );
    let o = Optiuni { anonim: true, articole: false, ..Default::default() };
    let (f, n) = discutii::fire_cu(&w, &o);
    assert_eq!(f.len(), 1);
    let f = &f[0];
    assert_eq!(f.intrebare, "De unde e citatul din articol?");
    let t: Vec<&str> = f.raspunsuri.iter().map(|r| r.text.as_str()).collect();
    assert_eq!(
        t,
        vec![
            "Din cartea din 1903, pagina 12.",
            "Mulțumesc! Am găsit-o.",
            "Sunt de acord cu interlocutorul, dar și propunerea interlocutorului e bună. Andrei a zis la fel.",
            "Salut, [NUME]-ul nu e un nume de familie bun.",
        ]
    );
    assert_eq!(f.semne, vec![String::from("NUME")]);
    assert_eq!(n.fire_cu_nume, 1);
    // niciun nume din semnături nu a rămas (în afara celui cu semnul NUME și a lui „Andrei”, care nu e al nimănui din pagină)
    let tot: String = std::iter::once(f.intrebare.clone()).chain(f.raspunsuri.iter().map(|r| r.text.clone())).collect();
    for x in ["Ana", "Testescu", "Bogdan", "Inventat", "Corina", "Exemplu", "[utilizator]", "\u{E000}", "\u{E001}"] {
        assert!(!tot.contains(x), "{} a rămas în {:?}", x, tot);
    }
}

#[test]
fn nota_nesemnat_si_numele_fara_diacritice() {
    let w = format!(
        "== Întrebare ==\nCum se scrie corect „a-și” sau „aș”? <small> ← ''Acest comentariu [[Ajutor:Semnătura personală|nesemnat]] a fost adăugat de \
         [[Utilizator:Ionuț Probă|Ionuț Probă]] ([[Discuție utilizator:Ionuț Probă|discuție]] • \
         [[Special:Contribuții/Ionuț Probă|contribuții]]) </small>\n\
         :Depinde de verb. Cum zicea și Ionut Proba mai sus, contextul decide. {SB}\n"
    );
    let (f, n) = discutii::fire_cu(&w, &Optiuni { anonim: true, articole: false, ..Default::default() });
    assert_eq!(f.len(), 1);
    assert_eq!(f[0].intrebare, "Cum se scrie corect „a-și” sau „aș”?");
    assert_eq!(f[0].raspunsuri[0].text, "Depinde de verb. Cum zicea și interlocutorul mai sus, contextul decide.");
    assert_eq!(n.semnaturi, 2);
}

#[test]
fn datele_largi_ale_semnaturilor() {
    // cu `anonim`, și semnăturile cu luna prescurtată sau cu virgulă după an sunt recunoscute
    let w = "== T ==\nCe e asta? -- [[Utilizator:Ion Probă|Ion Probă]] 14 Dec 2004 22:35 (UTC)\n\
             :E un exemplu. // [[User:Ana Test|Ana]] [[User talk:Ana Test|Test]] / sâmbătă, 17 ianuarie 2009, 15:25 (EET)\n";
    let (f, n) = discutii::fire_cu(w, &Optiuni { anonim: true, articole: false, ..Default::default() });
    assert_eq!(n.semnaturi, 2);
    assert_eq!(f[0].an, Some(2004));
    assert_eq!(f[0].intrebare, "Ce e asta?");
    assert_eq!(f[0].raspunsuri[0].text, "E un exemplu.");
    // fără zonă, la capătul rândului
    let w2 = "== T ==\nCe e asta? // [[User:Ana Test|A]][[User talk:Ana Test|T]] 21 decembrie 2007 20:18\n:Un exemplu. -- [[Utilizator:Ion Probă|Ion]] 22 decembrie 2007 10:00 (EET)\n";
    let (f2, _) = discutii::fire_cu(w2, &Optiuni { anonim: true, articole: false, ..Default::default() });
    assert_eq!(f2[0].intrebare, "Ce e asta?");
    // fără `anonim`, ca înainte (ieșirile vechi rămân aceleași)
    assert_eq!(discutii::fire(w).1.semnaturi, 0);
}

#[test]
fn numele_din_toate_paginile() {
    // „Nord Vest” are legătură doar în pagina A, dar e pomenit și în pagina B; „Bine” e și cuvânt obișnuit (scris cu
    // literă mică de 3 ori în pagini), deci nu se caută în afara paginii lui
    let a = "== X ==\nÎntrebare? [[Utilizator:Nord Vest|NV]] 1 martie 2020 10:00 (EET)\n:Da. [[Utilizator:Bine|Bine]] 1 martie 2020 11:00 (EET)\n";
    // „ion” scris cu literă mică doar în ținte de legături și adrese nu face din „Ion” un cuvânt obișnuit
    let b = "== Y ==\nE bine așa, bine de tot, bine. Cum zicea Nord Vest, Bine e un nume. [[Utilizator:Ana Test|A]] 2 martie 2020 10:00 (EET)\n:Mersi. [[Utilizator:ion|I]] [[Special:Contribuții/ion|c]] http://exemplu.ro/ion 2 martie 2020 11:00 (EET)\n";
    let (g, lasate) = discutii::nume_globale(&[a, b], 3);
    assert!(g.contains(&String::from("Nord Vest")) && !g.contains(&String::from("Bine")), "{:?}", g);
    assert!(g.contains(&String::from("Ion")), "{:?}", g);
    assert_eq!(lasate, 1);
    let o = Optiuni { anonim: true, articole: false, nume_globale: g };
    let (f, _) = discutii::fire_cu(b, &o);
    assert_eq!(f[0].intrebare, "E bine așa, bine de tot, bine. Cum zicea interlocutorul, Bine e un nume.");
}
