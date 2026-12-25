//! Runda a treisprezecea: `verifica_noapte` pe pachete mici făcute aici — unul bun și câte unul stricat într-un singur fel.
//! Pachetul bun: dosarul `a2/jumatate` (făcut de `unelte/pachet_os_a2.py`: `FORMAT.md`, `ferestre.bin`, `index.json`,
//! `reteta.json`, `SHA256SUMS`), cu rețeta mutată pe un model mic (2 × 32, 4 capete; comanda și `setari_model` refăcute
//! din argumente, ca unealta) și un `start_f32.kgr` de forma aceea (vocabular 64), scris aici după `format_greutati.md`.

mod noapte_comun;

use std::path::Path;
use std::process::Command;

use noapte_comun::{aur, citeste_json, pachet_bun, refa_sume, reteta_mica, start};
use pachet_kronos::json::Json;
use pachet_kronos::noapte::{parametri_gpt, tensori_asteptati};
use pachet_kronos::pyjson;

fn ruleaza(d: &Path, extra: &[&str]) -> (i32, String) {
    // modelele probei au vocabularul 64 (nu al plăcii, 16.384)
    let voc: &[&str] = if extra.contains(&"--vocabular") { &[] } else { &["--vocabular", "64"] };
    let o = Command::new(env!("CARGO_BIN_EXE_verifica_noapte")).arg(d).args(extra).args(voc).output().unwrap();
    (o.status.code().unwrap_or(-1), String::from_utf8_lossy(&o.stdout).into_owned())
}

fn refuzuri(out: &str) -> Vec<&str> {
    out.lines().filter(|l| l.starts_with("  REFUZ")).collect()
}

#[test]
fn parametrii_ca_in_fisierele_adevarate() {
    // vectorii de control S39 (2 × 32, vocabular 16.384, context 64): 551.808 de numere, 28 de tensori, ca în fișier
    let b = std::fs::read(aur().join("../../../../../integrare/kronos/vectori/mic_f32.kgr")).unwrap();
    let k = pachet_kronos::kgr::Kgr::citeste(&b).unwrap();
    assert_eq!(parametri_gpt(2, 32, 16384, 64), 551_808);
    let ast = tensori_asteptati(2, 32, 16384, 64);
    assert_eq!(k.tensori.len(), ast.len());
    for (t, (n, f)) in k.tensori.iter().zip(&ast) {
        assert_eq!((&t.nume, &t.forma), (n, f));
    }
    assert_eq!(b.len() as u64, k.inceput_date as u64 + 4 * 551_808);
    // 12 × 768 (modelul nopților): 98.032.128 de parametri = 392.128.512 octeți fără antet; K-C1 are 392.361.792 (placa/COADA.md),
    // deci antetul lui ar fi 233.280 = 32 × 7.290 (multiplu de 32, cum cere formatul)
    assert_eq!(parametri_gpt(12, 768, 16384, 512), 98_032_128);
    assert_eq!(parametri_gpt(16, 768, 16384, 512), 98_032_128 + 4 * (12 * 768 * 768 + 13 * 768));
}

#[test]
fn pachetul_bun_trece() {
    let d = pachet_bun("bun");
    let (c, out) = ruleaza(&d, &[]);
    assert_eq!(c, 0, "{}", out);
    assert!(out.contains("BUN: dosarul se poate pune pe stick"), "{}", out);
    assert!(out.contains("5 din 5 sume la fel"), "{}", out);
    assert!(out.contains("toate numerele finite"), "{}", out);
    let (c, out) = ruleaza(&d, &["--minute", "60", "--forma", "2x32"]);
    assert_eq!(c, 0, "{}", out);
    // perechea hotărâtă (sumele întregi sau primele 8 cifre), pașii rândului; forma ≠ 12 × 768 dă o ATENȚIE, nu un refuz
    let s_start = pachet_kronos::sha256::sha256_hex(&std::fs::read(d.join("start_f32.kgr")).unwrap());
    let s_fe = pachet_kronos::sha256::sha256_hex(&std::fs::read(d.join("ferestre.bin")).unwrap());
    let (c, out) = ruleaza(&d, &["--start", &s_start, "--ferestre", &s_fe[..8], "--pasi", "30"]);
    assert_eq!(c, 0, "{}", out);
    assert!(out.contains("start_f32.kgr: suma") && out.contains("e cea hotărâtă"), "{}", out);
    assert!(out.contains("ATENȚIE rețeta e 2 × 32: OS-ul de azi"), "{}", out);
    assert!(out.contains("citește cele 1 ATENȚIE"), "{}", out);
    // o sumă prea scurtă nu e primită ca argument
    assert_eq!(ruleaza(&d, &["--start", "98c1"]).0, 1);
    // și sumele scrise cu „ *” (sha256sum -b) sunt primite
    let s = std::fs::read_to_string(d.join("SHA256SUMS")).unwrap().replace("  ", " *");
    std::fs::write(d.join("SHA256SUMS"), s).unwrap();
    assert_eq!(ruleaza(&d, &[]).0, 0);
    std::fs::remove_dir_all(&d).unwrap();
}

/// Fiecare stricare, cu bucata de text pe care trebuie s-o aibă un refuz.
#[test]
fn pachetele_stricate_sunt_refuzate() {
    type Strica = fn(&Path) -> Vec<&'static str>;
    let cazuri: Vec<(&str, Strica, &str)> = vec![
        ("octet_schimbat", |d| {
            let mut f = std::fs::read(d.join("ferestre.bin")).unwrap();
            let n = f.len();
            f[n - 1] ^= 1;
            std::fs::write(d.join("ferestre.bin"), f).unwrap();
            vec![]
        }, "ferestre.bin: suma SHA-256 diferită"),
        ("fisier_in_plus", |d| {
            std::fs::write(d.join("nota.txt"), "uitat aici").unwrap();
            vec![]
        }, "nota.txt e în dosar, dar nu e în SHA256SUMS"),
        ("start_nesumat", |d| {
            refa_sume(d, &["start_f32.kgr"]);
            vec![]
        }, "start_f32.kgr lipsește din SHA256SUMS"),
        ("fara_index", |d| {
            std::fs::remove_file(d.join("index.json")).unwrap();
            let mut r = citeste_json(&d.join("reteta.json"));
            if let Some(Json::Obiect(mut s)) = r.cheie("sha256").cloned() {
                s.retain(|(n, _)| n != "index.json");
                r.pune("sha256", Json::Obiect(s));
            }
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "lipsește index.json din dosar"),
        ("fereastra_afara", |d| {
            let mut f = std::fs::read(d.join("ferestre.bin")).unwrap();
            let fe = pachet_kronos::kfe1::Ferestre::citeste(&f).unwrap();
            let mut fe2 = fe.clone();
            fe2.inceputuri[100] = 3721 - 19; // încape doar cu 19, fereastra are 16 + 4
            f = fe2.scrie().unwrap();
            std::fs::write(d.join("ferestre.bin"), f).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "ferestre ies din șir"),
        ("lot_altul", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            reteta_mica(&mut r, 2, 4, 32, Some(6));
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "ferestre.bin: lotul = 3, rețeta cere 6"),
        ("comanda_schimbata", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            let c = r.cheie("comanda_windows").unwrap().ca_text().unwrap().replace("--minute-bucati 15.2", "--minute-bucati 30.0");
            r.pune("comanda_windows", Json::Text(c));
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "comanda_windows nu e cea din argumente"),
        ("minute", |_| vec!["--minute", "304"], "60 minute, noaptea cere 304"),
        ("forma_ceruta", |_| vec!["--forma", "16x32"], "modelul e 2 × 32, noaptea cere 16 × 32"),
        ("start_alta_forma", |d| {
            std::fs::write(d.join("start_f32.kgr"), start(3, 4, 32, 16, 64, false)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "start_f32.kgr: n_straturi = Some(3), rețeta / noaptea cere 2"),
        ("start_taiat", |d| {
            let mut s = start(2, 4, 32, 16, 64, false);
            s.truncate(s.len() - 4);
            std::fs::write(d.join("start_f32.kgr"), s).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "start_f32.kgr nu se citește"),
        ("start_mai_lung", |d| {
            let mut s = start(2, 4, 32, 16, 64, false);
            s.extend_from_slice(&[0u8; 32]);
            std::fs::write(d.join("start_f32.kgr"), s).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "parametri = "),
        ("start_nan", |d| {
            std::fs::write(d.join("start_f32.kgr"), start(2, 4, 32, 16, 64, true)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "1 numere nefinite"),
        ("pe_grupe", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            let mut f = r.cheie("ferestre").unwrap().clone();
            let mut pg = f.cheie("pe_grupe").unwrap().clone();
            pg.pune("en", Json::Int(127));
            pg.pune("wiki", Json::Int(36));
            f.pune("pe_grupe", pg);
            r.pune("ferestre", f);
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "ferestre.pe_grupe.en = 127, în ferestre.bin sunt 128"),
        ("buget_faze", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            let mut f = r.cheie("faze").unwrap().clone();
            f.pune("buget_secunde", Json::Real(18240.0));
            r.pune("faze", f);
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "faze.buget_secunde = 18240, iar minute × 60 = 3600"),
        ("amestec_cu_spatiu", |d| {
            // ca intrarea probei din runda a doua: OS-ul desparte comanda la spații și nu știe cuvântul „wiki=…”
            let mut r = citeste_json(&d.join("reteta.json"));
            let mut a = r.cheie("argumente").unwrap().clone();
            a.pune("amestec", Json::text("en=0.4, wiki=0.1,web=0.1,carti=0.1,cod=0.2,numere=0.1"));
            r.pune("comanda_windows", Json::Text(format!("python -X utf8 unelte/laborator_date.py {}", pachet_kronos::reteta::argv_din(&a).join(" "))));
            r.pune("argumente", a);
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "OS-ul ar refuza comanda_windows: cuvântul „wiki=0.1,web=0.1,carti=0.1,cod=0.2,numere=0.1” nu e cunoscut de OS"),
        ("amestec_dupa_ceas", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            let c = r.cheie("comanda_windows").unwrap().ca_text().unwrap().to_string() + " --amestec-2 en=1.0";
            r.pune("comanda_windows", Json::Text(c));
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "--amestec-2: amestecul după ceas nu e primit de OS"),
        ("reteta_0", |d| {
            let mut r = citeste_json(&d.join("reteta.json"));
            let mut a = r.cheie("argumente").unwrap().clone();
            a.pune("reteta", Json::Int(0));
            r.pune("argumente", a);
            std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "noaptea (--faza-bucati) cere rețeta 1"),
        ("vocabular_placa", |_| vec!["--vocabular", "16384"], "vocabularul 64, placa pornește doar cu 16384"),
        ("start_nehotarat", |_| vec!["--start", "98c154eb"], "start_f32.kgr: suma"),
        ("ferestre_nehotarate", |_| vec!["--ferestre", "a9e175fd04181477"], "nu e cea hotărâtă (a9e175fd04181477)"),
        ("pasi_putini", |_| vec!["--pasi", "31"], "ferestre.bin: 30 pași, rândul nopții cere 31"),
        ("subdosar", |d| {
            std::fs::create_dir(d.join("vechi")).unwrap();
            vec![]
        }, "subdosarul „vechi”"),
        ("suma_stricata", |d| {
            let s = std::fs::read_to_string(d.join("SHA256SUMS")).unwrap().replacen("  ", " ", 1);
            std::fs::write(d.join("SHA256SUMS"), s).unwrap();
            vec![]
        }, "SHA256SUMS: rând stricat"),
        ("index_partial", |d| {
            let t = std::fs::read_to_string(d.join("index.json")).unwrap().replace("\"partial\": false", "\"partial\": true");
            std::fs::write(d.join("index.json"), t).unwrap();
            refa_sume(d, &[]);
            vec![]
        }, "index.json: șirul e parțial"),
    ];
    for (nume, strica, asteptat) in cazuri {
        let d = pachet_bun(nume);
        let extra = strica(&d);
        let (c, out) = ruleaza(&d, &extra);
        assert_eq!(c, 1, "{}: trebuia refuzat\n{}", nume, out);
        let rf = refuzuri(&out);
        assert!(rf.iter().any(|l| l.contains(asteptat)), "{}: niciun refuz cu „{}”\n{}", nume, asteptat, out);
        assert!(out.contains("REFUZAT:"), "{}", out);
        std::fs::remove_dir_all(&d).unwrap();
    }
}

#[test]
fn dosar_care_nu_exista() {
    let (c, out) = ruleaza(Path::new("/nu/exista/deloc"), &[]);
    assert_eq!(c, 1);
    assert!(out.contains("REFUZAT"));
}
