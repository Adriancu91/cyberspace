//! Proba de 30 (TABELE-SABLOANE.md §1): pentru fiecare articol din `proba30.jsonl`, textul de azi și textul plin, în
//! două fișiere `<dosar>/<fel_id>.inainte.txt` / `.dupa.txt`, și un rând cu numerele. Datele nu intră în hub.
use pachet_kronos::{json, plin, wikitext};
fn t(j: &json::Json, k: &str) -> String { match j.cheie(k) { Some(json::Json::Text(x)) => x.clone(), _ => String::new() } }
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let text = std::fs::read_to_string(&a[0]).unwrap();
    let dosar = &a[1];
    std::fs::create_dir_all(dosar).unwrap();
    for r in text.lines() {
        let j = json::citeste(r).unwrap();
        let id = t(&j, "id").replace(':', "_");
        let w = &t(&j, "text");
        let t0 = wikitext::desface(w);
        let d = plin::desface_plin(w);
        std::fs::write(format!("{}/{}.inainte.txt", dosar, id), &t0).unwrap();
        std::fs::write(format!("{}/{}.dupa.txt", dosar, id), &d.text).unwrap();
        println!("{}\t{}\tinainte {} lit.\tdupa {} lit.\ttabele {} (+{} complexe)\trand.tabel {}\tdesfacute {}\tgoluri {}\tschelet {}\t{:?}",
            id, t(&j, "title"), t0.chars().count(), d.text.chars().count(), d.tabele,
            d.tabele_complexe, d.randuri_tabel, d.sabloane_desfacute, d.goluri, d.schelet, d.nume_goluri);
    }
}
