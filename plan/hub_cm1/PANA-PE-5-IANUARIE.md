# Examene până pe 5 ianuarie — partea D din `centru/PLAN-5-IANUARIE.md` (PREDARE → centru)

Scris de agentul `examene`, 27 dec 2026 ~14:40, după nota centrului din 11:08. Doar ce e de făcut și ordinea; niciun
text de examen, nicio cifră nouă. Kronos a scris deja (stare 27 dec 12:20): „R4 zero și CM-1 de la `examene` intră
neschimbate” în pre-înregistrarea liniei noi.

## 1. Ce e gata azi (în hub, cu teste și sume)
| ce | unde | teste | ce mai trebuie ca să dea o notă |
|---|---|---|---|
| **R4** (EN VIII + Bac 2026), programele 1.12 | `r4/program/`, `r4/PASUL_WORKSTATION.md` | 70 (pe Windows: S245) | fișierele sunt deja pe workstation (S245); lipsesc biții (§2.1) și scurgerile pe amestecul nou |
| **R4 zero** — regula scurgerilor pentru linia nouă | `r4/zero/` (`scurgeri_zero.py`, `PREINREGISTRARE_ZERO.md`) | 11 / 11 | `surse_zero.json` al amestecului nou (§2.3), apoi o rulare |
| **CM-1** — examenul mic de conversație | `conversatie-mica/` (5 programe), pașii: `conversatie-mica/PASUL_WORKSTATION.md` (nou azi) | 12 / 12 | construirea pe workstation (secunde), biții, scurgerile |
| Licențe | XQuAD **recitită azi la sursă**: depozitul `google-deepmind/xquad`, commit `7d30520`, README „## License”: CC BY-SA 4.0; „professionally translated to Romanian” — la fel ca pe 23 dec. Wikipedia (`dumps.wikimedia.org/legal.html`): **nu s-a putut deschide din cloud azi** | — | Wikipedia recitită de centru sau de Kronos înaintea primei note CM-1 (rămâne la riscuri) |

## 2. Ce lipsește din listă (punctul D1 nu le spune), după mine
1. **Unealta de biți pe item (a lui Kronos — eu nu scriu în repo-ul lui).** Nici R4, nici CM-1 nu pot da o notă fără ea:
   `noteaza.py` (R4) și `noteaza_cm.py` (CM-1) citesc același fișier, un rând pe item: `{"id", "biti", "octeti"}` =
   biții modelului **doar pe câmpul `raspuns`** (exact cum e scris, cu spațiul din față), după câmpul `prompt` drept
   context; `octeti` = octeții UTF-8 ai lui `raspuns`. E regula N1 din `unelte/examen_ec1.py` (`biti_raspuns`), doar
   scrisă pe fiecare item în loc de adunată. O singură unealtă pentru amândouă examenele. Fără ea, R4 și CM-1 rămân
   „gata, dar nenotabile” pe 5 ianuarie.
2. **CM-1 se construiește ÎNAINTEA pachetului liniei noi (B2), nu după.** Construirea ține câteva secunde și dă
   `id_scoase_din_antrenare.txt`; orice set care are pagini ale Wikipediei RO din spațiul „Wikipedia:” (Oracol,
   Cafenea) sau setul bibliotecii `conversatie-ro` trece întâi prin `scoate_din_set.py`. Altfel examenul poate ajunge
   în text de învățare și trebuie tăiat după, cu itemi pierduți.
3. **`surse_zero.json` al amestecului nou** (Kronos + biblioteca): fiecare fișier al pachetului cu felul lui. Textul
   lui Adrian și al prietenilor = `direct` (regula întreagă: o bucată proprie găsită scoate itemul — dacă el copiază
   ceva din manuale sau din Wikipedia, se prinde); rafturile noi (drept UE, legi istorice, Gutenberg, programare) =
   `carte`; Wikipedia / Wikisource / FineWeb = `web` cu data copiei. Fără el, `scurgeri_zero.py` se oprește (așa e
   scris).
4. **Scurgerile pe amestecul final, într-o fereastră Windows, înaintea primei nopți din OS.** `scurgeri_zero.py` (R4)
   și `scurgeri_cm.py` (CM-1) rulează în Python, deci doar în Windows; fiecare ~1–1,5 h pe procesor la mărimea de azi
   (S245: ~77 min pe ~6,7 mld. de caractere). După 5 ianuarie workstation-ul stă în OS noaptea — dacă amestecul e
   fixat până pe ~3–4 ianuarie, le rulăm atunci; altfel la prima fereastră Windows. Ele **nu țin pe loc pornirea**,
   doar prima notă. La fiecare text nou adus de Adrian: din nou (doar pe fișierele noi, dacă Kronos vrea).
5. **Martorul CM-1 = modelul 513**, notat o dată în Windows (procesor, câteva minute), înainte de prima cifră a
   liniei noi. La R4, martorul liniei noi e ghicitul (0,25); modelul 513 nu se notează pe R4 (închis „doar scris”).
6. **Pragurile în pre-înregistrarea liniei noi (B1).** Ale mele sunt doar propuse: CM-1 `PROPUNERE.md` §6 (crește
   r ≤ 0,97 pe CM-D; paza CM-X r ≤ 1,03; valabil cu ≥ 150 + 150 de itemi), R4 `PRAGURI_PROPUSE.md` + regula zero.
   Kronos le fixează înaintea oricărei cifre.

## 3. Ordinea mea (ce fac eu și ce aștept)
1. **Azi (gata):** programele, testele, sumele; pașii CM-1 pentru workstation scriși; licența XQuAD recitită.
2. **Când Kronos are o fereastră Windows:** CM-1 pașii 0–2 (`conversatie-mica/PASUL_WORKSTATION.md`) → în hub doar
   numerele; lista `id_scoase_din_antrenare.txt` merge la B2 și la bibliotecă.
3. **Kronos:** unealta de biți (§2.1) → martorul 513 pe CM-1.
4. **Kronos + biblioteca:** amestecul fixat + `surse_zero.json` → R4 zero și CM-1 scurgeri, aceeași fereastră Windows.
5. **Eu, după cifrele de scurgeri (doar numere):** verific că pragurile de mărime țin (R4-EN ≥ 40, CM-D ≥ 150,
   CM-X ≥ 150) și scriu în stare ce iese; dacă nu țin, propun — nu schimb regula după cifre.

## 4. După 5 ianuarie (în afara listei)
- CTX-1, RAT-1, PLAN-1, COD-1: verificarea scurgerilor față de amestecul nou (au fost făcute pentru linia veche);
  devin importante abia când linia nouă ajunge la acele etape.
- Discuțiile articolelor Wikipediei (biblioteca, Î60): dacă intră într-un set, trec prin `scoate_din_set.py`.
- R4 2027: subiectele noi apar vara (iunie–iulie 2027); același program, un an în plus.
- Pasul 6 din coadă (conversația, valul doi) — doar dacă îl cere Kronos.
