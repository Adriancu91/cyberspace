# Pre-înregistrare: S144 B — laboratorul pe 8 biți: Q3 → (Q1 → Q2), înmulțirile Linear din straturi pe întregi de 8 biți, 2.865 de pași de la zero, față de S135 (0)

<!-- scrisa: 2026-11-29T18:40:36 -->
*Scrisă la 2026-11-29 18:40, înainte de rulare. După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere
se adaugă doar secțiunea „Ce a ieșit” (python unelte/preinregistrare.py --inchide laborator_q8).*

## Întrebarea

Dacă înmulțirile Linear din straturi se fac pe întregi de 8 biți (cum le-ar face placa din OS cu `imma`), învață Kronos
la fel de bine, în același număr de pași (2.865) și pe aceleași loturi ca S135 (0)? Întâi cu tot pasul pe 8 biți (Q3:
înainte + dX + dW); dacă Q3 pică, doar înainte (Q1), apoi Q1 + dX (Q2). (Sarcina S144, C-169 piciorul II, aprobată de
Adrian în hub `COMENZI.md` C-169 punctul 4 și `DECIZII.md`, 29 nov 2026 16:52.)

## Ce rulează

- Cine: executantul cascadei, pe RTX 3070 Ti 8 GB, **doar** după S138 B `gata` și după ce supraveghetorul scrie în
  coadă „fereastra de la centru” la S144; în 07:00–23:00; protocolul S138 B (`porneste-test.txt` → nu pornesc;
  `C:\Kronos\cyber-test\laborator-ocupat.txt` cu „S144 Q<treapta>”, început, sfârșit estimat; placa sub 1.000 MB și
  50 °C la pornire; răcire și verificarea `porneste-test.txt` între probe).
- Întâi **proba de 3 minute la Q3** (`--pasi` mic, `--fara-examene`, în `lucru/cascada/S144_proba/placa_3min_Q3/`):
  din pașii/minut calculez durata pentru 2.865 de pași. Dacă iese **peste 3 h**, sau sfârșitul estimat (+ 30 min
  examene) trece de 23:00 → nu pornesc, scriu estimarea (decide supraveghetorul).
- Comenzile (ordinea **Q3 întâi**; Q1 doar dacă Q3 PICĂ; Q2 doar dacă Q1 TRECE):
  - **Q3** `.venv/Scripts/python -X utf8 unelte/laborator_q8.py --treapta 3 --dispozitiv cuda --iesire lucru/laborator/S144_Q3`
  - **Q1** `.venv/Scripts/python -X utf8 unelte/laborator_q8.py --treapta 1 --dispozitiv cuda --iesire lucru/laborator/S144_Q1`
  - **Q2** `.venv/Scripts/python -X utf8 unelte/laborator_q8.py --treapta 2 --dispozitiv cuda --iesire lucru/laborator/S144_Q2`
- **Rețeta S135 (0)**, dar **după pași, nu după ceas**: 12 straturi, 12 capete, n_emb 768, context 512, vocabular
  16.384 (`date/ws/bpe_16384.json`), capul legat, de la zero, sămânța 1163, doar W2 (`lucru/bucati/w2_amestec_be12`),
  **aceleași trageri ale loturilor în aceeași ordine** (testul `test_bucla_pasi_trage_aceleasi_loturi_ca_bucla_de_azi`),
  lot 12 × 512 × adunare 8 = 49.152 simboluri pe pas, AdamW (0,9/0,999, eps 1e-8, scăderea 0,1, tăierea 1,0), bf16 cu
  autocast, vârf 6e-4, încorporările din N(0; 0,02).
- **Programul ratei, din `lucru/laborator/S135_0/progres.csv`** (interpolare liniară între rândurile de la fiecare
  minut): (0) era la minutul 3 (180,0 s) la pasul **143**, la minutul 45 (2.700 s) la pasul **2.148** (între 2.101 la
  2.640,5 s și 2.149 la 2.700,9 s). Deci: încălzire liniară 0 → 6e-4 în pașii 0–143, constantă, răcire liniară la 0
  în pașii 2.148–2.865. Exact **2.865** pași.
- **Ce se rotunjește:** DOAR cele 4 înmulțiri Linear din fiecare strat (qkv, proiecția atenției, MLP sus, MLP jos;
  4 × 12 = 48 de înmulțiri pe trecere). **Atenția (QK, AV), capul legat, normele, încorporările, deplasările și
  optimizatorul rămân exact ca la bază** (bf16 cu autocast, greutățile la AdamW în F32). Operanzii sunt cei pe care i-ar
  vedea înmulțirea de azi (intrarea și greutatea aduse în bf16), rotunjiți cu o scară pe rând pe dimensiunea care NU se
  adună (s = max|rând| / 127, q = round_half_even(x / s) tăiat la ±127, fără zar); produsul întreg exact
  (`torch._int_mm`, int8 × int8 → int32; altfel F32 pe bucăți ≤ 1.024, exact), apoi × s_X × s_W în F32 → bf16.
  Q1 = doar Y = X·Wᵀ; Q2 = Q1 + dX = dY·W (dY pe simbol, W pe coloană); Q3 = Q2 + dW = dYᵀ·X (scările pe coloana lui dY
  și a lui X). Codul: `module/model_q8.py`, testele `teste/test_laborator_q8.py`.
- Examenele: funcția `examene` din `unelte/laborator_trepte.py`, neschimbată: **română curat (`romana_bpb`,
  judecătorul)**, **`examen_bpb` / `val_bpb` (martorul)**, **R1 instrucțiuni**. Examenele rulează cu aceeași rotunjire
  (modelul e cel antrenat, aceeași trecere).
- Modelele rămân **doar** în `lucru/laborator/S144_Q<treapta>/` (nu în jurnal, nu în interfață, nu în export).
- SHA-256 înainte/după pe aceleași 21 de fișiere ca la S138 (`lucru/cascada/S144_proba/sha_inainte.json`, identic cu
  S138).
- **Baza = S135 (0)** (`lucru/laborator/S135_0/rezultat.json`): română 1,5343, `examen_bpb` 0,5394, R1 instrucțiuni
  42,07, 2.865 pași, placa max 5.952 MB / 65 °C, 60 min.

## Pragurile (ale supraveghetorului, copiate întocmai din coadă)

- **Poarta P-II** pentru o treaptă = română ≤ **1,5443** (baza + 0,010) **și** `examen_bpb` ≤ **0,5444** (baza + 0,005).
  Trece → „TRECE”; altfel „PICĂ”.
- **ordinea:** **Q3 întâi.** Dacă Q3 TRECE → ne oprim (P-II trecută cu totul). Dacă Q3 PICĂ → **Q1**; dacă Q1 PICĂ →
  ne oprim (8 biți rămân doar la scris; piciorul II se închide); dacă Q1 TRECE → **Q2**.
- **rotunjirea cu zar** (stocastică) **nu** în S144: dacă Q2/Q3 pică, propune supraveghetorul o sarcină nouă.
- dacă (0′) din S138 a ieșit cu zgomotul z ≥ 0,010, scriu lângă verdict că pragul e sub zgomot.
- **R1** se măsoară, nu decide.
- **validitate:** exact 2.865 de pași; aceeași ordine a loturilor ca (0); sub 2,0 bpb română; sub 7.000 MB și 83 °C;
  SHA înainte = după; nicio NaN.
- Paznicul: peste 7.000 MB / 83 °C → oprire; NaN sau eroare care urcă fără oprire → oprire, fără să reglez nimic.

## Așteptările, în cifre

Semnalul ieftin pe procesor (S144 A pasul 4; model mic 2 straturi × 64, lot 4 × 512, 1.000 de pași, încălzire 50,
răcire de la 750, aceleași loturi; validarea mică = primele 50.000 de caractere din validare): biți pe octet
**Q0 1,5972 · Q1 1,5970 · Q2 1,5971 · Q3 1,5973**; eroarea finală 5,1217 / 5,1213 / 5,1221 / 5,1207. Diferențe de
ordinul 0,0003 — modelul mic e departe de a fi învățat, deci semnalul e slab, dar nimic nu diverge. Partea de valori
la ±127 în qkv-ul stratului 1 ≈ 1,6 % (X) și 1,6–1,9 % (W), cât un element pe rând (1/64). Pe procesor bucla Q3 a
durat 146,8 s față de 113,2 s la Q0 (1,30×).

| | S135 (0) (măsurat) | Q3 ghicit | Q1 ghicit (doar dacă Q3 pică) | Q2 ghicit (doar dacă Q1 trece) |
|---|---|---|---|---|
| durata antrenării pe placă (2.865 pași) | 60 min | **~85 min** (între 65 și 150) | ~75 min | ~80 min |
| **română curat** | **1,5343** | **~1,542** (între 1,532 și 1,575) | ~1,537 | ~1,539 |
| `examen_bpb` | 0,5394 | ~0,542 (între 0,538 și 0,555) | ~0,540 | ~0,541 |
| R1 instrucțiuni | 42,07 | ~40 (între 28 și 55) | ~41 | ~41 |
| memoria maximă a plăcii | 5.952 MB | ~6.100 MB (între 5.700 și 6.900) | ~6.000 MB | ~6.050 MB |
| verdict | — | **TRECE, la limită** | (TRECE) | (TRECE) |

De ce: rotunjirea „la cel mai apropiat” pe 8 biți cu o scară pe rând dă o eroare relativă de ~1–2 % pe fiecare produs
(testul (b): 1,5 % pe K = 3.072), mult sub zgomotul gradientului stocastic; înainte (Q1) e bine cunoscut că merge. Riscul
e la dW (Q3): o scară pe coloană peste 6.144 de simboluri pe micro-lot taie mult din valorile mici ale lui dY (o
singură valoare mare pe coloană strică precizia celorlalte), iar fără zar eroarea nu e nepărtinitoare. De aceea ghicesc
că Q3 pierde puțin (~+0,008) și trece la limită, cu încredere mică. Durata: în PyTorch rotunjirea e făcută din operații
separate (amax, împărțire, round, conversie) și 3 × 48 de produse pe `_int_mm` + rescalări în F32 pe pas — pe placă
probabil mai încet decât bf16 de azi, nu mai repede; viteza nu decide.

## Ce ar infirma așteptările

- Q3 cu română > 1,5443 sau `examen_bpb` > 0,5444 → **PICĂ** (atunci Q1, apoi poate Q2, după ordinea de mai sus);
  ghicirea mea „trece la limită” ar fi greșită.
- Q3 cu română ≤ 1,5363 (cel mult +0,002 față de bază) → 8 biți nu costă practic nimic nici la dW (mai bine decât am
  ghicit).
- NaN sau eroare care urcă fără oprire la Q3 → oprire, raport, fără reglaje (decide supraveghetorul).
- durata Q3 pentru 2.865 de pași > 3 h (din proba de 3 minute) → nu pornesc, scriu estimarea.
- română ≥ 2,0, alt număr de pași decât 2.865, peste 7.000 MB / 83 °C, sau SHA schimbat → **probă nevalidă**.

## Să nu uit

- B pornește **doar** după S138 B `gata` și cu „fereastra de la centru” completată la S144 (cât e „—”, nu pornesc).
- Proba de 3 minute merge în `lucru/cascada/S144_proba/placa_3min_Q3/` (de exemplu `--pasi 60 --fara-examene`), nu în
  `lucru/laborator/S144_Q3/`; în ea verific și că `_int_mm` merge pe placă (`--metoda-produs auto`); dacă pică pe
  placă, scriu și propun `--metoda-produs f32`, nu schimb singur.
- Verific că programul ratei din `rezultat.json` → `program_rata` e {143, 2.148} și `bucla.pasi` = 2.865.
- Oracolul (după B): primii 10 pași Q3 pe lotul 2 ca la S141, F32, procesor: pierderea la fiecare pas + SHA-256 al
  greutăților după pasul 10 → `docs/integrare_kronos/oracol_q8/`.
- Rândurile în al doilea tabel din `docs/integrare_kronos/BANC_ANTRENARE.md` (cu coloana „pași” și durata).
- Nu combin cu piesele v2 din S138; fiecare probă față de (0).
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Notă datată (30 nov 2026 18:37, înainte de pornirea lui B)

30 nov: fereastra o dă centrul, fără limita de 23:00 (Adrian, hub DECIZII 30 nov 14:56); rămâne limita de 3 h de
antrenare; paza 7.000 MB / 83 °C neschimbată. (Testul OS os-536 a rulat la 17:31:52; S144 B pornește după el.)

## Ce a ieșit

*Adăugat la 2026-12-01 04:34, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Laboratorul nu scrie în jurnal, cum era stabilit. Cifrele de mai jos sunt din `lucru/laborator/S144_Q3/progres.csv` și
`lucru/laborator/S144_Q3/examene.json`.)

## Verdictul (1 dec 2026 04:34)

**Q3: TRECE** → poarta P-II e trecută cu totul și ne oprim aici (Q1 și Q2 nu se mai rulează).

| | S135 (0) baza | Q3 (măsurat) | prag | ghicit |
|---|---|---|---|---|
| română curat | 1,5343 | **1,5314** (−0,0029) | ≤ 1,5443 ✓ | ~1,542 |
| `examen_bpb` | 0,5394 | **0,5400** (+0,0006) | ≤ 0,5444 ✓ | ~0,542 |
| R1 instrucțiuni (nu decide) | 42,07 | 35,63 | — | ~40 |
| pași | 2.865 | 2.865 | exact 2.865 ✓ | |
| durata antrenării pe placă | 60 min | 154,8 min (2,58×) | ≤ 3 h ✓ | ~85 min |
| memoria maximă (nvidia-smi) | 5.952 MB | 5.856 MB, 63 °C | < 7.000 MB / 83 °C ✓ | ~6.100 MB |

- **Pe ce dispozitiv:** antrenarea pe placă (RTX 3070 Ti, 30 nov 18:33–21:08). Examenele au căzut de două ori pe placă
  (cuBLAS refuză `torch._int_mm` la o bucată de 258 de simboluri), deci au rulat **pe procesor** (1 dec 02:29–04:15,
  `unelte/examene_q8.py --dispozitiv cpu`, aceeași treaptă 3, metoda `auto`; produsul întreg e exact, bit cu bit cu int64
  după testul (b)).
- **Validitate:** 2.865 de pași, aceleași loturi, română < 2,0, fără NaN, sub 7.000 MB / 83 °C, SHA 21/21 neschimbat
  (`lucru/cascada/S144_proba/sha_dupa_examene.json`), `model.pt` neatins (SHA-256 `ed0d817a…`).
- Zgomotul (0′) din S138 a fost z = 0,0029 < 0,010 → pragul e peste zgomot. Q3 iese la română cu exact cât zgomotul
  **mai bine** decât baza, deci: „la fel”, nu „mai bine”.
- **Ghicirea mea a fost greșită în două locuri:** calitatea a ieșit mai bună decât am ghicit (am ghicit ~+0,008 la română,
  a ieșit −0,0029; „trece la limită” → trece larg), iar durata mult mai proastă (154,8 min față de ~85 min ghicite; în
  PyTorch rotunjirea e imitată din operații separate — viteza reală pe 8 biți o măsoară OS-ul, nu noi).
- Pragul „Q3 cu română ≤ 1,5363 → 8 biți nu costă practic nimic nici la dW” din „Ce ar infirma” e atins.
- Oracolul pentru OS: `docs/integrare_kronos/oracol_q8/` (primii 10 pași Q3 pe lotul 2, F32, procesor, din #513).
