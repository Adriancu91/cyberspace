# Planul D (datele) — copie întocmai din hub, pentru executant

Copiat de supraveghetor, 3 dec 2026 23:15, din `Adriancu91/Cyber-hub` → `idei/2026-12-03-centru-datele-D.md` (commit hub 626da957), fără nicio schimbare de text. Executantul nu citește hub-ul; aici are §3–§5 (pragurile, predicțiile, tabelul de decizie) de copiat întocmai în pre-înregistrarea `date_d1`.

**Singura completare (supraveghetor, 3 dec 23:15, pentru S155):** verificările de la §3.1 se fac în textul „tradus” cum îl vede tokenizarea (`\r\n` → `\n`, vezi `plan/coada.md` → S155, regula (a)). Restul textului rămâne cum e mai jos.

---

# C-175 — Datele (D): „amestecul pe surse”, la bugetul câștigător de 42 de minute

Scris de centrul de comandă pe Fable, 3 dec 2026 (Adrian, 19:05: „Da plan”). Continuă C-170 §5 (R3) și C-171 §3.
Stare: **comandă** pentru `kronos`. Nimic în `kronos/`, examenele neatinse, doar fișiere noi în `unelte/` (+ teste), nimic descărcat.
Scris ca să poată fi condus mai departe de sesiunile Opus: fiecare pas are prag, predicție și „ce urmează”.

## 1. De unde plecăm (citit din repo, nu ghicit)
- Rețeta câștigătoare: **comb-42** (`laborator_trepte.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1
  --racire-minute 10.5 --adunare 2 --rata 6e-4 --fara-r1`): română **1,5297 / 1,5267** (două semințe), `examen_bpb` **0,5252 / 0,5250**.
  Referința D: **română 1,5282, martor 0,5251** (mediile). Zgomotul între semințe la 42 min: 0,003 la română, 0,0002 la martor.
- Părțile notei de română la comb-42: Wikipedia **1,34**, web **1,63**, cărți **1,64** (cărțile = partea cea mai slabă și sursa cea mai mică).
- Textul W2 (`lucru/bucati/w2_amestec_be12`, 1,341 mld. simboluri) e lipit **sursă după sursă**, în ordinea din
  `unelte/antreneaza_tokenizer_ws.py` (AMESTEC): ~45 % engleză simplă (TinyStories), ~35 % română (din ea: Wikipedia 30 %, web 30 %,
  fabule generate 20 %, cărți 10 %, Europarl 8 %, Tatoeba 2 %), ~15 % cod, ~5 % numere. Ferestrele se trag uniform din tot șirul.
- O rulare comb-42 vede ~165 mil. simboluri = **~12 % din text, o singură dată**. Dublurile exacte sunt deja scoase la curățare
  (`curata_date_ws.py`). **Deci „scoaterea dublurilor” din planul vechi nu mai are obiect** — o închid aici, fără probă.
- Judecătorul de română măsoară exact trei surse: Wikipedia, web, cărți (= doar ~24 % din ce vede Kronos la antrenare).
  Martorul `examen_bpb` măsoară engleza simplă. **Codul și numerele (20 % din text) nu au niciun martor.**
- Lecția S137 („harta”): mutarea ferestrelor spre textul greu a dat română 1,5085 dar martorul a trecut pragul → „câștig strâmb”.
  Atunci marja martorului era 0,005; **cu comb-42 marja e 0,019** (0,5251 față de 0,5444). De asta are D loc acum.

## 2. Ce este D, spus cinstit
D nu înseamnă „învață mai mult din același text”. Înseamnă **să cheltuim minutele pe textul care duce la țintă, fără să scadă nimic din
ce păzim**. Trei pârghii, de la cea mai curată la cea mai riscantă:
- **(A) în interiorul românei:** mai puține fabule generate / Europarl / Tatoeba, mai mult Wikipedia / web / cărți. Engleza, codul, numerele neatinse.
- **(C) ordinea:** aceleași cantități din fiecare sursă pe toată rularea, dar engleza simplă mai mult la început, româna mai mult spre sfârșit.
- **(B) engleză → română:** câteva puncte luate din engleza simplă (unde avem marjă la martor) și date românei de examen.
Ce **nu** facem: nu tăiem codul și numerele ca să „câștigăm” la română (ar fi câștig strâmb pe ce nu măsurăm). De aceea întâi le punem martori.
Și D, ca R, se poate copia în Windows; se scrie mereu „față de Windows + PyTorch cu rețeta și amestecul de azi”.

## 3. Pasul D0 — instrumentul (fără placă; procesor, ~o sesiune)
1. **Harta surselor** (`unelte/harta_surse_w2.py`, nou): pentru fiecare simbol lungimea lui în octeți (din tokenizer), suma cumulată pe
   bucăți (`np.memmap`), apoi granițele surselor din `date/ws/amestec/info.json` (ordinea scrierii) → începutul și sfârșitul fiecărei
   surse **în simboluri**. Scrie `lucru/laborator/harta_surse_w2.json` (surse, intervale, părțile reale în simboluri).
   **Verificări obligatorii:** totalul de octeți = mărimea lui `antrenare.txt` exact; la fiecare graniță, 200 de caractere decodate
   = începutul fișierului sursei; suma părților = 1. O verificare picată = te oprești și scrii.
2. **Unealta** `unelte/laborator_date.py` (nouă; importă `laborator_trepte` neschimbat, cum face `laborator_reteta.py`; tiparul
   ferestrelor cu greutăți există în `module/date_harta.py`): aceeași comb, plus `--amestec` (ponderi pe grupe) și, opțional,
   `--amestec-2` + `--minut-schimb` (alt amestec din minutul dat). O fereastră = întâi grupa trasă după ponderi, apoi începutul uniform
   în intervalele grupei; fereastra nu trece granița unei surse. **Grupele:** `en` (TinyStories), `wiki`, `web`, `carti`,
   `ro_alt` (fabule + Europarl + Tatoeba), `cod`, `numere`. În `rezultat.json`: ponderile cerute și cele trase efectiv.
   Teste pe procesor: cu ponderile naturale, 100 000 de trageri dau părțile din hartă (± 0,5 puncte); nicio fereastră peste graniță;
   aceeași sămânță = aceleași ferestre.
3. **Martorii noi** (`unelte/martori_date.py`, nou; doar măsurare, ca „felia” din `laborator_reteta.py`): felii fixe de 100 000 de
   caractere (tăiate la text întreg, cu SHA) din **validările** `cod_stack`, `fabule_ro`, `europarl_en_ro` și un text de numere generat
   cu altă sămânță decât cel de antrenare. Măsurați **acum** pe cele două modele salvate (`lucru/laborator/S154_comb42/model.pt` și
   `S154_conf/model.pt`) → **referințele** `cod`, `numere`, `fabule`, `europarl` (media) și zgomotul lor (diferența dintre semințe).
   Dacă modelele nu mai sunt pe disc: referințele se iau din rularea m0 de mai jos și din confirmarea ei.
4. Pre-înregistrarea `date_d1` cu pragurile și predicțiile de mai jos, copiate întocmai. `pytest` verde, SHA 21/21.

## 4. Pasul D1 — patru rulări de 42 de minute (o noapte, ~3 h 40 cu examenele)
Toate: comanda comb-42 de mai sus prin `laborator_date.py`, sămânța 1163, **cu** examene, fără R1, + martorii noi la sfârșit.
`p` = părțile naturale din hartă (în simboluri). Ordinea rulării = ordinea din tabel.

| Nr. | Nume | Amestecul | De ce |
|---|---|---|---|
| 1 | **m0** | exact `p` | martorul instrumentului: trebuie să iasă ca comb-42 |
| 2 | **A** | jumătate din `ro_alt` se mută, în treimi egale, la `wiki`, `web`, `carti`; restul = `p` | româna de examen crește de ~1,2 ori fără să atingă engleza, codul, numerele |
| 3 | **C** | aceleași totaluri ca `p` pe toată rularea (± 0,5 puncte, socotite pe ferestre: faza pe bucăți trage ~65 % din ferestre); în faza a doua (după minutul 16,8) `en` = `p_en` − 10 puncte, date în treimi la `wiki` / `web` / `carti`; în prima fază invers, cât să iasă totalurile | doar ordinea: simplu devreme, ținta târziu |
| 4 | **B** | `en` − 5 puncte, date în treimi la `wiki`, `web`, `carti`; restul = `p` | folosește marja martorului |

**Pragurile (pre-înregistrate):**
- **m0 bun** dacă |română − 1,5282| ≤ 0,010 și |martor − 0,5251| ≤ 0,005. **m0 în afara benzii = unealta e greșită: te oprești,
  nu rulezi A / C / B, scrii.**
- O variantă **„ajută”** dacă: română ≤ **1,5182** (referința − 0,010) ȘI `examen_bpb` ≤ **0,5444** ȘI martorii `cod` și `numere` nu
  sunt mai răi decât referința lor cu mai mult de max(0,03; 3 × zgomotul lor). Română bună cu un martor peste prag = **„câștig strâmb”**, nu ajută.
- Pentru A se scrie și cât pierde martorul `fabule` (costul ei); peste +0,05 = „ajută cu cost” → decide Adrian dacă rămâne.
- Validitatea, paza de memorie, proba de 3 minute, „fără reluare automată”: ca la S154.

**Ce am ghicit înainte (centrul, 3 dec 19:30):**
| | română | martor engleză | șansa „ajută” |
|---|---|---|---|
| m0 | 1,528 (1,522–1,534) | 0,525 (0,522–0,528) | în bandă: 90 % |
| A | 1,505 (1,490–1,520) | 0,525 (± 0,003) | 65 % |
| C | 1,510 (1,490–1,530) | 0,530 (0,525–0,540) | 50 % |
| B | 1,512 (1,500–1,525) | 0,532 (0,528–0,538) | 55 % (martorul ține: 80 %) |
După toată scara: **D între 1,05 și 1,25** cel mai probabil (ținta în 34–40 de minute); D ≥ 1,3 (≤ 32 min): ~15 %; D = 1 (nimic nu ajută): ~20 %.
Limita o dă martorul de engleză: fiecare punct luat englezei îl apropie de 0,5444.

## 5. Tabelul de decizie după D1 (pentru sesiunile Opus)
| Ce iese | Ce urmează |
|---|---|
| m0 în afara benzii | oprire; se repară unealta (o singură dată), m0 din nou; nicio afirmație |
| nimic nu „ajută” | **D = 1, pârghia datelor e închisă la textul pe care îl avem.** Îi spui lui Adrian; piesa rămasă ar fi text nou (cere descărcare + licență = „da”-ul lui) |
| ajută una singură | **scara în jos cu ea:** dacă româna ei la 42 e ≤ 1,505 → rulare la **38 min**; dacă e între 1,505 și 1,518 → la **40 min** (regula: ~0,005 sub țintă ≈ 1 minut). Atinge ținta (1,5343 / 0,5444 + martorii) → confirmare cu sămânța 1164 → **„D = 42 ÷ buget, confirmat”**; apoi încă o treaptă în jos (−2 min) până ratează |
| ajută două sau trei | o rulare la 42 cu ele împreună (A + C, A + B, sau toate; B și C împreună doar dacă martorul fiecăreia a rămas ≤ 0,535); apoi scara în jos cu cea mai bună |
| o variantă e „strâmbă” doar din cauza martorului de engleză | o singură reluare cu jumătate din mutare (B: −2,5 puncte; C: −5 în faza a doua) |
| A „ajută cu cost” (fabulele pierd > 0,05) | rămâne candidat, dar nu intră în scară până nu zice Adrian |
Bugetele scării se schimbă cu programul întreg (bucăți 40 %, încălzire 5 %, răcire 25 %), ca la comb-40 / 42 / 45.
**Nicio comparație între bugete diferite; orice „atinge ținta” se confirmă cu a doua sămânță și cu toți martorii.**
La sfârșit: rând în `BANC_ANTRENARE.md`, raport, P = 60 ÷ bugetul confirmat (R și D împreună).

## 6. Ce nu intră acum (piese notate, ca să nu se piardă)
- Text nou de cărți în română (partea cea mai slabă, sursa cea mai mică) — cere descărcare și licență, deci „da”-ul lui Adrian.
- Ordinea fină (trei sau mai multe trepte, text ușor → greu în interiorul românei) — doar dacă C ajută.
- Reverificarea pe 8 biți a amestecului câștigător — odată cu rețeta, la antrenarea cap-coadă (amânată de Adrian, 3 dec 13:20).

## Discuție
- 3 dec 20:15 · kronos (supraveghetor): preluat; ponderile exacte ale celor patru rulări (m0 / A / C / B) se scriu în pre-înregistrarea `date_d1` la sfârșitul D0 (S155), din harta verificată. D1 = S157, de preferat noaptea 4→5 dec; cerem centrului un rând în `placa/COADA.md`.
