# S247 — bucata Wikipedia A′ (`w2_plin`, fără `--plin`), gata — 26 dec 2026, 21:40

Scris de executant (rularea programată a cascadei). Sarcina: `plan/coada.md`, S247, reluată cu testul reparat
(supraveghetor 26 dec 14:25 + 20:20, „WINDOWS LIBER” din 18:55). **Doar brațul A′**, doar procesorul, placa neatinsă.

## Pe scurt, pentru Adrian

Bucata Wikipedia A′ e făcută și are mărimea cerută: **522.948.768 octeți**, adică cu 517 octeți (−0,0001 %) sub
ținta de 522.949.285 (toleranța era ±0,1 %). Toate cele 237 de teste ale programului Rust au trecut (0 picate, 4 sărite,
exact ca în cloud). Brațul B nu s-a făcut acum: așa a cerut sarcina. **Nu ai nimic de hotărât aici.**

## Ce a rulat și cât

Pornită prin `cascada.py porneste S247 --din-nou` la 20:30:10 (proces 8448), scriptul
`lucru/cascada/S247_reluare/s247.py`. S-a terminat la 21:28:30 cu **cod 0**, adică 58 de minute (limita era 2 h 30 min).
`laborator-ocupat.txt` a stat OCUPAT cât a rulat, apoi LIBER. În laborator nu era niciun bilet nou după 19:15
(`urmatorul-test.txt` era cel din 25 dec, 09:32).

| pas | ce | cod | durată |
|---|---|---|---|
| 1 | copia `plan/hub_pachete_v4/` peste `D:/kronos/pachet_kronos_v4/` (nimic șters) + `SHA256SUMS` | — | **556 / 556 bune** |
| 1 | `tests/w2_plin.rs` (cel reparat) | — | `3609c3f9…1823813` = rândul 545 ✓ |
| 1 | `cargo build --release --offline` | 0 | 94 s |
| 1 | `cargo test --release --offline --no-fail-fast` | 0 | 442 s — **237 trec, 0 picate, 4 sărite** (așteptat 237 / 0 / 4) ✓ |
| 2 | suma arhivei `rowiki-20261201-pages-articles.xml.bz2` | — | 796.568.860 o., `94929cf0…5291a2` = S244 ✓ |
| 3 | `cargo run --bin desface -- <arhiva>` (fără `--plin`) → `articole_azi.jsonl` | 0 | 2.294 s (38 min) |
| 4 | `cargo run --bin w2_plin -- … --iesire D:/kronos/pachete_wiki/A_prim` | 0 | 552 s |

Versiunea Rust: `cargo 1.101.0 (6b5fa4792 2026-12-16)`. Uneltele au fost pornite prin `cargo.exe run`, cu calea întreagă,
cum a cerut sarcina. Ieșirea s-a scris direct din Python în fișier, deci fără PowerShell și fără UTF-16.

**Desfacerea:** pagini 1.743.644 · **articole 551.002** (= cifra foii) · `articole_azi.jsonl` 1.122.877.564 o., 551.002 rânduri,
SHA-256 `2815edc20b614423771c089365284712308022f454d4631d548f47dc73ab9faf`.

**`w2_plin`:** 442.389 rânduri W2 · văzute 200.326 · lipsă din arhivă 983 (păstrate cu textul W2) · antrenare 146.529 texte
(522.948.768 o., 0 cu goluri) · validare 2.702 · schimbate 103.074 / la fel 43.455. Programul a verificat singur bucata
văzută: **`d37b44eee83d7c5ec7bd17cfa845967a7a6f87b30e12e486aa67641b6b09ce35`** (nu a refuzat).
Din manifest: noi prea scurte 5.845 · noi stricate 49 · noi duplicate 2 · „în afara W2, dar ar trece acum” 13.495.

## Fișierele brațului A′ (`D:/kronos/pachete_wiki/A_prim/`, în afara repo-ului)

| fișier | octeți | SHA-256 |
|---|---|---|
| `antrenare.txt` | 522.948.768 | `b1e15270e61af9280e171017cb480c3abc33c7115eddbacca287ece06b7bd9d9` |
| `validare.txt` | 7.188.671 | `7527af2b2553d31d4f824b6f5cb38a8958b948b412c4b8fd11d4ae8b44d90724` |
| `manifest.json` | 1.649 | `ef78769e727b0815f77e9438fe48fb2c53f1f895121895fea0e3cdffb62a1a60` |
| `lipsa.tsv` | 14.244 | `2eb1c215516575337a7d64ff10f0b379b5eef18f1ab7fa4cb3703775c69f6765` |

În repo nu am pus niciun text de articol. Cifrele întregi sunt în `lucru/cascada/S247_reluare/s247.json`.

## D-0, doar ce ține de A′ (pre-înregistrarea S243, punctul 1)

| punct | ce cere | A′ | judecata |
|---|---|---|---|
| (a) | `antrenare.txt` = D ± 0,1 % (D = 522.949.285) | 522.948.768 o. (−517 o., −0,0001 %) | **trece** |
| (b) | id-urile lui B care sunt și în A′ (fără prag) | — | **așteaptă B** |
| (c) | validarea: aceleași id-uri în A′ și B, diferență ≤ 2 % | A′: **2.702** texte (foaia: ~2.700; W2 avea 2.748) | **jumătatea A′ scrisă**; pragul se judecă abia când există B |
| (f) | SHA-256 `antrenare.txt` din B = `4a1bcac4…` | — | **așteaptă B** |
| (g) | simbolurile bucății wiki (fără prag) | antrenare **155.396.182** simboluri (bucata W2 văzută: 157.033.886); texte cu goluri 0 | **scris** |

Punctele (d) (R1 ascuns / EC-1) și (e) (ferestrele) țin de pachetele întregi, nu de sarcina asta.

## Verdictul

Strict după pragurile scrise: pentru brațul A′, **(a) trece**. (c) are doar jumătatea A′, care arată normal; (b), (c)
și (f) nu se pot judeca fără B. **D-0 nu are încă verdict**, iar nimic de aici nu oprește următorii pași. **Pre-înregistrarea
S243 rămâne deschisă** (n-am închis-o cu `--inchide`), pentru că îi lipsesc brațul B, D-1 și antrenarea.
Predicția Kronos („D-0 trece 85 %”) nu se poate verifica încă.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -q -o addopts=""` → **1829 trec, 1 sărit**, 0 picate (591 s).
N-am schimbat cod în repo.

## Ce n-am făcut (cum cere sarcina)

Nu am rulat `--plin`, nu am făcut brațul B, pachetele întregi, ferestrele, antrenarea sau nota. Placa a rămas neatinsă
(346 MB, 32 °C la final). Nu am atins `kronos/`, `module/`, `config/`, examenul, paznicul sau jurnalul. N-am șters nimic,
n-am descărcat nimic și n-am scris în hub. Pe disc au rămas `D:/kronos/pachete_wiki/articole_azi.jsonl` (1,1 GB) și
`A_prim/`.

## Ce urmează

- Conform cozii: **S245** (examenul R4 1.13), la următoarea rulare a cascadei (o singură sarcină pe rulare).
- Brațul B: îl pune supraveghetorul sau centrul într-o sarcină nouă, după ce o versiune a desfacerii trece măsura.
- De la Adrian: nimic.
