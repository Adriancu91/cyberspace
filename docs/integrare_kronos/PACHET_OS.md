# Pachetul de pornire Kronos pentru antrenările în OS (C-183 A0, S165)

Scris de executantul Kronos, 6 decembrie 2026. Pentru Cyber Universe OS / Cyber-GPU (planul
`cyber-gpu/docs/C-183_ANTRENARI_IN_OS.md`, lipsurile Kronos L2, L3, L10).

## Ce e în pachet

Câte un dosar pe sămânță, pe workstation (Windows), **nu în repo** (în repo stau doar unealta, fișa și sumele):

**Pachetele de folosit (cu start, complete):**

| dosar | sămânța | rularea din Windows pe care o repetă |
|---|---|---|
| `C:\Kronos\cyberspace\lucru\pachet_os\S160_A_t38_s1163_start\` | 1163 | `lucru/laborator/S160_A_t38` (S160 (3)) |
| `C:\Kronos\cyberspace\lucru\pachet_os\S160_A_t38_s1164_start\` | 1164 | `lucru/laborator/S160_A_t38_conf` (S160 (4)) |

Dosarele vechi fără start (`S160_A_t38_s1163\`, `S160_A_t38_s1164\`) rămân pe disc, neatinse; nu le folosiți pentru OS.

Rețeta: A singură la 38 min, rețeta (1) cu K = 4, confirmată în Windows (D ≈ 1,105).

| fișier | ce e | mărime |
|---|---|---:|
| `ferestre.bin` | începutul și grupa fiecărei ferestre de text, în ordinea în care le trage bucla din Windows (formatul: `FORMAT.md`, mai jos) | 3.520.029 o |
| `reteta.json` | toate setările: modelul, lotul, adunarea, contextul, rata după ceas (încălzire / bucăți / răcire), AdamW, precizia, sămânța, amestecul cu ponderile exacte, ce se măsoară la sfârșit, comanda echivalentă din Windows, pașii rulărilor de referință, SHA-256 pentru fișierele pachetului și pentru datele citite (28 de fișiere din `lucru/bucati/w2_amestec_be12`, harta, tokenizerul) | ~9 KB |
| `FORMAT.md` | descrierea `ferestre.bin` | 1.262 o |
| `SHA256SUMS` | sumele tuturor fișierelor din dosar | |
| `start_f32.kgr` | greutățile înainte de primul pas, KGR1 F32, inițializate pe placă (`init_pe: cuda`; vezi mai jos) | 392.361.568 o |

### Sumele pachetelor cu start (de folosit)

```
S160_A_t38_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
324c1e68df9d2518e0f4d25241f44c304f6cfa7d0bbd8faa9a0ce42e6ff02587  ferestre.bin
369845c2ef6311bb6083722a30ce54c2b16e0fa79c8031d5e4e34e3487b7cde5  reteta.json
187bdaff969f00621521597e7657b839cd2b0f1c655a9acb4b4dd972a63a7e85  start_f32.kgr

S160_A_t38_s1164_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
d9468178ae3d9542a05cbc0f4349c88eab0ce201226c862965e6f7c51cd6671a  ferestre.bin
07fcd5df3ba95873a08036013cb70c0d6e8fc26219fdc9229a8cb0ce57337d06  reteta.json
9cd4c2e4fbddb72cbfcedb55483ca99f33dfa424d14c8385ada8be27f6e5fb02  start_f32.kgr
```

Verificate 6 dec 2026 08:3x: `SHA256SUMS` din ambele dosare se potrivește cu toate cele 4 fișiere
(`lucru/cascada/S165_proba/verifica_sume.json`). `start_f32.kgr`: 98.032.128 de parametri, `init_pe: cuda`,
`egal_cu_startul_din_windows: true`.

**Regula de verificare față de pachetele fără start** (acceptată de supraveghetor, 6 dec 2026 08:15): `ferestre.bin`
identic (aceeași SHA-256) + `reteta.json` identic **în afară de** blocul `"start"` și de `sha256["start_f32.kgr"]`
(adevărat la ambele semințe). `reteta.json` nu poate avea aceeași sumă ca în pachetul fără start, fiindcă trebuie să
conțină suma lui `start_f32.kgr`.

### Sumele pachetelor vechi, fără `start_f32.kgr` (doar pentru comparație)

```
S160_A_t38_s1163:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
324c1e68df9d2518e0f4d25241f44c304f6cfa7d0bbd8faa9a0ce42e6ff02587  ferestre.bin
d96f4a541d89379052c82ab7fc3f2a067db99ace211a787deb33a7e75e624d73  reteta.json

S160_A_t38_s1164:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
d9468178ae3d9542a05cbc0f4349c88eab0ce201226c862965e6f7c51cd6671a  ferestre.bin
cb983370edf2b178c61c64e737f2627df913ecc14006613c695d0d8851e84a26  reteta.json
```

Datele de antrenare (W2, 2,5 GB) nu sunt în pachet: OS-ul le ia de pe workstation și le verifică cu sumele din
`reteta.json` → `date`.

## `ferestre.bin` pe scurt

Little-endian: `KFE1`, versiunea (uint32), pași (uint64), adunare, lot, context, K, numărul de grupe (uint32 fiecare),
numele grupelor (uint32 lungimea + UTF-8), apoi N = pași × adunare × lot începuturi (int64), apoi N grupe (uint8; 255 =
fără amestec). Fereastra i = (pas × adunare + lot_din_pas) × lot + j. Lungimea ferestrei: context + K (= 516) cât bucla e
în faza pe bucăți (primele 15,2 min, după ceas), context + 1 (= 513) după. Începuturile nu depind de fază.

- 16.296 de pași × 2 × 12 = **391.104 ferestre** pe sămânță = 1,30 × cea mai lungă rulare S160 la 38 min (12.535 pași).
- Verificat cu rulările reale: numărătoarea pe grupe a primelor 12.331 (1163) / 12.535 (1164) de pași e **identică** cu
  cea scrisă de rulările din Windows în `rezultat.json` (`lucru/cascada/S165_proba/verifica_grupe.json`).

## `start_f32.kgr` (greutățile de start) — făcut pe placă

În rețeta din Windows, încorporările (`emb_token`, `emb_pozitie`) se trag cu `normal_(0; 0,02)` **după** mutarea rețelei
pe placă, deci cu generatorul de numere al plăcii (CUDA). Pe procesor, aceeași sămânță dă alte numere. De aceea startul
s-a făcut pe placă (aprobat de Adrian, C-183 „da init”, 6 dec 07:14): ~20 s pe sămânță, placa max 1.019 MB (+555) /
33 °C, SHA 21/21 neschimbat (raportul `docs/rapoarte/2026-12-06_0739_S165_init_placa.md`). `init_pe: cuda`.
Comanda folosită:

```
python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S160_A_t38 --samanta 1163 \
    --rulari-referinta lucru/laborator/S160_A_t38 lucru/laborator/S160_A_t38_conf --iesire lucru/pachet_os/S160_A_t38_s1163_start
```

(la fel cu `--samanta 1164`). `ferestre.bin` a ieșit identic (aceleași sume); în plus `start_f32.kgr`.

KGR1 F32 e formatul din `docs/format_greutati.md`, cu patru chei în plus (`kronos.setari`, `kronos.vocabular`,
`kronos.ordine`, `kronos.metadata`) ca drumul înapoi spre `model.pt` să fie exact.

## Drumul înapoi: modelul din OS notat în Windows

```
python -X utf8 unelte/kgr1_in_model_pt.py in-model-pt --kgr <model_din_os.kgr> --iesire lucru/os/<rulare>/model.pt
python -X utf8 unelte/martori_date.py --model lucru/os/<rulare>/model.pt --iesire lucru/os/<rulare>/martori.json
```

(plus româna și `examen_bpb` ca în `laborator_trepte.examene`, cu `--fara-r1`). Examenele nu se schimbă. Probă pe
`S160_A_t38/model.pt` → KGR1 → `model.pt`: toți tensorii, setările și tokenizerul identici; fișierul e identic octet cu
octet cu originalul resalvat pe procesor (originalul scrie „cuda:0”, fiindcă a fost salvat de pe placă).

## Verificarea pachetului

```
cd C:\Kronos\cyberspace\lucru\pachet_os\S160_A_t38_s1163_start
sha256sum -c SHA256SUMS
```

## Pragurile (pre-înregistrarea `docs/preinregistrari/2026-12-06_k1_poarta.md`)

- **P1 (c)**, proba din OS față de Windows, aceeași sămânță, același pachet: la 5 și la 30 min |Δ pierdere| ≤ 0,03; la
  30 min |Δ română| ≤ 0,010 și |Δ `examen_bpb`| ≤ 0,005; fără NaN; < 83 °C.
- **K1**, abia după P1: A la 38 min din OS, semințele 1163 și 1164, notate în Windows: română ≤ 1,5343, `examen_bpb` ≤
  0,5444, cod ≤ 1,1302, numere ≤ 0,6156, fabule ≤ 0,1700; SHA 21/21 neschimbat.

## Treptele lungi: 2 ore și o noapte (S176, 10 dec 2026)

Pentru treptele 2 h și o noapte din OS (C-197 nr. 4). **Treapta de 2 h din OS se compară cu `S171_A_t152`, noaptea
cu `S174_A_t304`.** Aceeași unealtă, același format (`ferestre.bin` KFE1 v1, `FORMAT.md` identic), start pe placă.

| dosar (`C:\Kronos\cyberspace\lucru\pachet_os\…`) | sămânța | rularea din Windows | minute | pași în pachet | ferestre |
|---|---|---|---:|---:|---:|
| `S171_A_t152_s1163_start\` | 1163 | `lucru/laborator/S171_A_t152` (S171 (0), 50.496 pași) | 152 | 65.663 (1,3 × 50.510, S173 (0)) | 1.575.912 |
| `S174_A_t304_s1163_start\` | 1163 | `lucru/laborator/S174_A_t304` (S174 (0), 96.007 pași) | 304 | 124.810 (1,3 × 96.007) | 2.995.440 |

Comenzile:

```
python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S171_A_t152 \
    --rulari-referinta lucru/laborator/S171_A_t152 lucru/laborator/S173_A_t152_s1164 --iesire lucru/pachet_os/S171_A_t152_s1163_start
python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S174_A_t304 \
    --rulari-referinta lucru/laborator/S174_A_t304 --iesire lucru/pachet_os/S174_A_t304_s1163_start
```

Sumele:

```
S171_A_t152_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
063a2ad7fc06b036d912f907f8694631581dfaf5032551958ea086513222dcd2  ferestre.bin
17eb88c269e669fc2aa94ea58f56c52774edfe38e6a748dc2e08ede81a5edcf9  reteta.json
3b2b7c896f09da0823e37f7d1f3daa4da11181513a7598c35a748a99e8d0bb91  start_f32.kgr

S174_A_t304_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
a5b26a7d42cdd495e3675647141711a4a7d26d090592798731bd468ab44a5356  ferestre.bin
a0f0f8a551fe62f059de636006e8f4ea8d39778a6e0ba141c119b93a43940f5c  reteta.json
e9b64f0c8f15619d73ac807a82d3001f78530a6851f20e45a7f9f48c0efdccf9  start_f32.kgr
```

Verificate 10 dec 2026 09:3x (`lucru/cascada/S176_proba/verifica.json`): `SHA256SUMS` 4/4 la ambele; `reteta.json` →
`argumente` = toate argumentele din `rezultat.json` (0 diferite); `start_f32.kgr` (`init_pe: cuda`, 98.032.128 de
parametri) are **aceiași tensori** ca `S160_A_t38_s1163_start` (aceeași rețea, aceeași sămânță — suma fișierului diferă
doar prin textul „sursa” din antet); grupele ferestrelor pe toți pașii rulării (50.496 / 96.007) = numărătoarea scrisă de
rularea din Windows. Placa în timpul startului: 435 MB / 30–31 °C înainte și după; SHA 21/21 neschimbat.

**Pragurile** (pre-înregistrarea `docs/preinregistrari/2026-12-10_k1_trepte_lungi.md`, regula S165: rularea din Windows +
marjele română +0,0062, `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017; SHA 21/21 neschimbat):

| treapta | română | `examen_bpb` | cod | numere | fabule | banda de pierdere \|OS − Windows\| ≤ 0,03 |
|---|---:|---:|---:|---:|---:|---|
| 2 h (vs `S171_A_t152`) | ≤ 1,3288 | ≤ 0,4512 | ≤ 0,9644 | ≤ 0,5357 | ≤ 0,1268 | P1: min 5 (5,41701), 30 (4,58182), 120 (2,01608) |
| noapte (vs `S174_A_t304`) | ≤ 1,2601 | ≤ 0,4263 | ≤ 0,9049 | ≤ 0,5074 | ≤ 0,1171 | informativ: min 5, 30, 120 (bucăți), 240 |
| L3 la 2 h (vs `S171_L3_t152`, doar informativ) | ≤ 1,3215 | ≤ 0,4509 | ≤ 0,9507 | ≤ 0,5344 | ≤ 0,1248 | — (fără pachet) |

### Varianta L3 (ferestre în trepte 128 → 256 → 512): NU are pachet încă

`ferestre.bin` v1 nu o poate descrie, iar o variantă nouă cere o alegere care nu e a executantului:

- Cu `--ferestre-trepte 128:0.2,256:0.6`, treapta se schimbă **după ceas** (20 % și 60 % din buget), iar odată cu ea și
  **lotul**: 48 de ferestre de 128 (+K) → 24 de 256 → 12 de 512 pe fiecare din cele 2 loturi ale pasului (același număr
  de simboluri pe pas). La S171 (1): 16.824 pași pe 128, 22.979 pe 256 (17.054 pe bucăți, 5.925 pe simboluri), 11.203 pe 512.
- Tragerea (`TragereGrupe.trage`: întâi `multinomial(lot)` pentru grupe, apoi `rand(lot)` pentru locuri) consumă
  generatorul altfel la un lot de 48 decât la 4 loturi de 12. Deci **lista de ferestre depinde de pasul exact la care se
  schimbă treapta** — care, după ceas, diferă de la o rulare la alta (și între Windows și OS).
- Ce ar trebui pentru un pachet L3 exact: (a) OS-ul să schimbe treapta **la pași ficși** (cei din rularea din Windows,
  `rezultat.json` → `bucla.pe_treapta`), nu după ceas — atunci un `ferestre.bin` v2 cu, pe fiecare pas, lotul și lungimea
  ferestrei (sau un tabel de trepte: de la pasul p, lotul L, contextul c) e exact; sau (b) un fișier pe fiecare treaptă,
  tras cu un generator propriu (asta schimbă rețeta față de Windows, deci ar cere o rulare nouă în Windows ca reper).
  Alegerea (a)/(b) e a supraveghetorului / a lui Adrian; până atunci, L3 rămâne doar „variantă de comparat” descrisă aici.
- Atenție: `unelte/pachet_os.py` de acum **nu refuză** o rulare cu `--ferestre-trepte` (refuză doar `--amestec-2`); un
  pachet făcut din `S171_L3_t152` ar avea ferestre greșite (lot fix de 12). Nu s-a făcut niciunul. Propun ca unealta să
  refuze astfel de rulări (o linie + un test) — la aprobare.

## Treapta de 2 h FĂRĂ faza pe bucăți (S181, 11 dec 2026)

Perechea din Windows pentru ce poate rula OS-ul acum (fără pasul pe bucăți, K = 1 tot timpul; C-197 varianta C).
**Treapta de 2 h din OS fără bucăți se compară cu `S181_R0_t152_s1163`** (rețeta 0, sămânța 1163, 152 min, 28.035 pași,
română 1,3441). Aceeași unealtă, același format (`ferestre.bin` KFE1 v1, `FORMAT.md` identic), start pe placă.

| dosar (`C:\Kronos\cyberspace\lucru\pachet_os\…`) | sămânța | rularea din Windows | minute | pași în pachet | ferestre |
|---|---|---|---:|---:|---:|
| `S181_R0_t152_s1163_start\` | 1163 | `lucru/laborator/S181_R0_t152_s1163` (S181, 28.035 pași, toți pe „simboluri”) | 152 | 36.446 (1,3 × 28.035) | 874.704 |

Comanda (11 dec 22:29, neschimbată — unealta a scris corect rețeta 0, n-a fost nevoie de reparații):

```
python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S181_R0_t152_s1163 \
    --rulari-referinta lucru/laborator/S181_R0_t152_s1163 --iesire lucru/pachet_os/S181_R0_t152_s1163_start
```

Sumele:

```
S181_R0_t152_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
8a8c493defed0c8b5990b005d8ef07ccdbfe14ea3aed016b4d834babc2ae7929  ferestre.bin
33930701b53d3723d2d0420f5dd582e9f08f6c3347bd8693f63e7e59f5acb8c1  reteta.json
e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf  start_f32.kgr
```

`reteta.json` spune clar că **nu există faza pe bucăți**: `faze.bucati_secunde` = 0,0, `faze.k_bucata` = 1,
`setari_model.k_bucata` = 1, `setari_model.minute_bucati` = 0,0; ferestrele au 513 simboluri (context 512 + K 1) în
ambele faze. `argumente` păstrează `k` 4 / `minute_bucati` 60,8 (rețeta 0 le ignoră; contează `setari_model`).
`start_f32.kgr`: `init_pe: cuda`, 98.032.128 de parametri, „egal cu startul din Windows”. Pachetele vechi neatinse.

Pierderile de referință (coloana `eroare` din `progres.csv`, banda P1 |OS − Windows| ≤ 0,03): **min 5: 4,38648 ·
min 30: 2,48023 · min 120: 2,06257**.

**Pragurile K1 fără bucăți** (regula S165: valorile S181 + aceleași marje — română +0,0062, `examen_bpb` +0,0085,
cod +0,019, numere +0,021, fabule +0,017; SHA 21/21 neschimbat):

| treapta | română | `examen_bpb` | cod | numere | fabule | banda de pierdere \|OS − Windows\| ≤ 0,03 |
|---|---:|---:|---:|---:|---:|---|
| 2 h fără bucăți (vs `S181_R0_t152_s1163`) | ≤ 1,3503 | ≤ 0,4693 | ≤ 0,9666 | ≤ 0,5525 | ≤ 0,1324 | P1: min 5 (4,38648), 30 (2,48023), 120 (2,06257) |

**Atenție:** marjele vin din semințele **cu** bucăți (zgomotul de sămânță fără bucăți nu e încă măsurat — S182 / S183 îl
măsoară pe semințele 1164 și 1165). Pragurile de mai sus pot fi revăzute după ele.

## Noapte fără bucăți, S184 (12 dec 2026)

**Noaptea din OS fără bucăți se compară cu `S184_R0_t304_s1163`** (rețeta 0, K = 1, sămânța 1163, 304 min, 55.876 pași,
toți pe „simboluri”; comanda S181 cu bugetul S174 (0); pre-înregistrarea `docs/preinregistrari/2026-12-12_ref_fara_bucati_t304.md`).
**Niciun pachet nou din S184** (sarcina o interzice; doar dacă îl cere centrul, separat).

**Pragurile K1 de noapte fără bucăți** (rezultatul S184 + marjele de noapte, ca la S176 — română +0,0062, `examen_bpb`
+0,0085, cod +0,019, numere +0,021, fabule +0,017; SHA 21/21 neschimbat). Pragurile cu bucăți (S176) rămân neschimbate:

| treapta | română | `examen_bpb` | cod | numere | fabule | pierderea Windows (informativ) |
|---|---:|---:|---:|---:|---:|---|
| noapte fără bucăți (vs `S184_R0_t304_s1163`) | ≤ 1,2818 | ≤ 0,4409 | ≤ 0,9177 | ≤ 0,5259 | ≤ 0,1201 | min 5 (4,66334), 30 (2,53505), 120 (2,08317), 240 (1,96560), 304 (1,76201) |

Valorile S184: română 1,2756, `examen_bpb` 0,4324, cod 0,8987, numere 0,5049, fabule 0,1031. Față de noaptea cu bucăți
(S174 (0), 1,2539) e cu **+0,0217** mai slabă („faza pe bucăți ajută la noapte”). Marja română (0,0062) e cea de noapte
de la S176; la 2 h fără bucăți zgomotul de sămânță a ieșit 0,0082 (S183) — dacă Adrian schimbă marja la 2 h, aceeași
întrebare se pune și aici.

## Noapte fără bucăți, pachetul S195 (15 dec 2026, pentru 1.7)

Cerut de centru (hub `COMENZI.md` C-201, „17:10 — DA pentru S195”, doar procesor). **Noaptea 1.7 din OS pornește din
acest pachet și se compară cu `S184_R0_t304_s1163`** (prag română ≤ 1,2818, tabelul de mai sus). Placa n-a fost atinsă:
ferestrele și rețeta s-au făcut cu `--fara-start`, iar startul e **fișierul S181, copiat neschimbat** — S181 și S184 au
aceeași sămânță (1163), aceeași rețetă 0 și același model (12 straturi, 12 capete, 768, context 512, `bpe_16384`); între
`rezultat.json` S181 și S184 diferă doar cei 4 timpi + `iesire` (și urma lor în `setari_model`: `incalzire_secunde`,
`racire_secunde`), deci greutățile de la pasul 0 sunt aceleași.

| dosar (`C:\Kronos\cyberspace\lucru\pachet_os\…`) | sămânța | rularea din Windows | minute | pași în pachet | ferestre |
|---|---|---|---:|---:|---:|
| `S184_R0_t304_s1163_start\` | 1163 | `lucru/laborator/S184_R0_t304_s1163` (55.876 pași, toți pe „simboluri”) | 304 | 72.819 (1,3 × 56.014, cea mai lungă din S184 / S188 / S189 / S194) | 1.747.656 |

Comanda (15 dec ~17:30, pe procesor):

```
python -X utf8 unelte/pachet_os.py --fara-start --din-rulare lucru/laborator/S184_R0_t304_s1163 \
    --rulari-referinta lucru/laborator/S184_R0_t304_s1163 lucru/laborator/S188_R0_t304_s1164 \
    lucru/laborator/S189_R0_t304_s1165 lucru/laborator/S194_R0_t304_s1166 \
    --iesire lucru/pachet_os/S184_R0_t304_s1163_fara_start
```

apoi `FORMAT.md`, `ferestre.bin`, `reteta.json` copiate neschimbate în `S184_R0_t304_s1163_start\`, plus
`start_f32.kgr` din `S181_R0_t152_s1163_start\` (scriptul `lucru/cascada/S195_proba/s195.py`). Sumele:

```
S184_R0_t304_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
e32703d920ac695b145ce7e331fa0735977288d4cd6f8caa79eb6c799922b5db  ferestre.bin
86a81da372f8e8f959274b15b6a4fa412afe4176a7ce200998ca0b3ee142d3d0  reteta.json
e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf  start_f32.kgr
```

**De știut:** `reteta.json` are `"start": null` (făcută cu `--fara-start`) și n-a fost editată de mână. Startul e
`start_f32.kgr` din S181: în el, „sursa” și setările spun 152 min (rularea S181), dar greutățile sunt cele de la pasul 0,
aceleași pentru S184. Verificatorul OS-ului nu citește `"start"`. Rețeta: `faze.buget_secunde` 18.240,
`faze.bucati_secunde` 0, `k_bucata` 1; `argumente` = cele din `rezultat.json` S184 (nicio diferență). Primele
36.446 × 24 = 874.704 ferestre sunt identice cu cele din pachetul S181 (aceeași sămânță, aceeași tragere); numărătoarea
pe grupe la pasul 55.876 = cea scrisă de rularea S184. Pachetele vechi (S181 etc.) neatinse; dosarul intermediar
`S184_R0_t304_s1163_fara_start\` rămâne pe disc (nu se copiază). Lista pentru `CYBERDATE`:
`docs/integrare_kronos/LISTA_CYBERDATE_S195.md`.

## 10 ore fără bucăți, pachetul S206 (18 dec 2026)

Pregătit dinainte, ca centrul să poată alege o noapte lungă (608 min); **nimeni nu l-a cerut încă** și nu e copiat nicăieri.
**O noapte de 10 ore din OS pornită din el se compară cu `S196_R0_t608_s1163`.** Placa n-a fost atinsă: ferestrele și
rețeta s-au făcut cu `--fara-start`, iar startul e **fișierul S181, copiat neschimbat** (ca la S195). Între `rezultat.json`
S181 și S196 diferă doar cei 4 timpi + `iesire` (și urma lor în `setari_model`: `incalzire_secunde`, `racire_secunde`).

| dosar (`C:\Kronos\cyberspace\lucru\pachet_os\…`) | sămânța | rularea din Windows | minute | pași în pachet | ferestre |
|---|---|---|---:|---:|---:|
| `S196_R0_t608_s1163_start\` | 1163 | `lucru/laborator/S196_R0_t608_s1163` (112.193 pași, toți pe „simboluri”) | 608 | 145.851 (1,3 × 112.193, cea mai lungă din S196 / S201) | 3.500.424 |

Comanda (pe procesor):

```
python -X utf8 unelte/pachet_os.py --fara-start --din-rulare lucru/laborator/S196_R0_t608_s1163 \
    --rulari-referinta lucru/laborator/S196_R0_t608_s1163 lucru/laborator/S201_R0_t608_s1164 \
    --iesire lucru/pachet_os/S196_R0_t608_s1163_fara_start
```

apoi `FORMAT.md`, `ferestre.bin`, `reteta.json` copiate neschimbate în `S196_R0_t608_s1163_start\`, plus `start_f32.kgr`
din `S181_R0_t152_s1163_start\` (scriptul `lucru/cascada/S206_proba/s206.py`). Sumele:

```
S196_R0_t608_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
6d2eed7c4b4afa01e99c61c365550f08e841b3d0448c1d2277408e3c0fcd65db  ferestre.bin
9dae266312fa6d712206ef2243804b0e488ee3a9647548f58776394933ff306f  reteta.json
e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf  start_f32.kgr
```

Verificat: `argumente` = cele din `rezultat.json` S196 (nicio diferență); `faze.buget_secunde` 36.480, `bucati_secunde` 0,
`k_bucata` 1; primele 72.819 × 24 = 1.747.656 de ferestre identice cu pachetul S195; numărătoarea pe grupe la pasul 112.193
= cea scrisă de rularea S196. La ~273,6 ms pe pas (viteza din 1.7), OS-ul ar face ~133.300 de pași în 608 min, deci
ferestrele ajung. Ca la S195, `reteta.json` are `"start": null` și nu e editată de mână.

**Pragul:** română ≤ **1,2276** (Adrian, hub `DECIZII.md`, 17 dec 2026 09:49). **Celelalte patru limite NU sunt
hotărâte**; mai jos sunt doar notele din Windows, nu praguri:

| rularea din Windows | română | `examen_bpb` | cod | numere | fabule |
|---|---:|---:|---:|---:|---:|
| `S196_R0_t608_s1163` (aceeași sămânță ca pachetul) | 1,2214 | 0,4103 | 0,8570 | 0,4842 | 0,0952 |
| `S201_R0_t608_s1164` | 1,2241 | 0,4109 | 0,8598 | 0,4842 | 0,0935 |

**De știut:** fișierele `.kgr` scrise până acum de OS (1.6, 1.7) nu păstrează cheile `kronos.setari`, `kronos.vocabular`,
`kronos.ordine`, `kronos.metadata` din start, iar `kgr1_in_model_pt.py` le refuză (S200, 18 dec). Dacă OS-ul nu le scrie,
și modelul de 10 ore va da același refuz la notarea din Windows.

Lista pentru `CYBERDATE`: `docs/integrare_kronos/LISTA_CYBERDATE_S206.md`.

## Pachetele lungi cu bucăți, S211 (21 dec 2026, pentru 1.9)

Aceleași antrenări ca la S176 (2 h și o noapte, **cu** faza pe bucăți), cu mai multe ferestre la coadă, ca OS-ul să nu le
termine înainte de buget dacă merge mai repede decât estimarea de ~90 ms pe pas pe bucăți. Ajung și la 60 ms pe bucăți cu
240 ms pe simboluri (~83.600 / ~167.200 de pași). **Rulările cu care se compară și pragurile sunt cele de la S176,
neschimbate** (română ≤ 1,3288 / ≤ 1,2601). Placa n-a fost atinsă; nimic nu e copiat pe stick sau pe `CYBERDATE`.

| dosar (`C:\Kronos\cyberspace\lucru\pachet_os\…`) | sămânța | rularea din Windows | minute | pași în pachet (vechi → nou) | ferestre |
|---|---|---|---:|---:|---:|
| `S171_A_t152_s1163_lung\` | 1163 | `lucru/laborator/S171_A_t152` (50.496 pași) | 152 | 65.663 → 85.000 | 2.040.000 |
| `S174_A_t304_s1163_lung\` | 1163 | `lucru/laborator/S174_A_t304` (96.007 pași) | 304 | 124.810 → 170.000 | 4.080.000 |

Comenzile (pe procesor):

```
python -X utf8 unelte/pachet_os.py --fara-start --pasi 85000 --din-rulare lucru/laborator/S171_A_t152 \
    --rulari-referinta lucru/laborator/S171_A_t152 lucru/laborator/S173_A_t152_s1164 --iesire lucru/pachet_os/S171_A_t152_s1163_lung_fara_start
python -X utf8 unelte/pachet_os.py --fara-start --pasi 170000 --din-rulare lucru/laborator/S174_A_t304 \
    --rulari-referinta lucru/laborator/S174_A_t304 --iesire lucru/pachet_os/S174_A_t304_s1163_lung_fara_start
```

apoi `FORMAT.md`, `ferestre.bin`, `reteta.json` copiate neschimbate în dosarele `…_lung\`, plus `start_f32.kgr` din
pachetul vechi al aceleiași rulări (scriptul `lucru/cascada/S211_proba/s211.py`). Sumele:

```
S171_A_t152_s1163_lung:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
19f29fd9356143fb33be755b0ac4eba60160d41b9a7c3a11df9ebff102096085  ferestre.bin
7d91aca16cf86402b98485e6f08a97eb3cdc5b4b3fed3a88a23e512162c81cdc  reteta.json
3b2b7c896f09da0823e37f7d1f3daa4da11181513a7598c35a748a99e8d0bb91  start_f32.kgr

S174_A_t304_s1163_lung:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md
f9ac6868b6d90f6e5eb8ca22ad68b5650d4cb2dea2b92da845dde2443bc2853e  ferestre.bin
c7eaf895c71ec569740dea51258c783128416e14a29ce9a172762c0f4d69626d  reteta.json
e9b64f0c8f15619d73ac807a82d3001f78530a6851f20e45a7f9f48c0efdccf9  start_f32.kgr
```

Verificat, la ambele: `argumente` și `setari_model` = cele din `rezultat.json`; `faze.buget_secunde` 9.120 / 18.240,
`bucati_secunde` 3.648 / 7.296, `k_bucata` 4; **toate ferestrele pachetului vechi (1.575.912 / 2.995.440, începuturi și
grupe) sunt identice cu primele din cel nou**; numărătoarea pe grupe la pasul 50.496 / 96.007 = cea scrisă de rulare.
Pachetele vechi sunt neatinse și rămân bune. Ca la S195, `reteta.json` are `"start": null` și nu e editată de mână.
Dosarele `…_lung_fara_start\` sunt intermediare (nu se copiază).

Lista pentru `CYBERDATE`: `docs/integrare_kronos/LISTA_CYBERDATE_S211.md`.

## Pachetul K-C1, S219 (22 dec 2026): prima antrenare de conversație în OS

Pentru S218 (K-C1, C-205). Făcut de executant cu `unelte/pachet_os_amestec.py` (unealtă nouă; `pachet_os.py` și pachetele
vechi neatinse — sumele lui `S174_A_t304_s1163_lung` și `…_lung_fara_start` verificate din nou, la fel).

**Locul:** `lucru/pachet_os/S218_kc1_t304/` + șirul `lucru/bucati/w2conv_kc1_be12/`.

```
e0a4ecd228502baed39847f6beaed8dbdb9314e19d6a0c58b297ac84eaf8e224  FORMAT.md
db77b0f5050decd910f0eb1232ce2177b9bb3dd90166d3949ccf61faa9157a02  ferestre.bin
fb5501ecbe5f459ee9fa15edd1b21c098ac8f7dbfb2875e253eb8bd22533ef25  index.json
8541adb8ca6c2f22c62b1f71a051cd337ff6a2df8453e64d926ea07e4a453188  reteta.json
c014a83e623b1a9064b36d7488c8998ce8a762995bdf5a7bc16e6c13c484c31e  start_f32.kgr
```

Ce e nou față de pachetul 1.9 de noapte (`S174_A_t304_s1163_lung`):

1. **Șirul unic** `w2conv_kc1_be12`: cele 27 de bucăți W2 (aceleași nume `bucata_00000…00026.bin`, aceleași sume — legate
   tare, nu copiate) + bucata conversației S217 ca `bucata_00027.bin` (aceeași sumă `6ff1b2c7…1023`). Total
   **1.350.104.642** simboluri (W2 1.341.190.791 + conversație 8.913.851), `sha256_tot`
   `79ee50f0a294f52424d435e4b39a716126df6a296e0de97760eb9513a68dfec5`. Granița: simbolul **1.341.190.791**. Indexul
   (`index.json`, același în pachet și în dosarul șirului) are `inceput` pentru fiecare bucată și `sursa.surse` cu
   granițele; OS-ul îl ia din `SHA256SUMS`.
2. **Ferestrele:** aceleași 170.000 de pași × 2 × 12 = 4.080.000 ca la `…_lung`; **408.000 (exact 10,000 %)**, cu indicii
   aleși cu `random.Random(2219).sample`, au acum începuturi trase cu același generator (`randint`) în
   [1.341.190.791, 1.350.104.126], deci fereastra întreagă (context + K = 516) e în conversație. Grupa lor e a 8-a,
   `conversatie` (G = 8 în antet; la 1.9 G = 7). Celelalte 3.672.000 sunt identice cu `…_lung`, la aceleași poziții, și
   niciuna nu trece granița.
3. **Startul antrenat:** `start_f32.kgr` = modelul 1.9 de noapte (S214, `kgr-din-os/model_513_pas_117156.kgr`,
   `c014a83e…c31e`), copiat neschimbat; 148 de tensori, 12 × 768, aceleași nume și forme ca `start_f32.kgr` din S174.
   Nu are momentele AdamW (nici cel din S174 nu le are): AdamW și rata (încălzirea) pornesc de la zero.
4. **Pierderea** se socotește pe tot textul ferestrei, și în conversație (nu doar pe răspunsuri), ca la W2.
5. `reteta.json`: aceleași `argumente`, `setari_model`, `faze` (buget 18.240 s, bucăți 7.296 s, K 4), sămânța 1163; în plus
   `amestec_conversatie`, `sir`, `start` și `date.bucati` pe cele 28 de bucăți.

Lista pentru `CYBERDATE`: `docs/integrare_kronos/LISTA_CYBERDATE_S219.md`.

## Unde e codul

- `unelte/pachet_os.py` — face pachetul (importă `laborator_date`, `laborator_trepte`, `exporta_greutati`, neschimbate).
- `unelte/pachet_os_amestec.py` — S219: șirul unic din mai multe șiruri, ferestrele cu p % mutate, startul verificat;
  testul `teste/test_pachet_os_amestec.py`.
- `unelte/kgr1_in_model_pt.py` — model.pt ↔ KGR1 F32.
- `teste/test_pachet_os.py` — dus-întors bit cu bit, ferestrele = bucla reală pe 200 de pași (peste trecerea din faza pe
  bucăți), startul = pasul 0, rețeta = toate argumentele.
