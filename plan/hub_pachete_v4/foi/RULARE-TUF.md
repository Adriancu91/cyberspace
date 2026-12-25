# RULARE-TUF — `wiki_nou`, `discutii` și cititoarele bibliotecii pe TUF (o pagină + §B)

Pentru Laborator (TUF, Linux, procesor). Scris de `e25-pachete`, 24 dec 2026; fiecare comandă a fost rulată aici pe bucăți
mici (fluxuri din aceeași arhivă). Tot ce ies sunt **date pe TUF**; în hub urcă **doar** manifestele și numărătorile.

**Intrări:** arhiva `rowiki-20261201-pages-articles.xml.bz2` (796.568.860 o., SHA-256 `94929cf0156ff4557458b07cdac36185df4e56d353734d462ff8dd224b5291a2`,
deja pe TUF); hub-ul (`pachet_kronos`, tokenizerul W2 din `integrare/kronos/vectori/mic_f32.kgr`, același text ca
`bpe_16384.json`, SHA-256 `99ed5a5f…`); cele două fișiere parquet **publice** ale copiei W2 (descărcarea Wikipediei e aprobată:
Adrian, 23 dec 17:34). Nimic de la Kronos: titlurile ținute deoparte, EC-1, validările și examenele **rămân pe workstation**.

```sh
H=~/hub   # clona hub-ului (alt loc → se schimbă doar H)
P=$H/echipa-25/e25-pachete/pachet_kronos; K=$H/integrare/kronos/vectori/mic_f32.kgr
A=~/laborator-sim/wiki-nou/rowiki-20261201-pages-articles.xml.bz2; S=94929cf0156ff4557458b07cdac36185df4e56d353734d462ff8dd224b5291a2
D=~/laborator-sim/wiki-nou; R="nice -n 19 ionice -c3"
# 0. programele (fără dependențe; ~20 s)
cd $P && cargo build --release --offline --bin w2_id_titlu --bin wiki_nou --bin discutii --bin masura_fire
# 1. lista id⇥titlu a W2, fără Python (~467 MB descărcați, 2,5 s de lucru)
U=https://huggingface.co/datasets/wikimedia/wikipedia/resolve/b04c8d1ceb2f5cd4588862100d08de323dccfbaa/20231101.ro
for f in train-00000-of-00002 train-00001-of-00002; do curl -sL -o $D/$f.parquet $U/$f.parquet; done
sha256sum $D/train-0000*.parquet   # 3caae45c692dfa9b205225d2700ab756922700e522c9824aefeb43a075ce653a  c8ee8de1caeac0abd6895db203c740fec4e699f54a3734239a4ec23bceaad565
$P/target/release/w2_id_titlu $D/train-00000-of-00002.parquet $D/train-00001-of-00002.parquet > $D/w2_id_titlu.tsv
sha256sum $D/w2_id_titlu.tsv       # e8d226b4e32cd75b5eb7c3995b5593cfb08c6f3baaa158f7260ee5f43325e31c (442.389 rânduri)
# 2. Wikipedia nouă: arhiva → bucata (articole cu id și titlu care NU sunt în W2), într-o comandă
$R $P/target/release/wiki_nou --arhiva $A --sha256-sursa $S --w2-id-titlu $D/w2_id_titlu.tsv --tokenizer $K \
   --scrie-articole $D/articole_noi_toate.jsonl --iesire $D/wiki_nou_20261201
# 3. discuțiile (Oracol, Cafenea): arhiva → fire.jsonl, perechi.jsonl, manifest.json; apoi măsura
$R $P/target/release/discutii --arhiva $A --sha256-sursa $S --tokenizer $K --iesire $D/discutii_20261201
$P/target/release/masura_fire $D/discutii_20261201/fire.jsonl --tokenizer $K > $D/discutii_20261201/masura_fire.json
```
(`--scrie-articole` scrie toate articolele desfăcute, ~1,1 GB, ca la `desface`; se poate lăsa deoparte.)

**Ce ies și unde rămân:**
| fișier | ce e | unde |
|---|---|---|
| `wiki_nou_20261201/antrenare.txt`, `validare.txt` | textul nou (curățat ca `wikipedia_ro`, fără dubluri) | **TUF** |
| `wiki_nou_20261201/manifest.json` | numărătorile fiecărui pas, simbolurile, sumele, 10 titluri publice | **hub** |
| `discutii_20261201/fire.jsonl`, `perechi.jsonl` | firele și perechile (fără semnături; pot rămâne mențiuni de oameni) | **TUF** |
| `discutii_20261201/manifest.json`, `masura_fire.json` | doar numere și numele paginilor de discuții | **hub** |
| `w2_id_titlu.tsv`, `train-*.parquet` | lista publică W2 (11,8 MB) și sursa ei | **TUF** |

În hub, în dosarul Laboratorului (de ex. `laborator-tuf/wiki-nou/`): cele trei JSON-uri + un rând cu timpul și RAM-ul fiecărui pas.

**Ce înseamnă rezultatul (de spus lângă cifre):** bucata de la pasul 2 e **preliminară**: are regulile 1, 2, 4 și 6 din
`WIKI-NOU.md` §3, dar **nu** regula 3 (titlurile ținute deoparte), nici regula 5 (EC-1, examenele, validarea W2), iar din
regula 4 lipsește „la fel ca un text din W2” după amprentă (manifestul arată `w2_curat`, `deoparte`, `ferit` goale). Nu intră în nicio
antrenare până nu o trece Kronos prin filtrul lui, pe workstation; intrarea în antrenare (și a lui `conversatie-2`) e
hotărârea lui Adrian.

**Cât ar trebui să dureze (socoteala, nu măsurat pe TUF):** pasul 2 și pasul 3 citesc fiecare arhiva întreagă, ca
`desface` (8 min 12 s pe TUF): ~8–12 min fiecare; memoria: pasul 2 ~100–200 MB (lista W2 + amprentele), pasul 3 sub 100 MB.
Pe bucata de aici (25 MB de arhivă): pasul 2 în 6,7 s cu 91 MB. **Dacă ceva se oprește:** suma arhivei greșită → programul
iese fără să lase nimic scris; dosarul de ieșire există deja → la fel (se alege alt nume). Verificarea programelor:
`cd $P && cargo test --release --offline --test parquet --test wiki_nou --test capat --test discutii --test masura_fire`.

## B. Cititoarele bibliotecii (runda a cincisprezecea, 24 dec 2026; pentru `biblioteca`)
Toate patru au fost rulate aici pe **arhivele întregi** din 1 dec 2026 (timpii și memoria de mai jos sunt MĂSURAȚI aici, pe
un singur fir). Ieșirile rămân pe TUF, în `biblioteca-kronos/`; în hub urcă doar `numaratori.json` / `manifest.json`.
Aducerea celor trei arhive mici o cere centrul (Î1: „copia bibliotecii o aduce tot Laboratorul”).

```sh
B=~/biblioteca-kronos; W=https://dumps.wikimedia.org
cd $P && cargo build --release --offline --bin categorii --bin raft --bin texte_vechi --bin proverbe --bin dictionar
# B1. categoriile enciclopediei, din arhiva deja pe TUF ($A, $S de mai sus): 158 s, 268 MB RAM (aici, pe arhiva multistream; TUF are varianta fără multistream, aceeași formă)
$R $P/target/release/categorii --arhiva $A --sha256-sursa $S --iesire $B/categorii_20261201
# B2. rafturile, cu fișierul de potrivire dat de `biblioteca` (formatul: CATEGORII.md §3): 2 s
$R $P/target/release/raft --categorii $B/categorii_20261201/categorii.jsonl --arbore $B/categorii_20261201/arbore.tsv \
   --potrivire $H/biblioteca/<potrivirea>.tsv --iesire $B/rafturi_<data>
# B3. cele trei arhive mici (SHA-1 din lista publică a fiecărei arhive; SHA-256 măsurat aici)
for p in rowikisource rowikiquote rowiktionary; do curl -s -o $B/$p-20261201.xml.bz2 \
   $W/$p/20261201/$p-20261201-pages-articles-multistream.xml.bz2; done
sha1sum $B/*-20261201.xml.bz2   # 0c985df9957681120848bfa5c58baeccf3dd9d63 (source, 53.322.417 o.)
                                # 31cff1b9c879bb36a243276e1623fd1f3106b8a1 (quote, 1.295.907 o.)
                                # e0e7f093b3960465cd9f73497407bd1d48c033b5 (tionary, 33.075.231 o.)
$R $P/target/release/texte_vechi --arhiva $B/rowikisource-20261201.xml.bz2 --iesire $B/texte_vechi_20261201 \
   --sha256-sursa 485baae8a7a304f26dcf425deeb3045830cf598d0996b556271d226fc1c3b93c          # 11 s
$R $P/target/release/proverbe --arhiva $B/rowikiquote-20261201.xml.bz2 --iesire $B/proverbe_20261201 \
   --sha256-sursa 569a0f38421dfbdcebb0f536c145917f15bf9eba0e0833ee34ad092d1d9e1f99          # sub 1 s
$R $P/target/release/dictionar --arhiva $B/rowiktionary-20261201.xml.bz2 --iesire $B/dictionar_20261201 \
   --sha256-sursa c769fa0e77d6640daf8fc9361c220e47a71df28b44d57e8b1417786706c5d327          # 5 s
```
| ieșire | mărime aici | unde |
|---|---|---|
| `categorii.jsonl`, `arbore.tsv` | 108 MB, 21 MB | **TUF** |
| `texte.jsonl` (texte vechi) · `proverbe.jsonl` · `dictionar.jsonl` | 139 MB de text · 1.894 de rânduri · 72.879 de rânduri | **TUF** |
| `numaratori.json`, `manifest.json` (ale fiecăruia) | câțiva KB, doar numere, nume de pagini și de categorii | **hub** |

Ce înseamnă: ieșirile sunt **materie primă pentru rafturi**, nu rafturi gata: proba de 30 a fiecărei surse, licențele și
hotărârile (Î1–Î5, Biblia din 1982, „DEX '98” la 81 % din dicționar — `PROVERBE-DICTIONAR.md` §3) sunt ale lui `biblioteca`
și ale centrului. Verificarea programelor: `cargo test --release --offline --test categorii --test texte_vechi
--test proverbe_dictionar`.

## C. Runda a șaisprezecea (24 dec 2026): numele scoase, discuțiile articolelor, regula celor 70 de ani, `AFARA-automat`
Aceleași variabile ca mai sus (`H`, `P`, `A`, `S`, `D`, `R`, `K`) și `B=~/biblioteca-kronos`. Timpii sunt MĂSURAȚI aici.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin anonimizeaza --bin discutii --bin texte_vechi --bin raft --bin masura_fire
# C1. firele Oracol / Cafenea din nou, cu numele scoase (în loc de [utilizator]; ANONIM.md) — apoi cititorii recitesc doar
#     firele care aveau NUME / OAMENI; firele noi au "semne": ["NUME"] unde un nume n-a putut ieși
$R $P/target/release/anonimizeaza --arhiva $A --sha256-sursa $S --tokenizer $K --iesire $D/discutii_anonim_20261201
$P/target/release/masura_fire $D/discutii_anonim_20261201/fire.jsonl --tokenizer $K > $D/discutii_anonim_20261201/masura_fire.json
# C2. rafturile din nou (rafturi.tsv are acum a patra coloană: AFARA-automat / SEMN-in-viata); 2 s
$R $P/target/release/raft --categorii $B/categorii_20261201/categorii.jsonl --arbore $B/categorii_20261201/arbore.tsv \
   --potrivire $H/biblioteca/potrivire/wikipedia_ro.tsv --iesire $B/rafturi_20261224
# C3. textele vechi cu regula celor 70 de ani: cele două tabele publice ale sitului (1,4 MB), apoi programul (24 s)
for t in categorylinks linktarget; do curl -s -o $B/rowikisource-20261201-$t.sql.gz \
   https://dumps.wikimedia.org/rowikisource/20261201/rowikisource-20261201-$t.sql.gz; done
sha1sum $B/rowikisource-20261201-*.sql.gz   # 7a3bbab00952154402a9964cd5a273a0ab83dc2a (categorylinks, 808.239 o.)
                                            # df21a1a32e5d23e7062db5e306db4544fae32cb2 (linktarget, 589.988 o.)
$R $P/target/release/texte_vechi --arhiva $B/rowikisource-20261201.xml.bz2 --iesire $B/texte_vechi_70_20261201 \
   --sha256-sursa 485baae8a7a304f26dcf425deeb3045830cf598d0996b556271d226fc1c3b93c \
   --categorylinks $B/rowikisource-20261201-categorylinks.sql.gz --linktarget $B/rowikisource-20261201-linktarget.sql.gz
# C4. ABIA ÎN 1–6 IANUARIE 2027 (RETETA.md §1–§2 ale lui biblioteca, după nota centrului de aducere): discuțiile articolelor
$R $P/target/release/discutii --spatiu 1 --arhiva $B/discutii-articole/rowiki-20270101-pages-meta-current.xml.bz2 \
   --vii $B/rafturi_20261224/rafturi.tsv --tokenizer $K --iesire $B/discutii-articole/fire_20270101
```
| ieșire | unde |
|---|---|
| `fire.jsonl`, `perechi.jsonl` (C1, C4), `rafturi.tsv` (C2), `texte.jsonl`, `regula_70.tsv` (C3) | **TUF** |
| `manifest.json` (C1, cu blocul `anonim`: doar numere), `masura_fire.json`, `numaratori.json` (C2, C4), `manifest.json` (C3, cu `regula_70_de_ani`) | **hub** (doar numere) |

Ce s-a măsurat aici: C1 pe arhiva multistream întreagă (465 s, un fir, două treceri; 9.269 de fire, 168 cu `NUME` — `ANONIM.md` §4), C2 cu potrivirea `wikipedia_ro.tsv`,
C3 pe arhiva întreagă (`TEXTE-VECHI.md` §5); C4 doar pe o arhivă inventată (`DISCUTII.md` §8). Verificarea programelor:
`cargo test --release --offline --test anonim --test discutii --test discutii_articole --test drepturi --test categorii`.

## D. Runda a șaptesprezecea (24 dec 2026): desfacerea plină — tabelele și valorile din șabloane (`TABELE-SABLOANE.md`)
Aceleași variabile (`H`, `P`, `A` = arhiva Wikipediei 1 dec 2026, `S`, `D`, `R`, `K`, `B`). Timpii sunt MĂSURAȚI aici, un fir.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin wiki_nou --bin masura_sabloane
cargo test --release --offline --test plin --test wikitext --test capat     # trebuie: toate verzi
# D1. măsura (doar numere, ~7 min): ce pierdea desfacerea de azi și ce rămâne după cea plină
$R $P/target/release/masura_sabloane $A --top 120 > $D/masura_sabloane_20261201.json
# D2. articolele din nou, cu desfacerea plină: fiecare rând are în plus "goluri" (câte [...] au rămas) și "semne" (["SCHELET"])
$R $P/target/release/desface --plin $A > $B/articole_plin_20261201.jsonl
# D3. Wikipedia nouă din nou, cu desfacerea plină (aceleași argumente ca la A, plus --plin; manifestul scrie
#     "desfacere": "pachet_kronos::plin v1 …")
#     $R $P/target/release/wiki_nou --plin --arhiva $A … (restul ca în A)
```
| ieșire | unde |
|---|---|
| `articole_plin_20261201.jsonl`, bucata nouă cu `--plin` | **TUF** |
| `masura_sabloane_20261201.json` (numere și nume de șabloane) | **hub** (`laborator-tuf/biblioteca/`) |

Cititorii: un rând cu `"goluri": N > 0` are în text `[…]` în locul unui șablon pe care programul nu l-a putut desface sigur
(de obicei date luate din Wikidata: primarul, populația, datele de naștere); `SCHELET` = un tabel cu alt tabel înăuntru, iar
fără el rămân sub 300 de litere. Regula `SCHELET` din sită se poate muta pe acest semn.

## E. Runda 18 (25 dec 2026): ce verdicte rămân, câte goluri mai sunt, de ce (`RAMASE.md`)
Aceleași variabile. `F` = dosarul feliilor citite (`citire/<sursa>/`), `N` = `$B/articole_plin_20261201.jsonl` (din D2).
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin verdicte_ramase --bin goluri_tipare --bin pricini_goluri
cargo test --release --offline --test ramase --test plin          # trebuie: 4 + 13 verzi
# E1. ce nu se mai recitește (MĂSURAT aici: toată arhiva ca „vechi” 2 min, 259 MB; 25.925 de texte 6 s, 13 MB)
$P/target/release/verdicte_ramase --nou $N --vechi $F/felie_*.jsonl --verdicte $F/verdicte_* --lista $F/ramase.tsv > $F/ramase.json
#     ramase.tsv: id ⇥ ACELASI | ACELASI-CURAT | SCHIMBAT | LIPSA ⇥ câte […] are textul nou ⇥ verdictul ⇥ codul
#     (dacă feliile au textul în alt câmp decât "text": --camp <nume>)
# E2. câte texte mai au goluri, pe tiparele tale (un tipar pe rând, căutat întocmai; @nume = un tipar scris în program)
$P/target/release/goluri_tipare --tipare ~/biblioteca-kronos/citire/tipare.txt $D/articole.jsonl $N > $D/goluri_tipare.json
#     doar o listă (de ex. Natura 2000): --ids <lista.tsv>, sau --doar "<subșir>" --doar-inceput 400 [--scrie potrivite.jsonl]
# E3. (doar dacă se vrea din nou) pricinile golurilor rămase, cu felul paginii „Format:” (~3,5 min)
$R $P/target/release/pricini_goluri $A --top 60 > $D/pricini_goluri.json
```
| ieșire | unde |
|---|---|
| `ramase.tsv`, `potrivite.jsonl` (au id-uri și text) | **TUF** |
| `ramase.json`, `goluri_tipare.json`, `pricini_goluri.json` (doar numere și nume de șabloane / tipare) | **hub** |

## F. Runda 18, partea a doua (25 dec 2026): doar frazele schimbate, proverbele, proba W2 (`RAMASE.md` §5–§7)
Aceleași variabile ca la E (`F`, `N`, `D`, `P`). Toate trei au rulat aici pe arhivele întregi (timpii în `RAMASE.md`).
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin fraze_noi --bin proverbe --bin proba_w2
cargo test --release --offline --test fraze --test proverbe_dictionar --test proba_w2     # trebuie: 7 + 6 + 8 verzi
# F1. pentru fiecare felie citită: doar frazele noi / schimbate, cu o frază de context (feliile întregi: secunde)
$P/target/release/fraze_noi --nou $N --vechi $F/felie_0001.jsonl [--vechi …] --ids $F/plin-schimbate-wiki-nou.tsv \
   --iesire $F/de_citit > $F/de_citit_sumar.json
#     de_citit/<felie>.de_citit.txt: ce citește cititorul; de_citit/rezumat.tsv: un rând pe text (0 cuvinte de citit = verdictul rămâne)
# F2. proverbele cu desfacerea plină (aici: 0 schimbate, 0 […]: verdictele rămân toate)
$P/target/release/proverbe --arhiva <rowikiquote-20261201-…xml.bz2> --iesire $D/proverbe_plin --plin
# F3. proba de 40 de felii din W2 (parquet-urile de la pasul 1; sămânța o scrii în citire.md)
$P/target/release/proba_w2 --parquet $D/train-00000-of-00002.parquet --parquet $D/train-00001-of-00002.parquet \
   --samanta <S> [--fara <lista AFARA-automat>] [--octeti-invatati <N>] --iesire ~/biblioteca-kronos/citire/w2-proba-40
```
| ieșire | unde |
|---|---|
| `de_citit/*.de_citit.txt`, `rezumat.tsv`, `proverbe_plin/proverbe.jsonl`, `felia-*.jsonl`, `felii.tsv` (au text sau id-uri) | **TUF** |
| `de_citit_sumar.json`, `proverbe_plin/manifest.json`, `w2-proba-40/manifest.json` (doar numere și sume) | **hub** |

## G. Formulele (25 dec 2026, nota centrului 03:41; `FORMULE.md`)
Aceleași variabile ca la E (`A` = arhiva, `D`, `P`). `--plin` are acum `--formule gol` implicit: formula lasă `[…]` (nu mai
dispare fără urmă); manifestul scrie `pachet_kronos::plin v2 (…; formule: gol)`. Se schimbă doar articolele cu formule (3.672).
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin wiki_nou --bin formule_masura
cargo test --release --offline --test formule --test plin       # trebuie: 10 + 13 verzi
# G1. treapta de matematică și fizică din nou, cu golul vizibil (implicit) sau cu sursa LaTeX (de probă)
$P/target/release/desface --plin $A > $D/articole_plin_v2.jsonl
$P/target/release/desface --plin --formule latex $A > $D/articole_plin_latex.jsonl
# G2. (doar dacă se vrea din nou) numărătorile formulelor + exemple pe ecran (~5 min)
$P/target/release/formule_masura $A --exemple 3 > $D/formule.json
```
| ieșire | unde |
|---|---|
| `articole_plin_v2.jsonl`, `articole_plin_latex.jsonl` (au text) | **TUF** |
| `formule.json` (doar numere) | **hub** |

## H. Proba W2 doar din ce a învățat Kronos (25 dec 2026, nota centrului 07:12; `RAMASE.md` §8)
Aceleași variabile ca la E (`D` = dosarul cu cele două parquet de la pasul 1, `P`). N și D din `info.json` al amestecului W2
(Kronos, S237): N = `surse.wikipedia_ro.octeti`, D = `octeti_doriti`. Fișierul curățat e scris cu `\n` (`crlf` 0): **fără `--crlf`**.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin proba_w2
cargo test --release --offline --test proba_w2                 # trebuie: 8 verzi
# H1. feliile doar din cei 522.949.142 de octeți văzuți (+ bucata însăși, pentru alte numărători; ~70 s, ~1,5 GB RAM)
$P/target/release/proba_w2 --parquet $D/train-00000-of-00002.parquet --parquet $D/train-00001-of-00002.parquet \
   --samanta <S> [--fara <lista AFARA-automat>] --octeti-invatati 522949142 --octeti-doriti 522949285 \
   --scrie-invatat $D/w2_wikipedia_invatat.txt --iesire ~/biblioteca-kronos/citire/w2-proba-40-invatat
sha256sum $D/w2_wikipedia_invatat.txt   # trebuie: d37b44eee83d7c5ec7bd17cfa845967a7a6f87b30e12e486aa67641b6b09ce35 (522.949.142 o.)
```
Dacă N nu cade exact pe sfârșitul unui text (sau `inceputul(…, D)` nu dă N), programul refuză cu cod 1 și nu scrie nimic.
| ieșire | unde |
|---|---|
| `w2_wikipedia_invatat.txt`, `felia-*.jsonl`, `felii.tsv` (au text sau id-uri) | **TUF** |
| `w2-proba-40-invatat/manifest.json` (doar numere și sume) | **hub** |

## I. Bucata W2 reparată pentru pachetele noi (25 dec 2026, nota centrului 09:47; `PENTRU-KRONOS-PLIN.md` §2)
Doar dacă o cere centrul / Kronos (bucata se face la Kronos, din aceleași fișiere publice). ~5 min + ~10 min pe braț, ~4 GB RAM.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin w2_plin
cargo test --release --offline --test w2_plin                  # trebuie: 5 verzi
$R $P/target/release/desface --plin $A > $D/articole_plin_v2.jsonl     # B (dacă există deja de la G1, se refolosește)
$R $P/target/release/desface $A > $D/articole_azi.jsonl                # A′ (brațul de control: desfacerea de azi)
for b in plin_v2:B azi:A2; do
  $R $P/target/release/w2_plin --parquet $D/train-00000-of-00002.parquet --parquet $D/train-00001-of-00002.parquet \
     --articole $D/articole_${b%%:*}.jsonl --octeti-invatati 522949142 --octeti-doriti 522949285 --tokenizer $K \
     --iesire $D/w2_plin_${b##*:}
done
grep -A3 '"invatat"' $D/w2_plin_B/manifest.json   # sha256 trebuie d37b44ee… (partea văzută a W2, verificată de program)
```
| ieșire | unde |
|---|---|
| `antrenare.txt`, `validare.txt`, `lipsa.tsv`, `articole_*.jsonl` (text / id-uri) | **TUF** |
| `w2_plin_*/manifest.json` (doar numere și sume) | **hub** |

## J. Desfacerea plină v3 (25 dec 2026, nota centrului 10:06; `SEMNE.md`)
Tot ce s-a desfăcut cu `--plin` v2 se reface cu v3 înainte să plece la Kronos (doar 0,84 % din articole se schimbă). ~6 min.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin semne_stricaciuni
cargo test --release --offline --test plin                    # trebuie: 20 verzi
$R $P/target/release/desface --plin $A > $D/articole_plin_v3.jsonl
$R $P/target/release/semne_stricaciuni $D/articole_plin_v2.jsonl $D/articole_plin_v3.jsonl > $D/semne_v3.json
# pe arhiva 20261201 trebuie: sha256 v3 cdde49a2…, „in_in” 1765 → 174, „rand_incepe_gol” 35224 → 25408
$R $P/target/release/fraze_noi --nou $D/articole_plin_v3.jsonl --vechi <felii v2> --iesire <dosar gol>   # cititorii: doar ce s-a schimbat
```
| ieșire | unde |
|---|---|
| `articole_plin_v3.jsonl` | TUF |
| `semne_v3.json` (doar numere) | **hub** |

## K. Desfacerea plină v4 (25 dec 2026, nota centrului 11:55, lista M-61; `SEMNE.md` §5)
Tot ce s-a desfăcut cu `--plin` v2 / v3 se reface cu v4 înainte să plece la Kronos (3,64 % din articole se schimbă față de v3). ~5 min.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin semne_stricaciuni --bin fraze_noi
cargo test --release --offline --test plin                    # trebuie: 31 verzi
$R $P/target/release/desface --plin $A > $D/articole_plin_v4.jsonl
$R $P/target/release/semne_stricaciuni $D/articole_plin_v3.jsonl $D/articole_plin_v4.jsonl > $D/semne_v4.json
# pe arhiva 20261201 trebuie: sha256 v3 cdde49a2…, v4 1d9eeb39…; „rand_incepe_gol” 25408 → 25318, „goluri” 944276 → 914227
$R $P/target/release/fraze_noi --nou $D/articole_plin_v4.jsonl --vechi <felii v3> --iesire <dosar gol>   # cititorii: doar ce s-a schimbat
```
Pentru cititori: din cele 1.110 rânduri STRICAT ale M-57, recitiți întâi felurile „steag / coloană goală”, „infocasetă ca
tabel”, „listă împărțită cu |”, „valoare dublată” (rândul „rowspan” și capul dublu) cu `fraze_noi`; o „dublare” care e scrisă
așa și în wikitext (`SEMNE.md` §5.2: 10 din primele 20) e greșeala sursei, nu a desfacerii — semnul de pus: `SURSA`, nu `STRICAT`.
| ieșire | unde |
|---|---|
| `articole_plin_v4.jsonl` | TUF |
| `semne_v4.json` (doar numere) | **hub** |

## L. Codul păstrat pentru Wikimanuale (25 dec 2026, nota centrului 13:03, cererea bibliotecii Î45 c; `COD.md`)
Doar la cerere, pe arhivele mici (`$A` = `rowikibooks-20261201-pages-articles-multistream.xml.bz2`, SHA-1 `f9fa53b6…`):
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface
cargo test --release --offline --test cod                     # trebuie: 9 verzi
$R $P/target/release/desface --plin $A | sha256sum             # trebuie: f7f6e74a… (neschimbat)
$R $P/target/release/desface --plin --cod pastrat $A > $D/wikimanuale_plin_cod.jsonl   # trebuie: e8ae79c3…, 47 articole schimbate
```
Pe Wikipedia nu se rulează cu `--cod pastrat` până nu hotărăsc Kronos / biblioteca (`COD.md` C1); dacă se cere doar
numărătoarea: aceeași comandă pe arhiva Wikipediei și compararea rând cu rând cu `articole_plin_v4.jsonl` (câte rânduri diferă).
| ieșire | unde |
|---|---|
| `wikimanuale_plin_cod.jsonl` | TUF (`biblioteca` o trece prin `curata_mic`, ca înainte) |
| suma și numărul de articole schimbate | **hub** |

## M. Desfacerea plină v5 (25 dec 2026, nota centrului 17:17; `SEMNE.md` §6) — trecerea v4 → v5 doar cu frazele schimbate
Aceleași variabile ca la E (`A` = arhiva Wikipediei 1 dec 2026, `D`, `P`, `R`). Tot ce s-a desfăcut cu `--plin` v4 se reface
cu v5; se schimbă **1,4 %** din articole (casetele de succesiune, tabelele deschise de șabloane, țara din steag, `{{Drapel}}`). ~4 min.
```sh
cd $P && git -C $H pull --ff-only && cargo build --release --offline --bin desface --bin semne_stricaciuni --bin fraze_noi
cargo test --release --offline --test plin                    # trebuie: 41 verzi
$R $P/target/release/desface --plin $A > $D/articole_plin_v5.jsonl
# pe arhiva 20261201 trebuie: sha256 v4 1d9eeb39… (neschimbat), v5 8fb5e950…; „goluri” 914227 → 914286
$R $P/target/release/semne_stricaciuni $D/articole_plin_v4.jsonl $D/articole_plin_v5.jsonl > $D/semne_v5.json
# cititorii: DOAR frazele schimbate între textul citit pe v4 și v5 (textele la octet aceleași nu intră: verdictul rămâne)
$R $P/target/release/fraze_noi --nou $D/articole_plin_v5.jsonl --vechi <felie v4 citită> [--vechi …] \
   --iesire <dosar gol, ex. $F/de_citit_v5> > $F/de_citit_v5_sumar.json
```
Cititorul care lucrează acum pe v4 are nevoie și de v4: hub-ul de acum face v5, iar v4 e la commitul `18951c02b` (25 dec
15:04; `git -C $H worktree add --detach ~/hub-v4 18951c02b`, apoi `cargo build` acolo; `desface --plin` → `1d9eeb39…`).
Ce citesc cititorii în `de_citit_v5/*.de_citit.txt`: rândurile noi ale casetelor („Predecesor: X | Funcția, anii | Succesor: Y”),
rândurile tabelelor de comune care erau marcaj („| align=… |”), coloanele „Țara” care acum au numele țării în loc de nimic,
rândurile `|-` / `|}` care au dispărut. Semnul `SURSA` (nu `STRICAT`) pentru ce e scris așa și în wikitext, ca la §K.
| ieșire | unde |
|---|---|
| `articole_plin_v5.jsonl`, `de_citit_v5/*` | TUF |
| `semne_v5.json`, `de_citit_v5_sumar.json` (doar numere) | **hub** |
