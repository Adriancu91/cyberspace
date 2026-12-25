//! Proba de aur a rundei a unsprezecea (1): `a2::reordoneaza` și `a2::verifica` față de unealta Kronos
//! `unelte/pachet_os_a2.py` (`df6b791`), pe datele din `tests/aur/a2/` (scoase cu `../proba/valori_a2.py`, pe Linux:
//! rânduri `\n`). Fiecare fișier al fiecărui dosar nou identic la octet; refuzurile în aceleași cazuri, cu același
//! mesaj; raportul lui `verifica` (stdout-ul uneltei) identic la octet pe pachetul bun și pe stricări; `round(x, 4)`.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::a2;
use pachet_kronos::json::{self, Json};
use pachet_kronos::kfe1::Ferestre;
use pachet_kronos::kgr;
use pachet_kronos::pyjson;
use pachet_kronos::Randuri;

const KGR_HUB: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn cazuri() -> Json {
    json::citeste(&fs::read_to_string(aur().join("a2/cazuri.json")).unwrap()).unwrap()
}

fn txt<'a>(c: &'a Json, k: &str) -> Option<&'a str> {
    c.cheie(k).and_then(|v| v.ca_text())
}

fn num(c: &Json, k: &str) -> i64 {
    c.cheie(k).and_then(|v| v.ca_i64()).unwrap()
}

/// Pachetul vechi: fișierele lui (nume → octeți). `s219_10_cu_start` = `s219_10` + `start_vechi.kgr`.
fn pachet_vechi(din: &str) -> Vec<(String, Vec<u8>)> {
    let baza = if din == "s219_10_cu_start" { "s219_10" } else { din };
    let d = aur().join("pachet_intreg/pachete").join(baza);
    let mut v: Vec<(String, Vec<u8>)> = fs::read_dir(&d)
        .unwrap()
        .map(|e| e.unwrap())
        .map(|e| (e.file_name().to_string_lossy().into_owned(), fs::read(e.path()).unwrap()))
        .collect();
    if din == "s219_10_cu_start" {
        v.push((String::from("start_f32.kgr"), fs::read(aur().join("a2/intrari/start_vechi.kgr")).unwrap()));
    }
    v
}

fn ia<'a>(v: &'a [(String, Vec<u8>)], n: &str) -> &'a [u8] {
    &v.iter().find(|(x, _)| x == n).unwrap_or_else(|| panic!("lipsește {}", n)).1
}

fn dosar(d: &Path) -> Vec<(String, Vec<u8>)> {
    let mut v: Vec<(String, Vec<u8>)> = fs::read_dir(d)
        .unwrap()
        .map(|e| e.unwrap())
        .map(|e| (e.file_name().to_string_lossy().into_owned(), fs::read(e.path()).unwrap()))
        .collect();
    v.sort();
    v
}

fn ruleaza(c: &Json) -> Result<Vec<(String, Vec<u8>)>, String> {
    let din = txt(c, "din").unwrap();
    let vechi = pachet_vechi(din);
    let start = txt(c, "start").map(|s| fs::read(aur().join("a2/intrari").join(s)).unwrap());
    let sv = vechi.iter().find(|(x, _)| x == "start_f32.kgr").map(|(_, b)| b.as_slice());
    let i = a2::Intrare {
        ferestre: ia(&vechi, "ferestre.bin"),
        index: ia(&vechi, "index.json"),
        format_md: ia(&vechi, "FORMAT.md"),
        reteta: ia(&vechi, "reteta.json"),
        start_vechi: sv,
        prag: num(c, "prag") as u64,
        samanta: num(c, "samanta") as i128,
        din_rel: txt(c, "din_rel").unwrap(),
        start: start.as_deref().map(|o| a2::StartNou {
            octeti: o,
            din: txt(c, "start_din").unwrap(),
            forma_ca_la: txt(c, "forma_ca_la").unwrap(),
        }),
    };
    a2::reordoneaza(&i, Randuri::Linux)
}

#[test]
fn reordoneaza_identic_cu_unealta() {
    let cz = cazuri();
    let Json::Lista(lista) = cz.cheie("reordoneaza").unwrap() else { panic!() };
    let (mut bune, mut refuzuri) = (0, 0);
    for c in lista {
        let nume = txt(c, "nume").unwrap();
        let rez = ruleaza(c);
        if num(c, "cod") == 0 {
            let fis = rez.unwrap_or_else(|e| panic!("{}: {}", nume, e));
            let asteptat = dosar(&aur().join("a2").join(nume));
            let mut noi = fis.clone();
            noi.sort();
            let nume_n: Vec<&str> = noi.iter().map(|(n, _)| n.as_str()).collect();
            let nume_a: Vec<&str> = asteptat.iter().map(|(n, _)| n.as_str()).collect();
            assert_eq!(nume_n, nume_a, "{}: alte fișiere", nume);
            for ((n, b), (_, a)) in noi.iter().zip(&asteptat) {
                assert!(b == a, "{}: {} diferă ({} față de {} octeți)", nume, n, b.len(), a.len());
            }
            // SHA256SUMS e ultimul în listă (ca la unealtă, scris la sfârșit)
            assert_eq!(fis.last().unwrap().0, "SHA256SUMS");
            bune += 1;
        } else {
            let e = rez.err().unwrap_or_else(|| panic!("{}: trebuia refuzat", nume));
            let py = txt(c, "eroare").unwrap();
            let py = py.strip_prefix("ValueError: ").unwrap_or(py);
            // Python scrie diferențele de formă ale tensorilor în ordinea unei mulțimi: comparăm bucățile, nu ordinea.
            let bucati = |s: &str| {
                let (cap, rest) = s.split_once(": ").unwrap_or((s, ""));
                let mut b: Vec<String> = rest.split("; ").map(String::from).collect();
                b.sort();
                (String::from(cap), b)
            };
            assert_eq!(bucati(&e), bucati(py), "{}: alt mesaj", nume);
            refuzuri += 1;
        }
    }
    assert_eq!((bune, refuzuri), (8, 7));
}

/// Stricările din `valori_a2.py`, refăcute pe octeți.
fn strica(nume: &str, p: &mut Vec<(String, Vec<u8>)>) {
    let pune = |p: &mut Vec<(String, Vec<u8>)>, n: &str, b: Vec<u8>| {
        p.iter_mut().find(|(x, _)| x == n).unwrap().1 = b;
    };
    match nume {
        "fereastra" | "schimb" | "grupa_redenumita" => {
            let mut f = Ferestre::citeste(ia(p, "ferestre.bin")).unwrap();
            match nume {
                "fereastra" => f.inceputuri[0] += 1,
                "schimb" => {
                    f.inceputuri.swap(0, 1);
                    f.grupe.swap(0, 1);
                }
                _ => f.nume_grupe.last_mut().unwrap().push_str("_x"),
            }
            let b = f.scrie().unwrap();
            pune(p, "ferestre.bin", b);
        }
        "index" => {
            let mut b = ia(p, "index.json").to_vec();
            b.push(b' ');
            pune(p, "index.json", b);
        }
        "cheie" => {
            let t = String::from_utf8(ia(p, "reteta.json").to_vec()).unwrap();
            pune(p, "reteta.json", t.replacen("{\n", "{\n \"x\": 1,\n", 1).into_bytes());
        }
        "start_stricat" => {
            let mut b = ia(p, "start_f32.kgr").to_vec();
            *b.last_mut().unwrap() ^= 1;
            pune(p, "start_f32.kgr", b);
        }
        _ => {}
    }
}

#[test]
fn verifica_identic_cu_unealta() {
    let cz = cazuri();
    let Json::Lista(lista) = cz.cheie("verifica").unwrap() else { panic!() };
    for c in lista {
        let nume = txt(c, "nume").unwrap();
        let mut p = dosar(&aur().join("a2").join(txt(c, "baza").unwrap()));
        strica(nume, &mut p);
        let vechi = pachet_vechi(txt(c, "din").unwrap());
        let refs: Vec<(&str, &[u8])> = p.iter().map(|(n, b)| (n.as_str(), b.as_slice())).collect();
        let rap = a2::verifica(&a2::IntrareVerifica {
            pachet: &refs,
            ferestre_vechi: ia(&vechi, "ferestre.bin"),
            index_vechi: ia(&vechi, "index.json"),
            format_vechi: ia(&vechi, "FORMAT.md"),
            reteta_veche: ia(&vechi, "reteta.json"),
            prag: num(c, "prag") as u64,
            samanta: num(c, "samanta") as i128,
            vazute: c.cheie("vazute").and_then(|v| v.ca_i64()).map(|v| v as u64),
        })
        .unwrap_or_else(|e| panic!("{}: {}", nume, e));
        let mut noi = pyjson::scrie(&rap);
        noi.push('\n');
        let asteptat = fs::read_to_string(aur().join("a2/verifica").join(format!("{}.json", nume))).unwrap();
        assert_eq!(noi, asteptat, "{}: alt raport", nume);
        let ok = rap.cheie("ok") == Some(&Json::Bool(true));
        assert_eq!(if ok { 0 } else { 1 }, num(c, "cod"), "{}", nume);
    }
}

#[test]
fn round_ca_python() {
    let t = fs::read_to_string(aur().join("a2/round.txt")).unwrap();
    let mut n = 0;
    for r in t.lines() {
        let (x, y) = r.split_once(' ').unwrap();
        let v = a2::round_py(x.parse().unwrap(), 4);
        assert_eq!(pyjson::repr_f64(v), y, "round({}, 4)", x);
        n += 1;
    }
    assert!(n > 2800);
}

#[test]
fn ordinea_si_textul() {
    let o = a2::ordine_a2(10, 4, 2230).unwrap();
    assert_eq!(&o[..6], &[4, 5, 6, 7, 8, 9]);
    let mut rest = o[6..].to_vec();
    rest.sort();
    assert_eq!(rest, vec![0, 1, 2, 3]);
    assert!(a2::ordine_a2(10, 0, 1).is_err() && a2::ordine_a2(10, 10, 1).is_err());
    assert_eq!(a2::cu_puncte(2812896), "2.812.896");
    assert_eq!(a2::cu_puncte(999), "999");
    assert_eq!(a2::cu_puncte(1000), "1.000");
    assert_eq!(
        a2::text_ordine(2812896, 4080000, 2230, "lucru/pachet_os/S225_A_v1_t304"),
        "A2: întâi 2.812.896…4.079.999, apoi restul (0…2.812.895) amestecat cu random.Random(2230).shuffle; \
         ferestrele din lucru/pachet_os/S225_A_v1_t304, neschimbate"
    );
}

#[test]
fn startul_din_hub_e_bun() {
    // vectorul KGR1 din integrare/kronos/vectori (scris de unealta Kronos): citit, F32, finit
    let s = kgr::verifica_start(KGR_HUB).unwrap();
    assert!(s.ok() && s.tensori > 0 && s.parametri > 0, "{:?}", s);
    let k = kgr::Kgr::citeste(KGR_HUB).unwrap();
    assert!(kgr::compara_forma(&k, &k).is_empty());
    assert!(kgr::Kgr::citeste(&KGR_HUB[..KGR_HUB.len() / 2]).is_err());
}

/// Programul întreg: `a2 reordoneaza` cu căile relative la `--radacina` (ca unealta în depozitul ei), apoi `a2 verifica`.
#[test]
fn programul_ca_unealta() {
    let cz = cazuri();
    let Json::Lista(lista) = cz.cheie("reordoneaza").unwrap() else { panic!() };
    let c = lista.iter().find(|c| txt(c, "nume") == Some("cu_start_vechi")).unwrap();
    let tmp = std::env::temp_dir().join(format!("a2_proba_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let din = tmp.join("lucru/pachet_os/s219_10_cu_start");
    fs::create_dir_all(&din).unwrap();
    for (n, b) in pachet_vechi("s219_10_cu_start") {
        fs::write(din.join(n), b).unwrap();
    }
    fs::create_dir_all(tmp.join("lucru/start")).unwrap();
    fs::copy(aur().join("a2/intrari/start_bun.kgr"), tmp.join("lucru/start/start_bun.kgr")).unwrap();
    let bin = env!("CARGO_BIN_EXE_a2");
    let o = Command::new(bin)
        .current_dir(&tmp)
        .args(["reordoneaza", "--din-pachet", "lucru/pachet_os/s219_10_cu_start", "--prag"])
        .arg(num(c, "prag").to_string())
        .args(["--samanta", "2230", "--start", "lucru/start/start_bun.kgr", "--iesire", "lucru/pachet_os/iesire"])
        .args(["--radacina", ".", "--randuri", "linux"])
        .output()
        .unwrap();
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    assert_eq!(dosar(&tmp.join("lucru/pachet_os/iesire")), dosar(&aur().join("a2/cu_start_vechi")));
    // a doua oară refuză (nu scrie peste)
    let o2 = Command::new(bin)
        .current_dir(&tmp)
        .args(["reordoneaza", "--din-pachet", "lucru/pachet_os/s219_10_cu_start", "--prag", "300", "--samanta", "1"])
        .args(["--iesire", "lucru/pachet_os/iesire"])
        .output()
        .unwrap();
    assert_eq!(o2.status.code(), Some(2));
    let v = Command::new(bin)
        .current_dir(&tmp)
        .args(["verifica", "--pachet", "lucru/pachet_os/iesire", "--din-pachet", "lucru/pachet_os/s219_10_cu_start"])
        .args(["--prag", "300", "--samanta", "2230", "--vazute", "200"])
        .output()
        .unwrap();
    assert_eq!(v.status.code(), Some(1)); // pe un pachet de 360 de ferestre grupele trec de ±0,5 puncte (ca la unealtă)
    let asteptat = fs::read_to_string(aur().join("a2/verifica/bun_start.json")).unwrap();
    assert_eq!(String::from_utf8_lossy(&v.stdout), asteptat);
    let _ = fs::remove_dir_all(&tmp);
}
