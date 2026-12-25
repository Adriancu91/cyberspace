//! `anonimizeaza`: ca `discutii`, cu numele scoase de `pachet_kronos::anonim` (`../ANONIM.md`) din oficiu.
//!
//! ```text
//! cargo run --release --bin anonimizeaza -- --arhiva rowiki-…-pages-articles-multistream.xml.bz2 --iesire <dosar>
//!     [--tokenizer bpe_16384.json] [--sha256-sursa <suma>]
//! cargo run --release --bin anonimizeaza -- --spatiu 1 --arhiva rowiki-…-pages-meta-current.xml.bz2 --vii rafturi.tsv --iesire <dosar>
//! ```
//! Pornește de la arhivă, nu de la `fire.jsonl`: lista vorbitorilor fiecărui fir vine din semnăturile lui.

#[path = "discutii.rs"]
mod discutii_prog;

fn main() {
    discutii_prog::principal(true)
}
