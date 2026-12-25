//! Proba lui `fraze_noi` (runda 18, partea a doua, `../RAMASE.md` §5): texte inventate de noi.

use pachet_kronos::fraze::{self, Semn};

fn texte(v: &[fraze::Fraza]) -> Vec<&str> {
    v.iter().map(|f| f.text.as_str()).collect()
}

#[test]
fn desparte_frazele() {
    let v = fraze::desparte("Ion a venit. Maria a plecat! Ce faci? Da.\nI. L. Caragiale a scris. Nr. 5 e bun.");
    assert_eq!(texte(&v), vec!["Ion a venit.", "Maria a plecat!", "Ce faci?", "Da.", "I. L. Caragiale a scris.", "Nr. 5 e bun."]);
    assert!(v[0].rand_nou && !v[1].rand_nou && v[4].rand_nou);
    let v = fraze::desparte("A spus: „Vin mâine.” Apoi a plecat. Avea 3 ani. 2001 a fost un an bun.\nAn | Valoare | Notă");
    assert_eq!(texte(&v), vec!["A spus: „Vin mâine.”", "Apoi a plecat.", "Avea 3 ani.", "2001 a fost un an bun.", "An | Valoare | Notă"]);
    assert!(v[4].tabel && !v[3].tabel);
    // fără literă mare după punct: aceeași frază
    let v = fraze::desparte("Are 15.904,8 ha. și multe altele etc. dar nu mai mult.");
    assert_eq!(v.len(), 1);
}

fn lcs_dp(a: &[u32], b: &[u32]) -> usize {
    let mut d = vec![vec![0usize; b.len() + 1]; a.len() + 1];
    for i in 1..=a.len() {
        for j in 1..=b.len() {
            d[i][j] = if a[i - 1] == b[j - 1] { d[i - 1][j - 1] + 1 } else { d[i - 1][j].max(d[i][j - 1]) };
        }
    }
    d[a.len()][b.len()]
}

#[test]
fn lcs_pe_biti_ca_tabelul_intreg() {
    assert_eq!(fraze::lcs(&[1, 2, 3, 4], &[1, 3, 5, 4], 1 << 20).unwrap(), vec![(0, 0), (2, 1), (3, 3)]);
    let mut x: u64 = 12345;
    let mut urm = |m: u64| {
        x = x.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        ((x >> 33) % m) as u32
    };
    for caz in 0..300 {
        let n = (urm(150) + 1) as usize;
        let m = (urm(150) + 1) as usize;
        let alfabet = 2 + (caz % 7) as u64;
        let a: Vec<u32> = (0..n).map(|_| urm(alfabet)).collect();
        let b: Vec<u32> = (0..m).map(|_| urm(alfabet)).collect();
        let p = fraze::lcs(&a, &b, 1 << 24).unwrap();
        assert_eq!(p.len(), lcs_dp(&a, &b), "cazul {}", caz);
        for w in p.windows(2) {
            assert!(w[0].0 < w[1].0 && w[0].1 < w[1].1);
        }
        for &(i, j) in &p {
            assert_eq!(a[i], b[j]);
        }
    }
    assert!(fraze::lcs(&[1; 1000], &[1; 1000], 100).is_none());
}

#[test]
fn valoare_pusa_in_gol() {
    let v = "Situl are o suprafață de , ha. Este în județul Alba. Are păduri. Are și ape.";
    let n = "Situl are o suprafață de 15.904,8 ha. Este în județul Alba. Are păduri. Are și ape.";
    let d = fraze::diferente(v, n, 1);
    assert_eq!(d.randuri, vec![
        (Semn::Schimbata, String::from("Situl are o suprafață de 15.904,8 ha.")),
        (Semn::Context, String::from("Este în județul Alba.")),
    ]);
    assert_eq!((d.n.noi, d.n.schimbate, d.n.valori_puse, d.n.scoase, d.n.goluri_aratate), (0, 1, 1, 0, 0));
    assert_eq!(d.n.cuvinte_de_citit, 7 + 4);
    assert_eq!(d.n.cuvinte_text, 7 + 4 + 2 + 3);
    let s = fraze::de_citit("12", "Sit", &d);
    assert!(s.starts_with("### 12 · Sit · noi 0 (din tabel 0) · schimbate 1 (valori puse 1) · scoase 0 · […] rămași 0 · cuvinte de citit 11 din 16\n~ Situl"));
}

#[test]
fn randuri_de_tabel_noi_si_salturi() {
    let v = "Introducere scurtă. Al doilea rând. Al treilea rând. Al patrulea rând.\nSecțiune\nUltima frază.";
    let n = "Introducere scurtă. Al doilea rând. Al treilea rând. Al patrulea rând.\nSecțiune\nAn | Valoare\n2001 | 5\nUltima frază.";
    let d = fraze::diferente(v, n, 1);
    assert_eq!(d.randuri, vec![
        (Semn::Context, String::from("Secțiune")),
        (Semn::Noua, String::from("An | Valoare")),
        (Semn::Noua, String::from("2001 | 5")),
        (Semn::Context, String::from("Ultima frază.")),
    ]);
    assert_eq!((d.n.noi, d.n.noi_din_tabel), (2, 2));
    // o schimbare la început și una la sfârșit: între ele „…”
    let v = "Unu a fost. Doi a fost. Trei a fost. Patru a fost. Cinci a fost.";
    let n = "Unu a fost acum. Doi a fost. Trei a fost. Patru a fost. Cinci a fost mare.";
    let d = fraze::diferente(v, n, 1);
    let semne: Vec<Semn> = d.randuri.iter().map(|x| x.0).collect();
    assert_eq!(semne, vec![Semn::Schimbata, Semn::Context, Semn::Sarit, Semn::Context, Semn::Schimbata]);
    assert_eq!(d.n.valori_puse, 2);
}

#[test]
fn fraza_scoasa_si_texte_la_fel() {
    let d = fraze::diferente("Alfa unu. Beta doi. Gama trei.", "Alfa unu. Gama trei.", 1);
    assert_eq!(d.randuri, vec![
        (Semn::Context, String::from("Alfa unu.")),
        (Semn::Scoasa, String::from("Beta doi.")),
        (Semn::Context, String::from("Gama trei.")),
    ]);
    assert_eq!(d.n.scoase, 1);
    // aceeași frază după curățare (sedilă → virgulă, spații la capete): nimic de citit
    let d = fraze::diferente("  Ştefan a venit.\n\n\n\nAtât. ", "Ștefan a venit.\n\nAtât.", 1);
    assert!(d.randuri.is_empty());
    assert_eq!(d.n.cuvinte_de_citit, 0);
}

#[test]
fn golul_ramas_se_numara_dar_nu_e_valoare() {
    let d = fraze::diferente("Orașul are  locuitori și este mare.", "Orașul are […] locuitori și este mare.", 1);
    assert_eq!((d.n.schimbate, d.n.valori_puse, d.n.goluri_aratate, d.n.goluri_text), (1, 0, 1, 1));
}

#[test]
fn programul() {
    let dir = std::env::temp_dir().join(format!("fraze_noi_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let vechi = dir.join("felia-0001.jsonl");
    std::fs::write(&vechi, concat!(
        "{\"id\": \"1\", \"title\": \"Sit\", \"text\": \"Are o suprafață de , ha. Este în Alba.\"}\n",
        "{\"id\": \"2\", \"title\": \"La fel\", \"text\": \"Nimic nou.\"}\n",
        "{\"id\": \"3\", \"title\": \"Lipsă\", \"text\": \"Șters.\"}\n",
    )).unwrap();
    let nou = dir.join("nou.jsonl");
    std::fs::write(&nou, concat!(
        "{\"id\": \"2\", \"title\": \"La fel\", \"text\": \"Nimic nou.\", \"goluri\": 0}\n",
        "{\"id\": \"1\", \"title\": \"Sit\", \"text\": \"Are o suprafață de 5291 ha. Este în Alba.\\nAn | Cât\", \"goluri\": 0}\n",
    )).unwrap();
    let ies = dir.join("ies");
    let exe = env!("CARGO_BIN_EXE_fraze_noi");
    let o = std::process::Command::new(exe)
        .args(["--nou", nou.to_str().unwrap(), "--vechi", vechi.to_str().unwrap(), "--iesire", ies.to_str().unwrap()])
        .output().unwrap();
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let sumar = String::from_utf8(o.stdout).unwrap();
    for x in ["\"texte_vechi\": 3,", "\"ACELASI\": 1,", "\"SCHIMBAT\": 1,", "\"LIPSA\": 1,", "\"fraze_noi\": 1,",
              "\"fraze_noi_din_tabel\": 1,", "\"fraze_schimbate\": 1,", "\"valori_puse\": 1,", "\"cuvinte_de_citit\": 12,"] {
        assert!(sumar.contains(x), "lipsește {} din\n{}", x, sumar);
    }
    let c = std::fs::read_to_string(ies.join("felia-0001.de_citit.txt")).unwrap();
    assert_eq!(c, "### 1 · Sit · noi 1 (din tabel 1) · schimbate 1 (valori puse 1) · scoase 0 · […] rămași 0 · cuvinte de citit 12 din 12\n\
~ Are o suprafață de 5291 ha.\n  Este în Alba.\n+ An | Cât\n\n");
    let r = std::fs::read_to_string(ies.join("rezumat.tsv")).unwrap();
    assert_eq!(r.lines().count(), 4);
    assert!(r.contains("\n3\tLIPSA\t"));
    // a doua oară: refuză, nu scrie peste
    let o = std::process::Command::new(exe)
        .args(["--nou", nou.to_str().unwrap(), "--vechi", vechi.to_str().unwrap(), "--iesire", ies.to_str().unwrap()])
        .output().unwrap();
    assert_eq!(o.status.code(), Some(1));
    std::fs::remove_dir_all(&dir).unwrap();
}
