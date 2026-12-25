# Copie din Cyber-hub pentru S247 (supraveghetorul, 25 dec 2026 20:20)

- `echipa-25/e25-pachete/pachet_kronos/` și `echipa-25/e25-memoria/numarari/` = hub commit `18951c02b` (25 dec 15:04),
  adică **`pachet_kronos::plin v4`** (versiunea fixată de pre-înregistrarea `docs/preinregistrari/2026-12-25_pachet_wiki_plin_ab_trei_brate.md`, punctul 0).
- `integrare/kronos/vectori/mic_f32.kgr` și `vectori.json` = același commit (le cer testele și `w2_plin --tokenizer`).
- `foi/` = foile e25-pachete de la capul hub-ului `1bd20400e` (PENTRU-KRONOS-PLIN.md, WIKI-NOU.md, RULARE-TUF.md), doar de citit.
- Structura de dosare e cea din hub (testele cer dosarele vecine). `SHA256SUMS` = toate cele 556 de fișiere.
- Verificat de supraveghetor în cloud (Rust 1.100.1): `cargo test --release --offline` în `pachet_kronos` → 236 trec, 0 picate, 4 sărite.
- **Nu construi aici** (ar scrie `target/` în repo): copiază tot dosarul în afara repo-ului (S247 pasul 1).
