# S263: pachetul liniei noi în forma OS, plus copia pe stick (31 dec 2026, 08:50)

Executantul, rularea automată de la 08:28, în Windows. Am lucrat doar pe procesor și pe disc. Placa n-am atins-o
(30 °C, 324 MB, încărcare 0 la pornire).

## Pe scurt

Pachetul e gata și e pe stick, în **`D:\antrenare\pachete\linia_noua_16x768\`**: **44 de fișiere, 1.513.522.573 octeți
(1,41 GiB)**, într-un singur dosar, fără subdosare. `verifica` iese cu **cod 0** atât pe C:, cât și pe stick. Sumele sunt
**43 / 43** pe amândouă, recitite de pe stick. Startul e 16 × 768 de la zero, cu **126.383.616 parametri** și 0 numere
nefinite. Pe un lot de 2 × 512 simboluri dă pierderea **9,848** (ln 16.384 = 9,704; pragul cerut era 9,0–10,5).

| ce | sha256 |
|---|---|
| `start_f32.kgr` | `38082966244dc408e2bfa1757704587e605ee14bfe0a92c39c06b350a1bb2b26` |
| `ferestre.bin` | `3aa4ba212fb5aa6ac9a6f225a80e99053a9e04bd3b543ab6f1c5d1fb91dd0193` (= S260 b, neschimbat) |
| `SHA256SUMS` | `21d0ba8330a15544691ece2507cb7421c9a2b88bbb4b9d4b2253bad7f3ccddd7` |
| `index.json` | `e54b86c8bc5bef24855fde5b3c2c3abe9351b377f6cfb78de84b65a7500ea84b` |
| `reteta.json` | `65c4019d3ff437e1faf93d18bff671ac305aa45bb4db4f8ec507ef959ad193a9` |
| `FORMAT.md` | `0f75d8a544a924309d29a6b89a53674488628b965166c136c016fc65c04a41fa` (= S260 b) |
| șirul întreg (`sha256_tot`) | `8a4a7d8f7c194526d72b217c151decb6b57a3c22630198d04a7fcaba6dd52db1` |

Nu am pornit nicio antrenare.

## Pornirea

- La 08:28 laboratorul era LIBER, scris la 05:40 după S260 (b). `porneste-test.txt` nu există. `urmatorul-test.txt` e
  cel vechi, din 25 dec. Deci regula serii e îndeplinită.
- `laborator-ocupat.txt` = OCUPAT („S263 pachetul OS linia noua”) de la 08:35 până la final. La sfârșit l-am pus LIBER.
- `in_lucru` în coadă e în commitul `9f24b65`, urcat înainte de pornire.
- `git pull` a mers doar cu `--autostash`, din cauza schimbării din `.gitignore`. Schimbarea nu e a mea și a rămas
  neatinsă. La fel `--help` și `punct.ck`.

## Pasul 0: verificările de dinainte

- S260 (b) e neschimbată. Cele 3 sume din `SHA256SUMS` ei (FORMAT.md `0f75d8a5…`, ferestre.bin `3aa4ba21…`,
  reteta.json `bbfe11c0…`) sunt egale cu cele din raportul S260 b. `fa` le recitește și refuză dacă diferă.
- Pe C: erau liberi **102.932.885.504 octeți (95,86 GiB)**, deci peste pragul de 5 GiB.
- `D:\antrenare\pachete\linia_noua_16x768\` nu exista.

## Pasul 1: unealta nouă și testele

- Unealta nouă `unelte/pachet_linia_noua_os.py`, cu două comenzi: `fa` și `verifica`. Testele noi sunt în
  `teste/test_pachet_linia_noua_os.py`. Commit `be29b65`.
- Unealta doar importă `pachet_os`, `kgr1_in_model_pt`, `exporta_greutati` și `amestec_linia_noua` (ultima doar în
  teste). Nu am schimbat niciuna dintre ele și nimic din `module/`.
- `fa` verifică totul **înainte** să scrie ceva pe disc. Refuză în 4 cazuri: ieșirea există deja; o bucată are altă
  mărime sau altă sumă decât indexul ei; o sursă începe în altă parte decât spune `reteta.json` S260 b; totalul nu iese
  482.623.688. Pe lângă asta, `fa` reface `sha256_tot` al fiecărei surse și îl compară cu indexul ei și cu `reteta.json`.
  Mai verifică și tokenizerul (`2fcb9937…b546`) față de indexul fiecărei surse.
- **7 teste noi**, pe 3 surse inventate, una dintre ele cu 2 bucăți, și un model mic de 2 × 64. Ele verifică:
  - forma dosarului și sumele;
  - granițele surselor;
  - că `verifica` iese ok;
  - cele 4 refuzuri: ieșire existentă, sumă greșită de bucată, graniță diferită, pachet S260 b schimbat;
  - că aceeași sămânță dă același `start_f32.kgr` la octet, iar altă sămânță dă alt fișier;
  - că `verifica` prinde o bucată stricată și un subdosar.

  Toate 7 trec.
- **`python -m pytest` întreg: 1863 trec, 1 sărit, 0 picate** (9 min 4 s, `CUDA_VISIBLE_DEVICES=-1`). Înainte erau 1856,
  plus cele 7 noi.

### Setările startului (pasul 1 b)

Un fișier de setări 16 × 768 de la probele A3 / A4 nu există în repo. Probele acelea au rulat în OS. Am folosit deci
calea de rezervă din sarcină. Fișierul `model_513_pas_117064.kgr` **nu e pe stație**. În `C:\Kronos\cyber-test\kgr-din-os\`
sunt alte puncte ale aceleiași rulări 513 (116964, 117156, 117204). Am citit `kronos.setari` din toate trei și sunt
identice: `{"context": 512, "dropout": 0.0, "n_capete": 12, "n_emb": 768, "n_straturi": 12}`. Am folosit aceste setări.

- **Singura cheie schimbată în `kronos.setari`: `n_straturi` 12 → 16.** Sămânța nu e o cheie în `kronos.setari`. Intră la
  construcție, prin `torch.manual_seed(20261231)` înainte de `pachet_os.model_la_pasul_0` (care o pune încă o dată în
  `_construieste`). În `reteta.json` → `start`, sămânța e scrisă 20261231.
- `kronos.setari` din start = `{"n_straturi": 16, "n_capete": 12, "n_emb": 768, "context": 512, "dropout": 0.0}`. E exact
  forma startului 16 × 768 din pachetul S232 (`lucru/pachet_os/S232_B_16x768_t304/start_f32.kgr`).
- Modelul l-am construit cu aceeași cale de cod ca pachetele OS: `ModelDate` → `_GPTTrepte`, pe **procesor**, cu
  `abatere_incorporari` 0,02 ca în `laborator_trepte.setari_model`. Lot 6, adunare 4 și K 4 vin din rețetă. Rata și ceasul
  nu ating greutățile de la pasul 0.
- Fișierul e scris cu `kgr1_in_model_pt.salvat_in_kgr1`. Are cheile `sursa`, `kronos.setari`, `kronos.vocabular` și
  `kronos.ordine`, în format F32.

## Pasul 2: `fa` și `verifica` pe datele adevărate

Comanda `fa --pachet lucru/pachet_os/linia_noua_16x768/ --reteta lucru/linia_noua/reteta_linia_noua.json --tokenizer
date/ws/bpe_16384.json --samanta 20261231 --iesire lucru/pachet_os/linia_noua_16x768_os/` a ieșit cu **cod 0**, în
câteva minute.

- **38 de bucăți**, toate legate tare (hard link), deci 0 copiate. Fiecare sursă are 1 bucată, cu două excepții:
  `gutenberg-t6t7` are 3 (`bucata_00028`–`00030`) și `wikipedia-ro-w2` are 5 (`bucata_00033`–`00037`, ultimele).
  Bucățile sunt la rând, în ordinea surselor din rețetă: `bucata_00000` = `adrian-carti` … `bucata_00032` = `manuale-en/M2`.
- `index.json` are versiunea 1, `int16`, `little`, `partial` false și `simboluri_total` **482.623.688**. Câmpul
  `sha256_tot` e cel din tabelul de sus.
- `reteta.json` e cea de la S260 b. Are în plus blocul `sir` (= index), blocul `start` (`cpu`, 20261231, `de_la_zero`
  true) și câmpul `sha256`, cu cele 42 de sume (bucățile, `index.json`, `start_f32.kgr`, `ferestre.bin`, `FORMAT.md`).
  `verifica` confirmă: **0 chei schimbate** față de S260 b, în afară de acestea trei.
- Mărimea iese 1.513.522.573 octeți (1,41 GiB): startul ~505,5 MB, șirul 965.247.376 octeți și ferestrele 42.467.801.
  E cât așteptam.

`verifica` pe C: a ieșit cu **cod 0, `ok: true`, `probleme: []`**:

- nu are subdosare; `SHA256SUMS` are exact fișierele dosarului, cu **43 / 43** sume OK;
- fiecare bucată are suma și mărimea din index; `sha256_tot` refăcut e egal cu cel din index;
- `sha256_tot` al fiecărei surse, refăcut din bucățile pachetului, e egal cu `reteta.json`: **32 / 32**;
- ferestrele: **4.718.568**, cu lungimea 516; **0** afară din [0, 482.623.688 − 516] și **0** peste granița sursei lor;
- startul: KGR1 `kronos_gpt` F32, 16 × 768, 12 capete, context 512, V 16.384, **126.383.616 parametri**, 0 nefinite;
- startul se încarcă înapoi (`kgr1_in_salvat` → `load_state_dict` strict). Pe primele 2 ferestre din `ferestre.bin`
  (2 × 512) dă **pierderea 9,8478** (ln V = 9,7041), adică **în 9,0–10,5**.

## Pasul 3: copia pe stick

- Am copiat dosarul în `D:\antrenare\pachete\linia_noua_16x768\`, ca dosar nou. Altceva pe D: n-am atins, n-am șters și
  n-am mutat.
- Am recitit de pe stick toate sumele cu `SHA256SUMS`: **43 / 43 OK** de prima dată, deci 0 fișiere recopiate. Pe stick
  nu e niciun fișier în plus. `SHA256SUMS` de pe stick e egal la octet cu cel de pe C:.
- Recitirea s-a făcut imediat după scriere, deci Windows putea încă ține în memorie o parte din fișiere. Din cauza asta
  poate să nu fi citit totul chiar de pe stick. Pentru siguranță, centrul poate rula `sha256sum -c SHA256SUMS` în OS.
- `verifica` pe copia de pe stick: **cod 0, `ok: true`**, cu aceleași cifre ca pe C: (sumele 43 / 43, 0 ferestre peste
  granițe, 126.383.616 parametri, pierderea 9,8478).

## Locul pe disc

| disc | înainte | după |
|---|---|---|
| C: | 102.932.885.504 o. (95,86 GiB) | 102.384.427.008 o. (95,35 GiB) |
| D: (stick) | 17.420.337.152 o. (16,22 GiB) | 15.906.390.016 o. (14,81 GiB) |

Pe C: s-au dus doar ~0,51 GiB: startul, ferestrele și fișierele JSON. Bucățile sunt legături tari către dosarele surselor
și nu ocupă loc în plus.

## Verdictul

Toate punctele cerute de S263 trec. Dosarul e în forma OS, `fa` și `verifica` ies cu cod 0 pe C: și pe stick, sumele
sunt 43 / 43 recitite de pe stick, iar pierderea startului e în 9,0–10,5. Suita de teste trece întreagă (1863 / 1 sărit).
Starea sarcinii: **gata**.

## Ce NU am făcut

- Placa; nicio antrenare; pre-înregistrarea n-am copiat-o.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic sau jurnal; nicio unealtă veche schimbată.
- Nimic din bucăți, start sau pachet în git sau în hub. Pachetul e doar pe C: și pe stick.
- S260 (b) e neatinsă; nimic șters, nici pe C:, nici pe D:.
- `punct.ck`, `--help` și `.gitignore` sunt neatinse.

## Ce urmează

Centrul poate lua pachetul de pe stick în OS. Pornirea antrenării cere „da”-ul lui Adrian. De la Adrian nu aștept nimic
acum.

Fișierele rulării sunt în `lucru/cascada/S263/` (`fa.json`, `verifica_c.json`, `verifica_d.json`, `copie.json`).
