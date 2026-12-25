# WIKI-NOU — drumul Wikipediei noi (runda a noua, partea 2; e25-pachete, 24 dec 2026)

Ce vrea Kronos (`stare/kronos.md`, „Ce oferă”): text nou din Wikipedia RO de azi, **doar ce nu e în copia W2**
(`wikimedia/wikipedia` `20231101.ro`), **fără cele 1.773 de titluri ținute deoparte și fără EC-1**, curățat ca
`wikipedia_ro` din W2. Totul de aici e citire de cod și SIMULARE pe procesor; aducerea pe workstation și intrarea în
amestec sunt „da”-ul separat al lui Adrian (nu se face nimic din ele aici).

## 1. Arhiva de pe TUF (măsurat pe dumps.wikimedia.org, 24 dec)
- `rowiki-latest-pages-articles.xml.bz2` = **796.568.860 de octeți** (759,7 MiB, „~760 MiB”), data 1 dec 2026, adică
  arhiva `rowiki-20261201`. SHA-1 publicat de Wikimedia (`rowiki-20261201-sha1sums.txt`):
  `da1369ffdaf6242b10f2258149b3376c9c20dfff`. Laboratorul TUF îl poate verifica cu `sha1sum` (o sumă publică, nu un secret).
- Copia W2: **442.389 de articole**, id-ul cel mai mare **3.021.220** (citit din cele două fișiere parquet publice,
  SHA-256 `3caae45c…`, `c8ee8de1…`). În indexul arhivei din 1 dec: **155.453** de pagini fără prefix de spațiu de nume
  au id peste 3.021.220 (cu redirecționări cu tot).

## 2. Verigile, de la arhivă la bucata gata de amestec

| # | Veriga | Ce intră → ce iese | Acoperit de crate? |
|---|---|---|---|
| 1 | dezarhivarea bz2 | `.xml.bz2` → XML (~3–4 GB) | **da, din runda a zecea**: `pachet_kronos::bz2` (scris de noi, bloc cu bloc, CRC verificat), identic cu `bzcat` |
| 2 | citirea XML (MediaWiki export 0.11) | XML → pagini: `title`, `ns`, `id`, `redirect`, `revision/text` (cu `&lt;` `&amp;` `&quot;` decodate) | **da, din runda a zecea**: `pachet_kronos::xml_wiki` (pagină cu pagină), aceleași pagini ca `xml.etree` |
| 3 | alegerea paginilor | doar `ns` = 0, fără `<redirect>` | **da**: `Pagina::e_articol()` |
| 4 | **desfacerea wikitext-ului în text** | wikitext → text simplu (șabloane, referințe, tabele, fișiere, categorii, legături, formatare) | **da, din runda a zecea**: `pachet_kronos::wikitext`, reguli scrise de noi în `WIKITEXT.md` (Î17 = varianta a); 83,8 % din rândurile W2 regăsite întocmai |
| 5 | **bucata nouă** | articole desfăcute (`articole.jsonl`: `id`, `title`, `text`, în ordinea arhivei) + copia W2 + mulțimile date din afară → `antrenare.txt`, `validare.txt`, `manifest.json` | **da**: `pachet_kronos::wiki_nou` + programul `wiki_nou` (§3) |
| 6 | simbolurile | textul → simboluri cu tokenizerul W2 | **da** (`tokenizer`, `simboluri`; numărate și în manifest) |
| 7 | bucățile | simboluri → `bucata_NNNNN.bin` + `index.json` | **da** (`bucati::scrie_sir`, FORMAT.md §11) |
| 8 | intrarea în amestec / pachet | — | **da** pentru forma de azi (`amestec`, `s219`); proporțiile = hotărârea lui Kronos |

## 3. Regula verigii 5 (propunerea noastră; hotărârea e a lui Kronos)
Pe rând, în ordinea arhivei, pentru fiecare articol desfăcut:
1. **id în W2** → sărit (articolul exista în noiembrie 2023; textul lui schimbat nu se ia, vezi Î19);
2. **titlu în W2** (alt id: pagină refăcută sau mutată) → sărit;
3. **titlu ținut deoparte** (lista de 1.773, dată din afară, potrivire exactă: Î18) → sărit;
4. curățarea **exact ca `wikipedia_ro`**: `strip()`, `normalizeaza` (NFC, sedilele, caracterele de control, rândurile goale),
   prea scurt (< 300 de litere), stricat (proză), amprenta BLAKE2b — **la fel ca a unui text din W2** → sărit, **dublură
   în bucată** → sărit (aceleași funcții ca în FORMAT.md §15, dovedite față de `curata_date_ws.py`);
5. **de ferit**: dacă textul are o bucată de **50 de litere la rând** comună cu textele de ferit → scos. Ferestrele sunt
   cele din `unelte/scurgeri_examen.py` (`amprente`, `coduri`), folosite de Kronos pentru același lucru la FineWeb-2
   (`hrana_fineweb_rest.py`, S110). Textele de ferit le dă Kronos: EC-1, examenele, **validarea W2**
   (`validare_curata.txt` din `wikipedia_ro`, ca la S110) — Î20. Amprenta articolului e trecută la „văzute” înainte de
   pasul 5 (o copie a unui text scos e numărată „dublură”);
6. validare dacă primii 4 octeți ai amprentei (big-endian) % 100 == 0, altfel antrenare; se scrie `text + "\n<|endoftext|>\n"`.

`manifest.json` (`json.dumps(…, ensure_ascii=False, indent=1)`): `format` `wiki_nou` v1, `sursa` + `sha256_sursa`,
`desfacere` (cum s-a făcut veriga 4), `licenta` (CC BY-SA 4.0 + GFDL), numărătorile fiecărui pas (`citite`,
`in_w2_dupa_id`, `titlu_in_w2`, `deoparte`, `prea_scurte`, `stricate`, `la_fel_ca_in_w2`, `duplicate`,
`atinge_textele_de_ferit`, `sedile_inlocuite`), textele / octeții / **simbolurile** din antrenare și validare,
`minim_caractere`, `fereastra_de_ferit`, `ferestre_de_ferit`, `intrari` (numele, SHA-256 și mărimea fiecărui fișier
de intrare), `primele_titluri` (10), SHA-256 ale celor două fișiere scrise.

**Programul** (Rust, doar crate-ul, fără dependențe; biblioteca rămâne `no_std + alloc`):
```
cargo run --release --bin wiki_nou -- --articole articole.jsonl \
  --w2-id-titlu w2_id_titlu.tsv --w2-curat date/ws/curat/wikipedia_ro/antrenare.txt --w2-curat …/validare.txt \
  --deoparte titluri_deoparte.txt --ferit …/validare_curata.txt --ferit examen_ec1.json \
  --tokenizer date/ws/bpe_16384.json --sursa rowiki-20261201-pages-articles.xml.bz2 --sha256-sursa <suma> \
  --desfacere "<unealta veriga 4>" --iesire date/ws/wiki_nou_20261201
```
`w2_id_titlu.tsv` = „id⇥titlu” pe rând, din parquet-ul W2 (cele 442.389 de rânduri; pe care l-am scos eu din fișierele
publice: 11.801.874 octeți, SHA-256 `e8d226b4e32cd75b…`; nu intră în hub, se reface din parquet). Ferit: fișiere de text
cu `<|endoftext|>` între texte, sau `.json` / `.jsonl` (toate șirurile, ca `siruri_din_json`). Dosarul de ieșire trebuie
să nu existe. Memoria: amprentele W2 (~442 k × 8 octeți) + ferestrele de ferit (8 octeți fiecare, sortate), fără arbori mari.

## 4. Proba (PREDICTIE.md, partea 2; `tests/wiki_nou.rs`)
- **Bucata publică** (`proba/bucata_wiki_nou.py`, `tests/aur/wiki_nou/`): trei fluxuri din
  `rowiki-latest-pages-articles-multistream.xml.bz2` (1 dec 2026), luate pe intervale de octeți după indexul multistream
  — de la pozițiile 639 (paginile cele mai vechi), 721.546.425 (granița W2) și 859.237.686 (cele mai noi); 271 de pagini,
  **153 de articole**, desfăcute cu un extractor simplu scris pentru probă (nu e veriga 4 a nimănui) + 8 cazuri scrise de
  noi (text la fel ca în W2 cu id nou, titlu din W2 cu alt id, scurt, stricat, dublură, sedile, de ferit, validare).
  Textul: al contribuitorilor Wikipedia în română, **CC BY-SA 4.0 + GFDL**.
- **Aurul:** aceeași regulă scrisă a doua oară, în Python, peste funcțiile Kronos neschimbate (`proba/valori_wiki_nou.py`:
  `normalizeaza`, `e_stricat`, `amprenta`, `amprente`, `coduri`, `texte_validare`, `TokenizerBPE`). Nu e o unealtă Kronos
  (nu există): e proba că programul face exact regula scrisă și curățarea Kronos.
- **Rezultat: identic din prima** — `manifest.json` identic la octet (deci și sumele lui `antrenare.txt` / `validare.txt`):
  161 citite → 91 cu id în W2, 1 titlu în W2, 1 deoparte, 3 scurte, 1 stricat, 1 la fel ca în W2, 1 dublură, 2 ating
  textele de ferit; **59 în antrenare (341.847 octeți, 101.569 simboluri) + 1 în validare**. Simbolurile numărate pe texte =
  fișierul întreg codificat o dată. Ferestrele sunt identice cu ale uneltei Kronos pe un text cu litere din afara BMP.
  Stricări: fără titlul W2, fereastra de 49, fără amprentele W2 — pică; fără `+1` la cod — pică doar testul ferestrelor
  (potrivirea rămâne aceeași, fiindcă ambele părți se schimbă la fel: de aceea testul compară și valorile Kronos).

## 5. Ce am măsurat pe bucată (probabil; trei fluxuri de câte 100 de pagini, deci cifre aspre)
- Paginile fără prefix cu id nou sunt articole adevărate în ~67 % din cazuri (85 din 127 în cele două fluxuri noi; restul
  redirecționări), iar ~47 % trec și de 300 de litere (60 din 127), cu ~6,0 KB de text pe articol (cu extractorul de probă).
  Socoteala aspră: 155.453 × 0,47 ≈ **73.000 de articole noi**, ~**440 MB**, ~**130 de milioane de simboluri** (3,37 octeți pe
  simbol în bucată). Poate fi mult mai puțin (articolele noi din fluxul cel mai nou sunt liste lungi de sport): cifra
  adevărată o dă programul pe arhiva întreagă.
- **Textul nou din articolele vechi** (Î19): în fluxul vechi, din 3.527 de paragrafe ≥ 80 de litere ale articolelor care
  sunt în W2, **2.606 (74 %)** se regăsesc întocmai în textul W2 al aceluiași articol, deși extractorul de probă nu e cel
  folosit pentru W2. Restul de 26 % amestecă text schimbat cu diferențe de extractor: fără același extractor ca W2, „ce e nou
  într-un articol vechi” nu se poate afla curat. De aceea regula de azi ia doar articolele noi.
- Programul de măsură: `proba/masura_wiki_nou.py`.

## 6. Întrebări pentru Kronos (prin centru)
- **Î17** — veriga 4 (wikitext → text): cine o face și cum? Copia W2 a fost desfăcută de cei care au publicat setul
  `wikimedia/wikipedia` (unealta lor n-am citit-o, deci nu știu regulile). Variante: (a) o scriem noi, în Rust, cu reguli
  publice scrise de noi (atunci textul nou are alt „stil” decât W2 la tabele, liste, titluri de secțiuni); (b) Kronos alege
  o unealtă publică cu licență liberă, rulată pe workstation. Programul `wiki_nou` primește textul deja desfăcut, deci merge cu
  oricare; `desfacere` din manifest spune care.
- **Î18** — cele 1.773 de titluri ținute deoparte și EC-1: în ce formă vin? Titlurile le potrivim **exact** (cum sunt în
  arhivă); EC-1 îl tratăm ca texte de ferit (ferestre de 50 de litere, ca la S110). Dacă vreți bucăți de 8 cuvinte (ca la
  conversație, `bucati`) sau potrivire după subiect, se schimbă un singur pas.
- **Î19** — doar articolele noi (id-ul nu e în W2), sau și textul nou din articolele vechi? Al doilea cere același extractor
  ca W2 (§5).
- **Î20** — textele de ferit: pe lângă EC-1, punem și validarea W2 (`wikipedia_ro/validare_curata.txt`), validările FineWeb-2 /
  Wikisource și examenele „răspuns din text” (lista lui S110, `DE_FERIT_TEXT` / `DE_FERIT_JSON`)?

## 7. Capătul: de la arhivă la bucată într-o comandă (runda a zecea)
```
cargo run --release --bin wiki_nou -- --arhiva rowiki-20261201-pages-articles.xml.bz2 \
  --sha256-sursa <suma SHA-256 a arhivei> --w2-id-titlu w2_id_titlu.tsv --w2-curat …/antrenare.txt --w2-curat …/validare.txt \
  --deoparte titluri_deoparte.txt --ferit …/validare_curata.txt --ferit examen_ec1.json --tokenizer date/ws/bpe_16384.json \
  [--scrie-articole articole.jsonl] --iesire date/ws/wiki_nou_20261201
```
Arhiva se citește pagină cu pagină (bz2 → XML → articole → `wikitext::desface` → regula §3), fără s-o desfacă pe disc;
suma SHA-256 a arhivei se calculează din octeții citiți și, dacă `--sha256-sursa` e dată și nu se potrivește, programul se
oprește și nu lasă nimic scris (Wikimedia publică SHA-1 / MD5; suma SHA-256 o scrie programul în manifest, ca s-o
compare Kronos). `desfacere` din manifest = `pachet_kronos::wikitext v1 (…)`. Manifestul descrie la `articole` exact
`articole.jsonl` cu textul desfăcut (scris doar dacă e cerut), deci e **identic la octet** cu cel făcut în doi pași
(`desface arhiva > articole.jsonl`, apoi `wiki_nou --articole articole.jsonl`). Proba: `tests/capat.rs` (cele două
fluxuri din hub: manifest, `antrenare.txt`, `validare.txt` identice între cele două drumuri; o sumă greșită oprește
programul). Mai multe arhive: `--arhiva a --arhiva b` (în ordine; `sursa` și `sha256_sursa` le înșiră cu spațiu).
Ce rămâne în afară: mulțimile date de Kronos (titlurile ținute deoparte, EC-1, examenele) și hotărârea dacă textul nou
intră în antrenare (a lui Adrian).
