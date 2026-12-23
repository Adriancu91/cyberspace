# Pre-înregistrare: S218 — K-C1, prima antrenare de conversație în OS: noaptea 1.9 (304 min) pe șirul W2 + conversație, 10 % ferestre de conversație, pornind de la modelul 1.9 de noapte

<!-- scrisa: 2026-12-22T17:52 -->
*Scrisă la 2026-12-22 17:52, înainte de probă (centrul o pornește din OS abia după ce fișierul ăsta e pe GitHub). Pragurile
le-a scris supraveghetorul în coadă la 22 dec 14:20, înaintea datelor S217 și a oricărei cifre a antrenării; aici sunt
copiate fără nicio schimbare. După ce proba a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar
secțiunea „Ce a ieșit” (python unelte/preinregistrare.py --inchide os_conversatie_kc1) și „Verdictul”.*

## Întrebarea

**Devine Kronos mai bun la conversația în română dacă antrenăm modelul 1.9 de noapte încă o noapte în OS, cu 10 % din
ferestre din conversația curată (S217) — fără să strice româna generală?**

(Sarcina S218 din `plan/coada.md`, aprobată de supraveghetor, 22 dec 2026 17:20, în granițe: granița 1, aceeași linie #513,
12 × 768, alt amestec de date; granița 2, notele. Direcția: hub **C-205** — Adrian, 21 dec 22:36: „Antrenăm Kronos direct
în OS … mai inteligent în conversație română”. Pachetul: S219. Hub-ul nu e pe disc la executant: tot ce e citat din el vine
din notele supraveghetorului din coadă.)

## Ce rulează

- **Antrenarea:** în OS, pornită de centru, o noapte hotărâtă de el; bugetul **304 min** (ca la 1.9 pasul 3) + notele.
  Executantul nu pornește nimic pe placă.
- **Startul:** modelul 1.9 de noapte (S214, `model_513_pas_117156.kgr`); mărimea 12 × 768 (cea de azi; 16 straturi doar cu
  „da”-ul lui Adrian).
- **Datele:** textul W2 (`w2_amestec_be12`) + conversația curată din S217 (`conv_ec1_be12`), într-un singur șir
  (`lucru/bucati/w2conv_kc1_be12`, 1.350.104.642 simboluri, `sha256_tot` `79ee50f0…dfec5`); **10 % din ferestre încep în
  partea de conversație** (S219: 408.000 din 4.080.000, sămânța 2219). De ce 10 % (din coadă): într-o noapte (~117.000 de
  pași × 24 de ferestre) asta înseamnă deja ~16 treceri prin cele 8,9 milioane de simboluri de conversație (doar ~33.000 de
  conversații unice), iar paza românei are marjă mică (1,2441 → 1,2601); 45 % (cât la #513 în Windows) ar însemna ~70 de
  treceri. Dacă K-C1 iese „parțial” cu paza trecută, următorul pas e mai multă conversație.
- **Pachetul:** `lucru/pachet_os/S218_kc1_t304` (S219, raportul `docs/rapoarte/2026-12-22_1744_S219_pachet_kc1.md`). Pe
  `CYBERDATE` îl copiază centrul (`docs/integrare_kronos/LISTA_CYBERDATE_S219.md`). Sumele:

```
e0a4ecd228502baed39847f6beaed8dbdb9314e19d6a0c58b297ac84eaf8e224  FORMAT.md
db77b0f5050decd910f0eb1232ce2177b9bb3dd90166d3949ccf61faa9157a02  ferestre.bin
fb5501ecbe5f459ee9fa15edd1b21c098ac8f7dbfb2875e253eb8bd22533ef25  index.json
8541adb8ca6c2f22c62b1f71a051cd337ff6a2df8453e64d926ea07e4a453188  reteta.json
c014a83e623b1a9064b36d7488c8998ce8a762995bdf5a7bc16e6c13c484c31e  start_f32.kgr
```

- **Notarea din Windows, după probă, doar pe procesor:** când centrul aduce modelul în `C:\Kronos\cyber-test\kgr-din-os\`,
  îl trec prin `unelte/kgr1_in_model_pt.py in-model-pt` **fără completare**, pe o copie în `lucru/os/S218_kc1/`. Apoi cele
  cinci note ale probei 1.9 **și** EC-1 (`unelte/examen_ec1.py`, manifestul neschimbat).

## Pragurile și regula (copiate întocmai din coadă, S218, scrise 22 dec 14:20)

- **valabilă** dacă: OS-ul scrie `GATA`, oprită la buget, toate numerele finite, sumele pachetului cele scrise. Altfel
  „nevalidă”, fără verdict.
- **„conversația crește”** dacă toate trei: **N1 `conv_bpb` ≤ 1,10** (start 1,2057; #651 1,2431), **N2 ≥ 26 / 200** și
  **N4 ≥ 44 / 200** (cât cele mai bune modele pe nevăzute, #513 / #651).
- **„parțial”** dacă N1 ≤ 1,10, dar N2 sau N4 sub prag (învață forma pe setul ținut deoparte, nu încă la examenele vechi).
  **„nu crește”** dacă N1 > 1,10.
- **paza româna generală:** română ≤ **1,2601** (pragul 1.9 de noapte; startul are 1,2441). Peste → „conversația a stricat
  româna”: scrii cu cât; hotărăște Adrian dacă o păstrăm.
- N3 (calcule) și N5 (R1): doar notate, fără prag (R1 vine din altă sursă).
- **nota din OS confirmată:** dacă OS-ul dă și el română, |Windows − OS| ≤ 0,001.

Cifrele startului (S214 / S216): română **1,244086** (OS 1,244087); EC-1 N1 `conv_bpb` **1,2057**.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** N1 ~0,85 (0,70–1,00); N2 ~35; N4 ~60; N3 ~10; română ~1,25
(1,24–1,26); „conversația crește” ~65 %, „parțial” ~25 %; paza trece ~75 %.

**Ghicitul meu (al executantului), scris acum, înainte de orice cifră:**

| N1 `conv_bpb` | N2 / 200 | N4 / 200 | N3 | română |
|---|---|---|---|---|
| ~0,95 (0,80–1,08) | ~30 | ~50 | ~8 | ~1,252 (1,245–1,262) |

- „conversația crește” **55 %**, „parțial” **30 %**, „nu crește” **10 %**, „nevalidă” **5 %**; paza trece **70 %**.
- De ce: N1 se măsoară pe conversații de același fel cu cele din antrenare, deci scade sigur mult (16 treceri); N2 și N4 sunt
  examene vechi, de alt fel, și urcă mai greu. Româna generală pierde puțin: 10 % din pași nu mai sunt W2, iar rata urcă din
  nou la 0,0006 pe un model deja răcit, ceea ce de obicei strică întâi puțin, apoi revine la răcire.

## Ce ar infirma așteptările

- N1 > 1,10 → conversația nu se învață nici pe setul de același fel, deși 10 % din pași sunt conversație.
- română > 1,2601 → conversația (sau a doua încălzire) a stricat româna generală.
- |română Windows − română OS| > 0,001 → nota din OS nu mai e de încredere pentru modelul ăsta.
- Fără `GATA`, oprire înainte de buget, numere nefinite sau alte sume ale pachetului → nevalidă, fără verdict.

## Să nu uit

- Suma modelului din raportul OS = suma copiei, înainte de orice notare; originalul din `kgr-din-os` doar se citește.
- Unealta trebuie să primească modelul fără completare; dacă îl refuză, scriu ce cheie lipsește și mă opresc acolo.
- Raportul `docs/rapoarte/<data>_<ora>_S218_kc1_conversatie_os.md`; `--inchide os_conversatie_kc1` + „Verdictul”; un rând în
  `plan/de_la_executant.md`; commit + push.
- Nimic pe placă; nimic în `kronos/`, `module/`, `config/`, unelte, examen, manifestul EC-1, paznic, jurnal; nimic pe stick
  sau pe `CYBERDATE`; niciun prag schimbat după cifre; nimic descărcat, nimic șters.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-23 17:40, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Antrenarea a rulat în OS, deci nu apare în jurnalul Kronos.) Modelul `model_513_pas_117204.kgr` (117.204 pași; SHA-256
`cf929935…291d2e`, 392.361.792 octeți = suma centrului și a OS-ului). Notele din Windows, pe procesor (23 dec, 17:01–17:12):

| | start (S214) | K-C1 | prag |
|---|---|---|---|
| română | 1,244086 | **1,239635** (OS 1,239636; diferența 0,0000014) | ≤ 1,2601 |
| `examen_bpb` / cod / numere / fabule / europarl | 0,4144 / – / – / – / – | 0,4171 / 0,8771 / 0,4830 / 0,0999 / 0,7970 | – |
| N1 `conv_bpb` | 1,2057 | **0,2549** | ≤ 1,10 |
| N2 chat /200 | 6 | **46** (fapte 9 + sociale 37) | ≥ 26 |
| N3 calcule /200 | 0 | 169 | fără prag |
| N4 formulări /200 | 7 | **155** (calcule 87 + sociale 68) | ≥ 44 |
| N5 R1 | 44,33 | 93,6 | fără prag |

## Verdictul

*Scris la 2026-12-23 17:40, strict după pragurile de mai sus, neschimbate.*

- **Valabilă**: OS-ul a scris `GATA`, oprită la buget, numere finite, sumele pachetului cele scrise (din notele
  supraveghetorului, 23 dec 14:20 și 16:35).
- **„Conversația crește”**: toate trei trec: N1 0,2549 ≤ 1,10, N2 46 ≥ 26, N4 155 ≥ 44.
- **Paza româna trece**: 1,2396 ≤ 1,2601 (chiar mai bună decât startul, −0,0045).
- **Nota din OS confirmată**: |1,239635 − 1,239636| = 0,0000014 ≤ 0,001.
- Față de ghicit: N1, N4 și N3 mult peste cel mai bun ghicit (N1 ghicit 0,70–1,00); de citit cu grijă în raport (N1 pe
  „text” 0,007 și „dialog” 0,05 arată că setul ținut deoparte seamănă foarte mult cu datele de antrenare, deși copiile au
  fost scoase; faptele noi, N2 a, rămân slabe: 9 / 150).
