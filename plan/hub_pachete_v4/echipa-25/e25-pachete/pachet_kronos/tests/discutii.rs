//! Proba lui `pachet_kronos::discutii` (runda a unsprezecea, `../DISCUTII.md`): cazuri scrise de mână (numele și
//! semnăturile sunt inventate, în formele întâlnite în paginile Oracol / Cafenea), plus, la cerere, rularea pe cele 5
//! fluxuri reale (`DISCUTII_FLUXURI=<dosar>`, aduse cu `../proba/aduce_discutii.sh`; fișierele nu sunt în hub).

use pachet_kronos::discutii::{self, Fir};

fn fire(w: &str) -> Vec<Fir> {
    discutii::fire(w).0
}

fn texte(f: &Fir) -> Vec<(&str, u32, bool)> {
    f.raspunsuri.iter().map(|r| (r.text.as_str(), r.adancime, r.de_la_intrebator)).collect()
}

const SEMN_A: &str = "--[[Utilizator:Ana Test|Ana Test]] ([[Discuție utilizator:Ana Test|discuție]]) 9 decembrie 2021 17:09 (EET)";
const SEMN_B: &str = "[[Utilizator:Bogdan_X|<span style=\"color: navy;\">'''Bog'''</span>]][[Discuție Utilizator:Bogdan X|<span>'''''dan'''''&nbsp;</span>]] 9 decembrie 2021 19:20 (EET)";

#[test]
fn un_fir_simplu() {
    let w = format!(
        "{{{{Arhivă}}}}\n\n== Uzanță ==\n\nDe unde vine cuvântul „efectiv”?{}\n: Din limbajul curent. {}\n::Mulțumesc!{}\n",
        SEMN_A, SEMN_B, SEMN_A
    );
    let f = fire(&w);
    assert_eq!(f.len(), 1);
    assert_eq!(f[0].titlu, "Uzanță");
    assert_eq!(f[0].an, Some(2021));
    assert_eq!(f[0].intrebare, "De unde vine cuvântul „efectiv”?");
    assert_eq!(texte(&f[0]), vec![("Din limbajul curent.", 1, false), ("Mulțumesc!", 2, true)]);
}

#[test]
fn semnaturile_in_toate_formele() {
    let cazuri = [
        // numele scris simplu înaintea legăturii
        "Logic ar fi al doilea. Cineva111 ([[Discuție utilizator:Cineva111|discuție]]) 1 decembrie 2024 13:44 (EET)",
        // `//<small>&nbsp;` + un steag + trei legături
        "Așa îl chema? //<small>&nbsp;[[Fișier:Steag.svg|16px|link=]]&nbsp;[[User:Gikx|<span>&nbsp;Gikx&nbsp;</span>]][[Discuție Utilizator:Gikx|vorbe]][[Special:Contributions/Gikx|fapte]]</small> 2 iunie 2022 23:17 (EEST)",
        // o legătură externă în semnătură
        "Mai pe înțeles. --[[Utilizator:Gz|Gz]]&nbsp;<small><sub>[[Discuție utilizator:Gz|D]]</sub><sup>[http://ro.wikipedia.org/w/index.php?title=Discuție_utilizator:Gz&action=edit D+]</sup></small> 2 februarie 2015 12:22 (EET)",
        // ziua săptămânii și zona scrisă de un șablon
        "Accept remarca ;) //<small> [[User:Gikx|Gikx]]</small> <small>''<span style=\"color: #808080;\">joi, 15 ianuarie 2015 22:30 ({{#ifeq:{{Daylight saving}}|1|EEST|EET}})</span>''</small>",
        // o adresă IP
        "Îmi puteți spune, vă rog? [[Special:Contributions/10.0.0.1|10.0.0.1]] ([[Discuție utilizator:10.0.0.1|discuție]]) 4 februarie 2022 16:10 (EET)",
        // un `<span>` cu stil lung înaintea legăturii
        "Să rămână așa... —<span style=\"background:#fe1d00;border:solid 0.1px;border-radius:8px;box-shadow:black 1px 1px 1px\">&nbsp;[[Utilizator:Val J.|<span style=\"color:#ffffff\">'''''Val'''''</span>]]&nbsp;</span> 5 ianuarie 2023 10:00 (EET)",
        // UTC, fără „--”
        "Da. [[Utilizator:Ion|Ion]] 3 martie 2010 10:00 (UTC)",
    ];
    let asteptat = [
        "Logic ar fi al doilea.", "Așa îl chema?", "Mai pe înțeles.", "Accept remarca ;)", "Îmi puteți spune, vă rog?",
        "Să rămână așa...", "Da.",
    ];
    for (c, a) in cazuri.iter().zip(asteptat) {
        let w = format!("== T ==\n{}\n:Răspuns. {}\n", c, SEMN_A);
        let f = fire(&w);
        assert_eq!(f.len(), 1, "{}", c);
        assert_eq!(f[0].intrebare, a, "{}", c);
        assert_eq!(f[0].raspunsuri[0].text, "Răspuns.");
    }
}

#[test]
fn mentiunile_si_numele_devin_utilizator() {
    let w = format!(
        "== Nume ==\nCine știe? {}\n:@[[Utilizator:Ana Test|Ana Test]] {{{{ping|Ana Test}}}} vezi ce spune Ana Test mai sus. {}\n\
         ::{{{{ut|Bogdan X|Bogdan}}}}, mulțumesc. Cu stimă, Maria Ionescu\n",
        SEMN_A, SEMN_B
    );
    let (f, n) = discutii::fire(&w);
    assert_eq!(texte(&f[0])[0].0, "[utilizator] [utilizator] vezi ce spune [utilizator] mai sus.");
    assert_eq!(texte(&f[0])[1].0, "[utilizator], mulțumesc. Cu stimă.");
    assert_eq!(n.nume_inlocuite, 1); // „Ana Test” scris simplu; legăturile și șabloanele nu se numără aici
    // numele de mai sus nu mai apar nicăieri
    for x in ["Ana", "Bogdan", "Maria", "2021", "EET"] {
        assert!(!f[0].raspunsuri.iter().any(|r| r.text.contains(x)) && !f[0].intrebare.contains(x), "{}", x);
    }
}

#[test]
fn replici_lipite_si_blocuri() {
    let w = format!(
        "== Cod ==\nAm o eroare:\n<source lang=\"cpp\">\nint main()\n</source>\nDe ce? {}\n\
         :Lipsește ceva.\n<source lang=\"cpp\">\nint main() {{}}\n</source>\n{}\n\
         ::Prima parte.\n::A doua parte. {}\n::PS: încă ceva, nesemnat.\n\
         :::Simplu, din surse:\n* Cartea 1\n* Cartea 2 {}\n\
         :''Discuție mutată de la [[Wikipedia:Cafenea]]''\n",
        SEMN_A, SEMN_B, SEMN_A, SEMN_B
    );
    let f = fire(&w);
    assert_eq!(f[0].intrebare, "Am o eroare:\nDe ce?");
    assert_eq!(
        texte(&f[0]),
        vec![
            ("Lipsește ceva.", 1, false),
            ("Prima parte.\nA doua parte.\nPS: încă ceva, nesemnat.", 2, true),
            ("Simplu, din surse:\nCartea 1\nCartea 2", 3, false),
        ]
    );
}

#[test]
fn ce_se_lasa_deoparte() {
    let w = format!(
        "Text dinaintea primei secțiuni. {}\n== Fără răspuns ==\nÎntreb ceva. {}\n\
         == Gol ==\n{{{{rezolvat}}}}\n\n== Cu subsecțiune ==\nÎntreb. {}\n=== Detaliu ===\n:Răspund. {}\n\
         == Nesemnat ==\nO întrebare fără semnătură.\n:Un răspuns. {{{{nesemnat|Cineva|9 mai 2020}}}}\n",
        SEMN_A, SEMN_A, SEMN_A, SEMN_B
    );
    let (f, n) = discutii::fire(&w);
    assert_eq!(f.len(), 2);
    assert_eq!((n.sectiuni, n.fara_raspuns, n.fara_intrebare), (4, 1, 1));
    assert_eq!(f[0].titlu, "Cu subsecțiune");
    assert_eq!(f[1].intrebare, "O întrebare fără semnătură.");
    assert_eq!(f[1].raspunsuri[0].text, "Un răspuns.");
    assert_eq!(f[1].an, None);
}

#[test]
fn randurile_iesite() {
    let w = format!("== Q ==\nCe e „x”?{}\n:E o literă.{}\n", SEMN_A, SEMN_B);
    let f = fire(&w);
    assert_eq!(
        discutii::rand_fir("42", "Wikipedia:Oracol/Arhivă/2021", &f[0]),
        "{\"id\": \"42#1\", \"pagina\": \"Wikipedia:Oracol/Arhivă/2021\", \"titlu\": \"Q\", \"an\": 2021, \
         \"intrebare\": \"Ce e „x”?\", \"raspunsuri\": [{\"text\": \"E o literă.\", \"adancime\": 1, \
         \"de_la_intrebator\": false}]}\n"
    );
    let r = discutii::primul_raspuns(&f[0]).unwrap();
    assert_eq!(
        discutii::rand_pereche("oracol", &f[0], r, "disc_42_1"),
        "{\"fel\": \"discutie\", \"tip\": \"oracol\", \"prompt\": \"Întrebare: Ce e „x”?\\nRăspuns:\", \"intrebare\": \
         \"Ce e „x”?\", \"raspuns\": \"E o literă.\", \"cheie\": [], \"subiect\": \"Q\", \"id\": \"disc_42_1\"}\n"
    );
    assert!(discutii::se_ia("Wikipedia:Oracol/Arhivă/2021", "4", false, discutii::PREFIXE));
    assert!(!discutii::se_ia("Wikipedia:Oracol", "0", false, discutii::PREFIXE));
    assert!(!discutii::se_ia("Wikipedia:Cafenea/Arhivă", "4", true, discutii::PREFIXE));
    assert!(!discutii::se_ia("Wikipedia:Pagini de șters/X", "4", false, discutii::PREFIXE));
}

/// Pe cele 5 fluxuri reale (doar la cerere): numărătorile de azi și sumele ieșirii, fixate după probă
/// (`../DISCUTII.md` §4); nicio dată de semnătură și nicio legătură spre utilizator în ieșire.
#[test]
#[ignore]
fn cele_cinci_fluxuri() {
    let d = std::env::var("DISCUTII_FLUXURI").expect("DISCUTII_FLUXURI=<dosarul cu s_*.bz2>");
    let tmp = std::env::temp_dir().join(format!("discutii_proba_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&tmp);
    let mut c = std::process::Command::new(env!("CARGO_BIN_EXE_discutii"));
    for s in ["s_169946595", "s_425592567", "s_678939664", "s_704313259", "s_728824257"] {
        c.arg("--arhiva").arg(format!("{}/{}.bz2", d, s));
    }
    let o = c.arg("--iesire").arg(&tmp).output().unwrap();
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = pachet_kronos::json::citeste(&std::fs::read_to_string(tmp.join("manifest.json")).unwrap()).unwrap();
    let t = m.cheie("total").unwrap();
    let n = |k: &str| t.cheie(k).and_then(|v| v.ca_i64()).unwrap();
    assert_eq!((n("fire"), n("replici"), n("perechi")), (86, 470, 83));
    let fire = std::fs::read_to_string(tmp.join("fire.jsonl")).unwrap();
    for (i, _, _) in discutii::date_semnatura(&fire) {
        panic!("dată de semnătură rămasă la octetul {}", i);
    }
    assert!(!fire.contains("[[Utilizator:") && !fire.contains("[[User:"));
    let _ = std::fs::remove_dir_all(&tmp);
}
