# Pre-înregistrare: S176 (C-197 nr. 4) — pragurile K1 pentru treptele lungi din OS (2 ore și o noapte)

<!-- scrisa: 2026-12-10T09:35:00 -->
*Scrisă la 2026-12-10 09:35, înainte de ORICE probă din OS cu pachetele de mai jos. După prima rulare din OS cu aceste
pachete, textul nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit” (`python unelte/preinregistrare.py --inchide
k1_trepte_lungi`) și „Verdictul”.*

## Întrebarea

**O antrenare a laboratorului de 152 min (treapta de 2 ore din OS) și una de 304 min (treapta de o noapte), pornite din
OS (Cyber-GPU) cu pachetele S176, dau același model ca în Windows la același buget?** Aceeași regulă ca la poarta K1 de
38 min (`docs/preinregistrari/2026-12-06_k1_poarta.md`, S165): rularea din Windows pe sămânța 1163 + marjele.

(Sarcina S176 din `plan/coada.md`, aprobată de Adrian în hub `COMENZI.md` C-194, nota centrului 9 dec 19:10, și C-197
nr. 4, 10 dec 07:20: poarta K1 pentru mutarea în OS; OS urcă treptele 5 min → 30 min → 2 h → o noapte.)

## Ce rulează (mai târziu, în OS, nu acum)

| treapta din OS | pachetul (pe workstation, `lucru/pachet_os/`) | rularea din Windows pe care o repetă | pași în `ferestre.bin` |
|---|---|---|---:|
| 2 ore | `S171_A_t152_s1163_start` | `lucru/laborator/S171_A_t152` (S171 (0), 152 min) | 65.663 = 1,3 × 50.510 (cea mai lungă din S171 (0) / S173 (0)) |
| o noapte | `S174_A_t304_s1163_start` | `lucru/laborator/S174_A_t304` (S174 (0), 304 min) | 124.810 = 1,3 × 96.007 |

- Rețeta = argumentele din `rezultat.json` al rulării (verificat: 0 argumente diferite în `reteta.json`), fără L3:
  `--reteta 1 --k 4 --adunare 2 --rata 6e-4 --fara-r1 --martori --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --samanta 1163`
  cu `--minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38` (2 h) și
  `--minute 304 --minute-bucati 121.6 --incalzire-minute 15.2 --racire-minute 76` (noaptea).
- Notarea în Windows, ca la S165: KGR1 din OS → `unelte/kgr1_in_model_pt.py in-model-pt` → examenele și martorii
  NESCHIMBAȚI (`laborator_trepte.examene` cu `--fara-r1`, `martori_date.py`).

### Reperele din Windows (din `rezultat.json` și `progres.csv`; `lucru/cascada/S176_proba/praguri.json`)

| rulare | min | pierderea min 5 (bucăți) | min 30 (bucăți) | min 120 | min 240 | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `S171_A_t152` | 152 | 5,41701 | 4,58182 | 2,01608 (simboluri) | — | 1,3226 | 0,4427 | 0,9454 | 0,5147 | 0,1098 | 50.496 |
| `S174_A_t304` | 304 | 5,54676 | 4,61991 | 4,33641 (bucăți) | 1,91621 (simboluri) | 1,2539 | 0,4178 | 0,8859 | 0,4864 | 0,1001 | 96.007 |
| `S171_L3_t152` (informativ) | 152 | 5,24220 | 4,64913 | 1,98669 (simboluri) | — | 1,3153 | 0,4424 | 0,9317 | 0,5134 | 0,1078 | 51.006 |

## Pragurile

Marjele (aceleași ca la S165): română +0,0062, `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017; SHA
21/21 neschimbat. Valorile exacte (valoarea din Windows + marja) sunt în `praguri.json`; mai jos rotunjite la 4 zecimale.

- **Banda P1 la 2 h** (rularea de 152 min din OS față de `S171_A_t152`, aceeași sămânță, același pachet): pierderea de
  antrenare medie pe minut la minutele **5, 30 și 120**, |OS − Windows| ≤ **0,03** (doar în aceeași fază: la 5 și 30 min
  e faza pe bucăți; la 120 min faza pe simboluri); fără NaN; < 83 °C.
- **K1 la 2 h (poartă)**, rularea de 152 min din OS, notată în Windows: română ≤ **1,3288**, `examen_bpb` ≤ **0,4512**,
  cod ≤ **0,9644**, numere ≤ **0,5357**, fabule ≤ **0,1268**; SHA 21/21 neschimbat.
- **K1 la o noapte (poartă)**, rularea de 304 min din OS: română ≤ **1,2601**, `examen_bpb` ≤ **0,4263**, cod ≤
  **0,9049**, numere ≤ **0,5074**, fabule ≤ **0,1171**; SHA 21/21 neschimbat. (La noapte, aceeași bandă de pierdere
  |OS − Windows| ≤ 0,03 la minutele 5, 30, 120 (încă pe bucăți) și 240, doar informativ.)
- **Varianta L3 (doar informativ, NU poartă):** din `S171_L3_t152`: română ≤ 1,3215, `examen_bpb` ≤ 0,4509, cod ≤ 0,9507,
  numere ≤ 0,5344, fabule ≤ 0,1248. Pachetul L3 nu există încă (vezi „Să nu uit”).
- P1 la 2 h pică → K1 la 2 h nu se rulează; K1 la 2 h pică → noaptea nu se rulează din OS.
- Trece → treapta respectivă e „la fel de bine ca Windows”; pică → rămânem în Windows pentru treapta aceea și se scrie de ce.

## Așteptările, în cifre (ghicitul executantului)

| ce | așteptarea | trece |
|---|---|---|
| P1 la 2 h, Δ pierdere la 5 / 30 / 120 min | ~0,01 / ~0,01 / ~0,01 | 75 % |
| K1 la 2 h | română ~1,324 (1,318–1,332), `examen_bpb` ~0,443, cod ~0,946 | 65 % |
| K1 la o noapte | română ~1,256 (1,250–1,264) | 60 % |

De ce nu mai sus: faza pe bucăți și rata merg după CEAS. Dacă OS-ul face cu ~3–5 % mai puțini pași (ca încetinirile de
7 % din faza pe bucăți la S173 (1) / S174), româna iese cu ~0,003–0,006 mai mare, adică aproape de marja de 0,0062.

## Ce ar infirma așteptările

- Δ la 5 min peste 0,03 cu același start și aceleași ferestre → diferă altceva (rata după ceas, adunarea, precizia,
  tokenizerul): se caută cauza, nu se mărește banda.
- Pași mult mai puțini în OS (< 95 % din 50.496 / 96.007) → pierderea mai mare din cauza vitezei, nu a pachetului: se
  scrie separat.

## Să nu uit

- Startul (`start_f32.kgr`) e făcut pe placă (`init_pe: cuda`), ca la S165; tensorii lui sunt identici cu cei din
  `S160_A_t38_s1163_start` (aceeași rețea, aceeași sămânță; verificat în `lucru/cascada/S176_proba/verifica.json`).
- Grupele ferestrelor din pachet = numărătoarea scrisă de rularea din Windows (toți pașii: 50.496 / 96.007) — verificat.
- Pierderea la 120 min în rularea de 304 min e încă pe bucăți (faza pe bucăți ține 121,6 min): se compară doar în aceeași fază.
- **L3 n-are pachet**: cu `--ferestre-trepte` lotul se schimbă după ceas (48 → 24 → 12 ferestre de 128 / 256 / 512) și
  tragerea depinde de mărimea lotului, deci lista de ferestre depinde de pasul la care se schimbă treapta în rularea
  respectivă; `ferestre.bin` v1 nu poate descrie asta. Ce ar trebui: `docs/integrare_kronos/PACHET_OS.md`.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; examenele nu se schimbă pentru OS.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.
