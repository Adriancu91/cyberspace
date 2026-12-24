# Pre-înregistrare: S229 — C-210 A-2, „memoria numărată la ieșire” pe modelul nopții 1 a brațului A (doar procesor)

<!-- scrisa: 2026-12-24T09:10 -->
*Scrisă la 2026-12-24 09:10, înainte de orice cifră a probei: nicio notare cu tabel n-a rulat, nicio numărare din
textul de învățare n-a rulat. Unealta și testele ei (pe texte mici, făcute de test) există deja; singurele „cifre”
văzute până acum sunt mărimile și sumele textului de reglaj (mai jos), fără model. Pragurile sunt ale centrului
(cererea `idei/2026-12-23-adrian-memoria-numarata/PASUL-3-KRONOS.md`, copiată în coadă la S229 de supraveghetor),
copiate neschimbat; unde le strâng, scriu de ce. După ce proba a început, textul de mai jos nu se mai schimbă; la
închidere se adaugă doar „Ce a ieșit” și „Verdictul”.*

## Întrebarea

**Dacă lângă Kronos punem, la ieșire, un tabel care numără „ce simbol urmează” după ultimele 1–4 simboluri, numărat din
același text din care a învățat, și amestecăm cele două probabilități, scade nota la română (biți pe octet) destul cât
să merite legat — fără să strice conversația?**

(Sarcina S229 din `plan/coada.md`, aprobată de Adrian, hub `DECIZII.md` 24 dec 07:08, „Da LA amândouă”, punctul 1;
granițele Kronos 2 — notări — și 5 — unealtă nouă în `unelte/`.)

## Ce rulează

- **Modelul:** `lucru/os/S228_bratA/model.pt` (copia din S228 a modelului nopții 1 a brațului A, 12 × 768);
  `model.kgr` din același dosar are SHA-256 `98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7`
  (verificat la pornire; altă sumă → `oprit`, nimic notat). Nota se face pe `model.pt` (cel notat la S228); unealta îi
  scrie suma înainte și după. Nu se antrenează și nu se schimbă nimic în el. Doar procesor (`CUDA_VISIBLE_DEVICES=-1`).
- **Unealta:** `unelte/a2_memoria_numarata.py ruleaza` (nouă) + `teste/test_a2_memoria_numarata.py` (9 teste: numărările
  = cele numărate de mână pe un șir mic, pe una și pe trei bucăți; un text mic cu numărări cunoscute; q e o
  distribuție întreagă — suma pe tot vocabularul = 1; λ = 0 = modelul la bit; T2 numără doar textul neatins).
- **Tabelul T1:** numărări (context, simbolul următor) pentru contexte de 1, 2, 3, 4 simboluri (vocabularul Kronos,
  16.384), din **textul de învățare al brațului A** = primele **2.807.136** ferestre ale pachetului
  `lucru/pachet_os/S225_A_v1_t304` (116.964 pași × 24 = cât a văzut noaptea 1), fiecare de 516 simboluri (context + K)
  din șirul unic `lucru/bucati/w2conv_kc1_be12`. O pereche se numără o dată pentru fiecare fereastră care o cuprinde
  întreagă (de câte ori a văzut-o modelul). Filtrele sunt ale pachetului V1: fără TinyStories / fabule_ro /
  cod_instruct, fără EC-1 ținut deoparte (bucata de conversație e `conv_ec1_be12`, fără setul ținut deoparte), fără
  validări și examene (care sunt fișiere separate de `antrenare.txt`). *De știut:* în faza a doua (după 121,6 minute)
  ferestrele au 513 simboluri, nu 516; numărând 516 la toate, numărăm cel mult 3 simboluri în plus pe fereastră (sub
  0,6 %) — scris aici, nereparat. Ca să încapă pe procesor, unealta ține doar contextele și perechile care apar în
  textele notate (proba + reglajul); pentru acelea numărarea e exactă.
- **Coborârea și netezirea (α):** q₀(w) = (c(w) + 1) / (N + V); q_k(w | h) = (c(h, w) + α · q_{k−1}(w | h′)) / (c(h) + α),
  h′ = h fără simbolul cel mai vechi; c(h) = 0 → q_{k−1}. Contextul tabelului = simbolurile de dinainte din același text
  (cel mult 4). Primul simbol al fiecărui text rămâne cu probabilitatea uniformă, ca la examen.
- **Amestecul:** (1 − λ) · p_model + λ · q_tabel pe simbolul adevărat (ambele distribuții întregi, deci și amestecul).
  **Un singur λ și un singur α, aleși DOAR pe reglaj** (cea mai mică notă pe reglaj), apoi aplicați neschimbați pe
  română și pe N1.
- **Grila:** α ∈ {1, 4, 16, 64, 256}; λ ∈ {0,005; 0,01; 0,02; 0,03; 0,05; 0,07; 0,1; 0,15; 0,2; 0,3; 0,4} (55 de
  perechi).
- **Bucata de reglaj (text scris de oameni, nici în învățare, nici în vreun examen):** din fiecare dintre cele trei
  validări curate ale românei, textul de DUPĂ bucata examenului (examenul ia primele 100.000 de litere, tăiate la text
  întreg), următoarele ~50.000 de litere, tot tăiate la text întreg. Validările nu sunt în învățare (sunt și pe lista
  „de ferit” a uneltelor de hrană), iar examenul român, `examen_validari_ws` și martorii folosesc doar primele 100.000
  de litere:
  - `date/ws/curat/wikipedia_ro/validare_curata.txt` de la litera 99.707: 49.993 litere, 52.444 octeți, SHA-256
    `56b9dd79c01720600a1abe6bb60f596d9265aa4f0a00e436512fd26948163816`;
  - `date/ws/curat/fineweb2_ro/validare_curata.txt` de la litera 96.545: 36.661 litere, 37.827 octeți, SHA-256
    `f00a3246632fc64ed447f95eba1e6dd12527a9b2c2ba55b823bbf7ad2fd97010`;
  - `date/ws/curat/wikisource_ro/validare_curata.txt` de la litera 74.461: 49.410 litere, 53.601 octeți, SHA-256
    `f14d0e50fb7b30baec8a86c1f03df765eedead04df6e868aa35b3377b02e3ffc`.
- **Notele, cu și fără tabel:** româna = cele trei texte ale examenului român (`module/examen_romana.py`, aceleași
  bucăți de câte 512 simboluri ca `biti_pentru`), biți / octeți pe toate trei; N1 = EC-1
  (`docs/conversatie/ec1/conv_tinut_deoparte.jsonl`, manifestul neschimbat, aceleași simboluri ca
  `examen_ec1.biti_raspuns`).
- **Zgomotul:** jumătățile probei — bucățile de 512 simboluri pare / impare, pe toate cele trei texte; câștigul (în %)
  pe fiecare jumătate; **zgomotul = diferența întreagă |câștig_pare − câștig_impare|** (nu jumătatea ei: mai strict).
- **Văzut / nevăzut:** un simbol al românei e „văzut” dacă cele 12 simboluri dinaintea lui apar împreună într-o fereastră
  văzută (hash de 64 de biți); simbolurile cu mai puțin de 12 înainte nu intră în niciuna. **Unde ajută:** continuare de
  cuvânt / început de cuvânt / nume (literă mare la început de cuvânt, nu după . ! ? :) / cifre / altele (semne).
- **T2:** pe disc există text scris de oameni pe care modelul nu l-a citit, în afara examenelor și fără nimic descărcat:
  părțile din `wikipedia_ro`, `fineweb2_ro`, `wikisource_ro` (în șir, după hartă) pe care **nicio** fereastră văzută nu
  le-a atins (nu sunt textele scoase la V1: acelea sunt TinyStories / fabule / cod_instruct, nefolosite). T2 = T1 + acel
  text (o pereche intră doar dacă toate simbolurile ei sunt neatinse și în aceeași sursă, o dată). T2 își alege α, λ tot
  doar pe reglaj. Pragurile de mai jos se judecă pe **T1** (cererea); T2 e scris alături.
- **Costul:** memoria tabelului ținut (GB), timpul numărării, ms pe simbol la căutarea simbol cu simbol (4 ordine, ca la
  generare). *De știut:* tabelul ținut e doar pentru textele notate; un tabel întreg (pentru generare liberă) ar fi mult
  mai mare — scriu cât, ca estimare, în raport.

## Pragurile (ale centrului, neschimbate; strânse unde scrie)

- **A2-1 (ajută), pe română, T1:** câștig = (nota modelului − nota cu tabel) / nota modelului.
  - câștig **≥ 2 % și > 2 × zgomotul** → „merită legat”;
  - câștig 1–2 % → „mic, se reține”; **strâns:** și un câștig ≥ 2 % care NU trece de 2 × zgomotul intră tot aici;
  - câștig < 1 % (și orice câștig negativ) → „nu merită la mărimea aceasta”.
- **A2-2 (merge și fără):** cu λ = 0, notele identice cu ale modelului la ultima cifră scrisă: româna **1,144049**
  (S228: 1,1440494509570758) și N1 **0,2408** (S228: 0,24077634521558874). Dacă nu → proba e greșită (nu se judecă A2-1).
- **A2-3 (nu strică conversația):** N1 cu tabel (același α, λ) nu e mai slab cu mai mult de **0,002** (N1 cu tabel −
  N1 fără ≤ 0,002). Dacă A2-1 zice „merită legat” dar A2-3 pică → „ajută româna, strică conversația” (nu se leagă așa).

## Predicția (scrisă înainte)

- **Centrul:** română −1 … −3 %; pe nevăzut < 1 %.
- **A mea (executantul):** T1: α ales 16 sau 64, λ ≈ 0,03–0,07; câștig la română **≈ 1,2 %** (1,144 → ~1,130);
  zgomotul ~0,3 puncte; văzut ~2,5 %, nevăzut ~0,4 %; unde ajută cel mai mult: nume și cifre, apoi continuare de cuvânt;
  N1 aproape neschimbat (+0,000 … +0,001, puțin mai slab: tabelul nu știe forma de conversație). T2: cu ~0,1–0,3 puncte
  peste T1. Deci verdictul pe care îl aștept: **„mic, se reține”**.

## Să nu uite

- Rezultatul negativ se scrie la fel de limpede ca unul pozitiv.
- Legarea în Kronos / OS, dacă trece, e hotărâre separată a lui Adrian.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nimic în datele de învățare; nu se scrie în hub.

## Ce a ieșit

*Adăugat la 2026-12-24 09:18, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Nu e antrenare; cifrele probei, din `lucru/a2/s229.json`, rularea `lucru/cascada/S229.log`, 09:09:20 – 09:16:27, cod 0.)

- **Ora pre-înregistrării:** antetul zice 09:10, dar ea a fost urcată la **09:07:45** (commit 8a92a46), înainte de
  pornirea probei (09:09:20). Ora din antet era o estimare greșită cu ~2 minute; nicio cifră nu exista atunci.
- **Suma modelului:** `model.kgr` `98c154eb…08a7` ✓; `model.pt` `b10f71f0…b901`, aceeași înainte și după.
- **Numărarea T1:** 2.807.136 ferestre × 516, tot șirul (1.350.104.629 poziții), 1.448.482.176 de „vederi” de simbol;
  143.390 de poziții notate (proba + reglaj + N1); contexte cerute 8.090 / 71.086 / 109.564 / 123.196 (ordinele 1–4).
  **T2:** în plus 20.270.178 de simboluri scrise de oameni (wiki / web / cărți) neatinse de nicio fereastră văzută.
- **Alegerea pe reglaj:** T1 **α = 1, λ = 0,07** (reglaj 1,252090 → 1,233497); T2 α = 1, λ = 0,07 (→ 1,233086).
  *De știut:* α = 1 e **marginea de jos a grilei** (cea mai mică valoare încercată); grila nu se lărgește după cifre.

| | fără tabel | T1 | T2 |
|---|---|---|---|
| româna (3 texte) | **1,144049** | **1,109182** (−3,048 %) | 1,107549 (−3,190 %) |
| — wikipedia | 0,940105 | 0,889088 | 0,887781 |
| — web | 1,241846 | 1,231710 | 1,231482 |
| — cărți | 1,287157 | 1,242799 | 1,239019 |
| câștig pe jumătăți (pare / impare) | | 3,089 / 3,006 % → zgomot **0,083** | 3,197 / 3,185 % → 0,012 |
| N1 (EC-1) | **0,2408** (0,240776) | **0,2174** (−0,0234) | 0,2172 (−0,0236) |
| văzut (12 înainte în învățare; 3.767 simb.) | | −13,79 % | −13,78 % |
| nevăzut (80.498 simb.) | | **−2,74 %** | −2,89 % |
| continuare de cuvânt (26.735) | | −8,33 % | −8,51 % |
| început de cuvânt (36.273) | | −1,92 % | −2,08 % |
| nume (4.124) | | −4,46 % | −4,54 % |
| cifre (2.562) | | **+0,18 % (mai rău)** | +0,19 % |
| semne / altele (14.604) | | −0,41 % | −0,48 % |

- **λ = 0:** româna 1,1440494116 (S228: 1,1440494510; diferența 4·10⁻⁸) și N1 0,2407764 (S228: 0,2407763) — identice la
  ultima cifră scrisă (1,144049 și 0,2408).
- **Costul:** tabelul ținut (doar contextele textelor notate) 0,018 GB; numărarea 5,5 min pe 6 procese (+ 1,5 min
  modelul); căutarea simbol cu simbol 0,061 ms / simbol (4 ordine, în Python). Un tabel întreg, pentru generare liberă,
  NU l-am făcut: e mărginit de ~1,35 mld. de poziții × 4 ordine; la ~12 octeți pe intrare, între ~15 și ~65 GB
  (estimare, nemăsurată).
- **Verificare informativă, după rezultat (nu schimbă nimic din praguri):** la N1, 55 % din simbolurile notate au
  contextul de 12 simboluri prezent undeva în bucata de conversație din învățare (`chat_dialog` 98 %, `chat_social`
  89 %, `text` 49 %, `chat_calcul` 43 %, `chat_fapt` 25 %); 860 din 1.500 de răspunsuri (cu ultimele 4 simboluri ale
  promptului) apar întocmai acolo — răspunsuri scurte și tipice („Cu plăcere!” etc.), nu copii ale înregistrărilor
  (acelea au fost scoase la S217). Deci câștigul la N1 vine mai ales din formulele repetate ale conversației.
  (`lucru/cascada/S229_proba/scurgere_n1.py` → `scurgere_n1.json`.)

## Verdictul

*Strict după pragurile de mai sus, pe T1.*

- **A2-2 (merge și fără): TRECE** — cu λ = 0 notele sunt ale modelului (1,144049; 0,2408).
- **A2-1 (ajută): „MERITĂ LEGAT”** — câștig la română **3,048 % ≥ 2 %** și **> 2 × zgomotul** (2 × 0,083 = 0,166).
- **A2-3 (nu strică conversația): TRECE** — N1 cu tabel 0,2174, cu 0,0234 **mai bun** (pragul: cel mult 0,002 mai slab).
- **Predicțiile:** a mea (≈ 1,2 %, „mic, se reține”) a fost **greșită** — câștigul e de ~2,5 ori mai mare; a centrului
  la română (−1 … −3 %) e la marginea de sus (3,05 %), iar „pe nevăzut < 1 %” e **infirmată**: pe nevăzut −2,74 %.
- **Ce NU spune proba:** α ales e la marginea grilei; tabelul e numărat doar pentru textele notate (generarea liberă
  ar cere tabelul întreg, ~15–65 GB, nemăsurat); la cifre tabelul strică puțin (+0,18 %). Legarea în Kronos / OS e
  hotărârea separată a lui Adrian.
