# R4 — cum se rulează (întâi pe TUF, apoi pe workstation; textele rămân pe mașini)

**Regula lui Adrian (23 dec 2026 10:48): doar examen, niciodată text de învățare; textele nu intră în hub.**
**Rularea pe TUF (Adrian, 23 dec 19:44):** de Laborator, abia după ce centrul a verificat programul; date publice;
programul citește `robots.txt` și se oprește dacă interzice sau la orice eroare, **în afară de 404 / 410** („nu
există” = fără restricții, hotărârea lui Adrian 23 dec 23:09, scrisă în jurnal și în manifest la `"robots"`, din
versiunea 1.3); fișierele rămân pe TUF; fără să
încurce bancul și simulările (cel mult o cerere la 2 s, câteva zeci de fișiere mici).
**Pazele cerute de centru (23 dec 20:22), în `aduce.py` de la versiunea 1.1:** nicio redirecționare spre altă gazdă
(se refuză, rând în jurnal); cel mult **50 MB pe fișier** (`--max-fisier-mb`) și **3 000 MB în total** descărcați și
scriși (`--max-total-mb`) — la plafonul total se oprește curat, scrie manifestul cu ce are (`"oprit"`) și iese cu
codul 2; numele `.zip` trec prin aceeași curățare a caracterelor ca PDF-urile; pauza nu coboară sub 2 s.
`DEST` = un dosar în afara hub-ului și în afara datelor de antrenare (TUF: de ex. `~/kronos-r4`; workstation:
`D:/kronos/examene_r4`). Programele sunt doar Python standard; `scurgeri.py` cere numpy, la `.parquet` și pyarrow.
Nu se instalează nimic.

## Întâi harta (versiunea 1.4; centrul, 24 dec 00:12)
Prima rulare pe TUF (23 dec 23:43–23:52) a adus **0 fișiere**: `/2024/` și `/2025/` dau 404 (și pe http), `/2026/`
merge doar pe http, iar toate cele 21 de legături .zip ale lui 2026 dau 404. Din manifestul de atunci nu se vede
de ce (nu scria ce era scris în `href` și nici paginile citite). De aceea, **înainte de o nouă aducere:**

| pas | comanda (din `examene/r4/program/`) | ce iese | durata |
|---|---|---|---|
| H0 | `python3 -m unittest test_r4` | 28 de teste „OK” | ~2,5 min |
| H1 | `python3 aduce.py --dest ~/kronos-r4-harta --harta` | `HARTA_R4.json` (cel mult ~900 kB), sumă și mărime tipărite | ~2–5 min (cel mult 120 de pagini, câte una la 2 s) |

`--harta` **nu descarcă niciun fișier**: citește `robots.txt` (aceleași reguli), pagina de pornire `/`, paginile
anilor `/2024/`, `/2025/`, `/2026/` (cu încercarea pe http dacă https nu merge) și paginile aceleiași gazde legate de
ele (primul nivel). Nu cere niciodată un .pdf / .zip, nici o altă gazdă; o „pagină” care răspunde cu alt fel de
conținut decât HTML se închide necitită. Pentru fiecare pagină: codul, adresa finală, felul conținutului, titlul,
`<base href>`, `<meta refresh>`, și legăturile (`href` întocmai, adresa întreagă, textul, gazda, felul:
`pagina` / `fisier` / `alta_gazda`); la sfârșit `legaturi_pe_gazda` și `fisiere_pe_gazda`. **`HARTA_R4.json` merge în
hub așa cum e** (de ex. `laborator-tuf/r4/HARTA_R4.json`): are doar adrese și texte de legături, niciun subiect.
Dacă harta arată că fișierele stau pe **altă gazdă** decât `subiecte.edu.ro`, programul nu le ia până nu hotărăște
centrul (nimic din alte site-uri fără întrebare). Din 1.4, și aducerea obișnuită scrie în manifest `pagini` (fiecare
pagină încercată și ce a răspuns) și `legaturi_negasite` (`href` întocmai, pagina, textul, eroarea) și ține seama de
`<base href>`, cum face un browser.

## Ce a arătat harta și ce s-a reparat (versiunea 1.5; centrul, 24 dec 01:20)
Harta (`laborator-tuf/r4/HARTA_R4.json`, Laboratorul 24 dec 00:51, 20 de cereri, niciun fișier) arată:
- toate cele 36 de legături spre fișiere sunt pe `subiecte.edu.ro` — **nu trebuie altă gazdă**;
- `/2024/` și `/2025/` dau 404 pe https și pe http; `/2026/` merge **doar pe http**; pornirea `/` trimite la `/2027/`
  (anul școlar curent, care nu e în `PREINREGISTRARE.md` și nu se ia);
- pagina EN VIII (`…/2026/evaluarenationala/index.html`) și cea de Bac leagă `legislatie`, `modeledesubiecte` și
  `Subiecte_si_bareme` — **dosare legate fără bară la capăt**; simularea leagă `simulare_en_VIII` și `simulare_bac_XII`.
**De ce 0 fișiere:** căutarea desfăcea legăturile unei astfel de pagini față de adresa cerută (`…/Subiecte_si_bareme`),
nu față de cea la care a dus serverul (`…/Subiecte_si_bareme/`); așa `EN_VIII_2026_Matematica.zip` ajungea la
`…/evaluarenationala/EN_VIII_2026_Matematica.zip` (404). La fel `bacalaureat/probescrise` (404). Paginile `index.html`
(olimpiadele) au mers — de aici cei 96 MB de arhive de olimpiadă, toate respinse apoi la clasificare.
**Ce face 1.5:** (1) baza legăturilor = adresa finală, ca la un browser; (2) dacă pagina pare un dosar fără bară
(fără `<base href>`) și o legătură dă 404, o singură încercare a aceleiași legături citite „ca în dosar” (aceeași gazdă,
același `href`; în manifest `citita_ca_dosar`, în jurnal „a doua citire a legăturii”); (3) sub pagina anului doar
ramurile `evaluarenationala`, `bacalaureat`, `simulare`, fără `legislatie` (`RAMURI`, `pe_ramura`); (4) o arhivă
nerecunoscută de clasificare se descarcă doar pe aceste ramuri; (5) adâncimea 5; `--harta --adancime` până la 3;
(6) `pagini` scrie și `url_final`.

**Predicția, scrisă înainte de rulare** (după legăturile pe care rularea din 23 dec le-a găsit, dar le-a desfăcut greșit):
la rularea 1.5 pe TUF, pentru 2026 se găsesc **cel puțin 16 arhive .zip** pe ramurile EN / Bac / simulare (EN VIII:
română, română rezervă, română modele, matematică, matematică rezervă, matematică model; simulări: 4 EN + E.a + E.c;
Bac august: E.a, E.a rezervă, E.c, E.c rezervă) și **0 legături negăsite** la ele; 2024 și 2025: 404, scris în jurnal.
Mai puțin de 16 = căutarea e tot greșită → manifestul (fără texte) vine în hub și repar din nou, fără să ghicesc.
**Mărimea examenului:** cu un singur an (2026), R4-EN are cel mult ~5 documente pe probă (examen, rezervă, model,
2 simulări). La matematică Subiectul I are 6 întrebări cu a)–d) → ~30 de grupuri; la română numărul de întrebări cu
literă nu îl știu (nu am văzut niciun subiect). Pragul de valabilitate din `PREINREGISTRARE.md` §5 rămâne **neschimbat**:
sub 40 de grupuri după scoatere, R4 doar se scrie și nu judecă nimic. Cifra adevărată o dă `raport_construire.json`.

## De ce examenul a ieșit mic și ce s-a reparat (versiunea 1.6; centrul, 24 dec 02:14)
Aducerea 1.5 (TUF, 24 dec 01:57–02:00) a mers: 22 de arhive, 69 de PDF-uri, 0 negăsite. Dar `construieste.py` a dat
**14 itemi** (R4-BAC-MAT 3, R4-BAC-RO 5, R4-EN-MAT 6, R4-EN-RO 0): al doilea cititor (`pdftotext`) a scos **22 din 36**
de grupuri. Din `laborator-tuf/r4/raport_construire.json` (fără texte) se vede:
- **toate** cele 15 grupuri de matematică de Bac și 6 din 12 de la EN matematică au fost scoase; la română doar 2 din 7
  — deci nepotrivirea stă **la formule**, nu la diacritice;
- la modelele și simulările EN matematică, 9–10 din 12 itemi aveau „variantă goală (probabil formulă sau desen)”;
- cele 3 grupuri R4-BAC-MAT rămase erau, de fapt, **`E_c_istorie_…`** (clasificarea lua orice `E_c_` drept matematică).
**Cauza, refăcută pe PDF-uri făcute aici** (`TestCititor16`): (1) Word pune formulele (MathType) în **obiecte /Form**,
chemate din pagină cu `Do`. Cititorul propriu 1.5 nu urma `Do`: lipea textul formelor la **sfârșitul paginii**, fără
locul lor și cu fonturile paginii (același nume `/F1`, alt font). Așa variantele cu formule ieșeau goale
(„a) b) c) d)”) și textul formulelor ajungea la alt item — `pdftotext` le pune la locul lor. (2) Un exponent mic și
ridicat (x², ca în Word: 7,5 pt, 4 pt mai sus) urca pe un **rând separat** la cititorul propriu, nu la `pdftotext`.
**Ce face 1.6** (doar cititorul și raportul; regula de comparare și pragul din `PREINREGISTRARE.md` neschimbate):
1. `pdftext.py`: `Do` pe un obiect /Form îl citește **pe loc**, cu matricea lui și cu fonturile lui (cel mult 8
   niveluri, fără cercuri); fonturile se țin pe resursă, nu se mai amestecă între pagină și forme;
2. `pdftext.py`: două bucăți sunt pe același rând dacă înălțimile lor se suprapun pe cel puțin jumătate din cea mai mică
   (`_acelasi_rand`) — la litere de aceeași mărime e exact regula de dinainte; exponenții și indicii rămân pe rândul
   lor; numărătorul unei fracții (o literă întreagă mai sus) rămâne pe rândul lui, ca la `pdftotext`;
3. `comun.py` / `construieste.py`: Bac E.c **istorie** nu mai intră (`alta_proba_e_c`; raport: `scoase_bac_e_c_istorie`);
4. `raport_construire.json` primește **numărători, fără texte**: la fiecare grup scos, `de_ce` (lipsește la al doilea /
   altă literă corectă / unde diferă: enunț sau variantă / lungimile / câte cifre, litere, semne matematice sunt doar
   la unul / cele mai dese 6 semne diferite, ca nume Unicode, de ex. `U+2212 MINUS SIGN`) și `de_ce_pe_scurt`; la
   fiecare fișier, `numarate`: câți itemi numerotați are fiecare Subiect, câți au semnele „a) b) c) d)”, „A. B. C. D.”,
   „A) …”, „a. …”, „(a) …”, căsuțe, „adevărat / fals”, și de ce lipsește litera din barem (item negăsit / nicio literă /
   mai multe). Tăierea rămâne doar pe „a) b) c) d)”: numărătorii doar arată cum sunt scrise variantele la română.

**De rulat pe TUF (Laboratorul), doar pasul 3 — fișierele sunt deja în `~/kronos-r4-b`, nu se descarcă nimic:**
`python3 -m unittest test_r4` (35 „OK”), apoi `python3 construieste.py --dest ~/kronos-r4-b --al-doilea pdftotext`.
Înapoi în hub: `raport_construire.json` și `SHA256SUMS` (manifestul surselor nu se schimbă).
**Predicția, scrisă înainte de rulare:** R4-EN-MAT trece de la 12 la **cel puțin 30** de grupuri tăiate de cititorul
propriu (variantele cu formule nu mai ies goale) și **cel puțin două treimi** dintre ele rămân la compararea cu
`pdftotext`; R4-BAC-MAT pierde cele 3 grupuri de istorie; R4-EN-RO rămâne probabil **0** — numărătorii vor arăta de
ce (dacă variantele la română sunt scrise altfel decât „a)–d)”, schimbarea tăierii se face într-o versiune următoare,
cu test, înainte de orice notare). Dacă predicția nu se împlinește, `de_ce` arată unde, fără să văd vreun text.

## Raportul 1.6 și ce s-a reparat în 1.7 (centrul, 24 dec 03:01; raportul Laboratorului 03:05)
Pasul 3 cu 1.6 (TUF, fără descărcare): **38 de grupuri, 20 la fel** (R4-EN-MAT 13, R4-BAC-MAT 2, R4-BAC-RO 5,
R4-EN-RO 0). Predicția mea (EN-MAT ≥ 30 de grupuri) **nu s-a împlinit**: EN-MAT a avut doar 17 grupuri tăiate. Din
`laborator-tuf/r4/raport_construire.json` (fără texte) se văd trei cauze:
1. **Baremul EN matematică: 19 itemi cu „niciun item numerotat în barem”** (5 + 5 + 3 + 4 + 2), câte unul din
   Subiectele I / II pe fișier. Bănuiala (verificată doar pe texte făcute aici): baremul are sus un rând de
   instrucțiuni care începe cu „SUBIECTUL I și SUBIECTUL al II-lea: se punctează doar rezultatul…”; programul lua
   **prima** apariție a titlului, iar acolo nu e niciun item. 1.7 ia **prima apariție după care vin itemi numerotați**
   (dacă nu e niciuna, prima, ca înainte) și scrie în raport câte titluri are fiecare Subiect și câte au itemi după ele.
   Dacă bănuiala e greșită, numărătorii `titlul Subiectul …` și `barem: itemi numerotați …` arată asta.
2. **10 grupuri „semne diferite” = fontul Symbol** (Word, formulele vechi): cititorul propriu citea un font Symbol fără
   /ToUnicode ca WinAnsi — „-” în loc de „−”, „p” în loc de „π”, „×” în loc de „⋅”, „®” în loc de „→”, „³” în loc
   de „≥”, „D” în loc de „∆”, „¢” în loc de „′” (exact perechile din raport). 1.7 are codificarea proprie a fontului
   Symbol (tabelul Adobe; `_SYMBOL`, `_e_symbol`), probată pe un PDF făcut aici: ambii cititori dau la fel. Un grup avea
   în plus 4 semne de control (U+0001) pe care `pdftotext` nu le scrie: 1.7 nu le scrie nici el.
3. **R4-EN-RO = 0:** la română variantele sunt scrise **„a. b. c. d.”** (4 itemi pe fișier, 0 cu „a)”). 1.7 le taie
   **doar la română**, cu aceleași verificări (patru, în ordine, nevide, diferite, niciuna în enunț); litera din barem
   poate fi „c)” sau „c.”, tot **una singură**. La matematică tăierea rămâne doar „a)”. Raportul scrie cum e scrisă
   litera în barem („c)”, „c.”, „răspuns corect”, fără semn).
4. **8 grupuri „aceleași semne, altă ordine”** (toate la Bac, informativ): nu le ghicesc. Raportul 1.7 scrie la fiecare
   grup scos **forma diferenței**, doar numere: câte bucăți diferă, cât de mari, ce fel de semne sunt în ele, unde
   începe prima (procent din lungime) și câte rânduri are textul la fiecare cititor.
**Neschimbate:** regula de comparare (același text fără spații și aceeași literă corectă la ambii cititori), pragul de
40 de grupuri la R4-EN, `PREINREGISTRARE.md` (`8c0037b5…`). Teste: **41 / 41** (`TestCititor17`, 6 noi).
**Predicția, scrisă înainte de rulare:** R4-EN-MAT **≥ 32** de grupuri tăiate și **≥ 28** la fel; R4-BAC-MAT **≥ 8 / 14**
la fel; R4-EN-RO: dacă baremul scrie litera „c)” sau „c.”, **≥ 16** grupuri; altfel 0, și numărătorii arată cum e
scrisă. Cu ambele, R4-EN ar trece de 40. Dacă nu, `de_ce` și numărătorii arată unde, fără să văd vreun text.

## Raportul 1.7 și ce s-a reparat în 1.8 (raportul Laboratorului 24 dec 04:16)
Pasul 3 cu 1.7 (TUF, fără descărcare): **57 de grupuri, 37 la fel** — R4-EN-MAT **30**, R4-BAC-RO 5, R4-BAC-MAT 2,
R4-EN-RO **0**. Deci **R4-EN = 30, sub pragul de 40**. Predicția 1.7: EN-MAT ≥ 32 tăiate și ≥ 28 la fel — **împlinită**
(36 tăiate, 30 la fel); BAC-MAT ≥ 8 / 14 — **neîmplinită** (2 / 14: 11 „aceleași semne, altă ordine”, adică formule
citite în altă ordine, și 2 cu semne de control doar la `pdftotext`); EN-RO ≥ 16 — **neîmplinită** (0).
1. **R4-EN-RO = 0:** pe fiecare din cele 5 fișiere, 4 itemi au variantele „a. b. c. d.”, 3 se taie curat, dar la toți 3
   **baremul nu scrie litera cu semn** („barem: litera scrisă fără literă cu semn” 3, „nicio literă a)–d) la item” 3;
   nici „răspuns corect”). Bănuiala: baremul scrie **litera singură** („c”, „c 2p”). 1.8 primește, **doar la română**,
   și litera fără semn, dar **numai când tot itemul din barem, fără punctaje, e doar litera** (cel mult cu „varianta”,
   „răspuns corect”, „litera” în față: `_LITERA_DOAR`, `litera_doar`) — tot „exact o literă la acel item”
   (`PREINREGISTRARE.md` §3). Dacă bănuiala e greșită, raportul scrie acum la fiecare item fără literă **forma** baremului,
   doar numere (`forma_barem_fara_litera`: lungimea, câte litere a–d stau singure, cuvintele de legătură, câte variante
   din subiect apar întregi în el). Al patrulea item (1 pe fișier) are semne de variantă și în enunț: rămâne afară;
   raportul spune câte semne are.
2. **Semnele de control** (U+0001–U+0004): în 1.7 doar cititorul propriu le scotea, iar `pdftotext` le scrie (2 grupuri
   Bac). 1.8 le scoate din textul **ambilor** cititori, înainte de tăiere (`_CONTROL` în `curata`). Nu e o pereche de
   semne „egale”: semnul de control nu e text.
3. **17 itemi EN matematică „semne necitite”** (model și simulări): raportul scrie acum **numele** semnelor (`semne_necitite`,
   „semn necitit U+…”), ca să se vadă dacă sunt bucăți de paranteze mari sau glife fără nume. Tăierea nu se schimbă.
4. **Cele 6 grupuri EN matematică scoase** (examenul 05: 01 / 02 și 03 / 04, „ab” și „5” trec de la un item la cel de
   după, la cei doi cititori invers; sII-06 altă ordine; simularea 2 sI-03 lipsește la `pdftotext`): paza a lucrat cum
   trebuie; nu le ating.
**Neschimbate:** regula de comparare, pragul de 40 la R4-EN, `PREINREGISTRARE.md` (`8c0037b5…`), tăierea la matematică.
Teste: **46 / 46** (`TestCititor18`, 5 noi).
**Predicția, scrisă înainte de rulare:** R4-EN-MAT rămâne **30**; R4-BAC-MAT **3** (+1: simularea st-nat avea doar
semne de control); R4-EN-RO: dacă baremul scrie litera singură, **≥ 12** grupuri la fel (din 15 tăiate) → **R4-EN ≥ 42**,
peste prag; altfel 0, și `forma_barem_fara_litera` arată cum scrie baremul răspunsul (atunci schimbarea regulii merge
întâi la centru, fiindcă nu mai e „o literă”).

## Raportul 1.8 și ce s-a reparat în 1.9 (raportul Laboratorului 24 dec 04:48)
Pasul 3 cu 1.8 (TUF, fără descărcare): **57 de grupuri, 38 la fel** — R4-EN-MAT **30**, R4-BAC-RO 5, R4-BAC-MAT **3**,
R4-EN-RO **0**. Deci **R4-EN = 30, tot sub pragul de 40**. Predicția 1.8: EN-MAT 30 — **împlinită**; BAC-MAT 3 —
**împlinită**; EN-RO ≥ 12 dacă baremul scrie litera singură — **neîmplinită** (0).
1. **R4-EN-RO = 0 — forma baremului (numărătorii 1.8, doar numere), la toți cei 15 itemi tăiați (3 × 5 fișiere):** 21–80
   de semne; are „răspuns”, „corect” și „:”; **exact o literă a–d singură**; nicio variantă scrisă întreg; fără
   „varianta”, „litera”, ghilimele, „/” sau „sau”. Deci baremul scrie **o singură literă**, dar cu alte cuvinte în jur
   (de ex. „Pentru indicarea răspunsului corect: c”), iar 1.8 cerea ca itemul să fie **doar** litera. 1.9 primește,
   **doar la română** și doar când baremul nu are literă cu semn: litera scrisă **imediat după** „răspuns… [cel mult 2
   cuvinte] corect… [este]” + „:” / „–” (cel mult „varianta” / „litera” între ele), urmată de capăt sau de un semn de
   punctuație (nu de un cuvânt: „a treia” nu e litera „a”), **și numai dacă e singura literă a–d singură din tot
   itemul din barem** (`_DUPA_RASPUNS`, `litera_dupa_raspuns_corect`). Tot „exact o literă la acel item”
   (`PREINREGISTRARE.md` §3). Dacă nici asta nu ajunge, raportul scrie acum, tot doar numere, câte cuvinte sunt înainte
   de „răspuns”, dacă „:” / „–” stă chiar înaintea literei și ce urmează după ea (nimic / doar semne / un semn, apoi text
   / un cuvânt direct).
2. **17 itemi EN matematică „semne necitite”** (modelul și cele două simulări; numele semnelor din raportul 1.8): U+F0B0
   (34), U+F0A2 (12), U+F0D7 (3), U+F05B (1) și 6 bucăți de paranteze mari (U+F0E6–E8, U+F0F9–FB). Sunt semnele fontului
   Symbol scrise de Word în zona privată (U+F000 + codul din fontul Symbol). **Regula dinainte, cu lista exactă a
   perechilor** (cerută de centru la 03:34): U+F000 + cod → `_SYMBOL[cod]` (tabelul fontului Symbol din `pdftext.py`,
   1.7) — deci U+F0B0 → „°”, U+F0A2 → „′”, U+F0D7 → „⋅”, U+F05B → „[”, U+F02D → „−” …; **doar când rezultatul nu e tot în
   zona privată** (bucățile de paranteze mari rămân necitite, iar itemul lor tot nu intră). Se face în textul
   **ambilor** cititori, în `curata`, înainte de tăiere și comparare (ca semnele de control în 1.8); paza celor doi
   cititori rămâne neschimbată. Raportul numără pe fiecare pereche câte semne au fost traduse.
   Risc (scris și în `RISCURI.md`): un font Wingdings ar folosi aceeași zonă; la matematica EN n-am văzut semne de
   Wingdings în numele din raport, iar al doilea cititor nu prinde asta (ambii primesc aceeași traducere).
**Neschimbate:** regula de comparare, pragul de 40 la R4-EN, `PREINREGISTRARE.md` (`8c0037b5…`), tăierea la matematică,
litera cu semn și regula 1.8 (`litera_doar` se încearcă întâi). Teste: **52 / 52** (`TestCititor19`, 6 noi).
**Predicția, scrisă înainte de rulare:** R4-EN-MAT **≥ 38** (30 + cel puțin 8 din cei 17: cel mult 1–2 au paranteze mari,
alții pot cădea la alte verificări sau la al doilea cititor); R4-BAC-MAT 3, R4-BAC-RO 5 (nu țintesc nimic acolo);
R4-EN-RO: dacă litera stă după „răspuns … corect:”, **≥ 12** la fel din 15 tăiați. Deci **R4-EN ≥ 50**; cu doar una din
cele două reparații: ≥ 42 (română) sau ≥ 38 (matematică). Dacă română dă tot 0, numărătorii noi arată forma, iar orice
regulă mai largă merge întâi la centru.

## Raportul 1.9 (Laboratorul, 24 dec 05:58) — R4-EN trece de 40
Pasul 3 cu 1.9 (TUF, fără descărcare; programele = `SHA256SUMS_PROGRAME`): **87 de grupuri tăiate, 65 la fel** la
`pdftotext`. Rămân: R4-EN-MAT **45** (din 51 tăiate), R4-EN-RO **12** (din 15), R4-BAC-MAT 3, R4-BAC-RO 5. Deci
**R4-EN = 57 de grupuri, peste pragul de 40** din `PREINREGISTRARE.md` §5 (înainte de scurgeri, care se fac pe workstation).
Predicția 1.9: EN-MAT ≥ 38 — **împlinită** (45); EN-RO ≥ 12 — **împlinită** (12); R4-EN ≥ 50 — **împlinită** (57).
Cele 22 de grupuri scoase de paza celor doi cititori (17 „aceleași semne, altă ordine”, 4 „semne diferite”, 1 lipsă la
`pdftotext`): la EN, 3 itemi de română (varianta 03: textul de citit în altă ordine), 5 de matematică la varianta 05
(„ab” / „5” trec de la un item la cel de după, invers la cei doi cititori; sII-06 altă ordine) și 1 la simularea 2.
Paza a lucrat cum trebuie; **niciun grup nu a fost trecut de mână**, regula și pragul neschimbate.
Pe fișiere (tăiate de cititorul propriu, înainte de pază): EN-MAT 11 / 11 / 11 / 10 / 8 (examen 01, examen 05, model,
simularea 2, simularea 1), EN-RO 3 pe fiecare din cele 5 fișiere; Bac: câte un document de biți pe fișier.
Tot ce e pe TUF și s-a întors în hub e și aici: `MANIFEST_R4_SURSE.json` (69 de fișiere, adrese și sume, fără texte),
`raport_construire.json` (doar nume de fișiere și numărători), `SHA256SUMS` (sumele de pe TUF pentru `itemi_r4.jsonl`,
`MANIFEST_R4_SURSE.json`, `MANIFEST.json`; pe workstation pasul 5 trebuie să dea aceleași sume).
**Ce rămâne (pe workstation, executantul Kronos):** pașii 4–8 de mai jos. Dacă scurgerile scot itemi și R4-EN coboară
sub 40, R4 doar se scrie (`PREINREGISTRARE.md` §5). Atenție: e un singur an (2026), iar regula „un an întreg iese la
≥ 2 itemi găsiți” poate scoate tot R4-EN dintr-odată (`RISCURI.md`).

## Pe TUF (Laboratorul)
| pas | comanda (din `examene/r4/program/`) | ce iese | durata |
|---|---|---|---|
| 0 | `python3 -m unittest test_r4` | 55 de teste „OK” (unul se sare fără `qpdf`, unul fără `pdftotext`) | ~2,5 min |
| 1 | `python3 aduce.py --dest DEST` | `DEST/fisiere/*.pdf`, `DEST/MANIFEST_R4_SURSE.json` | ~10 min – 1 h (la 250 kB/s: 100 MB ≈ 7 min; în 1.5 fără arhivele de olimpiadă) |
| 2 | `python3 aduce.py --dest DEST --verifica` | „N / N ok” | secunde |
| 3 | `python3 construieste.py --dest DEST --al-doilea pdftotext` (fără `--al-doilea` dacă lipsește `pdftotext`) | `itemi_r4.jsonl`, `raport_construire.json`, `previzualizare.txt`, `MANIFEST.json`, `SHA256SUMS` | minute |

Înapoi spre hub merg **doar**: `MANIFEST_R4_SURSE.json` (adrese și sume, fără texte), `raport_construire.json` (nume de
fișiere și numărători) și `SHA256SUMS` — de exemplu în `laborator-tuf/`, de unde le copiază agentul `examene` în
`examene/r4/`. **Niciodată** `itemi_r4.jsonl`, `text/`, `previzualizare.txt` sau PDF-urile.
Dacă pasul 1 găsește 0 fișiere ori pasul 3 dă 0 perechi: paginile au altă structură decât am presupus (nu le-am putut
citi din cloud). Se trimit manifestul + raportul (fără texte) și programul se repară; nu se taie nimic de mână.

## Pe workstation (executantul Kronos)
| pas | comanda | ce iese |
|---|---|---|
| 4 | `python aduce.py --dest DEST --compara MANIFEST_R4_SURSE.json` (manifestul de pe TUF, din hub) | aceleași fișiere; „0 diferite” (altfel stop: site-ul s-a schimbat) |
| 5 | `python construieste.py --dest DEST --grupuri-scoase raport_construire.json` (raportul de pe TUF, din hub; 1.10 — sau `--al-doilea pdftotext`, dacă există) | rândul `itemi_r4.jsonl` din `SHA256SUMS` identic cu cel de pe TUF și „rămân: 65 (acolo 65)” (altfel stop); `MANIFEST_R4_SURSE.json` și `MANIFEST.json` au data descărcării, deci nu ies la fel — vezi `../PASUL_WORKSTATION.md` |
| 6 | `python scurgeri.py --dest DEST --antrenare <W2 antrenare.txt> <conversația .jsonl> <hrana> … --iesire DEST/scurgeri_r4.json` | ce iese din examen și de ce; „potriviri rămase: 0” (~1–2 h pe W2) |
| 7 | unealta Kronos: biții pe fiecare rând din `itemi_r4.jsonl` → `biti.jsonl` `{"id", "biti", "octeti"}` (biți doar pe `raspuns`, `prompt` în față, tăiat din stânga) | `biti.jsonl` |
| 8 | `python noteaza.py --dest DEST --raspunsuri biti.jsonl --excluse DEST/scurgeri_r4.json --iesire nota_r4.json` | nota pe părți |

Din `scurgeri_r4.json` merg în hub doar numerele (`pe_parte`, `ani_scosi`, `motive`, `potriviri_ramase_in_ce_se_noteaza`).

## Formatul unui rând din `itemi_r4.jsonl`
`id`, `examen` (`R4-EN-MAT` / `R4-EN-RO` / `R4-BAC-MAT` / `R4-BAC-RO`), `grup`, `conditie` (`alegere` / `biti`), `prompt`,
`raspuns`, `corect` (la alegere: exact una din cele 4 variante e `true`), `pasaj`, `an`, `sesiune`, `url_subiect`,
`url_barem`, `sha256_subiect`, `sha256_barem`, `temei`.

## Cum verifică centrul programul (înainte de rularea pe TUF)
1. `python3 -m unittest test_r4` → 70 „OK”, ~2,7 min (`TestCompara113` — 1.13: cu manifestul TUF adevărat din hub, fără cele 6 `E_c_istorie_…` = „63 la fel, 0 diferite”, 6 scoase pe nume, 1.024.408 octeți; orice altă lipsă / sumă / fișier în plus = diferență; istoria adusă și azi se compară ca oricare; `construieste` dă același `itemi_r4.jsonl` cu sau fără istoria în manifest; `TestTls112` — 1.12, doar unde există `openssl` (altfel sărit): o autoritate de probă făcută în dosarul temporar, un server https local; fără `--ca-fisier` = oprit la `robots.txt` cu `CERTIFICATE_VERIFY_FAILED` și nicio cerere HTTP (ca pe workstation), cu `--ca-fisier` + suma = merge, manifestul are `tls`; suma greșită / o cheie în fișier / opțiunile fără pereche = refuz înainte de orice cerere; `--lant` = doar strângerea de mână, `LANT_R4.pem` = exact autoritatea, folosit pe altă rulare merge; `TestFaraOcolire112` — în cod nu există `CERT_NONE`, `_create_unverified_context`, `check_hostname = False`; lista Mozilla din `EXAMEN/certificate/` se încarcă doar cu suma ei; `TestWindowsCp1252111` — 1.11: copilul pornit cu `-I` și cu ieșirile puse în cp1252 strict, ca pe Windows; contra-proba (un `print("ț")` fără îndreptare chiar pică), `aduce.py` cap la cap și `--verifica`, `--help` la `aduce` / `construieste` / `noteaza` / `scurgeri`, `pdftext.py` cu diacritice, ieșire fără `reconfigure` lăsată în pace; `TestGrupuriScoase110` — 1.10: `--grupuri-scoase` scoate exact grupurile din raportul altei mașini, itemii la octet ca la filtrarea de mână a aceleiași rulări, grupul negăsit numărat, refuz la raport fără listă / listă dublată / fișier lipsă / ambele opțiuni, nimic scris la refuz; `TestCititor19` — 1.9: la română litera de după „răspuns … corect:” doar când e singura literă din item („a treia” nu e „a”), semnele Symbol din zona privată traduse la ambii cititori (paranteze mari neatinse), cap la cap cu `pdftotext` (2 / 2); `TestCititor18` — 1.8: la română litera singură în barem doar când itemul nu are nimic altceva, semnele de control scoase la ambii cititori, numărătorii noi doar numere, cap la cap cu `pdftotext` (2 / 2); `TestCititor17` — 1.7: fontul Symbol fără /ToUnicode la fel ca
   `pdftotext`, semnele de control nescrise, titlul de Subiect repetat în instrucțiuni, română „a. b. c. d.” cap la cap
   cu `pdftotext` (2 / 2), forma diferenței doar numere; `TestCititor16` — 1.6: obiectele /Form citite pe loc cu
   fonturile lor, o formă care se cheamă pe ea însăși nu blochează, exponentul pe rândul lui, Bac E.c istorie scos,
   numărătorii nepotrivirilor doar numere și nume de semne, cap la cap cu `pdftotext`: 2 / 2 grupuri la fel; `TestCautare15` — 1.5: dosarul fără bară redirecționat de
   server → fișierul găsit din prima, fără a doua citire; dosarul fără bară fără redirecționare → a doua citire, o
   singură dată, pentru fișiere și pagini; doar ramurile R4: olimpiade, EN IV, titularizare, `legislatie` necerute;
   `TestHarta` — modul hartă: niciun .pdf / .zip cerut, nicio
   altă gazdă, nivelul 2 doar cu `--adancime 2`, o „pagină” non-HTML închisă necitită, robots.txt 500 → oprit fără
   hartă, harta tăiată sub 900 kB, `<base href>` / `<meta refresh>`, `pagini` + `legaturi_negasite` în manifest; `TestPaze` — redirecționarea, plafoanele; `TestViteza` — limita de
   viteză, centrul 23 dec 22:02; `TestRobotsLipsa` — 404 și 410 → continuă, 500 / 403 / „Disallow” → oprit, nimic
   descărcat, Adrian 23 dec 23:09); sumele programelor = `EXAMEN/SHA256SUMS_PROGRAME`.
2. Citirea codului `aduce.py`: o singură gazdă (`subiecte.edu.ro`); `robots.txt` citit întâi; 404 / 410 = fără restricții
   (`ROBOTS_LIPSA`, rândul `"robots"` în manifest); oprire la orice altă eroare
   (`OPRIT: robots.txt nu se poate citi`) sau la interdicție (`robots.txt nu dă voie`); doar adrese sub
   `https://subiecte.edu.ro/<an>/` (sau `http://`) și doar pe ramurile `RAMURI` (`pe_ramura`); baza legăturilor = adresa
   finală (`cauta`, `analiza`); a doua citire „ca în dosar” doar la 404 și doar o dată (`url_dosar`, `alt`); doar `.pdf` / `.zip` cu nume de română / matematică; pauză ≥ 2 s între cereri;
   redirecționările doar pe aceeași gazdă (`_DoarAceeasiGazda` + a doua pază după răspuns); plafoanele (`Client._citeste`,
   `Client.scrie`, membrii din `.zip` citiți cu plafon); limita de viteză `--viteza-max-kb` (implicit 250 kB/s, media pe
   fiecare răspuns: `Client._citeste` citește bucăți de cel mult 64 KB și doarme cât trebuie; 0 sau mai puțin = refuz);
   nicio scriere în afara lui `--dest`; nimic trimis nicăieri (doar cereri GET).
3. Proba pe un server local (cum am făcut aici): `aduce.py` are o opțiune ascunsă `--baza http://127.0.0.1:PORT`,
   doar pentru probe; pe TUF nu se folosește.
