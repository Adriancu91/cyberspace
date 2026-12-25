# PENTRU KRONOS — pachetele noi cu textul Wikipediei reparat (`--plin`) (e25-pachete, 25 dec 2026, după „1 da” al lui Adrian, 09:47)

Hotărârea (DECIZII, 25 dec 09:47): pachetele noi se fac cu textul reparat, prin A / B-ul tău între pachetul de azi și cel
reparat (din nota centrului 11:55: trei brațe, W2 · A′ · B, la același buget de octeți, §4). Foaia spune: **cum se face bucata** (§1–§2), **ce se schimbă la ferestre** (§3), **cum compari cinstit** (§4) și ce
rămâne de hotărât (§5). Ce e `--plin`: `TABELE-SABLOANE.md`; ce rămâne marcat `[…]`: `RAMASE.md` §3; formulele: `FORMULE.md`.
Totul e SIMULARE pe procesor. MĂSURAT = rulat aici, pe arhiva `rowiki-20261201-pages-articles.xml.bz2` (SHA-256 `94929cf0…`)
și pe cele două parquet publice W2 (`3caae45c…`, `c8ee8de1…`).

## 0. De la ce versiune (notele centrului 25 dec 10:06 și 11:55) — **doar `pachet_kronos::plin v4`**
Pachetul se face cu `desface --plin` / `wiki_nou --plin` / `w2_plin` de la **v4** (crate-ul din hub de la 25 dec, sesiunea
a douăzeci și patra; câmpul `desfacere` din manifeste trebuie să scrie `pachet_kronos::plin v4`). **v2 și v3 nu pleacă.**
v3 a închis dublările „în în” / „Palestina Palestina” (`SEMNE.md` §1–§2); v4 închide ce au găsit cititorii în lista M-61
(`SEMNE.md` §5): celulele `&nbsp;` ale casetelor și ale consiliilor, rândul „rowspan singur” scris de două ori, capul pe două
rânduri scris de două ori, tabelele de așezare (stema, listele pe coloane), despărțitorul dintre perechi. Din primele 20 de
„dublări” ale cititorilor, 10 sunt scrise așa în sursă: nu le repară nicio desfacere. Ce n-a reparat nici v4 (tabele deschise
de șabloane, codurile din imagini, țara din steag): `SEMNE.md` §3. Cifrele de la §2 sunt ale lui v2 / v3 (diferența de octeți
v2 → v3 sub 0,02 %; v3 → v4 pe toată arhiva: `semne_plin_v4_20261201.json`); bucata B **se face din nou cu v4** înainte de pachet.

**Nou, 25 dec 19:45 — `plin v5`** (`SEMNE.md` §6): casetele de succesiune, tabelele deschise de șabloane, țara din steag;
1,40 % din articole au alt text, `[…]` neschimbat (+0,006 %), marcajul de tabel rămas în text 151.097 → 90 de rânduri. Nota
centrului (17:17) spune că A′ și B se fac cu **v4**; dacă le faci cu v5, manifestul scrie `pachet_kronos::plin v5` și ambele
brațe (A′ și B) trebuie făcute cu aceeași versiune. Hotărârea e a ta / a centrului. **Atenție:** hub-ul de acum face v5;
pentru v4 se ia crate-ul de la commitul `18951c02b` (25 dec 15:04): `git -C <hub> worktree add --detach ../hub-v4 18951c02b`.

## 1. Un pachet are două bucăți de Wikipedia
- **(a) `wikipedia_ro` din W2** — ce ai învățat deja: 200.326 de texte, N = 522.949.142 octeți, **157.033.886 de simboluri**
  (MĂSURAT, tokenizerul W2), SHA-256 `d37b44ee…` (`RAMASE.md` §8). E text turtit de altă unealtă: Laboratorul a găsit fraze
  ciuntite în **48,5 %** din el (proba de 40 de felii, 08:23). **Nu se poate repara din copia W2** (șablonul nu mai e acolo):
  se ia din nou din wikitext. Unealta nouă: `w2_plin` (§2).
- **(b) `wiki_nou`** — articolele care nu sunt în W2: deja cu `--plin` (`wiki_nou --plin …`, ca în `WIKI-NOU.md`; manifestul
  trebuie să scrie `pachet_kronos::plin v3`; cifrele de aici sunt ale lui v2): +14,97 % simboluri față de desfacerea veche, 103.363 de texte de antrenare.

## 2. Bucata (a) reparată: `w2_plin` (nou azi, 5 teste)
```sh
desface --plin rowiki-20261201-pages-articles.xml.bz2 > articole_plin.jsonl          # ~5 min, 551.002 articole
w2_plin --parquet train-00000-of-00002.parquet --parquet train-00001-of-00002.parquet --articole articole_plin.jsonl \
        --octeti-invatati 522949142 --octeti-doriti 522949285 --tokenizer mic_f32.kgr --iesire w2_plin_B   # ~10 min
```
Ce face: trece W2 rând cu rând, în ordinea lui, prin aceeași curățare `wikipedia_ro` (așa știe ce era antrenare văzută /
nevăzută / validare / aruncat — și verifică singur că bucata văzută are suma `d37b44ee…`), apoi pune în locul fiecărui text
**textul aceluiași articol (după id) desfăcut din nou**. Ieșiri: `antrenare.txt`, `validare.txt` (în forma amestecului),
`lipsa.tsv` (doar id-uri), `manifest.json`. Alegerile, toate în manifest:
- `--impartire veche` (implicit): articolul rămâne de partea lui din W2 — **un articol de validare al lui A nu ajunge în
  antrenarea lui B** (cu `noua` s-ar împărți după amprenta textului nou, deci altfel). `--buget texte` (implicit): aceleași
  articole pe care le-ai văzut; `--buget octeti`: tot W2 reparat, tăiat la D ca amestecul. `--lipsa veche` (implicit):
  cele 983 de articole șterse între timp păstrează textul W2; `--lipsa scoate` le scoate.
- Probe (`cargo test --release --offline --test w2_plin`, 5): cu textele neschimbate iese **la octet** bucata văzută (ambele
  împărțiri, ambele bugete); lipsă / schimbat / împărțirea veche / tăietura lui D / simbolurile / 4 refuzuri.

**Drumul folosit aici (R1): aceleași id-uri, textul din arhiva din 1 dec 2026.** Arhiva din 1 nov 2023 nu mai e publică
(MĂSURAT azi: cea mai veche de pe `dumps.wikimedia.org` e 20260301; oglinda căutată și archive.org n-o au). Deci R1 schimbă
**două** lucruri: desfacerea și reviziile (doi ani de editări). Brațul de control **A′** (aceleași id-uri, arhiva 2026,
desfacerea **de azi**, fără `--plin`) le desparte. MĂSURAT, cu `--buget texte`:

| bucata (a), antrenare | A: W2 văzut (azi) | A′: 2026, desfacerea de azi | B: 2026, `--plin` |
|---|---|---|---|
| texte | 200.326 | 194.608 | 194.513 |
| octeți | 522.949.142 | 565.268.873 (+8,09 %) | **607.823.862 (+16,23 %)** |
| simboluri | 157.033.886 | 168.060.638 (+7,02 %) | **186.789.101 (+18,95 %)** |
| text identic cu W2 | — | 57.476 (29,5 %) | 41.111 (21,1 %) |
| texte cu `[…]` (goluri marcate) | — (golurile sunt tăcute) | 0 | 35.076 (18,0 %), 254.928 de `[…]`, 68 `SCHELET` |
| validare (articolele W2) | 2.748 | 2.702 | 2.694 |
- Din 200.326: **983 (0,49 %)** nu mai sunt articole în 2026 (păstrate cu textul W2); la `--plin` cad la curățare 3.974 prea
  scurte + 1.892 „stricate” (tabele de cifre, regula ta din W2) + 1 dublură = **2,93 %**. 17.547 de texte aruncate în W2 (prea
  scurte) ar trece acum — **nu intră** cu împărțirea veche (n-ar mai fi aceleași articole).
- B față de A′ (doar repararea, aceleași revizii): **+7,53 % octeți, +11,14 % simboluri**.
- Cu bugetul amestecului (`--buget octeti`, D = 522.949.285, aceeași parte din amestec ca azi): B = **131.145 de texte**
  (65,5 % din cele văzute; 522.942.029 o., 159.788.164 simboluri, 29.847 cu `[…]`), A′ = 146.529 (73,1 %; 155.396.182 de
  simboluri). Se pierd articolele de la coada W2 (MĂSURAT: toate cele 131.145 sunt din începutul celor văzute); de ce atât de multe:
  probabil articolele dintâi (id-uri mici, cele mari) au crescut cel mai mult din 2023 — nemăsurat pe articol.

**Drumul exact (R2), dacă vrei la octet aceleași revizii pe care le-ai văzut:** istoricul complet
(`rowiki-20261201-pages-meta-history*`, 12 fișiere: **2,61 GiB în `.7z`** sau **11,94 GiB în `.bz2`**, MĂSURAT din
`dumpstatus.json`) are și reviziile din noiembrie 2023: pentru fiecare id W2, ultima revizie de dinainte de 1 nov 2023,
desfăcută `--plin`. Cere: descărcarea (peste 1 GB → „da”-ul lui Adrian), un cititor de istoric (o revizie la o dată) și,
pentru `.7z`, un decodor LZMA scris de noi. Nu e făcut. Proba că e revizia bună: desfăcută fără `--plin`, trebuie să semene
cu W2 mult mai mult decât A′ (29,5 % texte identice).

## 3. Ce se schimbă la ferestre
- **Numărul de ferestre al unei nopți nu se schimbă**: e `pași × adunare × lot` din rețetă (FORMAT.md §3), nu ține de text.
- Se schimbă **locurile valide** ale grupei Wikipedia (`valide[g]` = Σ max(0, simboluri − lungime + 1) pe surse): cu
  `--buget texte` ~**+19 %** la bucata (a) (+15 % la (b)) → fiecare loc e văzut mai rar, cu aceleași ferestre.
- **Ponderile:** cu `--amestec natural`, ponderea fiecărei grupe e `parte_reala` din hartă, deci **crește singură** partea
  Wikipediei. Pentru A / B dă ponderile **scrise** (`g=v,…`), aceleași în ambele brațe; altfel compari și alt amestec.
- `--buget octeti` ține octeții lui A (aceeași parte din amestecul W2), dar cu **o treime mai puține articole** (131.145 în
  loc de 200.326) și +1,8 % simboluri; `--buget texte` ține articolele, cu +16 % octeți. Propunerea de acum (nota
  centrului 11:55, §4): **`--buget octeti`** pentru toate brațele, cu ponderile scrise; `--buget texte` doar ca braț în plus.

## 4. Compararea cinstită (nota centrului 25 dec 11:55): **trei brațe, același buget de octeți**
1. **Brațele**, toate cu bucata (a) la **același buget de octeți** D = 522.949.285 (`w2_plin --buget octeti`, partea Wikipediei
   din amestec ca azi), restul pachetului la octet același:
   - **W2** = pachetul de azi (textul W2 din 2023, desfăcut de altă unealtă): 200.326 de texte;
   - **A′** = aceleași id-uri, revizia din 2026, **desfacerea de azi** (fără `--plin`): 146.529 de texte, 155.396.182 simboluri (§2);
   - **B** = aceleași id-uri, revizia din 2026, **`--plin` v4**: **131.307 texte, 522.948.981 o., 159.767.688 simboluri**, 29.791 cu `[…]`
     (MĂSURAT cu v4, `w2_plin_v4_20261201.json`; `antrenare.txt` SHA-256 `4a1bcac4…`, validare 2.696 de texte, `c13c1265…`).
   **A′ → B = doar repararea** (aceleași revizii, aceeași unealtă de citire a arhivei); **W2 → A′ = vârsta reviziilor** (+ felul
   de desfacere al W2 față de al nostru). Drumul exact R2 (istoricul) nu trebuie pentru asta (nota centrului 11:55); rămâne
   scris la §2, de cerut doar dacă arăți că fără el nu poți judeca.
2. **Același tot:** rețeta (straturi, lățime, `lot`, `adunare`, pași, minute), startul, sămânța ferestrelor, **ponderile
   scrise** (`g=v,…`, aceleași în toate trei), restul surselor la octet aceleași. `verifica_noapte` pe fiecare braț.
3. **Aceeași validare pentru toți:** fiecare model pe **toate** mulțimile: validarea W2 (textul vechi), validarea lui A′ și a lui
   B (aceleași ~2.700 de articole, `--impartire veche`), celelalte surse, examenele tale. Nicio mulțime nu e a unui singur braț.
4. **Aceeași unitate:** pierderea pe **literă** (biți / caracter), nu pe simbol (texte diferite, tokenizare diferită).
5. **Semințe:** cel puțin două pe braț; o diferență sub împrăștierea dintre semințe = „nu se vede”.
6. Cu același buget de octeți, B are **mai puține articole** decât A′ (131.307 față de 146.529: texte mai lungi): dacă B câștigă,
   câștigă cu mai puține articole; dacă vrei „aceleași articole”, al patrulea braț B-texte (`--buget texte`, v4: 194.568 de texte,
   607.767.986 o., 186.758.131 simboluri, `874c11bf…`) — dar atunci B are +16 % octeți.
7. Golurile: un braț C = B fără textele cu `[…]` arată dacă semnul ajută sau încurcă (opțional).

## 5. Ce rămâne de hotărât (al tău / al lui Adrian)
R1 (azi, fără descărcări noi) sau R2 (exact, cere „da” + lucru); `--buget texte` sau `octeti`; `--lipsa veche` sau
`scoate`; formulele (a) `[…]` / (b) LaTeX (`FORMULE.md`); dacă intră cele 17.547 de texte care trec acum (atunci e alt set).

## 6. Pe workstation (nota centrului 25 dec 17:17)
**Ce cere:** doar Rust stabil cu `cargo` (probat aici cu 1.100.1; mai vechi neprobat), **fără rețea și fără nicio bibliotecă
străină**: `cargo build --release --offline` în `echipa-25/e25-pachete/pachet_kronos` dintr-o clonă a hub-ului. Crate-ul
singur, copiat fără hub, **nu se construiește**: testele lui `numara` cer dosarul vecin `echipa-25/e25-memoria/numarari`
(MĂSURAT: copiat singur → eroare; cu cele două dosare → merge). **Cât durează (MĂSURAT aici, 2 nuclee, 8 GB):** construirea
~40 s; `desface --plin` pe arhiva întreagă ~4 min; `w2_plin` ~10 min (§2) — A′ și B împreună sub o jumătate de oră, plus
aducerea arhivei (`rowiki-20261201-pages-articles.xml.bz2`, ~860 MB) și a celor două parquet W2.
