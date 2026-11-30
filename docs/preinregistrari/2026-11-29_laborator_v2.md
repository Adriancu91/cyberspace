# Pre-înregistrare: S138 B — laboratorul, Kronos v2: (0′) zgomotul, (2) piesele ieftine, (3) + fără γ în straturi, față de S135 (0), câte 60 de minute de la zero

<!-- scrisa: 2026-11-29T18:06:32 -->
*Scrisă la 2026-11-29 18:06, înainte de rulare. După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere
se adaugă doar secțiunea „Ce a ieșit” (python unelte/preinregistrare.py --inchide laborator_v2).*

## Întrebarea

(0′): cât diferă nota la română între două rulări identice ale rețetei S135 (0), cu altă sămânță — e pragul de 0,010 al
laboratorului peste zgomot? (2) și (3): la aceeași oră de ceas pe placă, de la zero, piesele ieftine „Kronos v2”
(ReLU² în MLP, fără deplasări în toate Linear-urile, RMSNorm; la (3) și fără γ în normele din straturi) dau o notă la
română mai bună decât (0), fără ca martorul (`examen_bpb`) să urce? (Sarcina S138, C-169 piciorul M, aprobată de Adrian
în hub `COMENZI.md` C-169 punctul 7 și `DECIZII.md`, 29 nov 2026 17:01; §4 din `docs/integrare_kronos/KRONOS_V2_CALITATE.md`.)

## Ce rulează

- Cine: executantul cascadei, pe RTX 3070 Ti 8 GB, **doar** după ce supraveghetorul scrie în coadă „fereastra de la
  centru”, în 07:00–23:00 (ultima pornire 21:15), ordinea **(0′) → (2) → (3)**; la fiecare probă
  `C:\Kronos\cyber-test\laborator-ocupat.txt` scris înainte („S138 (0′)” / „(2)” / „(3)”, început + 1 h 40 min) și
  golit după; niciodată cât există `porneste-test.txt`; placa sub 1.000 MB și 50 °C la pornire; răcire sub 50 °C între probe.
- Înaintea fiecărei probe, o probă de 3 minute pe placă (`--fara-examene`) în `lucru/cascada/S138_proba/placa_3min_<p>/`, apoi:
  - **(0′)** `.venv/Scripts/python -X utf8 unelte/laborator_trepte.py --reteta 0 --minute 60 --samanta 1164 --dispozitiv cuda --iesire lucru/laborator/S138_0p`
  - **(2)** `.venv/Scripts/python -X utf8 unelte/laborator_v2.py --proba 2 --minute 60 --dispozitiv cuda --iesire lucru/laborator/S138_2`
  - **(3)** `.venv/Scripts/python -X utf8 unelte/laborator_v2.py --proba 3 --minute 60 --dispozitiv cuda --iesire lucru/laborator/S138_3`
- **Exact rețeta S135 (0)**: 12 straturi, 12 capete, n_emb 768, context 512, vocabular 16.384 (`date/ws/bpe_16384.json`),
  capul legat de încorporări, de la zero, sămânța 1163 (la (0′): 1164 — schimbă și inițializarea, și loturile), doar
  textul W2 (`lucru/bucati/w2_amestec_be12`), loturile trase uniform, lot 12 × 512 × adunare 8 = 49.152 simboluri pe
  pas, AdamW (0,9/0,999, eps 1e-8, scăderea greutăților 0,1, tăierea 1,0), bf16 cu autocast, vârf 6e-4, încălzire
  3 min, constantă, răcire liniară la 0 în minutele 45–60, 60 de minute pe ceas.
- **Singura diferență la (2)/(3): arhitectura** (`module/model_v2.py`). (2) = `relu2` + `deplasari nu` + `rms` +
  `gamma_straturi da`; (3) = (2) + `gamma_straturi nu` (γ păstrat la norma finală, înainte de capul legat).
  Parametri: (0) 98.032.128 · (2) 97.929.984 · (3) 97.911.552. Cu setările „ca azi” pasul e identic cu (0)
  (`teste/test_laborator_v2.py::test_a`).
- Examenele: funcția `examene` din `unelte/laborator_trepte.py`, nimic schimbat: **română curat (`romana_bpb`,
  judecătorul)**, **`examen_bpb` / `val_bpb` (martorul)**, **R1 instrucțiuni**.
- Modelele rămân **doar** în `lucru/laborator/S138_<p>/` (nu în jurnal, nu în interfață, nu în export).
- SHA-256 înainte/după pe aceleași 21 de fișiere ca la S135/S137/S139 (`lucru/cascada/S138_proba/sha_inainte.json`).
- **Baza = S135 (0)** (`lucru/laborator/S135_0/rezultat.json`, validă): română 1,5343, `examen_bpb` 0,5394, R1
  instrucțiuni 42,07, 2.865 pași, 140.820.480 simboluri văzute, viteza min 5–45 39.114,9 simb/s, placa max 5.952 MB / 65 °C.

## Pragurile (ale supraveghetorului, copiate întocmai din coadă)

- **(0′) zgomotul:** scrii z = |română(0′) − 1,5343| și |`examen_bpb`(0′) − 0,5394|. Dacă z ≥ **0,010** → scrii clar
  „pragul 0,010 e sub zgomot” (atunci verdictele (2)/(3) și cele vechi S135/S137/S139 sunt doar orientative); dacă
  z < 0,010 → „pragul e peste zgomot”. (0′) nu are verdict câștigă/pierde.
- **(2) și (3), fiecare față de (0):** **CÂȘTIGĂ** = română ≤ **1,5243** **și** `examen_bpb` ≤ **0,5444**; **LA FEL** =
  română între 1,5243 și 1,5443; **PIERDE** = română ≥ **1,5443**; română câștigă dar `examen_bpb` > 0,5444 →
  **„câștig strâmb”**, nu e câștig.
- **Poarta lui Kronos v2 (pentru antrenarea lungă aprobată de Adrian 29 nov 17:03):** trece doar o probă care
  **CÂȘTIGĂ**; „LA FEL” înseamnă „piesele se pot lua fără pierdere” (bun pentru viteza din OS), dar nu deschide singur
  antrenarea lungă — decide supraveghetorul, cu cifrele, și scrie în hub.
- pașii și simbolurile/s le scriu (în PyTorch piesele aproape nu grăbesc pasul — proba măsoară calitatea la cam același
  număr de pași); nu decid.
- **R1** se măsoară, nu decide.
- **validitate:** fiecare probă sub **2,0** bpb română (altfel „probă nevalidă”, nu verdict); sub 7.000 MB și 83 °C;
  SHA înainte = după; nicio NaN.
- Paznicul: peste 7.000 MB / 83 °C → oprire; NaN sau eroare care urcă fără oprire → oprire, fără să reglez nimic singur.

## Așteptările, în cifre

(Ghicirea executantului, înainte de orice probă pe placă. Proba de 2 minute pe procesor, model mic 2 × 64, pe W2:
(2) 17.864 simb/s, eroarea 7,26 → 5,66; (3) 18.604 simb/s, eroarea 7,21 → 5,61 — nu spune nimic despre nota mare.)

| | S135 (0) (măsurat) | (0′) ghicit | (2) ghicit | (3) ghicit |
|---|---|---|---|---|
| simboluri/s, minutele 5–45 | 39.115 | ~39.100 (±2 %) | ~40.000 (1,00×–1,05×) | ~40.200 (1,00×–1,06×) |
| pași | 2.865 | ~2.865 | ~2.920 | ~2.930 |
| simboluri văzute în 60 min | 140.820.480 | ~140,8 mil. | ~143 mil. | ~144 mil. |
| **română curat** | **1,5343** | **~1,540** (z ~0,006; între 0,000 și 0,020) | **~1,528** (între 1,505 și 1,555) | **~1,531** (între 1,505 și 1,560) |
| `examen_bpb` | 0,5394 | ~0,540 | ~0,537 | ~0,538 |
| R1 instrucțiuni | 42,07 | ~42 (între 30 și 55) | ~42 (între 28 și 56) | ~41 (între 27 și 55) |
| memoria maximă a plăcii | 5.952 MB | ~5.950 MB | ~5.850 MB | ~5.850 MB |

De ce: (0′) — la S135/S137/S139 diferențele la română au fost 0,006–0,026, iar judecătorul și martorul au mers de două
ori în sens opus, deci zgomotul e probabil de ordinul 0,005–0,010; ghicesc z ~0,006 („pragul e peste zgomot”), cu
încredere mică. (2) — ReLU² a dat în lucrările publice (Primer, So et al., 2021; modded-nanoGPT) un câștig mic la
aceeași cantitate de calcul; scoaterea deplasărilor și RMSNorm nu schimbă aproape nimic la calitate și grăbesc puțin
pasul (mai puține operații elementare). Ghicesc **LA FEL, înclinat spre câștig** (~−0,006). (3) — fără γ în straturi
se pierd 18.432 de parametri, iar RMSNorm fără γ pune toate canalele la aceeași scară; cu capul legat γ-ul final
păstrat ar trebui să ajungă; ghicesc **LA FEL**, cu o notă cu ~0,003 mai slabă decât (2).

## Ce ar infirma așteptările

- (0′): z ≥ 0,010 → **„pragul 0,010 e sub zgomot”** (verdictele (2)/(3) și cele vechi devin doar orientative);
  ghicirea mea (z ~0,006) ar fi greșită.
- (2) sau (3): română ≤ 1,5243 și `examen_bpb` ≤ 0,5444 → **CÂȘTIGĂ** (deschide poarta pentru antrenarea lungă v2,
  decizia supraveghetorului); română ≤ 1,5243 dar `examen_bpb` > 0,5444 → **câștig strâmb**; română ≥ 1,5443 →
  **PIERDE** (piesele costă calitate la o oră).
- (3) mai bună decât (2) cu ≥ 0,010 → γ-ul din straturi chiar strica (contrar ghicirii mele).
- viteza (2)/(3) < 0,98× sau > 1,08× față de (0) → ghicirea mea despre viteză e greșită.
- română ≥ 2,0 la oricare → **probă nevalidă**, fără verdict; NaN → oprire.

## Să nu uit

- B pornește **doar** cu „fereastra de la centru” completată în coadă (cât e „—”, nu pornesc, chiar cu placa liberă).
- Proba de 3 minute merge în `lucru/cascada/S138_proba/placa_3min_<p>/` (nu în `lucru/laborator/S138_<p>/`), ca
  ieșirea oficială să fie goală la pornire (uneltele refuză să scrie peste).
- Verific `porneste-test.txt` IMEDIAT înainte de `porneste`. Prima probă: `cascada.py porneste S138 -- …`; următoarele
  cu `porneste --din-nou S138 -- …`.
- O probă întreruptă de o repornire se reia de la zero (nu e `oprit`); ieșirea veche o mut, nu o șterg.
- Viteza: `rezultat.json` → `viteza_minutele_5_45` la (2)/(3); la (0′) o calculez cu `viteza_intre` din
  `unelte/laborator_portar.py` pe `progres.csv` (laborator_trepte nu o scrie).
- După fiecare probă: `laborator-ocupat.txt` rescris „LIBER”; după toate: SHA după, `--inchide laborator_v2` +
  „Verdictul”, rândurile (0′), (2), (3) în al doilea tabel din `docs/integrare_kronos/BANC_ANTRENARE.md`, coloana
  „Probă C-163” / verdictul în `docs/integrare_kronos/KRONOS_V2_CALITATE.md` §4, un rând sus în `plan/pentru_adrian.md`.
- **Nu** încep antrenarea lungă v2 (o pune supraveghetorul în coadă, după porți).
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Notă datată — 30 nov 2026, 11:31 (executant, înainte de pornirea (2))

30 nov: la (2) și (3) singura schimbare e `--memorie-max-gb 6.3` (decizia lui Adrian 10:38, plafonul total 7 GB);
rețeta, sămânța, examenele și pragurile rămân identice. (Motivul: dimineață proba de 3 minute a (2) a picat cu „CUDA out
of memory” în limita implicită de 5,9 GB — raportul `docs/rapoarte/2026-11-30_0840_S138_laborator_v2_B.md`.) Dacă
nvidia-smi arată peste 7.000 MB sau proba pică iar cu „out of memory” → opresc, nu încerc alte valori.

## Notă datată — 30 nov 2026, 14:52 (executant, înainte de reluarea (3))

30 nov: (3) refăcută identic în `S138_3b`, după oprirea de la minutul 55 (7.099 MB, salt din afara PyTorch). Aceeași
rețetă, sămânță, limită (`--memorie-max-gb 6.3`) și praguri; o singură reluare — dacă paza o oprește iar, nu mai încerc nimic.

## Ce a ieșit

*Adăugat la 2026-11-30 15:59, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Corect: probele laboratorului nu intră în jurnalul Kronos. Cifrele de mai jos sunt din `lucru/laborator/S138_<p>/rezultat.json`.)

| | S135 (0) baza | (0′) `S138_0p` | (2) `S138_2` | (3) `S138_3b` (refăcută) |
|---|---|---|---|---|
| pași | 2.865 | 2.880 | 2.535 | 2.553 |
| simboluri văzute | 140.820.480 | 141.557.760 | 124.600.320 | 125.485.056 |
| simboluri/s, minutele 5–45 | 39.114,9 | 39.323,3 (1,005×) | 34.611,2 (0,885×) | 34.859,4 (0,891×) |
| **română curat** | **1,5343** | **1,5314** | **1,5493** | **1,5522** |
| `examen_bpb` | 0,5394 | 0,5412 | 0,5456 | 0,5478 |
| R1 instrucțiuni | 42,07 | 28,62 | 39,42 | 40,23 |
| memoria maximă (nvidia-smi) | 5.952 MB | 6.001 MB | 6.949 MB | 6.833 MB |
| temperatura maximă | 65 °C | 63 °C | 62 °C | 62 °C |

Prima încercare a (3) (`S138_3`, 13:03) a fost oprită de pază la minutul 55 (7.099 MB) → nevalidă, fără cifre; (3)
de mai sus e reluarea identică aprobată de supraveghetor. SHA 21/21 neschimbate după fiecare probă (ultima verificare
30 nov 16:00, `lucru/cascada/S138_proba/sha_dupa_B.json`). Nicio NaN.

## Verdictul

*Scris la 30 nov 2026, 16:10, strict după pragurile de mai sus.*

- **(0′) zgomotul:** z = |1,5314 − 1,5343| = **0,0029** la română și |0,5412 − 0,5394| = **0,0018** la `examen_bpb`
  → z < 0,010 → **„pragul e peste zgomot”**. Ghicirea mea (z ~0,006) a fost corectă ca sens.
- **(2) piesele ieftine:** română 1,5493 ≥ 1,5443 → **PIERDE** (+0,0150). Validă.
- **(3) + fără γ în straturi:** română 1,5522 ≥ 1,5443 → **PIERDE** (+0,0179). Validă (60 min, 6.833 MB < 7.000, 62 °C, fără NaN).
- **Poarta lui Kronos v2:** **nicio probă nu CÂȘTIGĂ → poarta NU se deschide.** Nici „LA FEL” nu e: ambele pierd.
- **Ce infirmă așteptările mele:** am ghicit LA FEL (~1,528 / ~1,531) — ambele au ieșit PIERDE; viteza (2) 0,885× și
  (3) 0,891× < 0,98× → ghicirea despre viteză a fost greșită (în PyTorch pe Windows piesele încetinesc pasul). (3) față de
  (2): +0,0029 — sub 0,010, deci γ-ul din straturi nici nu strica, nici nu ajuta vizibil.
- **De ținut minte (nu schimbă verdictul):** la „aceeași oră de ceas” (2) și (3) au văzut ~11 % mai puține simboluri
  decât (0), fiindcă pasul a fost mai lent în PyTorch; o parte din pierdere poate veni de aici. O probă „la același număr
  de pași” ar despărți calitatea de viteză — decizia e a supraveghetorului / a lui Adrian.
