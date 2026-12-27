# CM-1 — examenul mic de conversație în română, din surse publice scrise de oameni (propunere, 27 dec 2026)

Scris de agentul `examene` pentru întrebarea (3) a centrului (`examene/COADA.md`, notele 27 dec 02:17 și 07:07): ce examen
mic de conversație s-ar putea face din surse publice scrise de oameni, pentru textul pe care îl scrie Adrian
(dialoguri `Întrebare: / Răspuns:`, `biblioteca/FORMAT-TEXT-ADRIAN.md`). **Doar propunere:** pragurile le fixează
supraveghetorul Kronos, înaintea oricărei cifre. Eu n-am scris nicio întrebare și niciun răspuns: itemii sunt replici
ale oamenilor de pe Wikipedia și întrebările XQuAD, alese de un program după o regulă scrisă aici, dinainte.
Textele **nu sunt în hub** (sursele nu sunt în cloud azi); aici sunt regula, programele și cifrele așteptate.

## 1. Ce măsoară (și ce nu)
- **Măsoară:** cât de bine „prezice” Kronos **răspunsul unui om** la o întrebare pusă de alt om, în română, în forma
  `Întrebare: … Răspuns: …` — exact forma în care scrie Adrian. Biți pe octet doar pe răspuns (ca la EC-1 N1); mai
  mic = mai bine. Plus o parte „răspunde din textul dat” (XQuAD), unde răspunsul e o bucată din paragraf.
- **Nu măsoară:** dacă răspunsul generat e adevărat sau frumos (asta ar cere un judecător; fără alt AI, nu se face
  aici), nici „caracterul” lui Adrian — pentru acela rămâne planul Kronos, punctul 4 (fișierele lui puse deoparte și
  cele 20 de răspunsuri citite de el). CM-1 e reperul **public și automat** de lângă acela.

## 2. Părțile și sursele (licența citită la sursă pe 23 dec 2026, `../conversatie-2/SURSE.md`)
| parte | sursa | ce e | licența | câți itemi (așteptat) |
|---|---|---|---|---|
| **CM-O** | Wikipedia RO, `Wikipedia:Oracol/Arhivă/<an>`, copia 20261201 | întrebări de cultură generală puse de oameni, răspunse de alți oameni | CC BY-SA 4.0 + GFDL (`dumps.wikimedia.org/legal.html`) | toate firele anilor ≥ 2023: ~20–30 (Kronos, S227: 31 de fire după 2022, înainte de scoaterea EC-1) |
| **CM-C** | Wikipedia RO, `Wikipedia:Cafenea/Arhivă/<an>` | discuții reale: cerere → răspuns, ton politicos | la fel | 300, alese după sumă dintre firele anilor ≥ 2023 (~600 de candidați) |
| **CM-X** | XQuAD ro (`google-deepmind/xquad`, commit `7d30520`) | întrebare + paragraf + răspunsul luat din paragraf; „professionally translated” (oameni) | CC BY-SA 4.0 (README, § License) | ≥ 300, paragrafe întregi (~60–65 din 240) |
**CM-D = CM-O + CM-C** e partea de dialog și **principala**. Fișierele de intrare sunt cele scoase de `extrage.py` la S227
pe workstation (sumele lor = `iesiri_extrage_sha256` din `../conversatie-2/SUPRAPUNERE_EC1.json`, verificate 7 / 7 de
Kronos pe 25 dec); `construieste_cm.py` refuză orice altă sumă. Re-citirea licențelor azi (27 dec) n-a fost posibilă
din această rulare (pagina nu s-a putut deschide); octeții sunt aceiași cu cei din 23 dec, deci licența citită atunci
se aplică — dar o scriu la riscuri și o recitește centrul sau Kronos înainte de prima notare.

## 3. Regula de construire (`program/construieste_cm.py`, scrisă înainte de orice cifră)
- CM-O: toate firele anilor ≥ 2023, fără cele scoase pentru EC-1; întrebarea = prima replică, răspunsul = a doua.
- CM-C: firele anilor ≥ 2023 fără cele EC-1, în ordinea `sha256(id + "cm1")`, primele 300 care trec filtrul.
- CM-X: paragrafele în ordinea `sha256(titlu_en + "#" + paragraf + "cm1")`, întregi, până la ≥ 300 de întrebări.
- Replicile: capetele de rând → un spațiu (nimic altceva schimbat); 10–2.000 de caractere, altfel firul nu intră.
- De ce anii ≥ 2023: sunt cele mai noi, deci cel mai puțin copiate pe web până la FineWeb-2 (aprilie 2024), și nu sunt
  în rețetele „până în 2022” ale valului doi.
- Ieșiri: `itemi_cm.jsonl` (câmpurile EC-1 + `sursa`, `url`, `licenta`, `autor`), `id_scoase_din_antrenare.txt`,
  `MANIFEST.json`, `numaratori.json` (doar numere), `SHA256SUMS`. Două rulări dau aceleași sume (test).

## 4. Ținut deoparte și scurgerile
1. **Din antrenare ies:** firele CM-O și CM-C și **paragrafele CM-X întregi** (cu toate întrebările lor). Pentru setul
   bibliotecii `conversatie-ro` (aceleași pagini, alt program, alte id-uri) se caută **pe text**:
   `program/scoate_din_set.py` (doar Python standard, merge pe TUF) dă lista pentru `aduna_set --examene`. Costul:
   ~330 din ~9.200 de fire de discuții (~3,5 %) și ~25–30 % din XQuAD ro.
2. **Scurgerile** (`program/scurgeri_cm.py`, pe workstation, pe fiecare linie comparată): bucăți de 50 de caractere ca
   la R4; formula comună = în ≥ 3 itemi CM, nu scoate; o bucată proprie găsită → itemul iese; paragraful CM-X găsit
   ≥ 50 % → toate întrebările lui ies; după scoatere, bucăți proprii rămase = 0. Același `surse_zero.json` ca R4.
3. Se notează **doar itemii rămași la toate liniile** comparate (`noteaza_cm.py` scoate reuniunea).

## 5. Notarea (`program/noteaza_cm.py`, determinist, fără alt AI)
- Intrare: biții pe răspuns scoși de unealta Kronos (`id`, `biti`, `octeti`), ca la EC-1 N1. Refuză la sume greșite,
  la scurgeri ≠ 0, la un id lipsă sau la octeți care nu sunt ai răspunsului.
- Note: `bpb` pe CM-O, CM-C, CM-X și **CM-D** (biții adunați / octeții adunați). Valabil doar cu CM-D ≥ 150 și
  CM-X ≥ 150 itemi rămași; altfel „doar scris”.
- Martorul: **modelul de azi (513)**, notat pe aceiași itemi (la el, scurgerile pe amestecul lui).

## 6. Pragurile propuse (ghicitul meu, cu motivul — le fixează Kronos)
Raportul r = bpb(linia nouă) / bpb(martor), pe CM-D:
- **crește:** r ≤ 0,97 · **parțial:** 0,97 < r < 1,00 · **nu crește:** r ≥ 1,00.
- **Paza:** pe CM-X, r ≤ 1,03 (să nu uite să răspundă din textul dat).
- **Ghicitul meu: „parțial” (r ≈ 0,98–1,00).** Motivul: amândouă liniile au aceeași Wikipedia și același web; martorul
  are în plus ~10 % conversație în chiar forma `Întrebare / Răspuns` (din șabloane), care îl ajută la formă; linia nouă
  are în schimb dialogurile lui Adrian, puține ca volum (~0,02 % din simboluri) dar repetate. Dacă textul lui Adrian
  ajunge la ~200 de pagini și e mai ales dialog, aș aștepta „crește”.

## 7. Riscuri
- **Licența:** CC BY-SA cere autorul și aceeași licență la o copie dată mai departe — itemii păstrează sursa, adresa și
  licența; examenul rămâne pe workstation. **XQuAD recitită la sursă pe 27 dec ~14:30** (depozitul `google-deepmind/xquad`,
  commit `7d30520`, README „## License”: CC BY-SA 4.0; „professionally translated to Romanian”). Pagina de licență a
  Wikipediei nu s-a putut deschide din cloud nici la a doua încercare: o recitește centrul sau Kronos înaintea primei note.
- **Date personale:** în Cafenea pot rămâne nume de utilizatori în text; `extrage.py` scoate semnăturile, IP-urile,
  e-mailurile, telefoanele și replicile care pomenesc un utilizator al paginii. Dacă centrul vrea, CM-C se poate
  restrânge la firele pe care cititorii bibliotecii le-au marcat PĂSTREZ (fără `DELICAT` / `SEMN`).
- **Părtinire:** Cafeneaua vorbește mai ales despre Wikipedia (reguli, articole), nu despre viața de zi cu zi; Oracolul
  are puține fire noi. CM-D măsoară „română de discuție între oameni”, nu „sfaturi de zi cu zi” — în română o sursă
  publică de acest fel aproape lipsește (`biblioteca/ACOPERIRE.md`).
- **XQuAD** e tradus din engleză (de oameni): limba poate suna a traducere; de aceea e doar paza, nu principala.
- **Martorul are avantaj de formă** (șabloanele în forma `Întrebare / Răspuns`) — de aceea pragul de „crește” e mic.

## 8. Testele și sumele
`cd program && python -m unittest test_cm` → **12 OK** (construirea, refuzul la sumă, aceleași sume de două ori,
formulele comune, paragraful, notarea, refuzurile, căutarea pe text în set). Sumele programelor: `SHA256SUMS`.
