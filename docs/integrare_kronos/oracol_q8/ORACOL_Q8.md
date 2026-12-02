# Oracolul pasului pe 8 biți (Q3) — primii 10 pași, lot 2, F32, procesor (S144 B, 1 dec 2026)

Pentru ce e: când motorul de antrenare din OS face pasul cu înmulțirile pe întregi de 8 biți (`imma`), poate verifica
aici că primii 10 pași dau aceleași pierderi și aceleași greutăți ca imitația din PyTorch (Windows), care e exactă.

## Rețeta, în cuvinte simple

**Totul exact ca oracolul S141** (`docs/integrare_kronos/oracol_date_reale/ORACOL_DATE_REALE.md`): pornind din #513
(`experiment_513.pt`, SHA-256 `605c4084…ba58b2c`, doar citit, neschimbat), aceleași date reale (amestecul W2, 27 de bucăți),
sămânța **1134**, lot **2 × 512**, aceleași ferestre (`loturi.i64` e identic cu cel din `S141_l2_f32`), AdamW lr 5e-5
(0,9/0,999, eps 1e-8, scăderea 0,1), tăierea gradientului 1,0 (norma din tabel = înainte de tăiere), rata constantă,
dropout 0, **F32**, procesor.

**Singura diferență — treapta Q3:** cele 4 înmulțiri Linear din fiecare strat (qkv = `atentie.in_proj_weight`, proiecția
atenției `atentie.out_proj`, MLP sus `mlp[0]`, MLP jos `mlp[2]`; 4 × 12 = 48) se fac pe întregi de 8 biți, la toate trei
produsele:

- înainte: Y = X·Wᵀ — X rotunjit cu o scară pe fiecare simbol (rând), W cu o scară pe fiecare ieșire (rând);
- înapoi, eroarea: dX = dY·W — dY cu o scară pe fiecare simbol, W cu o scară pe fiecare intrare (coloană);
- înapoi, greutățile: dW = dYᵀ·X — se adună peste simboluri, deci dY cu o scară pe fiecare ieșire (coloana lui dY), X cu
  o scară pe fiecare intrare (coloana lui X).

Rotunjirea, peste tot la fel: s = max|rând| / 127 (pe dimensiunea care NU se adună; 1 dacă rândul e numai zero),
q = round_half_even(x / s) tăiat la [−127, 127] (fără zar); produsul întreg **exact** (int32); rezultatul × s_a × s_b în
F32; + deplasarea (bias) ca azi. Gradientul deplasării (Σ dY), atenția (QK, AV), capul legat, normele, încorporările și
AdamW rămân exact ca la S141. Codul: `module/model_q8.py` (`_LiniarQ8`); unealta: `unelte/oracol_q8.py`.

## Ce e în dosar

`S144_Q3_l2_f32/`: `rezultat.json` (pierderea, norma gradientului, timpul la fiecare pas; SHA-256 al greutăților înainte
și după pasul 10, total și pe fiecare tensor), `reteta.json`, `loturi.i64` (ca la S141).

**SHA-256 al greutăților** = peste `state_dict()` al rețelei, în ordinea cheilor (toate, inclusiv `cap.weight`, legată de
`emb_token.weight`), fiecare tensor ca F32 little-endian contiguu, lipite una după alta.

- înainte de pasul 1 (= #513): `dc590cef05aa4c622822a0c2fb9732a489b8d48fbf1c84d33218757fc9ebc66b`
- **după pasul 10, Q3:** `366812d498d68eaf18b6e7599cdc173516ef5274d44c933bcd0526dc1bceffe5`
- după pasul 10, fără 8 biți (treapta 0, = S141 F32, pentru comparație): `d78aa47b9d8f132c15fc188e351807f78943eb354da40f18775cd996d4311479`

## Tabelul: lot 2, F32

| pas | pierderea Q3 | pierderea S141 (fără 8 biți) | Q3 − S141 | norma gradientului Q3 |
|---|---|---|---|---|
| 1 | 1,078878 | 1,067867 | +0,011012 | 3,764891 |
| 2 | 0,607312 | 0,595912 | +0,011400 | 3,628700 |
| 3 | 1,434918 | 1,426418 | +0,008500 | 4,683676 |
| 4 | 0,857471 | 0,846728 | +0,010743 | 3,863097 |
| 5 | 1,345660 | 1,336231 | +0,009430 | 4,415312 |
| 6 | 2,680844 | 2,682398 | −0,001554 | 5,484644 |
| 7 | 2,425912 | 2,421172 | +0,004740 | 5,390209 |
| 8 | 1,151759 | 1,150661 | +0,001099 | 4,549968 |
| 9 | 1,817498 | 1,808648 | +0,008851 | 4,442117 |
| 10 | 1,137447 | 1,136150 | +0,001298 | 3,925225 |

(Valorile întregi, cu toate zecimalele, sunt în `rezultat.json`.) La pasul 1 diferența e doar de la înainte (greutățile
sunt încă ale lui #513): rotunjirea pe 8 biți a unui model antrenat în bf16 costă ~0,01 la pierdere; pe 60 de minute de
antrenare de la zero (S144 Q3) n-a costat nimic măsurabil (română 1,5314 față de 1,5343).

## Cât de sigure sunt cifrele

- **Verificarea de cinste:** aceeași unealtă cu treapta 0 dă pierderile și normele S141 F32 **bit cu bit** (toți 10 pașii).
- **Repetabil:** Q3 rulat de două ori (a doua oară în `lucru/cascada/S144_proba/oracol_Q3_l2_f32_repetat/`) → pierderi,
  norme și SHA-ul greutăților identice bit cu bit.
- Produsul întreg din imitație e egal bit cu bit cu un produs int64 (testul (b) din `teste/test_laborator_q8.py`). Pe OS,
  cu `imma` (int8 × int8 → int32), produsul întreg trebuie să iasă la fel; diferențele mici pot veni doar din ordinea
  adunărilor în F32 din restul pasului (ca la S141).
- Mediul: PyTorch 2.14.1 (procesor, 18 fire), Python 3.12.10, Windows 11.

## Varianta cu ieșirea atenției rotunjită la f16 (S152, C-172, 2 dec 2026)

`S144_Q3_l2_f32_att16/` = exact `S144_Q3_l2_f32` (aceleași loturi, sămânța 1134, pașii 1–10), cu o singură linie în plus:
în fiecare strat, ieșirea atenției face `o = o.half().float()` imediat înainte de `out_proj` (opțiunea `--atentie-f16`
din `unelte/oracol_q8.py`, implicit oprită; `reteta.json` are `atentie_f16: true`). Nicio altă schimbare; fără opțiune
unealta dă pe 10 pași exact ce e în `S144_Q3_l2_f32` (pierderi, norme și SHA, verificat din nou la S152).

- **Atenție la înapoi:** PyTorch rotunjește la f16 și **gradientul** care trece prin `.half().float()` (verificat: 1e-8
  devine 0, 1,234567e-7 devine 1,192e-7). Deci NU e „ca prin identitate”: din pasul 1 se mută și gradientul, nu doar
  înaintea. Pierderea pasului 1 e doar din înainte; normele și pașii 2–10 cuprind amândouă efectele.
- SHA-256 al greutăților după pasul 10: `83d363175537e78b2325b62853b219dda6d9f0346514e9c6cfb48676042e9a52`
  (fără f16: `366812d4…ceffe5`).

Cifrele pas cu pas: `docs/rapoarte/2026-12-02_1828_S152_oracol_q3_att16.md`. Comanda:

```
python -X utf8 unelte/oracol_q8.py --treapta 3 --atentie-f16 --iesire docs/integrare_kronos/oracol_q8/S144_Q3_l2_f32_att16
```

Comenzile (cu `CUDA_VISIBLE_DEVICES=-1`):

```
python -X utf8 unelte/oracol_q8.py --treapta 3 --iesire docs/integrare_kronos/oracol_q8/S144_Q3_l2_f32
python -X utf8 unelte/oracol_q8.py --treapta 0 --iesire lucru/cascada/S144_proba/oracol_Q0_l2_f32
```
