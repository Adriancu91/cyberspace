//! Runda 18: `verdicte_ramase` și `goluri_tipare`, pe texte inventate (așteptările scrise înainte de prima rulare).

use std::path::PathBuf;
use std::process::Command;

use pachet_kronos::verdicte::{self, rand_verdict, Soarta};
use pachet_kronos::xml_wiki::rand_jsonl;

fn dosar(nume: &str) -> PathBuf {
    let d = std::env::temp_dir().join(format!("pk_ramase_{}_{}", nume, std::process::id()));
    let _ = std::fs::remove_dir_all(&d);
    std::fs::create_dir_all(&d).unwrap();
    d
}

#[test]
fn compara_amprentele() {
    let a = verdicte::amprente("Satul are 100 de locuitori.");
    assert_eq!(verdicte::compara(&a, &verdicte::amprente("Satul are 100 de locuitori.")), Soarta::Acelasi);
    assert_eq!(verdicte::compara(&a, &verdicte::amprente("Satul are 1.000 de locuitori.")), Soarta::Schimbat);
    // felia făcută din textul curățat (ș cu virgulă, fără spațiile de la capete) față de desfacerea nouă cu sedile
    let curat = verdicte::amprente("Râul Șes trece prin sat.");
    assert_eq!(verdicte::compara(&curat, &verdicte::amprente("  Râul Şes trece prin sat.\n")), Soarta::AcelasiCurat);
    // și invers: ambele trecute prin curățare
    let brut = verdicte::amprente("Râul Şes trece prin sat.\n\n\n");
    assert_eq!(verdicte::compara(&brut, &verdicte::amprente("Râul Șes trece prin sat.")), Soarta::AcelasiCurat);
    assert!(Soarta::AcelasiCurat.ramane() && Soarta::Acelasi.ramane());
    assert!(!Soarta::Schimbat.ramane() && !Soarta::Lipsa.ramane());
    assert_eq!(verdicte::goluri("a […] b […]"), 2);
}

#[test]
fn randurile_de_verdict() {
    let v = rand_verdict("123 · 450 · PĂSTREZ · — · 0").unwrap();
    assert_eq!((v.id.as_str(), v.verdict.as_str()), ("123", "PĂSTREZ"));
    let v = rand_verdict("77\t120\tSEMN\tGAURA\t0").unwrap();
    assert_eq!((v.id.as_str(), v.verdict.as_str(), v.cod.as_str()), ("77", "SEMN", "GAURA"));
    let v = rand_verdict("`9` | 30 | SCOT | RUPT trunchiat | 0").unwrap();
    assert_eq!((v.id.as_str(), v.verdict.as_str(), v.cod.as_str()), ("9", "SCOT", "RUPT"));
    assert_eq!(rand_verdict("5 · 10 · Pastrez · — · 0").unwrap().verdict, "PĂSTREZ");
    assert!(rand_verdict("").is_none());
    assert!(rand_verdict("# felia 3").is_none());
    assert!(rand_verdict("rezumat · 40 texte · 39.000 cuvinte").is_none());
}

#[test]
fn verdicte_ramase_pe_o_felie_inventata() {
    let d = dosar("v");
    // felia veche: 5 texte (unul de două ori, recitit), unul curățat de wiki_nou
    let vechi = [
        rand_jsonl("1", "Alfa", "Alfa este un sat. Are o suprafață de , și  locuitori."),
        rand_jsonl("2", "Beta", "Beta este un râu."),
        rand_jsonl("3", "Gama", "Gama e un oraș cu școli."),
        rand_jsonl("4", "Delta", "Delta a fost ștearsă."),
        rand_jsonl("2", "Beta", "Beta este un râu."),
    ]
    .concat();
    let nou = [
        // 1: reparat, cu un gol rămas
        String::from("{\"id\": \"1\", \"title\": \"Alfa\", \"text\": \"Alfa este un sat. Are o suprafață de 12 ha și […] locuitori.\", \"goluri\": 1, \"semne\": []}\n"),
        String::from("{\"id\": \"2\", \"title\": \"Beta\", \"text\": \"Beta este un râu.\", \"goluri\": 0, \"semne\": []}\n"),
        // 3: în arhivă cu sedile; felia era din textul curățat
        String::from("{\"id\": \"3\", \"title\": \"Gama\", \"text\": \"Gama e un oraş cu şcoli.\", \"goluri\": 0, \"semne\": []}\n"),
        String::from("{\"id\": \"8\", \"title\": \"Zeta\", \"text\": \"Altceva.\", \"goluri\": 0, \"semne\": []}\n"),
    ]
    .concat();
    std::fs::write(d.join("felie.jsonl"), vechi).unwrap();
    std::fs::write(d.join("nou.jsonl"), nou).unwrap();
    std::fs::write(d.join("verdicte.txt"), "1 · 11 · SEMN · GAURA · 0\n2 · 4 · PĂSTREZ · — · 0\n3 · 6 · PĂSTREZ · — · 0\n# rezumat\n").unwrap();
    let o = Command::new(env!("CARGO_BIN_EXE_verdicte_ramase"))
        .args(["--nou", d.join("nou.jsonl").to_str().unwrap(), "--vechi", d.join("felie.jsonl").to_str().unwrap()])
        .args(["--verdicte", d.join("verdicte.txt").to_str().unwrap(), "--lista", d.join("lista.tsv").to_str().unwrap()])
        .output()
        .unwrap();
    assert_eq!(o.status.code(), Some(0), "{}", String::from_utf8_lossy(&o.stderr));
    let s = String::from_utf8(o.stdout).unwrap();
    let v = pachet_kronos::json::citeste(&s).unwrap();
    let n = |k: &str| match v.cheie(k) { Some(pachet_kronos::json::Json::Int(x)) => *x, _ => panic!("{} lipsește în {}", k, s) };
    assert_eq!(n("texte_vechi"), 5);
    assert_eq!(n("ids_diferite"), 4);
    assert_eq!(n("ACELASI"), 2);
    assert_eq!(n("ACELASI-CURAT"), 1);
    assert_eq!(n("SCHIMBAT"), 1);
    assert_eq!(n("LIPSA"), 1);
    assert_eq!(n("verdict_ramane"), 3);
    assert_eq!(n("de_recitit"), 2);
    assert_eq!(n("schimbate_cu_goluri"), 1);
    assert_eq!(n("goluri_in_schimbate"), 1);
    assert_eq!(n("texte_fara_verdict"), 1);
    let pv = v.cheie("pe_verdict").unwrap();
    assert!(matches!(pv.cheie("SEMN · GAURA").and_then(|x| x.cheie("SCHIMBAT")), Some(pachet_kronos::json::Json::Int(1))));
    assert!(matches!(pv.cheie("PĂSTREZ").and_then(|x| x.cheie("ACELASI")), Some(pachet_kronos::json::Json::Int(2))));
    let l = std::fs::read_to_string(d.join("lista.tsv")).unwrap();
    let r: Vec<&str> = l.lines().collect();
    assert_eq!(r, ["1\tSCHIMBAT\t1\tSEMN\tGAURA", "2\tACELASI\t0\tPĂSTREZ\t—", "3\tACELASI-CURAT\t0\tPĂSTREZ\t—", "4\tLIPSA\t0\t\t", "2\tACELASI\t0\tPĂSTREZ\t—"]);
    // fără --nou: cod 1, nimic pe ieșire
    let o = Command::new(env!("CARGO_BIN_EXE_verdicte_ramase")).args(["--vechi", "x"]).output().unwrap();
    assert_eq!(o.status.code(), Some(1));
    assert!(o.stdout.is_empty());
}

#[test]
fn goluri_tipare_inainte_si_dupa() {
    let d = dosar("g");
    let inainte = [
        rand_jsonl("1", "SCI A", "Situl A este un sit de importanță comunitară din Bulgaria. Are o suprafață de , coordonatele ."),
        rand_jsonl("2", "Sat", "Satul are o populație de  locuitori ( %)."),
        rand_jsonl("3", "Râu", "Râul curge spre est."),
    ]
    .concat();
    let dupa = [
        rand_jsonl("1", "SCI A", "Situl A este un sit de importanță comunitară din Bulgaria. Are o suprafață de 12 ha."),
        rand_jsonl("2", "Sat", "Satul are o populație de […] locuitori (12 %)."),
        rand_jsonl("3", "Râu", "Râul curge spre est."),
    ]
    .concat();
    std::fs::write(d.join("inainte.jsonl"), inainte).unwrap();
    std::fs::write(d.join("dupa.jsonl"), dupa).unwrap();
    std::fs::write(d.join("tipare.txt"), "# tiparele mele\nsuprafață de ,\n\"de  locuitori\"\n@procent-gol\n@spatiu-dublu\n").unwrap();
    let rul = |extra: &[&str]| {
        let o = Command::new(env!("CARGO_BIN_EXE_goluri_tipare"))
            .args(extra)
            .args([d.join("inainte.jsonl").to_str().unwrap(), d.join("dupa.jsonl").to_str().unwrap()])
            .output()
            .unwrap();
        assert_eq!(o.status.code(), Some(0), "{}", String::from_utf8_lossy(&o.stderr));
        pachet_kronos::json::citeste(&String::from_utf8(o.stdout).unwrap()).unwrap()
    };
    let int = |v: &pachet_kronos::json::Json, k: &str| match v.cheie(k) { Some(pachet_kronos::json::Json::Int(x)) => *x, _ => panic!("{}", k) };
    let v = rul(&["--tipare", d.join("tipare.txt").to_str().unwrap()]);
    let Some(pachet_kronos::json::Json::Lista(f)) = v.cheie("fisiere") else { panic!() };
    assert_eq!((int(&f[0], "texte"), int(&f[0], "alese"), int(&f[0], "cu_tipar")), (3, 3, 2));
    assert_eq!((int(&f[1], "cu_tipar"), int(&f[1], "cu_gol_marcat"), int(&f[1], "cu_tipar_sau_gol_marcat")), (0, 1, 1));
    let pe = f[0].cheie("pe_tipar").unwrap();
    assert_eq!(pe.cheie("de  locuitori"), Some(&pachet_kronos::json::Json::Lista(vec![pachet_kronos::json::Json::Int(1), pachet_kronos::json::Json::Int(1)])));
    assert!(pe.cheie("procent-gol").is_some() && pe.cheie("@spatiu-dublu").is_some());
    // --doar: doar cioturile Natura 2000; --scrie le scrie pe cele cu gaură
    let v = rul(&["--doar", "sit de importanță comunitară", "--doar-inceput", "200", "--scrie", d.join("natura.jsonl").to_str().unwrap()]);
    let Some(pachet_kronos::json::Json::Lista(f)) = v.cheie("fisiere") else { panic!() };
    assert_eq!((int(&f[0], "alese"), int(&f[0], "cu_tipar"), int(&f[1], "alese"), int(&f[1], "cu_tipar")), (1, 1, 1, 0));
    let s = std::fs::read_to_string(d.join("natura.jsonl")).unwrap();
    assert_eq!(s.lines().count(), 1);
    assert!(s.starts_with("{\"id\": \"1\""));
    // --ids: doar textele din listă (primul câmp)
    std::fs::write(d.join("ids.tsv"), "2\tSCHIMBAT\t1\n").unwrap();
    let v = rul(&["--ids", d.join("ids.tsv").to_str().unwrap()]);
    let Some(pachet_kronos::json::Json::Lista(f)) = v.cheie("fisiere") else { panic!() };
    assert_eq!((int(&f[0], "alese"), int(&f[0], "cu_tipar"), int(&f[1], "alese"), int(&f[1], "cu_tipar"), int(&f[1], "cu_gol_marcat")), (1, 1, 1, 0, 1));
}
