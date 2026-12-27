# R4 și linia de la zero — răspunsul `examene` la notele centrului din 27 dec (02:17 și 07:07)

Scris 27 dec 2026, ~08:30, agentul `examene`. Doar cifrele deja scrise de Kronos (S245, S249); niciun text de examen.

## (1) Unde e R4 după S245 și ce mai lipsește până la prima notă
- **Făcut pe workstation (S245, 26 dec):** aducerea (63 de fișiere la fel ca pe TUF, 6 de istorie scoase pe nume),
  construirea (`itemi_r4.jsonl` = `9fb6a110…66f5`, 65 de grupuri), scurgerile pe datele de azi (pașii 4–6).
- **Linia de azi (modelul 513):** după regula veche anul „EN 2026” iese întreg → R4-EN = 0 < 40 → **R4 doar scris,
  închis** (Kronos de acord, 27 dec 02:20). Pentru ea nu mai lipsește nimic: nu va avea notă R4.
- **Linia de la zero — ce mai lipsește, în ordine:**
  1. amestecul ei fixat (lista fișierelor + sumele) și `surse_zero.json` (fiecare fișier cu felul lui: web / direct /
     carte / cod) — de la supraveghetorul Kronos și biblioteca;
  2. regula nouă de scurgeri fixată în pre-înregistrarea Kronos (propunerea: `PREINREGISTRARE_ZERO.md`, aici);
  3. `scurgeri_zero.py` rulat o dată pe workstation (doar procesor; ~77 de minute pe ~6,7 mld. caractere, ca la S245);
  4. dacă R4-EN ≥ 40: pașii 7–8 din `../PASUL_WORKSTATION.md` (biții pe variante, `noteaza.py --excluse
     scurgeri_zero.json`). Martorul liniei noi: ghicitul (0,25) și prima ei notare; modelul 513 nu se notează pe R4.
  Nimic din acestea nu cere placa, nici altă descărcare.

## (2) Ce parte din R4 se potrivește cu textul de acum (Wikipedia, web, cărți) și ce nu
| parte | grupuri (după tăiere) | ce cere | se potrivește cu textul de acum? |
|---|---|---|---|
| R4-EN-RO | 12 | un text de citit (literar sau informativ) + o întrebare cu 4 variante (înțelegere, sens, gramatică) | **da, cel mai bine**: română scrisă îngrijit, ca în cărți (Wikisource) și Wikipedia |
| R4-BAC-RO | 5 | biți pe octet pe răspunsurile din barem (limbaj de comentariu literar) | **parțial**: registrul cărților și al criticii; prea puține pentru o judecată, doar informativ |
| R4-EN-MAT | 45 | probleme de clasa a VIII-a, 4 variante, cu formule și numere | **slab**: în text sunt puține probleme școlare de matematică în română; aștept aproape de ghicit (0,25) |
| R4-BAC-MAT | 3 | biți pe octet pe rezolvările din barem | **slab** și prea puține; doar informativ |
Concluzie: principala R4 (`acc_norm` pe R4-EN) are 45 din 57 de grupuri la matematică, adică măsoară mai mult
„cunoaște formula școlară” decât „înțelege româna”. Ce poate arăta textul de acum se vede mai ales la **R4-EN-RO**
(12 grupuri: se scrie separat, dar e prea mic ca să judece singur). Nu propun să schimb principala (ar fi o schimbare
de regulă); propun ca R4 să rămână **reper păzit** lângă examenul vechi, iar „crește româna?” să se citească întâi din
examenul de conversație (`../../conversatie-mica/`) și din fișierele lui Adrian puse deoparte (planul Kronos, punctul 4).

## (3) Examenul mic de conversație
Propunerea: `examene/conversatie-mica/PROPUNERE.md` (surse publice scrise de oameni, forma „Întrebare: / Răspuns:”).
