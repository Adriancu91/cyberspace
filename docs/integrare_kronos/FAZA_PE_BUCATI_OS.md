# Faza „pe bucăți”, descrisă pentru OS (S187, C-198 pasul 1.9, partea Kronos)

Scris de executant, 13 dec 2026. Surse citite (fără nicio schimbare): `module/model_trepte.py` (`_GPTTrepte.inainte_bucati`,
`pierdere_bucati`, `ModelTrepte.pas_optimizator`, `rata_dupa_ceas`, `secunde_bucati`), `unelte/laborator_date.py`
(`ModelDate.bucla_date`, `fereastra_treptei`), `unelte/pachet_os.py` (formatul), pachetele cu bucăți ale S176
(`lucru/pachet_os/S171_A_t152_s1163_start/` și `S174_A_t304_s1163_start/`: `reteta.json`, `FORMAT.md`, `ferestre.bin`)
și `progres.csv` din rulările lor de referință (`lucru/laborator/S171_A_t152`, `S174_A_t304`).
Probele de la §5 sunt scoase cu `lucru/cascada/S187_proba/ferestre_probe.py` (doar citire) → `probe.json`.

Pe scurt: **aceeași rețea, aceleași greutăți, același AdamW, aceleași ferestre**; în primele `minute_bucati` minute (după
ceas) fereastra are 4 simboluri în plus și se citește în grupuri de câte 4 — intrarea unei poziții e media celor 4
încorporări, iar ținta sunt cele 4 simboluri ale grupului următor. După aceea, exact pasul obișnuit.

## 1. Unde sunt câmpurile

| ce | unde | 2 h (S171) | noapte (S174) |
|---|---|---:|---:|
| K (simboluri pe bucată) | `reteta.json` → `faze.k_bucata` = `setari_model.k_bucata`; `ferestre.bin` octetul 28 (uint32) | 4 | 4 |
| durata fazei, minute | `setari_model.minute_bucati` | 60,8 | 121,6 |
| durata fazei, secunde | `faze.bucati_secunde` (= min(minute_bucati × 60, buget)) | 3.648 | 7.296 |
| bugetul, secunde | `faze.buget_secunde` | 9.120 | 18.240 |
| fereastra în faza pe bucăți | `faze.lungime_fereastra_bucati` (= context + K) | 516 | 516 |
| fereastra după fază | `faze.lungime_fereastra_simboluri` (= context + 1) | 513 | 513 |
| încălzirea / răcirea ratei, s | `setari_model.incalzire_secunde` / `racire_secunde` | 456 / 2.280 | 912 / 4.560 |
| context, lot, adunare | `setari_model` și `ferestre.bin` (octeții 24, 20, 16) | 512, 12, 2 | 512, 12, 2 |

`argumente.k` / `argumente.minute_bucati` sunt doar argumentele comenzii; **contează `setari_model` și `faze`** (la
rețeta 0, S181, argumentele au tot 4 / 60,8, dar `setari_model.k_bucata` = 1 și `faze.bucati_secunde` = 0 → fără fază).
Regula: faza pe bucăți există doar dacă `k_bucata > 1` și `bucati_secunde > 0`.

`ferestre.bin` (KFE1 v1) **nu scrie** nici durata fazei, nici pasul la care se trece: are doar K. Durata vine din
`reteta.json`, iar trecerea se face după ceas (§3).

## 2. Ferestrele

- Antetul KFE1 al ambelor pachete are 93 de octeți (36 fix + 7 nume de grupe: en, wiki, web, carti, ro_alt, cod, numere);
  apoi N începuturi int64, apoi N grupe uint8. N = pași × 2 × 12 (S171: 65.663 pași → 1.575.912; S174: 124.810 → 2.995.440).
- Fereastra i = (pas × adunare + lot_din_pas) × lot + j, cu **`pas` = numărul pasului de optimizator de la începutul
  antrenării, NUMĂRAT ÎN CONTINUARE peste trecerea de fază** (nu se reîncepe de la 0 la faza pe simboluri).
- Începutul ferestrei e același în ambele faze (tragerea s-a făcut o singură dată, cu loc pentru context + K: pozițiile
  sunt în `[0, lungime − 512 − 4)`). Doar câte simboluri citești de acolo se schimbă:
  - faza pe bucăți: `sir[inceput : inceput + 516]`;
  - faza pe simboluri: `sir[inceput : inceput + 513]`.
- `sir` = șirul de simboluri W2 (`lucru/bucati/w2_amestec_be12`, int16 little-endian, 1.341.190.791 simboluri,
  bucăți de 50.000.000), ca în `PACHET_OS.md`.
- Lotul NU se schimbă la trecere (12 ferestre × 2 loturi pe pas, în ambele faze). Simbolurile „văzute” se numără la fel
  în ambele faze: 2 × 12 × 512 = 12.288 pe pas.

## 3. Pasul, în faza pe bucăți (K = 4, context 512)

Pentru fiecare din cele 2 loturi ale pasului (fereastra `f` are forma [12, 516]):

1. `n = 516 / 4 − 1 = 128`. Se taie primii (n + 1) × 4 = 516 simboluri în 129 de bucăți de câte 4: `blocuri` [12, 129, 4].
2. **Intrarea:** bucățile 0…127 (simbolurile 0…511). Pentru poziția p (0…127):
   `x[p] = media( emb_token[blocuri[p][0..3]] ) + emb_pozitie[p]` — media aritmetică a celor 4 vectori de încorporare,
   plus încorporarea de poziție **p** (pozițiile 0…127, nu 0…511). Aceleași tabele `emb_token` / `emb_pozitie` ca la
   faza pe simboluri; nicio greutate nouă.
3. Straturile (12 blocuri, atenție cauzală pe cele 128 de poziții), `ln` final, capul (legat de `emb_token`) → logits
   [12, 128, 16.384]. Logits trec în float32 (sub autocast bf16 pe placă).
4. **Ținta:** bucățile 1…128 (simbolurile 4…515), [12, 128, 4]. Pierderea =
   `−mean( log_softmax(logits)[b, p, ținta[b, p, t]] )` pe toate cele 12 × 128 × 4 = 6.144 de ținte — o singură
   distribuție pe poziție, notată față de fiecare din cele 4 simboluri ale bucății următoare.
5. `(pierdere / 2).backward()` (gradientele celor 2 loturi se adună); pierderea raportată a pasului = media celor 2.

Apoi, la fel în ambele faze: tăierea gradientului la norma 1,0 (pe toți parametrii), un pas AdamW (beta 0,9 / 0,999,
eps 1e-8, scăderea greutăților 0,1, rata de mai jos).

**Faza pe simboluri** (după trecere): pe [12, 513] — intrarea simbolurile 0…511, ținta 1…512, cross-entropy pe toate
pozițiile, poziții 0…511. Exact pasul de azi (cel din pachetul S181).

## 4. Ceasul, trecerea și rata

- Ceasul `acum` = secunde de la începutul buclei de antrenare (după ce rețeaua, AdamW și datele sunt gata; `perf_counter`).
- La începutul fiecărui pas: dacă `acum ≥ buget_secunde` → stop. Altfel `faza = „bucati” dacă acum < bucati_secunde,
  altfel „simboluri”`. Un pas început în faza pe bucăți se termină pe bucăți; trecerea e la primul pas care începe după
  `bucati_secunde`. Nu se mai revine.
- **La trecere nu se schimbă nimic altceva:** aceleași greutăți, aceeași stare AdamW (momentele nu se resetează), același
  lot și aceeași adunare, aceeași rată (rata depinde doar de ceas), indicele ferestrelor continuă.
- Rata pe pas (setată înainte de pas): `rata = 6e-4 × max(0, min(1, acum / incalzire_secunde, (buget − acum) / racire_secunde))`.
  La 2 h: urcă liniar în 456 s, constantă, coboară liniar la 0 în ultimele 2.280 s. Noaptea: 912 s / 4.560 s.
  Faza pe bucăți se termină înainte de răcire în ambele (3.648 < 6.840; 7.296 < 13.680).
- Fiindcă trecerea e după ceas, **pasul la care se trece diferă de la o mașină la alta** (Windows: S171 la pasul
  33.698, S173 la 33.703, S174 la 62.550). OS-ul folosește ferestrele în ordine, oricare ar fi pasul de trecere; pachetul
  are 1,3 × pașii maximi din Windows (S171: 65.663; S174: 124.810), deci ajunge chiar dacă OS-ul face mai mulți pași.

Ce s-a văzut în Windows (RTX 3070 Ti, `progres.csv`, coloana `eroare` = media pe minut):

| | 2 h (S171) | noapte (S174) |
|---|---|---|
| pași pe bucăți / pe simboluri / total | 33.698 / 16.798 / 50.496 | 62.550 / 33.457 / 96.007 |
| pași pe minut (bucăți → simboluri) | ~554 → ~185 (≈ 3×) | ~514 → ~185 |
| memoria plăcii (bucăți → simboluri) | 3.400 → 6.090 MB | 3.374 → 6.046 MB |
| eroarea min 5 / 30 | 5,41701 / 4,58182 | 5,54676 / 4,61991 |
| eroarea chiar înainte de trecere | 4,42127 (min 60) | 4,33205 (min 121) |
| eroarea după trecere | 4,36222 (min 61, amestec) → 2,81974 (min 62) | 4,16543 (min 122) → 2,60615 (min 123) |
| eroarea min 120 / 240 / sfârșit | 2,01608 / — / 1,81763 (min 152) | — / 1,91621 / 1,70524 (min 304) |

Atenție la citire: **eroarea pe bucăți nu e pe aceeași scară cu cea pe simboluri** (o distribuție notată față de 4
simboluri); scăderea bruscă de la ~4,4 la ~2,8 la trecere e normală, nu o eroare. Banda P1 (|OS − Windows| ≤ 0,03) se
compară doar minut cu minut, aceeași fază cu aceeași fază; în minutul trecerii, media amestecă fazele.

## 5. Pragurile și ce înseamnă „gata” la 1.9

Pragurile cu bucăți (S176, pre-înregistrarea `docs/preinregistrari/2026-12-10_k1_trepte_lungi.md`, copiate din
`PACHET_OS.md`; modelul din OS notat în Windows, „Drumul înapoi” din `PACHET_OS.md`; SHA 21/21 neschimbat):

| treapta din OS | se compară cu | română | `examen_bpb` | cod | numere | fabule | pierderea, banda ±0,03 |
|---|---|---:|---:|---:|---:|---:|---|
| 2 h cu bucăți | `S171_A_t152` (pachetul `S171_A_t152_s1163_start`) | ≤ 1,3288 | ≤ 0,4512 | ≤ 0,9644 | ≤ 0,5357 | ≤ 0,1268 | P1: min 5 (5,41701), 30 (4,58182), 120 (2,01608) |
| noapte cu bucăți | `S174_A_t304` (pachetul `S174_A_t304_s1163_start`) | ≤ **1,2601** | ≤ 0,4263 | ≤ 0,9049 | ≤ 0,5074 | ≤ 0,1171 | informativ: min 5 (5,54676), 30 (4,61991), 120 (4,33641, bucăți), 240 (1,91621) |

**„Gata” la 1.9 (partea Kronos)**, după cum e scrisă poarta în coadă („noapte în OS ≤ 1,2601”): o noapte din OS cu
pachetul `S174_A_t304_s1163_start` (faza pe bucăți ca mai sus, 121,6 min, apoi simboluri până la 304 min), validă — cod 0,
fără NaN, placa sub 83 °C și sub limita de memorie, SHA 21/21 neschimbat în Windows —, al cărei model, adus în Windows și
notat cu examenele neschimbate, are **româna ≤ 1,2601** și `examen_bpb` + martorii sub pragurile din rândul „noapte”.
Treapta de 2 h cu bucăți (≤ 1,3288 și banda P1) e pasul firesc dinainte, ca să se prindă o greșeală a fazei în 2 h, nu
într-o noapte. `PLAN-OS.md` nu e în acest repo (e în hub); dacă acolo „gata” e scris altfel, acela are întâietate.

Pentru comparație (nu schimbă nimic): fără bucăți, noaptea are pragul ≤ 1,2818 (S184) și 2 h ≤ 1,3503 (S181); faza pe
bucăți a adus ~0,02 la ambele (S181: +0,0215; S184: +0,0217).

**L3** (ferestre în trepte 128 → 256 → 512) e doar o variantă de mai târziu: formatul v1 nu o poate descrie (S179, vezi
`PACHET_OS.md`); nu face parte din 1.9.

## 6. Ce să probeze OS-ul în QEMU (din pachetele existente, fără cod nou)

1. **Antetul:** `ferestre.bin` din ambele pachete → `KFE1`, versiunea 1, adunare 2, lot 12, context 512, **K 4**,
   7 grupe; datele încep la octetul **93**. Pași: 65.663 (S171), 124.810 (S174).
2. **Pasul 0 (identic în ambele pachete, aceeași sămânță 1163):** ferestrele 0, 1, 2 încep la **987.675.891** (ro_alt),
   **672.769.235** (wiki), **333.798.501** (en); fereastra 23 (ultima a pasului) la **1.128.900.617** (cod). Pasul 1:
   fereastra 24 la 943.471.653 (carti).
3. **Fereastra 0 pe bucăți (516 simboluri):** primele 12 simboluri `11058 7168 2251 2159 | 15772 1449 1358 2727 |
   4896 2159 9723 3265` → bucata 0 = (11058, 7168, 2251, 2159) e intrarea poziției 0, bucata 1 = (15772, 1449, 1358, 2727)
   e ținta ei. Ultimele 5 simboluri (511…515): `44 1561 4769 1561 11128` — simbolul 511 (44) e ultimul din intrare
   (bucata 127), iar 512…515 (1561 4769 1561 11128) sunt ținta poziției 127. După trecere, aceeași fereastră ar avea
   513 simboluri: ultimul = 1561 (poziția 512).
4. **Trecerea, la pașii din Windows** (doar ca reper: în OS pasul va fi altul, după ceas): S171 — ultimul pas pe bucăți
   33.697 (ferestrele 808.728…808.751; prima la 1.082.529.900, cod), primul pe simboluri 33.698 (ferestrele
   808.752…808.775; prima la 1.186.093.564, cod). S174 — ultimul pe bucăți 62.549 (ferestrele 1.501.176…; prima la
   537.992.231, en), primul pe simboluri 62.550 (ferestrele 1.501.200…; prima la 1.284.630.386, numere). Proba: OS-ul își
   scrie pasul de trecere și primul început citit după trecere, iar acesta trebuie să fie `inceput[pas_trecere × 24]`.
5. **Pierderea la pasul 0 pe bucăți** (din `start_f32.kgr`, fără niciun pas de optimizator) — **nu e măsurată în Windows**
   (`progres.csv` are doar medii pe minut); o pot măsura pe procesor dacă se cere, ca sarcină separată.
6. **Ritmul:** în Windows faza pe bucăți face ~3× mai mulți pași pe minut și folosește ~55 % din memoria fazei pe
   simboluri. Dacă în OS raportul e mult altul, merită văzut înainte de o noapte (nu e un prag, doar un semn).

## 7. Ce nu face documentul

Nu schimbă cod, unelte, pachete, praguri sau examene; nimic copiat pe `CYBERDATE`, stick sau hub. Supraveghetorul îl
copiază în hub (`integrare/kronos/`).
