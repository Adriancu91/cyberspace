# CIORNĂ — pre-înregistrarea NOPȚII 2 a liniei noi (continuare 16 × 768, din modelul nopții 1)

*Scrisă de supraveghetor la 1 ian 2027, 05:15 (hub `COMENZI.md` C-216, notele centrului 04:05 / 04:16), **înaintea oricărei
cifre a nopții 2 și înaintea oricărei note a modelului nopții 1** (nu s-a notat nimic; știu doar pierderea de antrenare a
nopții 1, 9,8539 → 2,3065, din `rezultate/2026-12-31-noaptea-1/REZULTAT.md`). Executantul o copiază NESCHIMBATĂ în
`docs/preinregistrari/2027-01-01_noaptea_2.md` (coada S267, pasul 7) înainte de pornire. Intră în vigoare la pornirea nopții 2
(„da”-ul lui Adrian e dat dinainte: hub `DECIZII.md` 1 ian 04:12). Commitul ei în `plan/` e dovada orei.*

**Legătura cu pre-înregistrarea liniei noi** (`docs/preinregistrari/2026-12-31_linia_noua.md`): aceea se judecă **doar pe
modelul nopții 1** (`model_513_pas_193803.kgr`, capătul bugetului ei, §4 / §16.5), cu pragurile ei. Noaptea 2 NU îi schimbă
nimic și nu e „noaptea în plus” din §5.4 de acolo: e o întrebare nouă, cu pragurile de mai jos.

## 1. Întrebarea
**O a doua antrenare a aceluiași model (16 × 768), pornită din modelul nopții 1 (N1), cu ferestre noi și un amestec mai
românesc, face modelul (N2) să vorbească mai bine decât N1 pe CM-1, fără să strice româna și fără să tocească textul pe de rost?**

## 2. Ce rulează (totul scris înainte)
1. **Startul:** `model_513_pas_193803.kgr` (505.773.728 o., `7dd7f930…ba14`), pus neschimbat ca `start_f32.kgr`. m, v și ceasul
   rețetei de la zero (pe `cc24ac5` un punct oprit la buget nu se continuă — sesiunea OS, `LISTA-NOAPTEA-2-CONTINUARE.md` §1).
2. **Rețeta:** `plan/linia_noua/reteta_noaptea_2.json` (SHA-256 `2bd352c8…277d`): 126.500 de pași × 4 × 6 = **3.036.000 de
   ferestre**, sămânța **20270101**, același `index.json` și aceleași bucăți ca N1. Treceri: textul lui Adrian **8** (`apasat`;
   regula §3.4 a liniei noi spune 8 dacă apare semnul „pe de rost”, iar eu nu știu încă dacă a apărut — aleg de pe acum partea
   prudentă); cărți românești 4 (Wikivoyage 3); Wikipedia W2 4,4 (umplerea −2.543); drept UE 2–3; conversațiile EN 3; Gutenberg 2;
   rațiune și manuale EN 4; cod 1. Ferestrele: **română ~69 %, engleză ~21 %, drept UE ~9,5 %** (N1: 43 / 39 / 18 %).
3. **Ceasul:** **720 min** de antrenare (`minute` 720), **fără faza pe bucăți** (`reteta` 0, `minute_bucati` 0), rata vârf
   **3e-4** (jumătate din N1: modelul pornește deja învățat), încălzire liniară **36 min** (5 %), constantă, răcire liniară la 0 în
   ultimele **180 min** (25 %) — aceleași proporții ca N1. Aștept ~125.200 de pași (~0,345 s / pas cu „fără acc”), 98,9 % din ferestre.
4. **Motorul:** rândul nopții 1 pe `cc24ac5`, varianta B a OS-ului: fără `--faza-bucati`, cu `--adunare-fara-acc` (identic la bit,
   −1,4 %, `cand-886c`); paza `--garda-scara --garda-creste 250` neschimbată. `ore-max` 15 (socoteala OS). Dacă reviziile scot
   `--adunare-fara-acc`, nimic altceva nu se schimbă (se pierd ~1.700 de pași la capăt; scriu cifra, pragurile rămân).
5. **Ce nu intră (fără măsurătoare pe placă sau cer cod nou):** harta E-1, lot mai mare, `--act-comun` / `--ln-comun`, ajutorul
   din RAM, `--adunare-loturi-8`. Șabloanele și lista din RAM țin de chat (C-220).

## 3. Examenele (o dată, pe modelul de la capătul bugetului nopții 2; aceleași fișiere, sume și unelte ca la linia nouă §3 / §16)
Notele lui N1 (verdictul liniei noi) se fac oricum, pe N1; dacă nu sunt gata înainte de noaptea 2, se fac după, **înaintea
notelor lui N2**. Pragurile de mai jos sunt formule pe notele lui N1, scrise acum, înainte să existe vreuna.
1. **CM-1 (principalul):** pe aceeași reuniune a scoaterilor ca la N1 (§16.4), r = CM-D(N2) / CM-D(N1).
   **Crește:** r ≤ **0,97** · **parțial:** 0,97 < r < 1,00 · **nu crește:** r ≥ **1,00**. Valabil cu ≥ 150 + 150 de itemi.
2. **Paza română (aceeași ca la linia nouă, §16.1):** media pe octeți `romana_wikipedia_curat` + `romana_carti_curat` a lui N2
   ≤ **1,124434** (pragul S265, absolut). Alături, informativ: diferența N2 − N1 pe aceleași două bucăți.
3. **Semnul „tocește” (nou):** paza de la punctul 2 a lui N2 **mai mare** decât a lui N1 cu peste **0,005** (modelul a văzut mai
   mult text și notează mai prost text nou) — SAU semnul „pe de rost” al setului deoparte (linia nouă §3.4: `recita_vazut −
   recita_deoparte` > 0,10 sau `diferenta` > 0,30) apare la N2 fără să fi apărut la N1. Nu schimbă verdictul §4; dacă apare, nu
   mai facem o a treia trecere pe același șir fără text nou (regula scrisă acum).
4. **Paza CM-X:** aceeași alegere ca la linia nouă (§6 f / §12.1), cu factorul ales acolo, pe CM-X(N1) în loc de martor.
5. **Informative, fără prag:** R4 zero, europarl, EC-1, `examen_bpb`, RoGPT2 (§9 al liniei noi, dacă se face), cele 20 de
   răspunsuri citite de Adrian, pierderea pe pas a nopții 2.

## 4. Verdictul (o dată)
- **CREȘTE:** CM-1 „crește” **și** paza română ținută **și** paza CM-X ținută.
- **PARȚIAL:** CM-1 „parțial”, pazele ținute.
- **NU CREȘTE:** CM-1 „nu crește”, sau o pază picată (se scrie care).
- Chatul lui Adrian (C-220) folosește modelul cu verdictul mai bun dintre N1 și N2; la egalitate, N2 doar dacă paza română e
  mai mică decât a lui N1. Nu se alege alt model de pe drum.

## 5. Valabilitatea
1. Raportul nopții: „oprită la bugetul rețetei” (sau, cu placa mai iute, „toți cei 126.500 de pași” — atunci „valabil, cu
   mențiune: răcirea neterminată”); toate pierderile și normele finite.
2. **Pierderea primului pas între 2,0 și 3,0** (dovada că startul e N1); peste 9 → nevalid (startul greșit), oprim și citim.
3. Paza plăcii: ca la linia nouă §5.2 (R = 0 și M = 0 → valabil; R ≤ 0,1 % → cu mențiune; `Stop` → nevalid).
4. Pe disc: `ferestre.bin`, `reteta.json`, `start_f32.kgr` cu sumele din raportul S267.

## 6. Predicția mea (nu intră în verdict)
CM-1 față de N1: **crește 30 %** · parțial 45 % · nu crește 25 %. Paza română ținută **65 %**. Semnul „tocește” **25 %**.
Pierderea medie pe ultimul sfert sub a lui N1 (2,505): **80 %**. Valabil (cu sau fără mențiune): **85 %**.

## 7. Ce nu se face
Nimic în `kronos/`, `module/examen_bpb.py`, paznic, jurnal; nicio descărcare; niciun prag schimbat după o cifră; nimic șters
(punctul 193.803 se pune deoparte întreg, cu m și v, înainte de noapte).
