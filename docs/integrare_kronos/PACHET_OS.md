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

## Unde e codul

- `unelte/pachet_os.py` — face pachetul (importă `laborator_date`, `laborator_trepte`, `exporta_greutati`, neschimbate).
- `unelte/kgr1_in_model_pt.py` — model.pt ↔ KGR1 F32.
- `teste/test_pachet_os.py` — dus-întors bit cu bit, ferestrele = bucla reală pe 200 de pași (peste trecerea din faza pe
  bucăți), startul = pasul 0, rețeta = toate argumentele.
