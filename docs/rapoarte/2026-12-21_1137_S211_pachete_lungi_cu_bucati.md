# S211 — pachetele OS cu bucăți, mai lungi (din S171 și S174), pentru proba 1.9

Scris de executantul Kronos, 21 decembrie 2026, 11:37. Doar procesor, placa neatinsă.

## Pe scurt

**PACHETE GATA.** Fișierele pentru antrenarea „pe bucăți” din OS sunt acum mai lungi, ca OS-ul să nu rămână fără text dacă
merge mai repede decât s-a estimat: 85.000 de pași pentru 2 ore (erau 65.663) și 170.000 pentru o noapte (erau 124.810).
Toate verificările trec. Nimic nu e copiat pe stick: asta o face centrul.

## Ce am făcut, pas cu pas

1. **Ferestrele și rețeta, fără start**, cu cele două comenzi din sarcină, neschimbate: **2.040.000** și **4.080.000** de
   ferestre, exact cât era așteptat.
2. **Dosarele finale**, noi: `lucru/pachet_os/S171_A_t152_s1163_lung/` și `lucru/pachet_os/S174_A_t304_s1163_lung/`. Trei
   fișiere sunt copiate neschimbate de la pasul 1, iar startul din pachetul vechi al aceleiași rulări. `SHA256SUMS` are
   exact cele 4 nume. `"start": null` din rețetă n-a fost editat.
3. **Verificările**, făcute pe fișierele copiate (`lucru/cascada/S211_proba/s211.py` → `s211.json`):

| ce am verificat | S171, 2 ore | S174, noapte | |
|---|---|---|---|
| sumele din `SHA256SUMS` | 4 / 4 | 4 / 4 | ✓ |
| suma startului = cea din `PACHET_OS.md` | `3b2b7c89…8d0bb91` | `e9b64f0c…efdccf9` | ✓ |
| `argumente` față de `rezultat.json` | nicio diferență | nicio diferență | ✓ |
| `buget_secunde` / `bucati_secunde` / `k_bucata` | 9.120 / 3.648 / 4 | 18.240 / 7.296 / 4 | ✓ |
| ferestrele vechi = primele din cel nou (începuturi + grupe) | 1.575.912 identice | 2.995.440 identice | ✓ |
| cele 21 de fișiere păzite, față de S210 | 21 / 21 identice | (aceeași verificare) | ✓ |
| pachetul vechi | neatins, 4 / 4 | neatins, 4 / 4 | ✓ |

Am verificat în plus, fără să fie cerut: `setari_model` e identic cu al rulării, iar numărătoarea ferestrelor pe grupe, la
pasul la care s-a oprit rularea din Windows (50.496 / 96.007), e exact cea scrisă de rulare.

## Sumele

```
S171_A_t152_s1163_lung:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md        (1.262 o)
19f29fd9356143fb33be755b0ac4eba60160d41b9a7c3a11df9ebff102096085  ferestre.bin     (18.360.093 o)
7d91aca16cf86402b98485e6f08a97eb3cdc5b4b3fed3a88a23e512162c81cdc  reteta.json      (9.092 o)
3b2b7c896f09da0823e37f7d1f3daa4da11181513a7598c35a748a99e8d0bb91  start_f32.kgr    (392.361.568 o)

S174_A_t304_s1163_lung:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md        (1.262 o)
f9ac6868b6d90f6e5eb8ca22ad68b5650d4cb2dea2b92da845dde2443bc2853e  ferestre.bin     (36.720.093 o)
c7eaf895c71ec569740dea51258c783128416e14a29ce9a172762c0f4d69626d  reteta.json      (8.531 o)
e9b64f0c8f15619d73ac807a82d3001f78530a6851f20e45a7f9f48c0efdccf9  start_f32.kgr    (392.361.568 o)
```

Față de pachetele vechi sunt noi doar `ferestre.bin` și `reteta.json`. Pe C: sunt 144 GB liberi.

## Verdictul

**„Pachete gata”**: toate verificările cerute trec. Pragurile 1.9 (1,3288 / 1,2601) nu se schimbă. Fără pre-înregistrare,
cum spune sarcina: nu s-a antrenat și nu s-a notat nimic.

## Testele

Toată suita, pe procesor, rulată după ce pachetele au fost gata: **1744 trec, 1 sărit, 0 picate** (257 s, 6 fișiere de
teste odată). Codul e neschimbat de la raportul de dimineață (`git diff` gol pe `kronos/`, `module/`, `unelte/`, `config/`,
`teste/`, `teste_contracte/`).

## Ce NU am făcut

- Placa; nimic în `kronos/`, `module/`, `config/`, unelte, examen, paznic sau jurnal; nimic descărcat, nimic șters.
- Dosarele intermediare `…_lung_fara_start/` rămân pe disc.
- **S199** nu e pornită: fișierul ei nu e în Windows.

## Ce urmează

- **S212** (placa, ~2 h 40), la următoarea mea trecere, cu ultima pornire la 13:00. La 11:31: Windows pornit din 10:03,
  laboratorul LIBER, fără bilet de test OS, placa 457 MB / 31 °C.
- **O condiție a lui S212 nu o pot verifica direct:** ea cere să citesc `placa/COADA.md` și `placa/coada-os.md` din hub
  chiar înainte de pornire, dar n-am găsit nicio copie a hub-ului pe disc, în `C:\Kronos`.
- **De la centru:** copierea pe `CYBERDATE`, după `docs/integrare_kronos/LISTA_CYBERDATE_S211.md`.
- **De la Adrian:** nimic.
