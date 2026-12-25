# S235 — „Memoria numărată când modelul crește”: tabelul T1 pe 7 modele ale liniei 12 × 768 (doar procesor)

*Scris de executant, 25 decembrie 2026, 03:50. Pre-înregistrarea: `docs/preinregistrari/2026-12-25_memoria_la_marime.md`
(urcată la 02:35:21, commit `6cd394a`, înainte de orice notă cu tabel pe modelele vechi).*

## Pe scurt

- **Verdictul (după pragurile scrise dinainte): „PREA PUȚINE PUNCTE”.** Doar 2 modele (S228 și S218) au citit mai mult
  de jumătate din textul din care e numărat tabelul T1; regula cere cel puțin 3. Asta se știa dinainte de prima notă și
  era scris în pre-înregistrare. Dreapta oficială nu se judecă; nu există estimare pentru brațul B din proba asta.
- Cifrele, totuși, spun limpede: **cu cât modelul e mai slab, cu atât tabelul ajută mai mult** — de la −3,05 % (modelul
  nopții 1, cel mai bun) la −6,05 % (S200, cel mai slab). Pe toate cele 7 modele, tabelul ajută.
- Proba că unealta e aceeași: modelul nopții 1 a dat cu tabel **exact 1,1091821752** (= S229 / S234) ✓.
- Testele: **1810 trec, 1 sărit**. Placa neatinsă. Nimic șters.
- De la tine (Adrian): **nimic de hotărât acum.** Legarea tabelului rămâne hotărârea ta, ca până acum.

## Ce a rulat

- `lucru/cascada/S235_proba/s235.py`, pornit prin cascadă la 02:35:28, terminat la 03:19:11 (**44 de minute**), cod 0.
  Doar procesor (`CUDA_VISIBLE_DEVICES=-1`, 6 procese).
- Pe fiecare model: unealta S229 `unelte/a2_memoria_numarata.py ruleaza`, **neschimbată**, cu aceleași argumente ca la S229
  (pachetul `S225_A_v1_t304`, șirul `w2conv_kc1_be12`, 2.807.136 ferestre văzute, fereastra 516). ~6 min / model
  (numărarea ~4,6 min + modelul ~1,5 min). Ieșirile: `lucru/a2/s235_<model>.json`.
- Sumele `model.kgr` verificate înainte (toate ✓); suma `model.pt` aceeași înainte și după la toate 7.
- Tabelul întreg de la S234 nu l-am refolosit (unealta S229 nu-l citește); T1 s-a renumărat la fiecare model din
  aceleași ferestre (1.350.104.629 poziții de fiecare dată) — numărarea e exactă, deci e același tabel.

## Cifrele

Câștigul = (fără − cu) / fără, la română (cele 3 texte). Zgomotul = |câștig pe bucățile pare − câștig pe impare|.
„Văzut T1” = ce parte din ferestrele lui T1 a văzut modelul în antrenare (din pre-înregistrare).

| model | văzut T1 | română fără | română cu | câștig % | zgomot | α, λ ales | N1 fără → cu |
|---|---|---|---|---|---|---|---|
| S228 noaptea 1 brațul A | 100 % | 1,144049 | 1,109182 | **3,048** | 0,083 | 1; 0,07 | 0,2408 → 0,2174 |
| S218 K-C1 | 59,5 % | 1,239635 | 1,184823 | **4,422** | 0,045 | 4; 0,10 | 0,2549 → 0,2235 |
| S214 1.9 noapte | 49,5 % | 1,244086 | 1,188279 | 4,486 | 0,095 | 4; 0,10 | 1,2057 → 0,8695 |
| S213 1.9 2 h | 24,6 % | 1,309994 | 1,232605 | 5,908 | 0,112 | 4; 0,15 | 1,2833 → 0,8562 |
| S204 1.7 noapte | 4,0 % | 1,266553 | 1,203543 | 4,975 | 0,017 | 4; 0,15 | 1,2600 → 0,8473 |
| S209 2 h cerut | 2,0 % | 1,330876 | 1,250579 | 6,033 | 0,040 | 4; 0,15 | 1,3192 → 0,8854 |
| S200 1.6 2 h | 2,0 % | 1,331056 | 1,250584 | 6,046 | 0,131 | 4; 0,15 | 1,3100 → 0,8766 |

(N1 mare la S214 … S200: modelele acelea n-au învățat conversația EC-1; doar cifră.)

Mai departe, doar cifre:

| model | văzut / nevăzut (câștig %) | wiki / web / cărți (câștig %) | reglaj fără → cu (λ ales) | reglaj la α 1, λ 0,07 |
|---|---|---|---|---|
| S228 | 13,79 / 2,74 | 5,43 / 0,82 / 3,45 | 1,252090 → 1,233497 | 1,233497 |
| S218 | 16,87 / 4,05 | 7,63 / 1,86 / 4,36 | 1,351818 → 1,317643 | 1,319444 |
| S214 | 16,78 / 4,11 | 7,91 / 1,82 / 4,29 | 1,351234 → 1,317549 | 1,319246 |
| S213 | 21,40 / 5,43 | 10,08 / 2,77 / 5,48 | 1,420188 → 1,370383 | 1,376546 |
| S204 | 19,74 / 4,52 | 8,87 / 2,00 / 4,67 | 1,375601 → 1,338615 | 1,341267 |
| S209 | 21,76 / 5,53 | 10,29 / 2,93 / 5,44 | 1,441156 → 1,389534 | 1,396546 |
| S200 | 21,60 / 5,55 | 10,40 / 2,94 / 5,36 | 1,439595 → 1,388060 | 1,395177 |

**λ = 0,07 fix:** nota la română la λ = 0,07 o am doar la S228 (acolo λ ales = 0,07): 1,109182. La celelalte șase
unealta neschimbată nu o scrie („nedat”, cum am scris în pre-înregistrare); dau nota de reglaj la α = 1, λ = 0,07
(ultima coloană).

## Verdictul (strict după pragurile din pre-înregistrare)

1. **Pasul 1: „PREA PUȚINE PUNCTE”.** Regula „a citit” (> 50 % din T1) lasă în dreaptă doar S228 și S218 = 2 < 3.
   Pasul 4 (dreapta, estimarea pentru brațul B) **nu se judecă**. Rezultat negativ, cunoscut dinainte.
2. **Dreptele informative** (scrise dinainte; nu sunt verdict, modelele n-au citit toate textul T1):
   - **I-1, toate cele 7:** panta +16,6 puncte de câștig pe 1 bit/octet. Un punct iese: **S218** e la 0,118 de dreaptă,
     peste 2 × zgomotul lui (0,090). → **„linia nu dă estimare”**.
   - **I-2, S214 + S218 + S228:** panta +14,4 puncte pe 1 bit/octet; toate trei punctele stau pe dreaptă (abateri sub
     0,0001; cu trei puncte, dintre care două aproape la aceeași notă, asta nu spune mult). → „linia ține” (doar
     informativ). Câștigul la nota 1,139049 (nopții 1 − 0,005; A2 n-are notă): **2,98 %**; la 1,124049 (− 0,02):
     **2,76 %** — **extrapolare, nu măsură**, și pe o dreaptă care nu e verdict.
   - „Câștig neschimbat cu nota”: **nu** — câștigurile diferă cu până la 3,0 puncte, mult peste 2 × zgomotul (≤ 0,26).
3. **Predicția mea** (din pre-înregistrare): direcția a ieșit cum am spus (model mai slab → câștig mai mare), iar I-1 „nu
   ține”, tot cum am spus. Cifrele au ieșit ceva mai mari decât am prezis la modelele vechi (S218 4,4 față de ~3,6;
   S209 / S200 6,0 față de ~4,5), iar λ ales a fost 0,10–0,15 cu α = 4 (nu α = 1) la toate în afară de S228. Panta
   (~15–17) e de două ori cât am prezis (~8). Fișa centrului (−2 … −3 % la 16 × 768) nu se poate verifica aici; I-2 dă
   ~2,8–3,0 % la note puțin mai bune, ceea ce nu o contrazice — dar e extrapolare pe o dreaptă informativă.

## De știut

- Partea „văzut T1” amestecă două lucruri: cât de bun e modelul și cât text din T1 a văzut. Modelele slabe au văzut
  puțin din T1 și câștigă mult — deci din proba asta nu se poate despărți „model mai bun” de „a citit textul”. De aceea
  regula „a citit” lasă doar 2 puncte.
- S204 (4 % văzut, nota 1,2666) câștigă 4,98 %, mai puțin decât S213 (24,6 % văzut, nota 1,3100, mai slabă) cu 5,91 % — se
  potrivește cu nota, nu cu partea văzută.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -q`: **1810 trec, 1 sărit** (8 min 51 s). Unealta nu s-a
schimbat, deci niciun test nou.

## Ce s-a atins

- Scris: `lucru/a2/s235_*.json` + dosarele lor de lucru (7), raportul acesta, „Ce a ieșit” / „Verdictul” în
  pre-înregistrare, `plan/coada.md` (S235), `plan/de_la_executant.md`. `laborator-ocupat.txt` = LIBER (03:50).
- Neatins: placa, `kronos/`, `module/`, `config/`, examenul, paznicul, jurnalul, datele de învățare, hub-ul. Nicio
  descărcare. Nimic șters.

## Ce urmează

După coadă: **S237** (câteva secunde, o cifră din `info.json`), apoi **S227**, doar procesor, cu regula serii
(mă uit întâi în laborator după `urmatorul-test.txt` / `porneste-test.txt`).
