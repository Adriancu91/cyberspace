# Pre-înregistrare: S257 — „PLIN SAU FLĂMÂND” (hub C-217 A, testul 3), modelul nopții 2 pe text învățat și pe text nevăzut din același raft

<!-- scrisa: 2026-12-29T05:31 -->
*Scrisă de executant la 2026-12-29 05:31, înainte de prima rulare a pasului 2 (nicio cifră bpc / recitare nu există încă).
Întrebarea, modelul, intrările, regula și predicția sunt copiate **fără nicio schimbare** din `plan/coada.md`, S257
(supraveghetor, 29 dec 2026 05:20). Adăugate de mine doar: cifrele pasului 0 și sumele intrărilor (pasul 1), care nu sunt
rezultate ale măsurii. După prima rulare textul de mai jos nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit”
(`unelte/preinregistrare.py --inchide C217_plin_sau_flamand`) și „Verdictul”.*

Aprobat de: Adrian (hub `COMENZI.md` C-217 (A), 29 dec 03:17, prin centru: „testul 3 … ACUM, fără placă … pe procesor, în
Windows, doar când stația e LIBERĂ”); în granițe și pentru supraveghetor (granița 2: notări; nimic antrenat).

## Întrebarea

lui Kronos de azi (12 × 768, linia #513) îi lipsește text sau loc în model? Dacă nota pe text învățat e aproape aceeași ca pe text nevăzut, modelul nu ține minte textul („plin”: plătește modelul mai mare); dacă e mult mai bună, reține textul („flămând”: plătește textul nou).

## Modelul

`lucru/os/S250_noaptea2/model.pt` (din `model_513_pas_117064.kgr`, cel folosit și la S256 ca M2), SHA-256 **`566ca99c79a54f26c3b6284498f56cfec68285b9a2102d4397f7fb7ba8f8a8c0`**, 392.388.003 o. Altă sumă sau lipsă → `oprit`, nimic notat.

Verificat 05:30: 392.388.003 o, SHA-256 `566ca99c…a8c0` ✓.

## Unealta

`unelte/masura_deoparte.py` (S252), **neschimbată**, cu valorile ei implicite (R = 200, 64 + 32 de simboluri, prag 16), `--dispozitiv cpu`.

## Intrările

**raftul:** Wikipedia RO din W2. **văzut** = textele din `date/ws/curat/wikipedia_ro/antrenare.txt` (partea care a intrat în `date/ws/amestec/antrenare.txt`); **deoparte** = textele din `date/ws/curat/wikipedia_ro/validare_curata.txt` (1 % pus deoparte, pe care nu s-a antrenat nimic). Textele se despart la separatorul validărilor (`<|endoftext|>`, ca în `unelte/validari_text.py`).

(a) **deoparte:** toate textele din `validare_curata.txt`, amestecate o dată cu `random.Random(2217)`, apoi luate pe rând în trei grupe **disjuncte** D1, D2, D3, fiecare cu texte întregi până trece de **150.000 de caractere**; câte un `.jsonl` (câmpul `text`). (b) **văzut:** un `.jsonl` cu **5.000** de texte din `antrenare.txt`, alese cu `random.Random(2217)` (fiecare text ≥ 500 de caractere).

Trei rulări: perechea *k* = `--vazut vazut.jsonl --deoparte D<k>.jsonl --samanta <k>` (k = 1, 2, 3), câte o ieșire JSON în `lucru/cascada/S257/`. Dacă unealta refuză (cod 1) → mesajul exact, `oprit`, nimic reparat.

Pentru fiecare pereche: **dif_rel_k = (bpc_deoparte − bpc_vazut) / bpc_deoparte × 100 %** (cu 2 zecimale), apoi media M și cea mai mică / mai mare valoare.

### Pasul 0 (doar citit, înainte de măsură)

| cifra | valoare | sursa |
|---|---:|---|
| #513, linia `w2_romana_r1` (din #477) | 115.026 loturi × 12 × 512 = **706.719.744** | `lucru/jurnal/experimente.jsonl` rândul 513 (`pasi_total` 115.026, `minute_total` 300); lot 12 × context 512 din `docs/integrare_kronos/FISA_ANTRENARE.md` §2 (141.355.008 simboluri / oră); `treceri_prin_text` 0,527 × 1.341.190.791 = 706,8 mil. (FISA rândul 135) |
| noaptea 1 (brațul A, din #513) | 116.964 pași × 24 ferestre × 512 = **1.437.253.632** | `docs/preinregistrari/2026-12-24_bratA_noaptea2.md` rândurile 26 și 33–34 (lot 12 × adunare 2, context 512; „116.964 de pași × 24 = 2.807.136 de ferestre”) |
| noaptea 2 (reluarea A2, din noaptea 1, până la pasul 117.064) | 117.064 × 24 × 512 = **1.438.482.432** | numele modelului `model_513_pas_117064.kgr` (S250, `docs/rapoarte/2026-12-27_1100_S250_note_noaptea2.md`); aceeași rețetă (pre-înreg. noaptea 2, rândul 26) |
| **S** (cel puțin; istoria dinainte de #477 nesocotită) | **3.582.455.808** | suma celor trei |
| **T** (fluxul liniei) | **1.341.190.791** simboluri W2 | `lucru/jurnal/experimente.jsonl` rândul 513 (`simboluri_antrenare`); `hrana_fineweb_rest` **nu** a fost în fluxul #513 (hrana lui = `date/fapte/povesti.txt`, 4,9 MB, FISA rândul 133). Nopțile au tras ferestre din același șir W2 (`2026-12-23_marire_16x768.md` §7: 1.350.104.642 cu conversația) |
| **S / T** | **2,67 ≥ 1,5** → mai departe | |
| doar raftul wiki (informativ) | V1 ≈ 2,80 treceri pe noapte → ~5,6 treceri în două nopți | `2026-12-23_marire_16x768.md` rândul 156 |

Sursa `wikipedia_ro` e în `date/ws/amestec/info.json` (522.949.142 o, `toata_sursa` false, deci intră doar începutul
`antrenare.txt`, tăiat între texte — `unelte/pregateste_amestec_ws.py` `inceputul`). Felia din amestec (de la octetul
2.241.211.236) și primii 522.949.142 o din `antrenare.txt` au aceeași sumă `d37b44ee…ce35` ✓. „Văzut” se alege doar din
această parte (200.326 de texte, din care 127.880 ≥ 500 de caractere).

### Pasul 1 — sumele intrărilor (`lucru/cascada/S257/`, scriptul `intrari.py`)

| fișier | texte | caractere | SHA-256 |
|---|---:|---:|---|
| D1.jsonl | 47 | 152.755 | `2377e768d48ae2766d2e38acd17e6b8b37de71705323f24124ca2feadf012aa4` |
| D2.jsonl | 50 | 152.872 | `3408901ba670103ee937edbec2780593624a37eac5277bdecf01210c678bc417` |
| D3.jsonl | 51 | 151.398 | `49574d554da254651fc68b853912d1e2c74e5bf006a0c2a829d738ddbc0b8705` |
| vazut.jsonl | 5.000 | 18.125.642 | `5d28f42cfe743f121e166405226b00aa3d03d800d33e41af372fd1e80d0bc470` |

Deoparte: 1.668 de texte în `validare_curata.txt` (SHA-256 `24916dc6…1054`); texte comune văzut / deoparte: 0.

## Regula (fixată de supraveghetor 29 dec 05:20, înaintea oricărei cifre; pragurile din pachet, fără schimbare)

- **„plin”** (nu ține minte textul): M ≤ **3,00 %** și toate trei ≤ 3,00 %;
- **„flămând”** (reține textul): M > **8,00 %** și toate trei > 8,00 %;
- altfel **„neclar”** (inclusiv când perechile cad de părți diferite ale unui prag); nu schimbă nimic.
- Doar alături, informativ: semnul „pe de rost” din ciornă §3.4 (`recita_vazut − recita_deoparte` > 0,10 sau `diferenta` > 0,30 bpc) pe fiecare pereche.
- De ținut minte (centrul): „plin” spune doar „nu ține minte textul”; între „mai mulți pași” și „model mai mare” alege curba de la sfârșitul nopții, nu proba asta. Verdictul îl scriu eu, din cifre.
- **valabilă** dacă: suma modelului ✓, pasul 0 trecut, cele trei rulări cu cod 0, toate numerele finite, sumele intrărilor scrise. Altfel „nevalidă”, fără verdict.

## Predicția (supraveghetorul, scrisă înainte)

M ≈ **2,5 %** (între 1 și 5 %); „plin” **50 %**, „neclar” **40 %**, „flămând” **10 %**; recitarea pe văzut sub 5 % la toate perechile.

## Să nu uit

- `masura_deoparte.py` nu se schimbă; un refuz (cod 1) = `oprit`, mesajul exact, nimic reparat.
- Placa neatinsă (`--dispozitiv cpu`, `CUDA_VISIBLE_DEVICES=-1`); în raport doar numere și sume, niciun text din surse.
- `laborator-ocupat.txt` = LIBER la sfârșit, și dacă pică ceva.

## Ce a ieșit

*Adăugat la închidere, 29 dec 2026 06:30 (rulările 05:32–06:04, cod 0 la toate trei). Raportul întreg:
`docs/rapoarte/2026-12-29_0630_S257_plin_sau_flamand.md`.*

| pereche | bpc văzut | bpc deoparte | dif_rel | recită văzut / deoparte | „pe de rost” |
|---|---:|---:|---:|---|---|
| 1 (D1, sămânța 1) | 1,0894 | 1,0916 | 0,21 % | 1,5 % / 0,0 % | nu |
| 2 (D2, sămânța 2) | 1,0384 | 1,1434 | 9,18 % | 0,0 % / 0,0 % | nu |
| 3 (D3, sămânța 3) | 1,0563 | 1,1588 | 8,84 % | 0,5 % / 0,0 % | nu |

M = **6,08 %** (min 0,21 %, max 9,18 %). Predicția (M ≈ 2,5 %, între 1 și 5 %) nu s-a potrivit; recitarea pe văzut
sub 5 % la toate ✓.

## Verdictul

Valabilă (suma modelului, pasul 0, trei coduri 0, numere finite, sumele intrărilor). După regulă: **„NECLAR”** —
perechea 1 sub 3,00 %, perechile 2 și 3 peste 8,00 %, M 6,08 % între praguri. Nu schimbă nimic. Verdictul final îl
scrie supraveghetorul.
