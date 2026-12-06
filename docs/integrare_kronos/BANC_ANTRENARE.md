# Bancul de antrenare #513 (S134) — aceiași pași în PyTorch și în OS

Scopul (Adrian, hub `DECIZII.md`, 24 nov 2026 14:15): o măsurătoare cinstită Windows/PyTorch ↔ OS-ul nostru, în
aceleași condiții — același model (#513), același lot, aceeași precizie, aceleași date, același număr de pași. Partea
Windows o face unealta `unelte/banc_antrenare.py` (S134). Fișa completează `FISA_ANTRENARE.md` (S133, antrenarea reală)
și `PAS_DE_AUR.md` (S132, un lot fix, procesor).

## Rețeta, pe scurt

| Ce | Cum | Unde se vede |
|---|---|---|
| modelul de pornire | **#513** (linia `w2_romana_r1`), `lucru/stocare/modele/experiment_513.pt`, SHA-256 `605c4084f0a5db12…` (întreg în `reteta.json`); 98.032.128 parametri; doar citit, niciun model salvat | `reteta.json` → `model` |
| datele | șirul de simboluri al **textului** liniei #513 (amestecul W2, `date/ws/amestec/antrenare.txt` codificat cu `date/ws/bpe_16384.json`), tăiat în bucăți: `lucru/bucati/w2_amestec_be12/` (27 bucăți int16 little-endian, 1.341.190.791 simboluri, SHA-256 al șirului `560863a976b8d36ab1515ce5121868f994f2e2959591525d0060c9e14fb5d4af`; `index.json` → `sursa` = `lucru/cache/simboluri_be12c6d88276d79d.pt`, cache-ul liniei #513) | `reteta.json` → `date` |
| ce lipsește față de antrenarea reală | la #513 lotul avea și 45 % conversație și 5 % hrană (`FISA_ANTRENARE.md` §2); aici doar textul, ca OS-ul să tragă exact aceleași ferestre | — |
| sămânța | **1134** | `--samanta` |
| cum se trag loturile | exact ca `DateBucati.lot`: `g = torch.Generator().manual_seed(1134)` (MT19937, pe procesor); la fiecare pas `pozitii = torch.randint(1.341.190.791 − context − 1, (lot,), generator=g)`; fereastra de la p: intrarea = `sir[p : p+context]`, ținta = `sir[p+1 : p+context+1]`; un lot nou la fiecare pas | `loturi.i64` = pozițiile [pași, lot], int64 little-endian, pe rânduri |
| pasul | `zero_grad` → înainte → `cross_entropy(logits.float(), ținte)` (media pe **toate** pozițiile) → înapoi → `clip_grad_norm_(1,0)` → `AdamW.step()`; **AdamW la fiecare lot, fără adunare de loturi** | `reteta.json` → `pas` |
| AdamW | lr 5e-5 (constantă, fără încălzire), beta 0,9 / 0,999, eps 1e-8, scăderea greutăților 0,1, fără amsgrad; verificat pe optimizatorul pe care îl face #513 însuși | `pas.optimizator_citit_din_model` |
| dropout | 0 (verificat) | — |
| precizia | `f32`, sau `bf16` = `torch.autocast(bfloat16)` în jurul trecerii înainte și al pierderii, exact ca la antrenarea reală (`ModelGPT._autocast`); greutățile, gradientele și AdamW rămân în F32 | `--precizie` |
| ce se măsoară | pe fiecare pas: pierderea (înainte de actualizare), norma gradientului (înainte de tăiere), ms (de la `zero_grad` până după `step`, cu `torch.cuda.synchronize()` la ambele capete pe placă; loturile sunt deja pe dispozitiv, tragerea lor nu intră în timp), simb/s = lot × context ÷ timp. Pasul 1 (încălzirea) separat; media pe pașii 2..N. Pe placă: `max_memory_allocated`, `max_memory_reserved` și maximul `nvidia-smi` | `rezultat.json` |
| paza plăcii | peste 7.000 MB sau 83 °C → varianta se oprește singură, cu „nu încape în 7 GB” (fără recalcul sau alte trucuri) | `rezultat.json` → `oprit` |

## Comenzile

Fiecare variantă scrie într-un dosar nou (unealta refuză un dosar care există).

    # procesor (proba)
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cpu --lot 2 512 --pasi 3 --precizie f32 --iesire <dosar>
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cpu --lot 2 512 --pasi 3 --precizie bf16 --iesire <dosar>

    # placa (partea B, doar după „da”-ul lui Adrian), în ordinea asta:
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cuda --lot 2 512  --pasi 20 --precizie f32  --iesire lucru/banc_antrenare/v1_2x512_f32
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cuda --lot 2 512  --pasi 20 --precizie bf16 --iesire lucru/banc_antrenare/v2_2x512_bf16
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cuda --lot 12 512 --pasi 20 --precizie bf16 --iesire lucru/banc_antrenare/v3_12x512_bf16
    .venv/Scripts/python -X utf8 unelte/banc_antrenare.py --dispozitiv cuda --lot 12 512 --pasi 20 --precizie f32  --iesire lucru/banc_antrenare/v4_12x512_f32

Pentru OS: aceleași poziții din `loturi.i64` (sau aceeași sămânță prin `antrenare date … --lot`), aceleași greutăți de
pornire (#513), același pas. Fiind aceleași loturi, se compară și pierderea pas cu pas, nu doar viteza.

## Tabelul (Windows / PyTorch, RTX 3070 Ti 8 GB) — de completat la partea B

| # | lot × context | precizie | ms/pas (2..20) | simb/s (2..20) | pierderea pas 1 | pas 10 | pas 20 | memoria plăcii (alocat max / nvidia-smi max) |
|---|---|---|---|---|---|---|---|---|
| 1 | 2 × 512 | F32 | | | | | | |
| 2 | 2 × 512 | bf16 | | | | | | |
| 3 | 12 × 512 | bf16 | | | | | | |
| 4 | 12 × 512 | F32 | | | | | | |

## Proba pe procesor (24 nov 2026, partea A — doar ca să se vadă că merge)

Procesorul workstation-ului, PyTorch 2.14.1+cu132, 18 fire, `CUDA_VISIBLE_DEVICES=-1`, 3 pași, lot 2 × 512.

| precizie | pas | pierderea | norma gradientului | ms | simb/s |
|---|---|---|---|---|---|
| F32 | 1 | 1,067867 | 3,690 | 1.859,8 | 550,6 |
| F32 | 2 | 0,595912 | 3,586 | 1.596,9 | 641,2 |
| F32 | 3 | 1,426418 | 4,588 | 1.639,6 | 624,5 |
| F32 | media 2..3 | | | **1.618,3** | **632,9** |
| bf16 | 1 | 1,067842 | 3,690 | 5.148,4 | 198,9 |
| bf16 | 2 | 0,596395 | 3,586 | 4.823,5 | 212,3 |
| bf16 | 3 | 1,426466 | 4,586 | 4.896,1 | 209,1 |
| bf16 | media 2..3 | | | **4.859,8** | **210,7** |

- Pozițiile loturilor (`loturi.i64`, 3 × 2) au SHA-256 `c156e1cc9fb12878…`, aceleași în ambele rulări.
- bf16 față de F32 la pasul 1: 1,067842 vs 1,067867 (0,002 %). Pe procesor bf16 e de ~3 ori mai lent (procesorul n-are
  calcul bf16 nativ) — cifra de viteză care contează e cea de pe placă.
- **Pierderea ~1,07, nu „3–4”:** modelul e încărcat bine (ar fi fost ~9,70 = ln 16.384 dacă nu), dar amestecul W2 are
  multe povești TinyStories în engleză, pe care #513 le știe foarte bine (ambele ferestre ale pasului 1 sunt TinyStories).
  Pe 32 de ferestre la sorți (sămânța 777, fără antrenare) pierderea medie e 1,66, între 0,75 și 3,29.

## Al doilea tabel: laboratorul treptelor S135 (25 nov 2026, RTX 3070 Ti 8 GB, câte 60 de minute de la zero)

Aceeași rețea ca #513 (98.032.128 parametri), sămânța 1163, doar textul W2 (`lucru/bucati/w2_amestec_be12`), lot 12 × 512 ×
adunare 8 = 49.152 simboluri pe pas, AdamW, bf16, rata de vârf 6e-4 (încălzire 3 min, răcire minutele 45–60).
Unealta: `unelte/laborator_trepte.py`; rezultatele în `lucru/laborator/S135_<rețetă>/rezultat.json`.

| rețetă | minute bucăți / simboluri | simboluri văzute | pași | română curat | `examen_bpb` | R1 instrucțiuni | memoria maximă (nvidia-smi) | verdict |
|---|---|---|---|---|---|---|---|---|
| (0) rețeta de azi | 0 / 60 | 140.820.480 | 2.865 | **1,5343** | 0,5394 | 42,07 | 5.952 MB, 65 °C | baza (validă: < 2,0) |
| (1) bucăți K = 4 | 40 / 20 | 338.903.040 | 6.895 (5.940 + 955) | **1,5538** | 0,5144 | 60,12 | 6.018 MB, 65 °C | **PIERDE** (+0,0195 ≥ +0,010) |
| (H) harta (S137) | 0 / 60 (harta din min 5) | 139.542.528 | 2.839 (2.602 cu harta) | **1,5085** | 0,5485 | 43,33 | 6.005 MB, 65 °C | **CÂȘTIG STRÂMB** (română −0,0258, dar `examen_bpb` +0,0091 > +0,005) — nu e câștig |
| (P) portarul (S139) | 0 / 60 (portar la straturile 2, 4, …, 12, capacitate 50 %) | 149.520.384 | 3.042 | **1,5286** | 0,5426 | 26,44 | 5.997 MB, 65 °C | **LA FEL** (română −0,0057, între 1,5243 și 1,5443); viteza min 5–45 **41.527 simb/s = 1,062×** (0) 39.115 → „și mai rapid” |
| (0′) zgomotul (S138, sămânța 1164) | 0 / 60 | 141.557.760 | 2.880 | **1,5314** | 0,5412 | 28,62 | 6.001 MB, 63 °C | z = **0,0029** la română, 0,0018 la `examen_bpb` (< 0,010) → **„pragul e peste zgomot”**; viteza min 5–45 39.323 simb/s (1,005× (0)) |
| (2) piesele ieftine (S138: ReLU² + fără deplasări + RMS cu γ; `--memorie-max-gb 6.3`) | 0 / 60 | 124.600.320 | 2.535 | **1,5493** | 0,5456 | 39,42 | 6.949 MB, 62 °C | **PIERDE** (română +0,0150 ≥ +0,010; z (0′) = 0,0029); viteza min 5–45 **34.611 simb/s = 0,885×** (0) → și ~11,5 % mai puțini pași (30 nov 08:30 nu încăpuse în 5,9 GB; rulată 11:36–12:42 cu 6,3 GB) |
| (3) + fără γ (S138; `--memorie-max-gb 6.3`) | 0 / 55 (oprită) | 115.556.352 | 2.351 | — | — | — | **7.099 MB**, 61 °C | **NEVALIDĂ, fără verdict:** oprită de paza uneltei la minutul 55,0 (nvidia-smi 7.099 MB > 7.000 MB; PyTorch rezervat maxim tot 6.166 MB), fără examene; eroarea pe drum ~2,17–2,20 la min 55 (fără NaN); viteza min 5–45 35.024 simb/s = 0,895× (0) |
| (3) refăcută (S138, identic; `S138_3b`) | 0 / 60 | 125.485.056 | 2.553 | **1,5522** | 0,5478 | 40,23 | 6.833 MB, 62 °C | **PIERDE** (română +0,0179 ≥ +0,010; cu 0,0029 mai slabă decât (2) = cât zgomotul (0′)); viteza min 5–45 **34.859 simb/s = 0,891×** (0); validă (60 min întregi, fără NaN, SHA 21/21); rulată 14:49–15:55 |
| (Q3) 8 biți: înainte + dX + dW (S144; înmulțirile Linear din straturi pe întregi de 8 biți) | 0 / **după pași** (154,8 min) | 140.820.480 | 2.865 | **1,5314** | 0,5400 | 35,63 | 5.856 MB, 63 °C | **TRECE** poarta P-II (română −0,0029 ≤ 1,5443; `examen_bpb` +0,0006 ≤ 0,5444; z (0′) = 0,0029 → „la fel”); durata 2,58× (0) — rotunjirea imitată în PyTorch, nu viteza reală; examenele pe **procesor** (pe placă cuBLAS refuză `_int_mm` la 258 simboluri); validă (2.865 pași, fără NaN, SHA 21/21); rulată 30 nov 18:33–21:08 |
| (0)-15 proba scurtă (S146 R0; `laborator_reteta.py --minute 15 --fara-r1`, curba pe felie 4,24 / 2,57 / 2,32 / 2,12 la min 0 / 5 / 10 / 15) | 0 / 15 | 35.045.376 | 713 | **2,1190** | 0,8423 | — | 6.079 MB, 63 °C | la 08:05 NEVALIDĂ după pragul „sub 2,0”; după pragul corectat pentru 15 min (`reteta_r0_r1_15`: sub 2,5 + curba scade) **validă = baza R0/R1**; fără NaN, SHA 21/21; rulată 1 dec 07:29–07:45 |
| (1)-15 bucăți K = 4, proba scurtă (S146 R0; `laborator_trepte.py --reteta 1 --minute 15 --minute-bucati 10 --incalzire-minute 0.75 --racire-minute 3.75 --fara-r1`) | 10 / 5 | 86.802.432 | 1.766 (1.525 + 241) | **1,9834** | 0,7115 | — | 6.058 MB, 64 °C | **R0 PICĂ:** (1)-15 e cu **0,1356 mai BUNĂ** decât (0)-15 (trebuia mai rea cu ≥ 0,005, ca la 60 min unde (1) pierde +0,0195) → proba de 15 min NU ordonează ca cea de 60; R1 nerulat; validă (< 2,5, fără NaN, SHA 21/21); rulată 1 dec 08:31–08:46 |
| (1) a2-6 (S147 T40; `laborator_reteta.py --minute 40 --adunare 2 --rata 6e-4 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,38 / 2,12 / 1,93 / 1,82 / 1,75 / 1,70 / 1,63 / 1,57 la min 0 / 5 / … / 40) | 0 / 40 | 90.378.240 | 7.355 | **1,5714** (felia, min 40) | — | — | 5.980 MB, 63 °C | **n-atinge ținta** (1,5714 > 1,5343); față de baza-40 **−0,0679 → mai bună** (≤ 1,6093); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA la final); rulată 1 dec 14:57–15:37 |
| (2) a4-6 (S147 T40; `laborator_reteta.py --minute 40 --adunare 4 --rata 6e-4 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,43 / 2,16 / 1,99 / 1,85 / 1,78 / 1,72 / 1,64 / 1,59 la min 0 / 5 / … / 40) | 0 / 40 | 92.504.064 | 3.764 | **1,5918** (felia, min 40) | — | — | 6.001 MB, 63 °C | **n-atinge ținta** (1,5918 > 1,5343); față de baza-40 **−0,0475 → mai bună** (≤ 1,6093); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA la final); rulată 1 dec 15:59–16:40 |
| (3) baza-40 (S147 T40; `laborator_reteta.py --minute 40 --adunare 8 --rata 6e-4 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,54 / 2,27 / 2,08 / 1,96 / 1,84 / 1,77 / 1,69 / 1,64 la min 0 / 5 / … / 40) | 0 / 40 | 94.322.688 | 1.919 | **1,6393** (felia, min 40) | — | — | 5.999 MB, 64 °C | **n-atinge ținta** (1,6393 > 1,5343); martorul T40 (pragul „mai bună” = 1,6093); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA la final); rulată 1 dec 16:59–17:40 |
| (4) a2-3 (S147 T40; `laborator_reteta.py --minute 40 --adunare 2 --rata 3e-4 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,42 / 2,14 / 1,96 / 1,85 / 1,77 / 1,71 / 1,64 / 1,59 la min 0 / 5 / … / 40) | 0 / 40 | 90.537.984 | 7.368 | **1,5932** (felia, min 40) | — | — | 5.960 MB, 63 °C | **n-atinge ținta** (1,5932 > 1,5343); față de baza-40 **−0,0461 → mai bună** (≤ 1,6093); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA la final); rulată 1 dec 18:59–19:39 |
| (5) a1-3 (S147 T40; `laborator_reteta.py --minute 40 --adunare 1 --rata 3e-4 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,39 / 2,11 / 1,92 / 1,83 / 1,76 / 1,71 / 1,63 / 1,57 la min 0 / 5 / … / 40) | 0 / 40 | 86.618.112 | 14.098 | **1,5730** (felia, min 40) | — | — | 5.572 MB, 63 °C | **n-atinge ținta** (1,5730 > 1,5343); față de baza-40 **−0,0663 → mai bună** (≤ 1,6093); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA la final); rulată 1 dec 19:59–20:40 |
| (6) scurt-40 (S147 T40; `laborator_trepte.py --reteta 1 --minute 40 --minute-bucati 16 --incalzire-minute 2 --racire-minute 10 --fara-r1`, CU examene, fără curbă) | 16 / 24 | 173.309.952 | 3.526 (2.379 + 1.147) | **1,5649** (examenul de română) | 0,5404 | — | 6.044 MB, 63 °C | **n-atinge ținta** (1,5649 > 1,5343, +0,0306); față de baza-40 **−0,0744 → mai bună** (≤ 1,6093) — cea mai bună din T40; validă (fără NaN, < 83 °C, SHA 21/21 înainte = după; fără curbă → regula curbei nu se aplică); rulată 1 dec 20:59–21:40 |
| (1) t50-scurt40 (S148, **buget 50 min**; `laborator_trepte.py --reteta 1 --minute 50 --minute-bucati 20 --incalzire-minute 2.5 --racire-minute 12.5 --fara-r1`, CU examene, fără curbă) | 20 / 30 | 218.923.008 | 4.454 (3.020 + 1.434) | **1,5198** (examenul de română) | 0,5201 | — | 6.046 MB, 63 °C | **candidat „R = 1,2”** (1,5198 ≤ 1,5343, −0,0145) — confirmarea cu sămânța 1164 o pune supraveghetorul; buget 50 min, nu se compară cu rândurile de 40; validă (fără NaN, < 83 °C, SHA 21/21 înainte = după); rulată 1 dec 23:23–2 dec 00:14 |
| (1) comb-40 (S149, buget 40 min; `laborator_trepte.py --reteta 1 --k 4 --minute 40 --minute-bucati 16 --incalzire-minute 2 --racire-minute 10 --adunare 2 --rata 6e-4 --fara-r1`, CU examene, fără curbă) | 16 / 24 | 159.559.680 | 12.985 (8.564 + 4.421) | **1,5379** (examenul de română) | 0,5303 | — | 6.045 MB, 63 °C | **„la fel”** față de (6) scurt-40 (1,5649): −0,0270, pragul „ajută” cerea ≤ 1,5349; **n-atinge ținta** (1,5379 > 1,5343, +0,0036); validă (fără NaN, < 83 °C; SHA la final); rulată 2 dec 01:12–01:52 |
| (2) conf-t50-scurt40 (S149, **buget 50 min**, **sămânța 1164**; `laborator_trepte.py --reteta 1 --minute 50 --minute-bucati 20 --incalzire-minute 2.5 --racire-minute 12.5 --fara-r1 --samanta 1164`, CU examene, fără curbă) | 20 / 30 | 216.711.168 | 4.409 (2.976 + 1.433) | **1,5217** (examenul de română) | 0,5188 | — | 6.045 MB, 63 °C | **„R = 1,2 confirmat”** (1,5217 ≤ 1,5343 și 0,5188 ≤ 0,5444); față de S148 t50 (sămânța 1163, 1,5198) diferența e +0,0019 (cât zgomotul (0′) 0,0029); buget 50 min, nu se compară cu rândurile de 40; validă (fără NaN, < 83 °C, SHA 21/21 înainte = după); rulată 2 dec 01:59–02:50 |
| (1) r2-beta2 (S150, buget 40 min; `laborator_reteta.py --minute 40 --adunare 2 --rata 6e-4 --beta2 0.95 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,37 / 2,11 / 1,94 / 1,84 / 1,78 / 1,74 / 1,65 / 1,59 la min 0 / 5 / … / 40) | 0 / 40 | 90.759.168 | 7.386 | **1,5899** (felia, min 40) | — | — | 5.967 MB, 62 °C | **„la fel”** față de (1) a2-6 (1,5714): +0,0185 (între 1,5414 și 1,6014); **n-atinge ținta** (1,5899 > 1,5343); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA 21/21 înainte = după); rulată 2 dec 03:42–04:22 |
| (2) r2-scadere (S150, buget 40 min; `laborator_reteta.py --minute 40 --adunare 2 --rata 6e-4 --scadere 0.05 --fara-r1 --fara-examene`, curba pe felie 4,24 / 2,38 / 2,12 / 1,95 / 1,82 / 1,75 / 1,70 / 1,63 / 1,57 la min 0 / 5 / … / 40) | 0 / 40 | 90.808.320 | 7.390 | **1,5721** (felia, min 40) | — | — | 5.965 MB, 62 °C | **„la fel”** față de (1) a2-6 (1,5714): +0,0007 (între 1,5414 și 1,6014); **n-atinge ținta** (1,5721 > 1,5343); validă (curba scade la fiecare măsurare, fără NaN, < 83 °C; SHA 21/21 înainte = după); rulată 2 dec 04:29–05:10 |
| (1) comb-45 (S151, **buget 45 min**; `laborator_trepte.py --reteta 1 --k 4 --minute 45 --minute-bucati 18 --incalzire-minute 2.25 --racire-minute 11.25 --adunare 2 --rata 6e-4 --fara-r1`, sămânța 1163, CU examene, fără curbă) | 18 / 27 | 180.301.824 | 14.673 (9.685 + 4.988) | **1,5150** (examenul de română) | 0,5183 | — | 6.041 MB, 63 °C | **„candidat R ≈ 1,33 (45 min)”** (1,5150 ≤ 1,5343, −0,0193) — confirmarea cu sămânța 1164 (conf-comb-45) urmează; buget 45 min, nu se compară cu rândurile de 40 sau 50; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 2 dec 21:17–22:02 |
| (2) conf-comb-45 (S151, **buget 45 min**, **sămânța 1164**; `laborator_trepte.py --reteta 1 --k 4 --minute 45 --minute-bucati 18 --incalzire-minute 2.25 --racire-minute 11.25 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1164`, CU examene, fără curbă) | 18 / 27 | 180.473.856 | 14.687 (9.692 + 4.995) | **1,5157** (examenul de română) | 0,5191 | — | 6.038 MB, 64 °C | **„R ≈ 1,33 confirmat (45 min în loc de 60)”** (1,5157 ≤ 1,5343 și 0,5191 ≤ 0,5444); față de (1) comb-45 (sămânța 1163, 1,5150) diferența e +0,0007 (sub zgomotul (0′) 0,0029); buget 45 min, nu se compară cu rândurile de 40 sau 50; validă (fără NaN, < 83 °C, SHA 21/21 înainte = după); rulată 2 dec 23:29–3 dec 00:14 |
| (1) comb-42 (S154, **buget 42 min**; `laborator_trepte.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1`, sămânța 1163, CU examene, fără curbă) | 16,8 / 25,2 | 164.757.504 | 13.408 (8.763 + 4.645) | **1,5297** (examenul de română) | 0,5252 | — | 6.038 MB, 64 °C | **„candidat R ≈ 1,43 (42 min)”** (1,5297 ≤ 1,5343, −0,0046) — confirmarea cu sămânța 1164 (conf-comb-42) urmează; buget 42 min, nu se compară cu rândurile de 40, 45 sau 50; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 3 dec 02:42–03:24 |
| (2) conf-comb-42 (S154, **buget 42 min**, **sămânța 1164**; `laborator_trepte.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1164`, CU examene, fără curbă) | 16,8 / 25,2 | 169.562.112 | 13.799 (9.158 + 4.641) | **1,5267** (examenul de română) | 0,5250 | — | 6.022 MB, 64 °C | **„R ≈ 1,43 confirmat (42 min în loc de 60)”** (1,5267 ≤ 1,5343 și 0,5250 ≤ 0,5444); față de (1) comb-42 (sămânța 1163, 1,5297) diferența e −0,0030 (cât zgomotul (0′) 0,0029); buget 42 min, nu se compară cu rândurile de 40, 45 sau 50; validă (fără NaN, < 83 °C, SHA 21/21 înainte = după); rulată 3 dec 04:28–05:11 |
| m0 (S157 D1, **buget 42 min**, amestecul natural pe grupe; `laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --amestec en=0.410300,wiki=0.117085,web=0.109524,carti=0.029502,ro_alt=0.078617,cod=0.174698,numere=0.080274`, CU examene) | 16,8 / 25,2 | 169.660.416 | 13.807 (9.153 + 4.654) | **1,5291** (examenul de română) | 0,5260 | — | 6.021 MB, 64 °C | **„m0 în bandă”** (\|1,5291 − 1,5282\| = 0,0009 ≤ 0,010 și \|0,5260 − 0,5251\| = 0,0009 ≤ 0,005); martori cod 1,0941 / numere 0,5836 / fabule 0,1201 / europarl 1,0266; buget 42 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 00:43–01:25 |
| A (S157 D1, **buget 42 min**, ½ din ro_alt → ⅓ wiki / web / cărți; `laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274`, CU examene) | 16,8 / 25,2 | 166.883.328 | 13.581 (8.937 + 4.644) | **1,5073** (examenul de română) | 0,5271 | — | 6.013 MB, 64 °C | **„ajută”** (1,5073 ≤ 1,5182; 0,5271 ≤ 0,5444; cod 1,0963 ≤ 1,1302; numere 0,5874 ≤ 0,6156); costul la fabule 0,1455 (+0,0254 față de m0) ≤ 0,1700 → nu „cu cost”; europarl 1,1290; buget 42 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 01:29–02:11 |
| C (S157 D1, **buget 42 min**, aceleași totaluri, engleza simplă devreme și româna târziu; `laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --amestec en=0.462132,wiki=0.099808,web=0.092246,carti=0.012225,ro_alt=0.078617,cod=0.174698,numere=0.080274 --amestec-2 en=0.310299,wiki=0.150419,web=0.142857,carti=0.062836,ro_alt=0.078617,cod=0.174698,numere=0.080274 --minut-schimb 16.8`, CU examene) | 16,8 / 25,2 | 169.070.592 | 13.759 (9.115 + 4.644) | **1,4869** (examenul de română) | 0,5394 | — | 6.021 MB, 64 °C | **„ajută”** (1,4869 ≤ 1,5182; 0,5394 ≤ 0,5444; cod 1,0877 ≤ 1,1302; numere 0,5854 ≤ 0,6156); fabule 0,1200 / europarl 1,0189; totalurile trase = `p` ± 0,08 puncte (sub ± 0,5); buget 42 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 02:29–03:12 |
| B (S157 D1, **buget 42 min**, en − 5 puncte → ⅓ wiki / web / cărți; `laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --amestec en=0.360300,wiki=0.133752,web=0.126190,carti=0.046169,ro_alt=0.078617,cod=0.174698,numere=0.080274`, CU examene) | 16,8 / 25,2 | 168.284.160 | 13.695 (9.061 + 4.634) | **1,5006** (examenul de română) | 0,5393 | — | 6.021 MB, 64 °C | **„ajută”** (1,5006 ≤ 1,5182; 0,5393 ≤ 0,5444; cod 1,0972 ≤ 1,1302; numere 0,5878 ≤ 0,6156); fabule 0,1208 / europarl 1,0250; buget 42 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 03:29–04:12 |
| A + C (S158 D2, **buget 42 min**, A aplicat peste ambele faze ale lui C; `laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --amestec en=0.462132,wiki=0.112911,web=0.105349,carti=0.025327,ro_alt=0.039309,cod=0.174698,numere=0.080274 --amestec-2 en=0.310299,wiki=0.163522,web=0.155960,carti=0.075938,ro_alt=0.039309,cod=0.174698,numere=0.080274 --minut-schimb 16.8`, CU examene) | 16,8 / 25,2 | 167.251.968 | 13.611 (8.954 + 4.657) | **1,4706** (examenul de română) | 0,5403 | — | 6.031 MB, 64 °C | **„ajută”** (1,4706 ≤ 1,5182; 0,5403 ≤ 0,5444; cod 1,0916 ≤ 1,1302; numere 0,5869 ≤ 0,6156); fabule 0,1461 ≤ 0,1700 → nu „cu cost”; europarl 1,1151; bate C (1,4869) cu 0,0163 ≥ 0,003 → cea mai bună; totalurile trase = ponderile A ± 0,09 puncte; buget 42 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 19:10–19:52 |
| A + C la 38 (S158 D2 (2), **buget 38 min**, programul scalat; aceeași comandă ca (1) cu `--minute 38 --minute-bucati 15.2 --incalzire-minute 1.9 --racire-minute 9.5 --minut-schimb 15.2`, sămânța 1163, CU examene) | 15,2 / 22,8 | 152.948.736 | 12.447 (8.242 + 4.205) | **1,4879** (examenul de română) | **0,5480** | — | 6.022 MB, 64 °C | **NU atinge ținta la 38**: română 1,4879 ≤ 1,5343 ✓, dar `examen_bpb` 0,5480 > 0,5444 ✗ (cod 1,1093 ≤ 1,1302 ✓; numere 0,5925 ≤ 0,6156 ✓); fabule 0,1517; europarl 1,1272; fără (3); totalurile trase = media fazelor ± 0,09 puncte; buget 38 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 4 dec 19:59–20:38 |
| A + C la 40 (S159 D3 (1), **buget 40 min**, programul scalat; aceeași comandă ca S158 (1) cu `--minute 40 --minute-bucati 16.0 --incalzire-minute 2.0 --racire-minute 10.0 --minut-schimb 16.0`, sămânța 1163, CU examene) | 16,0 / 24,0 | 159.129.600 | 12.950 (8.529 + 4.421) | **1,4802** (examenul de română) | **0,5466** | — | 6.013 MB, 64 °C | **NU atinge ținta la 40**: română 1,4802 ≤ 1,5343 ✓, dar `examen_bpb` 0,5466 > 0,5444 ✗ (cod 1,0988 ≤ 1,1302 ✓; numere 0,5901 ≤ 0,6156 ✓); fabule 0,1495; europarl 1,1190; fără (2) confirmare; totalurile trase = media fazelor ± 0,1 puncte; buget 40 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 5 dec 01:39–02:20 |
| A la 40 (S160 D4 (1), **buget 40 min**, A singură, programul scalat; comanda S157 A cu `--minute 40 --minute-bucati 16.0 --incalzire-minute 2.0 --racire-minute 10.0`, sămânța 1163, CU examene) | 16,0 / 24,0 | 158.724.096 | 12.917 (8.490 + 4.427) | **1,5171** (examenul de română) | **0,5310** | — | 6.052 MB, 64 °C | **„atinge ținta la 40”**: română 1,5171 ≤ 1,5343 ✓; `examen_bpb` 0,5310 ≤ 0,5444 ✓; cod 1,1039 ≤ 1,1302 ✓; numere 0,5919 ≤ 0,6156 ✓; fabule 0,1497 ≤ 0,1700 → nu „cu cost”; europarl 1,1326; → (2) confirmarea cu sămânța 1164 urmează; totalurile trase = ponderile A ± 0,05 puncte; buget 40 min; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 5 dec 19:10–19:50 |
| A la 40, confirmarea (S160 D4 (2), **buget 40 min**, A singură, comanda de la (1) cu sămânța 1164, CU examene) | 16,0 / 24,0 | 158.908.416 | 12.932 (8.505 + 4.427) | **1,5136** (examenul de română) | **0,5308** | — | 6.044 MB, 64 °C | **atinge ținta → „D = 42 ÷ 40 = 1,05, confirmat”** (P = 1,5 cu rețeta și amestecul A): română 1,5136 ≤ 1,5343 ✓; `examen_bpb` 0,5308 ≤ 0,5444 ✓; cod 1,1030 ≤ 1,1302 ✓; numere 0,5884 ≤ 0,6156 ✓; fabule 0,1481 ≤ 0,1700 → nu „cu cost”; europarl 1,1385; → (3) A la 38 urmează; totalurile trase = ponderile A ± 0,05 puncte; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 5 dec 20:00–20:40 |
| A la 38 (S160 D4 (3), **buget 38 min**, A singură, comanda de la (1) cu `--minute 38 --minute-bucati 15.2 --incalzire-minute 1.9 --racire-minute 9.5`, sămânța 1163, CU examene) | 15,2 / 22,8 | 151.523.328 | 12.331 (8.128 + 4.203) | **1,5281** (examenul de română) | **0,5359** | — | 6.098 MB, 64 °C | **„atinge ținta la 38”**: română 1,5281 ≤ 1,5343 ✓; `examen_bpb` 0,5359 ≤ 0,5444 ✓; cod 1,1110 ≤ 1,1302 ✓; numere 0,5949 ≤ 0,6156 ✓; fabule 0,1531 ≤ 0,1700 → nu „cu cost”; europarl 1,1440; → (4) confirmarea la 38 urmează; totalurile trase = ponderile A ± 0,05 puncte; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 5 dec 21:00–21:38 |
| A la 38, confirmarea (S160 D4 (4), **buget 38 min**, A singură, comanda de la (3) cu sămânța 1164, CU examene) | 15,2 / 22,8 | 154.030.080 | 12.535 (8.307 + 4.228) | **1,5218** (examenul de română) | **0,5336** | — | 6.061 MB, 64 °C | **atinge ținta → „D = 42 ÷ 38 ≈ 1,105, confirmat”** (P = 60 ÷ 38 ≈ 1,58 cu rețeta și amestecul A): română 1,5218 ≤ 1,5343 ✓; `examen_bpb` 0,5336 ≤ 0,5444 ✓; cod 1,1139 ≤ 1,1302 ✓; numere 0,5927 ≤ 0,6156 ✓; fabule 0,1508 ≤ 0,1700 → nu „cu cost”; europarl 1,1439; treapta de 36 nu se rulează (decide supraveghetorul); totalurile trase = ponderile A ± 0,09 puncte; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 5 dec 22:00–22:38 |
| A la 36 (S163 D5 (1), **buget 36 min**, A singură, comanda de la S160 (1) cu `--minute 36 --minute-bucati 14.4 --incalzire-minute 1.8 --racire-minute 9.0`, sămânța 1163, CU examene) | 14,4 / 21,6 | 145.674.240 | 11.855 (7.852 + 4.003) | **1,5344** (1,534365, examenul de română) | **0,5395** | — | 6.072 MB, 65 °C | **NU atinge ținta → „scara D închisă la 38 min (D ≈ 1,105)”**: română 1,534365 > 1,5343 ✗ (cu 0,00007); `examen_bpb` 0,5395 ≤ 0,5444 ✓; cod **1,1337 > 1,1302 ✗**; numere 0,5989 ≤ 0,6156 ✓; fabule 0,1534 ≤ 0,1700 → nu „cu cost”; europarl 1,1525; confirmarea (2) nu se rulează; totalurile trase = ponderile A ± 0,09 puncte; validă (fără NaN, < 83 °C, SHA 21/21 identic după rulare); rulată 6 dec 00:38–01:14 |
| A la 38, răcirea pe 20 % (S167 L1 (1), **buget 38 min**, comanda S160 (3) cu `--racire-minute 7.6` în loc de 9.5, sămânța 1163, CU examene) | 15,2 / 22,8 | 153.759.744 | 12.513 (8.286 + 4.227) | **1,5229** (examenul de română) | **0,5346** | — | 6.061 MB, 64 °C | **„la fel (în zgomot)” → „L1 închis pentru Kronos (rețeta e deja WSD)”**: română 1,5229 > 1,5221 (nu „ajută”), < 1,5341 (nu „strică”); față de S160 (3) −0,0052; `examen_bpb` 0,5346 ≤ 0,5444 ✓; cod 1,1091 ≤ 1,1302 ✓; numere 0,5950 ≤ 0,6156 ✓; fabule 0,1523 ≤ 0,1700 ✓; europarl 1,1380; confirmarea (2) nu se rulează; validă (fără NaN, < 83 °C, SHA 21/21 identic, pași 12.513 ≥ 11.961); rulată 6 dec 22:08–22:47 |

- Judecătorul (româna curată) dă PIERDE; martorul `examen_bpb` și R1 sunt mai bune la (1) (−0,025, +18 puncte), dar nu
  decid. Pre-înregistrarea: `docs/preinregistrari/2026-11-25_laborator_trepte_k4.md`.
- (H) (S137, unealta `unelte/laborator_harta.py`, ieșirea `lucru/laborator/S137_H/`): ferestre trase pe sferturi după `ref`
  #513 (ușor → greu) 22,7 / 23,8 / 25,7 / 27,7 %. Pre-înregistrarea: `docs/preinregistrari/2026-11-25_laborator_harta.md`.
- (P) (S139, unealta `unelte/laborator_portar.py`, modulul `module/model_portar.py`, ieșirea `lucru/laborator/S139_P/`):
  examenele în modul cauzal (`sigmoid(r) > 0,5`); partea aleasă la română 38,9 % (validă: 35–65 %), potrivirea cu top-k
  88–89 %. Informativ top-k (nu decide): română 1,5229, `examen_bpb` 0,5370. Pre-înregistrarea:
  `docs/preinregistrari/2026-11-25_laborator_portar.md`.
- (Q3) (S144, unealta `unelte/laborator_q8.py`, modulul `module/model_q8.py`, ieșirea `lucru/laborator/S144_Q3/`): același
  program al ratei ca (0), dar după pași (încălzire 0–143, răcire 2.148–2.865). Examenele cu `unelte/examene_q8.py`.
  Oracolul pentru OS (primii 10 pași Q3, lot 2, F32, procesor, din #513): `docs/integrare_kronos/oracol_q8/`.
  Pre-înregistrarea: `docs/preinregistrari/2026-11-29_laborator_q8.md`.

## S140 — F32 vs bf16, 300 de pași (26 nov 2026, procesor, aceleași loturi)

Din #513, `unelte/banc_antrenare.py` neschimbată, `--dispozitiv cpu --lot 2 512 --pasi 300 --samanta 1134`, o dată
`--precizie f32` și o dată `--precizie bf16` (autocast bf16 la trecerea înainte și la pierdere; greutățile, gradientele și
AdamW în F32). AdamW lr 5e-5 constantă, tăierea 1,0. Loturile identice: SHA-256 `loturi.i64` = `82023c5d…3737` la amândouă.
Ieșirile: `lucru/banc/S140_f32/`, `lucru/banc/S140_bf16/` (`rezultat.json` cu toți pașii). Norma = înainte de tăiere.

| pas | pierdere F32 | pierdere bf16 | bf16 − F32 | relativ | norma gradient F32 | norma bf16 | ms/pas F32 | ms/pas bf16 |
|---|---|---|---|---|---|---|---|---|
| 1 | 1,067867 | 1,067842 | −2,43e-5 | 0,002 % | 3,690 | 3,690 | 1.428 | 2.872 |
| 10 | 1,136150 | 1,135774 | −3,76e-4 | 0,033 % | 3,899 | 3,888 | 1.284 | 2.661 |
| 50 | 2,266573 | 2,267512 | +9,39e-4 | 0,041 % | 4,909 | 4,902 | 1.339 | 2.915 |
| 100 | 1,625381 | 1,626824 | +1,44e-3 | 0,089 % | 4,766 | 4,794 | 1.335 | 2.659 |
| 200 | 2,206031 | 2,207622 | +1,59e-3 | 0,072 % | 4,978 | 4,986 | 1.310 | 2.678 |
| 300 | 0,894853 | 0,897521 | +2,67e-3 | 0,298 % | 3,593 | 3,609 | 1.275 | 2.646 |

- **Diferența maximă pe pașii 1–300: 5,11e-2 la pasul 291** (F32 1,2271, bf16 1,1760; 4,16 %). Maximul pe bucăți:
  1–50 1,42e-3 (pas 21) · 51–100 5,69e-3 (93) · 101–150 7,79e-3 (101) · 151–200 8,40e-3 (181) · 201–250 3,55e-2 (208) ·
  251–300 5,11e-2 (291). Pași cu |bf16 − F32| > 1e-3: 123 din 300; > 7,2e-3: 12 din 300 (toți după pasul 100).
- Media |bf16 − F32|: pașii 1–50 4,55e-4 · 101–150 1,20e-3 · 251–300 3,73e-3 · 1–300 1,93e-3.
- Media pierderii pe 251–300: F32 1,66611, bf16 1,66466 (−0,087 %). Pe 1–300: 1,67876 / 1,67884.
- Norma gradientului: la cei 6 pași diferă cu 0,01–0,57 %, dar la 40 din 300 de pași cu > 1 % (cel mai mult la pasul 275:
  5,09 vs 10,84). Tăierea la 1,0 face pasul AdamW mai puțin sensibil la normă decât arată cifra.
- ms/pas (media pașilor 2–300): F32 1.311 (781 simb/s), bf16 2.673 (383 simb/s) — bf16 de 2,04× mai lent pe procesor.
- Banda propusă pentru OS (pragul (c), |bf16 − F32| la pașii 1/10/50/100/200/300):
  **[2,4e-5; 3,8e-4; 9,4e-4; 1,4e-3; 1,6e-3; 2,7e-3]**. Atenție: e o singură pereche de rulări și diferența sare mult de la
  un pas la altul (până la 5,1e-2); banda la 6 pași e mică doar fiindcă pașii aceia au ieșit liniștiți. bf16 (8 biți de
  mantisă) e mai grosier decât f16 (11 biți) din OS.
- Verdict (pre-înregistrarea `docs/preinregistrari/2026-11-25_banc_f32_vs_bf16_300.md`): (a) valid; (b) **„bf16 nu strică
  învățarea pe 300 de pași”** (−0,087 %, în ±1 %); (c) banda de mai sus; (d) SHA înainte = după (21/21).
