# S240 — Legarea memoriei numărate (T1) în Kronos, ca piesă oprită implicit, + A / B-ul ei

*Scris de executant la 25 dec 2026, 10:40. Doar procesor, placa neatinsă. Verdictul e dat strict după pre-înregistrarea
`docs/preinregistrari/2026-12-25_legarea_memoriei_ab.md` (scrisă 09:33, commit 3311677, înaintea oricărei cifre a piesei).*

## Pe scurt

**Verdict: „nu se pornește”.** Piesa e făcută corect: oprită nu schimbă nimic (la bit), pornită dă exact cifrele vechi
(S229 / S234), iar la scris „memoria nu strică” se repetă. Dar au picat două praguri scrise dinainte:

- **L-2:** cu memoria pornită, Kronos e puțin **mai slab** la **numere** (+1,23 %, pragul era 0,16 %) și la **fabule**
  (+0,40 %, pragul era 0,27 %). La română (−3,05 %), cod (−2,70 %) și europarl (−2,75 %) e mai bun.
- **L-4:** costul e prea mare: tabelul ține **2,61 GB** în memorie (pragul 2 GB) și piesa cere **0,38 ms pe simbol** la
  scris (pragul 0,1 ms — de ~3,8 ori peste).

Piesa rămâne în cod, **oprită** (λ = 0 implicit), nimeni n-o folosește. Ce facem mai departe e hotărârea ta, prin centru.

## Ce s-a făcut

1. Pre-înregistrarea (09:33, 3311677) — înainte de orice cifră.
2. Piesa `module/memorie_numarata.py` (clasa `MemorieNumarata`, portul `inferenta`, cu `MANIFEST` și fișa
   `module/manifeste/memorie_numarata.toml`): p = (1 − λ) · p_model + λ · q_tabel, **λ = 0 implicit**; tabelul se încarcă
   cu toate cele 21 de sume SHA-256 verificate (altă sumă → refuză). Adăugată în `MODULE` din `teste_contracte/`, cu teste
   (λ = 0 = modelul la bit, text mic cu numărări cunoscute, tabel cu suma greșită refuzat). Configurare nouă, separată:
   `config/ab_memorie_numarata.toml`. Unealta `unelte/s240_ab_memorie.py`. Commit 9c528ff. Nimic în `kronos/`, examen,
   contracte, paznic, jurnal, date sau configurări existente.
3. Proba: pornită prin cascadă 09:41:05 (proces 2548), încheiată 10:14:05, **cod 0**, 1.975 s (~33 min), doar procesor →
   `lucru/s240/s240.json`.

Modelul: `lucru/os/S228_bratA/model.kgr` SHA-256 `98c154eb…899208a7` ✓; `model.pt` `b10f71f0…27b901` înainte = după ✓.
Tabelul T1 din S234: `lucru/a2/s234_lucru/tabel/`, 9.422.839.236 o, suma `11a274fe3f06…a9d3` ✓. α = 1, λ = 0,07, ordinul 4,
neschimbate.

## Cifrele

### L-0 — piesa oprită = modelul, la bit → TRECE

| notă | model singur | piesa implicită | piesa λ = 0 | S228 (alt proces) |
|---|---|---|---|---|
| română | 1,144049450566975 | la fel | la fel | 1,1440494509570758 (dif. 3,9e-10) |
| examen_bpb | 1,5091276807237952 | la fel | la fel | identic |
| cod | 0,8848831714456424 | la fel | la fel | identic |
| numere | 0,482243413178535 | la fel | la fel | identic |
| fabule | 0,8441666276728579 | la fel | la fel | 0,8441666284881907 (dif. 8,2e-10) |
| europarl | 0,7772668682040058 | la fel | la fel | 0,7772668686342481 (dif. 4,3e-10) |
| N1 | 0,2407763755022147 | la fel | la fel | 0,2408 |

La scris (λ = 0, argmax, 200 de începuturi): identic simbol cu simbol cu `oprit_argmax` din S234. Diferențele față de
S228 sunt sub 1e-9, din alt proces; pragul scris înainte era „la bit față de modelul singur în aceeași rulare”.

### L-1 — aceeași matematică cu unealta → TRECE

B română **1,1091821752** (S229: 1,1091821752; prag ± 0,000005); N1 **0,2174044** (S229: 0,2174044; prag ± 0,0001).

### L-2 — B nu strică celelalte note → PICĂ

Δ = 100 · (B − A) / A (plus = B mai slab); zgomot = |Δ pare − Δ impare|; trece dacă Δ ≤ 2 × zgomot.

| notă | A | B | Δ % | zgomot % | prag % | |
|---|---|---|---|---|---|---|
| examen_bpb | 1,509128 | 1,509175 | +0,003 | 0,175 | 0,350 | trece |
| cod | 0,884883 | 0,860998 | −2,699 | 0,716 | 1,433 | trece |
| europarl | 0,777267 | 0,755861 | −2,754 | 0,271 | 0,542 | trece |
| **numere** | 0,482243 | 0,488178 | **+1,231** | 0,082 | 0,163 | **pică** |
| **fabule** | 0,844167 | 0,847548 | **+0,401** | 0,137 | 0,275 | **pică** |
| N2 (EC-1) | 50 / 200 | 51 / 200 | +1 | 1 | ≥ −2 | trece |
| N4 (EC-1) | 153 / 200 | 153 / 200 | 0 | 0 | ≥ 0 | trece |

Pentru comparație, română: −3,048 % (pare −3,089, impare −3,006, zgomot 0,083). Pe texte: Wikipedia 0,9401 → 0,8891,
web 1,2418 → 1,2317, cărți 1,2872 → 1,2428. La numere și fabule pierderea e pe ambele jumătăți (numere +1,27 / +1,19;
fabule +0,33 / +0,47), deci nu e întâmplare.

### L-3 — la scris „memoria nu strică” din nou → TRECE

Cele trei brațe B (argmax, 0,8 sămânța 1, 0,8 sămânța 2) au ieșit **simbol cu simbol identice** cu `T1_007_*` din S234
(0 răspunsuri diferite din 200), deci măsurile sunt aceleași: argmax a1 13,535 / a2 53 / b 17; 0,8 s1 10,26 / 29 / 1;
0,8 s2 9,89 / 21 / 2. Verdictul S234 „memoria nu strică” se repetă la argmax și la 0,8.

### L-4 — costul → PICĂ

| ce | măsurat | prag | |
|---|---|---|---|
| (a) tabelul în RAM (vârful memoriei de lucru − înainte) | **2,61 GB** | ≤ 2 GB | **pică** |
| (b) încărcarea (21 de sume + deschidere) | 13,2 s | ≤ 2 min | trece |
| (c) timpul piesei pe simbol la scris (19.200 pași) | **0,382 ms** (0,8: 0,404 / 0,397) | ≤ 0,1 ms | **pică** |

Tabelul pe disc are 9,42 GB, deschis prin mmap; la notarea românei + 2.000 de pași de scris au intrat în memorie
2,61 GB din el. Doar q pe vocabularul întreg, pe 2.000 de pași, ia 0,138 ms / pas.

## Verdictul (după pragurile scrise înainte)

**„Nu se pornește” — au picat L-2 (numere, fabule) și L-4 (RAM, timp pe simbol).** L-0, L-1, L-3 trec.

Predicțiile mele de la 09:33: L-0 97 % ✓, L-1 90 % ✓, L-2 45 % ✗ (am greșit locul: am crezut că fabule ajută și că
riscul e la cod / `examen_bpb` — a fost invers), L-3 90 % ✓, L-4 (a) 50 % ✗, (b) 85 % ✓, (c) 45 % ✗; „gata de pornit”
~15 % → nu.

## Testele

`CUDA_VISIBLE_DEVICES=-1 python -m pytest`: **1826 trec, 1 sărit** (8 min 55 s). Nimic n-a picat.

## Ce urmează / ce aștept de la tine

Nu repar nimic singur și nu reglez λ după ce am văzut cifrele (regula „nu se reglează nimic”). Piesa rămâne în cod,
oprită. Variante posibile, pe care le propune centrul și le hotărăști tu:

1. **Lăsăm memoria deoparte** — câștigul la română (−3 %) nu plătește pierderea la numere / fabule și costul.
2. **O versiune nouă, cu A / B nou scris înainte** — de exemplu memoria folosită doar pe text românesc obișnuit, sau un
   tabel mai mic (mai puțină memorie, mai rapid). Ar fi o probă nouă, cu praguri noi, nu o reluare a acesteia.

Celelalte sarcini aprobate din coadă (S242, apoi S241) le iau la trecerile următoare.

Fișiere: `lucru/s240/s240.json` (toate cifrele), pre-înregistrarea închisă `docs/preinregistrari/2026-12-25_legarea_memoriei_ab.md`.
