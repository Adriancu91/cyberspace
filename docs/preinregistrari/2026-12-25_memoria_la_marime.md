# Pre-înregistrare: S235 — „memoria numărată când modelul crește”: același tabel T1 pe modelele mai vechi ale liniei 12 × 768 (doar procesor)

<!-- scrisa: 2026-12-25T02:40 -->
*Scrisă la 2026-12-25 ~02:40, înainte de orice notă cu tabel pe vreun model în afară de cele deja publicate (S229 / S234,
modelul nopții 1). Singurele cifre noi văzute până acum sunt sumele modelelor și „cât din textul T1 a văzut fiecare”
(pasul 1, mai jos), calculate din pachetele de pe disc, fără model. Notele fără tabel ale modelelor vechi sunt cele deja
scrise la S200 / S204 / S209 / S213 / S214 / S218 / S228. După ce proba a pornit, textul de mai jos nu se mai schimbă; la
închidere se adaugă doar „Ce a ieșit” și „Verdictul”.*

## Întrebarea

**Câștigul pe care îl dă tabelul T1 la română scade în linie cu nota modelului, pe modelele noastre de 12 × 768 — încât
linia să dea o estimare pentru un model mai bun (brațul B, 16 × 768)?**

(Sarcina S235 din `plan/coada.md`, aprobată de supraveghetor în granițe — granița 2, notări; direcția: Adrian, „da” la
proba memoriei numărate, hub `DECIZII.md` 24 dec 07:08; cererea: centrul, `COMENZI.md` C-205 nota 14:41, punctul 1, după
fișa `echipa-25/e25-cercetas/fise/M-memoria-cand-modelul-creste.md`. Legarea rămâne hotărârea lui Adrian.)

## Pasul 1 — modelele (alese înainte de orice notă)

Toate sunt pe disc, aceeași linie (12 straturi × 768, 12 capete, context 512, tokenizerul `date/ws/bpe_16384.json`),
fiecare `model.kgr` de 392.361.792 octeți. **Modelul A2 nu intră** (nevalid, NaN la pasul 90.290; nota supraveghetorului
02:20). Nimic nou antrenat.

**„A citit textul T1?”** T1 se numără din primele 2.807.136 ferestre ale pachetului `S225_A_v1_t304` (cât a văzut
noaptea 1). Pentru fiecare model am măsurat ce parte din aceste ferestre (începutul în șirul unic) se află printre
ferestrele pe care le-a văzut el în antrenare: pachetul lui, până la pașii lui (pașii = numele fișierului din
`kgr-din-os`), plus pachetul startului, unde startul e unul dintre modelele de aici. Unealta: `lucru/cascada/S235_proba/
acoperire.py` → `acoperire.json`. Pachetele vechi sunt pe șirul W2 (`w2_amestec_be12`), care e începutul șirului unic,
cu aceleași poziții (S219: „ferestrele W2 rămase = cele din `…_lung`, la aceleași poziții”).

| model | dosar | SHA-256 `model.kgr` | pachet, pași | română fără tabel (deja scrisă) | parte din T1 văzută |
|---|---|---|---|---|---|
| S228 noaptea 1 brațul A | `lucru/os/S228_bratA` | `98c154eb…899208a7` | S225, 116.964 (start K-C1) | 1,144049 | **100 %** |
| S218 K-C1 | `lucru/os/S218_kc1` | `cf929935…bf291d2e` | S218_kc1, 117.204 (start S214) | 1,239635 | **59,5 %** (cu startul: 59,5 %) |
| S214 1.9 noapte | `lucru/os/S214_k19_noapte_bucati` | `c014a83e…c484c31e` | S174 lung, 117.156 | 1,244086 | 49,5 % |
| S213 1.9 2 h | `lucru/os/S213_k19_2h_bucati` | `e8277604…591e7d` | S171 lung, 58.099 | 1,309994 | 24,6 % |
| S204 1.7 noapte | `lucru/os/S204_k1_noapte` | `682b7523…28f2` | S184 R0, 66.480 | 1,266553 | 4,0 % |
| S209 2 h cerut | `lucru/os/S209_k1_2h_cerut` | `36bbcecd…6933` | S181 R0, 33.085 | 1,330876 | 2,0 % |
| S200 1.6 2 h | `lucru/os/S200_k1_2h` | `62431d54…f891` | S181 R0, 32.990 | 1,331056 | 2,0 % |

*De știut:* (0) pașii lui S200 / S204 / S209 / S214 sunt cei din rapoartele lor sau din suma startului S218; pașii lui
S213 (58.099) și K-C1 (117.204) i-am potrivit după numele fișierelor din `kgr-din-os`, fără să compar sumele (dosarul e în
afara celui în care am voie să citesc sume). (i) startul lui S213 / S214 și al modelelor K1 e startul din pachetul lor, nu unul dintre modelele de aici
(după rapoartele S200 / S204 / S219) — nu l-am verificat bit cu bit; dacă ar fi fost S213 pentru S214, partea ar fi tot
49,5 % (măsurat). (ii) Partea măsoară ferestre, nu documente: un model poate fi văzut același document prin altă
fereastră; pentru pachetele R0 nu știu sigur că pozițiile sunt în același șir, deci 2–4 % pot fi doar suprapuneri
întâmplătoare. (iii) Partea e pe ferestre întregi; T1 numără și perechile din faza a doua (513 față de 516) — ca la S229.

**Regula „a citit” (scrisă acum, înainte de note):** în dreaptă intră doar modelele care au văzut **mai mult de jumătate**
din T1 (> 50 %). Asta dă **S228 și S218 — 2 puncte, sub 3**. Cea mai strictă citire („a văzut tot T1”) dă doar S228; tot
sub 3. **Deci verdictul pasului 1 e cunoscut dinainte: „prea puține puncte”** — pasul 4 (dreapta) nu se judecă. Celelalte
cinci modele se notează separat, doar ca cifră.

Ce rulez totuși, ca cifre (cum cer coada „dai cifrele” și „le notezi separat, doar ca cifră”): procedura S229 pe toate
cele 7 modele. Dreptele de mai jos sunt **doar informative, nu verdict**, scrise acum ca să nu fie alese după cifre:
- (I-1) dreapta pe toate cele 7 (câștig % față de română fără tabel), cu regula de la pasul 4 aplicată ca la verdict;
- (I-2) dreapta pe S214 + S218 + S228 (cele peste o treime din T1), la fel.
Amândouă poartă mențiunea „informativ — modelele n-au citit toate textul T1”; extrapolările, „extrapolare, nu măsură”.

## Ce rulează (procedura S229, neschimbată)

- **Unealta:** `unelte/a2_memoria_numarata.py ruleaza`, **neschimbată** (fără `--t2`), pe fiecare model, prin
  `lucru/cascada/S235_proba/s235.py`: verifică suma `model.kgr`, scrie suma `model.pt` înainte și după, apoi rulează cu
  aceleași argumente ca S229 (`--pachet lucru/pachet_os/S225_A_v1_t304 --sir lucru/bucati/w2conv_kc1_be12 --vazute
  2807136 --lungime 516 --procese 6`). Ieșirile: `lucru/a2/s235_<model>.json`. Doar procesor (`CUDA_VISIBLE_DEVICES=-1`).
- **Proba că unealta e aceeași:** primul rulat e modelul nopții 1 (S228); trebuie să dea nota cu tabel **1,1091821752**
  (S229 / S234). Altfel totul se oprește (`oprit`), nicio altă cifră nu se judecă.
- **T1** e același la toate (aceleași numărări, recalculate la fiecare model din aceleași ferestre, numărarea e exactă);
  nu refolosesc tabelul întreg de la S234 (unealta S229 nu-l citește; nu schimb unealta).
- **α, λ** aleși pe același text de reglaj, cu aceeași grilă (α ∈ {1, 4, 16, 64, 256}; λ ∈ {0,005 … 0,4}), pentru fiecare
  model separat. **Câștigul** = (fără − cu) / fără, în %, pe cele 3 texte ale românei. **Zgomotul** = |câștig pe bucățile
  pare − câștig pe bucățile impare|, ca la S229. Doar cifre: văzut / nevăzut, N1 cu și fără tabel.
- **λ = 0,07 fix:** unealta (neschimbată) scrie nota la română doar la λ ales; la λ = 0,07 scrie doar nota de reglaj (din
  grilă). Deci cifra „română la λ = 0,07” o dau doar unde λ ales = 0,07 (și α = 1); la celelalte scriu „nedat” și nota de
  reglaj la α = 1, λ = 0,07. *Mai puțin decât cere coada, ales ca să nu schimb unealta peste noapte.*

## Regula (pasul 4 din coadă, neschimbată; aici doar informativ, la I-1 și I-2)

Pe λ ales: câștigul (%) față de nota fără tabel, dreapta celor mai mici pătrate. **„Linia ține”** dacă fiecare punct e la
cel mult **2 × zgomotul** lui de dreaptă → panta și câștigul estimat la **română_A2 − 0,005** și **română_A2 − 0,02**.
A2 n-are notă (nevalidă), deci folosesc în locul ei nota modelului nopții 1 (1,144049) — scris ca atare. Altfel: **„linia
nu dă estimare”**. Dacă toate câștigurile sunt în ±2 × zgomot unul de altul: **„câștig neschimbat cu nota”**.

## Predicția (scrisă înainte)

- **Fișa centrului:** −2 … −3 % pentru 16 × 768 (câștigul scade încet cu modelul mai bun).
- **A mea:** câștigul crește cu nota (model mai slab → câștig mai mare): S218 ~3,6 %, S214 ~3,7 %, S213 ~4,3 %,
  S204 ~4,0 %, S209 / S200 ~4,5 %; zgomot 0,05–0,2 la fiecare; λ ales 0,07–0,1, α = 1 la toate. Totuși modelele care
  au citit mai puțin din T1 pot câștiga mai puțin decât ar spune nota (tabelul are text pe care nu l-au văzut, dar și
  românul de examen e nevăzut de toate). I-1: mă aștept ca linia **să nu țină** (zgomotul e mic, 0,1, iar punctele
  diferă și după cât au citit). Panta (dacă ține) ~+8 puncte de câștig pe 1 bit/octet.
- **Verdictul așteptat (și cunoscut): „prea puține puncte”.**

## Să nu uite

- Rezultatul negativ („prea puține puncte”, „linia nu dă estimare”) se scrie la fel de limpede ca unul pozitiv.
- Nicio extrapolare fără „extrapolare, nu măsură”. Legarea tabelului e hotărârea lui Adrian.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nimic în datele de învățare; nicio descărcare; nu se
  scrie în hub; placa neatinsă. Dacă la 07:00 nu e gata: oprire curată, reluare după raportul de dimineață.

## Ce a ieșit

*Adăugat la închidere, 25 dec 2026 03:50 (proba 02:35–03:19, cod 0). Raportul întreg:
`docs/rapoarte/2026-12-25_0350_S235_memoria_la_marime.md`.*

Proba unealtei: S228 cu tabel = **1,1091821752** = S229 ✓.

| model | văzut T1 | română fără | română cu | câștig % | zgomot | α, λ |
|---|---|---|---|---|---|---|
| S228 | 100 % | 1,144049 | 1,109182 | 3,048 | 0,083 | 1; 0,07 |
| S218 | 59,5 % | 1,239635 | 1,184823 | 4,422 | 0,045 | 4; 0,10 |
| S214 | 49,5 % | 1,244086 | 1,188279 | 4,486 | 0,095 | 4; 0,10 |
| S213 | 24,6 % | 1,309994 | 1,232605 | 5,908 | 0,112 | 4; 0,15 |
| S204 | 4,0 % | 1,266553 | 1,203543 | 4,975 | 0,017 | 4; 0,15 |
| S209 | 2,0 % | 1,330876 | 1,250579 | 6,033 | 0,040 | 4; 0,15 |
| S200 | 2,0 % | 1,331056 | 1,250584 | 6,046 | 0,131 | 4; 0,15 |

Informativ: I-1 (7 puncte) panta +16,6 %/bpb, S218 iese (0,118 > 2 × 0,045) → „linia nu dă estimare”. I-2 (S214, S218,
S228) panta +14,4 %/bpb, toate pe dreaptă → la 1,139049: 2,98 %, la 1,124049: 2,76 % (extrapolare, nu măsură; nu e
verdict). Câștigurile nu sunt „neschimbate cu nota” (diferă cu 3,0 puncte).

## Verdictul

**„PREA PUȚINE PUNCTE”** (2 modele peste 50 % din T1, regula cere 3) — cunoscut dinainte, scris înainte de note. Dreapta
de la pasul 4 nu se judecă; nicio estimare pentru brațul B din proba aceasta. Doar ca cifre: pe toate cele 7 modele
tabelul ajută, iar câștigul e mai mare la modelele mai slabe (3,05 % → 6,05 %).
