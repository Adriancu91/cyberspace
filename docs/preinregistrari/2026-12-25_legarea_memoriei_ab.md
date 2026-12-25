# Pre-înregistrare: S240 — legarea memoriei numărate (T1) în Kronos, ca piesă OPRITĂ implicit, + A / B-ul ei (doar procesor)

<!-- scrisa: 2026-12-25T09:33 -->
*Scrisă la 2026-12-25 09:33, înainte de orice cifră a piesei noi: piesa (`module/memorie_numarata.py`) nu e încă scrisă,
nicio notă cu ea n-a fost calculată. Cifrele de mai jos sunt doar cele vechi (S228, S229, S234), copiate din
`lucru/os/S228_bratA/note.json`, `lucru/a2/s229.json`, `lucru/a2/s234.json`. Pragurile sunt cele din coadă (S240,
pasul 2), copiate; unde a trebuit să aleg un detaliu pe care coada nu îl spune, îl scriu aici, înainte, și numai mai
strict. După ce proba începe, textul de mai jos nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit” și
„Verdictul”.*

## Întrebarea

**Memoria numărată (tabelul T1: „ce simbol urmează” după 1–4 simboluri, numărat din textul de învățare al brațului A),
făcută piesă a lui Kronos (un modul în `module/`, oprit implicit), dă exact ce a dat unealta la S229 / S234, nu strică
nimic când e oprită, nu strică celelalte note când e pornită (λ = 0,07) și încape în costul cerut?** Dacă da: „gata de
pornit” (pornirea ei în interfață / OS / într-o noapte rămâne întrebare separată, prin centru).

(Sarcina S240 din `plan/coada.md`; aprobată de Adrian, hub `DECIZII.md` 25 dec 07:28: „testează combină găsește cea mai
bună variantă și implementează”; citirea centrului: „Kronos pregătește legarea … ca opțiune pornită doar după A / B-ul
lui”.)

## Ce rulează

- **Modelul:** copia `lucru/os/S228_bratA/` — `model.kgr` SHA-256 `98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7`
  (cea din coadă; altă sumă → `oprit`), `model.pt` `b10f71f0a7a7c7265a8c5e11e92143211867db969f098681393517ee1527b901`
  (cel notat la S228 / S229 / S234). Nu se antrenează, nu se schimbă (suma lui se scrie și după). Doar procesor
  (`CUDA_VISIBLE_DEVICES=-1`), placa neatinsă.
- **Tabelul:** T1 întreg din S234, `lucru/a2/s234_lucru/tabel/` (21 de fișiere, 9,42 GB pe disc), suma tabelului
  `11a274fe3f06f1941d33394870deaaebae90b6e8dd24de446e2f1e15cc7fa9d3` (= SHA-256 peste rândurile „fișier suma” ale celor
  21 de fișiere, ca în `tabel.json`; piesa recalculează toate cele 21 de sume la încărcare; altă sumă → refuză).
  **α = 1, λ = 0,07, ordinul 4 — neschimbate** (alese la S229 pe reglaj; nu se mai reglează nimic).
- **Piesa:** `module/memorie_numarata.py`, clasa `MemorieNumarata`, portul `inferenta` (contractul existent: `logits`,
  `genereaza`, `statistici`), cu `MANIFEST`. Înfășoară un model: p = (1 − λ) · p_model + λ · q_tabel; **λ = 0 implicit
  (oprită)**: la λ = 0 piesa întoarce exact ce întoarce modelul (fără tabel citit). Pentru notare (biți pe text, pe
  multe poziții deodată) piesa are și o funcție pe vectori (q la pozițiile date + amestecul); modelul dă log p pe
  procesor cu PyTorch, exact ca la S228 / S229 (aceleași bucăți de 512).
- **Brațele:** **A** = modelul singur (prin piesă oprită, implicit — adică trecut prin ea, nu pe lângă); **B** = modelul +
  piesa, λ = 0,07.
- **Notele:** română (`ExamenRomana`, 100.000 de litere, cele 3 validări curate), `examen_bpb` (`ExamenBpb`, aceleași date
  ca la S228), martorii cod / numere / fabule / europarl (`unelte/martori_date.py`, ca la S228), EC-1 N1 (conv_bpb pe
  cele 1.500), EC-1 N2 și N4 (la scris, argmax, ca la S234 pasul 8), și scrisul S234 (200 de începuturi × 96 de
  simboluri: argmax, 0,8 cu semințele 1 și 2).
- **O configurare nouă, separată:** `config/ab_memorie_numarata.toml` (doar pentru A / B; nicio configurare existentă
  schimbată, modelul din interfață neatins).

## Pragurile (din coadă; detaliile mele, scrise acum, doar mai stricte)

- **L-0 — oprită = modelul, la bit.** Cu piesa oprită (implicit, fără tabel) **și** cu piesa cu tabelul încărcat și
  λ = 0: română **1,1440494509570758**, `examen_bpb` **1,5091276807237952**, cod 0,8848831714456424, numere
  0,482243413178535, fabule 0,8441666284881907, europarl 0,7772668686342481 (S228 `note.json`), N1 **0,2408** (S228;
  cifra întreagă de la notare se scrie) — toate **egale la bit** cu ale modelului trecut pe lângă piesă, în aceeași
  rulare, și egale cu S228 (română și `examen_bpb` la bit; dacă vreuna diferă de S228 doar pentru că S228 a rulat în alt
  proces, spun cu cât, dar pragul e „la bit față de modelul singur în aceeași rulare”). În plus (strâns de mine): la
  scris, piesa cu λ = 0, argmax, pe cele 200 de începuturi S234 = `oprit_argmax` din S234, **simbol cu simbol**.
- **L-1 — B e aceeași matematică cu unealta.** B: română **1,109182 ± 0,000005** (S229: 1,1091821752); N1
  **0,2174 ± 0,0001** (S229: 0,2174044).
- **L-2 — B nu strică celelalte note.** Pentru fiecare dintre `examen_bpb`, cod, numere, fabule și (adăugat de mine)
  europarl: Δ = 100 · (B − A) / A (în %, plus = B mai slab). Zgomotul = |Δ pe bucățile pare − Δ pe bucățile impare|
  (bucăți de 512 simboluri, ca la S229), **pe aceeași notă**. Trece dacă **Δ ≤ 2 × zgomotul** notei (orice Δ ≤ 0 trece).
  **N2 / N4 cu piesa:** se notează ca la S234 pasul 8 — răspunsul scris cu argmax pe (1 − λ) · p_model + λ · q_tabel(·
  | tot ce e înainte), λ = 0,07, aceeași tăiere și aceeași unealtă de notare; A = λ = 0. Zgomotul = |(B − A) pe
  întrebările de rang par − (B − A) pe cele de rang impar| (rangul în fișierul examenului). Trece dacă **B − A ≥ −2 ×
  zgomotul** (deci dacă zgomotul e 0, B nu are voie să piardă nicio întrebare). N3 și N5: „nu se aplică” (nu au fost
  cerute; N3 are aceeași buclă de scris ca N2, N5 e altă unealtă — nu le rulez).
- **L-3 — la scris, regula S234 „memoria nu strică” trece din nou** (argmax și 0,8, semințele 1 și 2, aceleași 200 de
  începuturi, λ = 0,07, ordinul 4). Cum o verific: generez cu piesa cele trei brațe; dacă ies **simbol cu simbol egale**
  cu `T1_007_argmax` / `T1_007_t08_s1` / `T1_007_t08_s2` din S234, măsurile a1 / a2 / b sunt aceleași și verdictul S234
  („memoria nu strică” la argmax și la 0,8) se repetă — îl recalculez cu `judeca` din aceleași cifre. Dacă vreun braț
  diferă, îi refac căutarea (aceeași unealtă S234, `cauta`) și aplic `judeca` față de `oprit_*` și zgomotul din S234.
- **L-4 — costul.** (a) **tabelul în RAM ≤ 2 GB**: măsurat ca vârful memoriei de lucru a procesului (PeakWorkingSetSize,
  psutil) minus memoria de lucru de dinainte de încărcarea tabelului, într-un proces separat care doar încarcă tabelul
  și face toată notarea B a românei + 2.000 de pași de scris; tabelul e deschis prin mmap (paginile atinse intră în
  memoria de lucru). Scriu și mărimea lui pe disc (9,42 GB): încărcat întreg nu ar încăpea în 2 GB. (b) **încărcarea
  ≤ 2 min**: timpul constructorului piesei (cele 21 de sume SHA-256 + deschiderea), cu fișierele cum sunt pe disc
  (fără să golesc memoria Windows). (c) **≤ 0,1 ms / simbol la scris**: timpul piesei (q pe tot vocabularul + amestecul)
  pe pas de scris, fără pasul modelului, media pe toți pașii brațului B argmax (200 × 96 = 19.200 de pași).
- **Verdictul:** **„gata de pornit”** dacă L-0 … L-4 trec toate; altfel **„nu se pornește”** + care a picat (și cu cât).

## Să nu uit

- Nimic în `kronos/` (dacă piesa nu se poate lega fără — `oprit` și scriu ce ar trebui schimbat); nimic în
  `module/examen_bpb.py`, contracte, paznic, jurnal; nicio configurare existentă schimbată; nimic în date; nu scriu în hub.
- Modulul nou intră în lista `MODULE` din `teste_contracte/` (cu un tabel mic făcut de test) și are fișa
  `module/manifeste/memorie_numarata.toml`; teste: λ = 0 = modelul la bit, un text mic cu numărări cunoscute, refuză un
  tabel cu suma greșită.
- `laborator-ocupat.txt` = LIBER la sfârșit, și dacă pică ceva. Suma `model.pt` și a tabelului și după.

## Predicția mea (scrisă acum)

- L-0 trece: **97 %** (la λ = 0 piesa nu face nimic).
- L-1 trece: **90 %** (aceeași formulă; singurul risc: ordinea operațiilor în virgulă mobilă, mult sub 5e-6).
- L-2 trece toată: **45 %**. Cred că B **ajută** la fabule și europarl (text românesc obișnuit) și poate la numere; la
  cod și la `examen_bpb` (alt fel de text decât tabelul) mi-e frică de un Δ mic pozitiv peste zgomot. N2 / N4: aștept
  51 / 153 (ca S234 λ = 0,07) față de 50 / 153 → trec.
- L-3 trece: **90 %** (aștept simbol cu simbol aceleași brațe ca S234).
- L-4: (a) ≤ 2 GB **50 %** (notarea românei atinge multe pagini din cele 9,4 GB); (b) ≤ 2 min **85 %**; (c) ≤ 0,1 ms
  **45 %** (patru căutări binare în fișiere mari + un vector de 16.384 pe pas).
- „Gata de pornit” (toate): **~15 %**. Cifrele pe care le aștept: B română 1,10918; N1 0,2174; `examen_bpb` A 1,5091 →
  B ~1,49–1,52; cod A 0,8849 → B ~0,88–0,90; RAM ~1–4 GB; încărcarea ~40–90 s; ~0,05–0,3 ms / simbol.

## Ce a ieșit

*Adăugat la 2026-12-25 10:38, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

Cifrele probei (fără antrenare; `lucru/s240/s240.json`, rularea 09:41–10:14 prin cascadă, cod 0, 1.975 s, doar procesor):

- Sumele: `model.kgr` `98c154eb…899208a7` ✓; `model.pt` `b10f71f0…27b901` înainte = după ✓; tabelul `11a274fe3f06…a9d3` ✓ (21 sume recalculate la încărcare).
- **L-0:** model singur = piesa implicită = piesa cu λ = 0, la bit, la toate notele (română 1,144049450566975; `examen_bpb` 1,5091276807237952; cod 0,8848831714456424; numere 0,482243413178535; fabule 0,8441666276728579; europarl 0,7772668682040058; N1 0,2407763755022147). Scrisul cu λ = 0, argmax = `oprit_argmax` S234 simbol cu simbol. Față de S228 (alt proces): română diferă cu 3,9e-10, fabule cu 8,2e-10, europarl cu 4,3e-10; `examen_bpb`, cod, numere identice. **Trece** (pragul: la bit în aceeași rulare).
- **L-1:** B română 1,1091821752 (S229 1,1091821752), N1 0,2174044 (S229 0,2174044). **Trece.**
- **L-2:** Δ = 100·(B − A)/A, zgomot = |pare − impare|: `examen_bpb` +0,003 % (zgomot 0,175) trece; cod −2,699 % trece; europarl −2,754 % trece; **numere +1,231 % (zgomot 0,082; prag 0,163) PICĂ**; **fabule +0,401 % (zgomot 0,137; prag 0,275) PICĂ**; N2 A 50 / B 51 (zgomot 1) trece; N4 153 / 153 trece. **Pică (numere, fabule).**
- **L-3:** cele trei brațe B (argmax, 0,8 s1, 0,8 s2) = `T1_007_*` din S234 simbol cu simbol → „memoria nu strică” la argmax și la 0,8, din nou. **Trece.**
- **L-4:** (a) RAM: vârful memoriei de lucru +2,61 GB (> 2 GB) **pică**; (b) încărcarea 13,2 s (≤ 2 min) trece; (c) 0,382 ms / simbol la scris (0,404 și 0,397 la 0,8; prag 0,1) **pică** (de ~3,8 ori peste).

## Verdictul

*Scris la 2026-12-25 10:40, strict după pragurile de mai sus.*

**„Nu se pornește” — au picat L-2 (numere +1,23 % față de pragul 0,16 %; fabule +0,40 % față de 0,27 %) și L-4 (RAM 2,61 GB față de 2 GB; 0,38 ms / simbol față de 0,1 ms).** L-0, L-1 și L-3 trec: piesa e aceeași matematică cu unealta S229 / S234 și oprită nu schimbă nimic. Câștigul la română (−3,05 %), cod (−2,70 %) și europarl (−2,75 %) rămâne, dar nu e suficient după regula scrisă înainte.

Predicțiile mele: L-0 97 % ✓, L-1 90 % ✓, L-2 45 % ✗ (am greșit locul: am crezut că fabule ajută și că riscul e la cod / `examen_bpb`; a fost invers), L-3 90 % ✓, L-4 (a) 50 % ✗, (b) 85 % ✓, (c) 45 % ✗; „gata de pornit” ~15 % → nu.
