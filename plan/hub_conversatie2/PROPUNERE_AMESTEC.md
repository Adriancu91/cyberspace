# Propunerea de amestec pentru Kronos — conversația, valul doi (pasul 8)

Scris 23 dec 2026, agentul `examene`. **Doar o propunere**: amestecul, rețeta și pragurile le hotărăște supraveghetorul
Kronos, înainte de orice cifră. Sursele și cifrele: `SURSE.md`; suprapunerea cu EC-1: `SUPRAPUNERE_EC1.json`.

## De unde pornim (din `cyberspace`, `plan/coada.md` S217 / S219)
Partea de conversație a lui K-C1 = `conv_ec1_be12`: **8.913.851 de simboluri**, 130.504 înregistrări (~33.000 de
conversații unice, din Wikipedia RO + șabloane), **10 % din ferestre**, ~16 treceri pe noapte. Faptele noi rămân slabe
(N2 a 9 / 150): modelul răspunde în formă bună, dar inventează.

## Ce propun să intre (după scoaterea a tot ce atinge EC-1)

| sursa | octeți | simboluri (estimat, ~3,6 o / simbol ca pe W2; de măsurat cu `bpe_16384`) | treceri propuse față de restul conversației | de ce |
|---|---|---|---|---|
| Oracolul Wikipedia, până în 2022 (335 de fire) | 541.784 | ~0,15 M | ×3 | singura sursă de **întrebări de fapt puse de oameni și răspunse de oameni**, în română |
| XQuAD ro (1.069) | 1.133.930 (paragrafele se repetă pe întrebări) | ~0,3 M | ×2 | răspunsul e **luat din text**: învață „caută în ce ți s-a dat”, nu „inventează” — chiar forma `Text / Întrebare / Răspuns` a lui Kronos |
| Cafeneaua Wikipedia, până în 2022 (4.711 fire) | 7.633.957 | ~2,1 M | ×1 | dialog real cu mai multe replici (cerere → răspuns → mulțumesc); ton politicos |
| Tatoeba, doar cele 9.940 fără traducere engleză (1.170 de întrebări; cele cu traducere sunt, probabil, deja în W2) | 455.947 | ~0,13 M | ×1 | întrebări și răspunsuri scurte de zi cu zi |
| MASSIVE ro-RO | 631.709 | ~0,2 M | **0** | n-are răspunsuri; o păstrez ca listă de cereri reale, eventual pentru un examen de înțelegere mai târziu |

Total nou ≈ **2,7 M simboluri unice** (~3,3 M cu trecerile propuse) lângă cele 8,9 M de azi. Propunerea mea: **10 % din
ferestre rămân conversație** (paza românei neatinsă), doar că partea de conversație devine ~12,2 M → vechea parte se
repetă mai rar (~16 → ~12 treceri pe noapte), ceea ce scade și învățatul pe de rost al șabloanelor.

## Cum s-ar așeza (sugestie de format; o face Kronos, nu eu)
- XQuAD: deja în forma Kronos (`prompt` + `raspuns` în `xquad_ro.jsonl`).
- Oracol și Cafenea: prima replică = `Întrebare:`, a doua = `Răspuns:`; firul continuă replică cu replică, ca la
  `chat_dialog`. Fără să schimbi vreun cuvânt al oamenilor.
- Tatoeba: ca text simplu (propoziții), nu ca perechi — perechi întrebare / răspuns nu există acolo.

## Cum s-ar vedea dacă ajută (pentru pre-înregistrarea supraveghetorului)
- Ținta: **N2 a** (faptele noi). Ghicitul meu: o creștere mică (de la 9 la 12–20 / 150), nu mare — faptele celor 1.773 de
  articole nu sunt în sursele noi (le-am scos dinadins), deci câștigul poate veni doar din „mai puțin inventat” și
  „răspuns scurt și la obiect”. Dacă N2 a nu crește, nu sursa e de vină, ci lipsa faptelor în model (sau rețeta „nu știu”).
- Să nu scadă: N1, N4, N5 și paza românei (azi ≤ 1,2601).

## Înainte de antrenare (pe workstation, la Kronos)
1. „Da”-ul lui Adrian pentru descărcare (0,84 GB, dintre care copia Wikipedia 0,80 GB) — `REGULI.md` §7.
2. `aduna.py`, `extrage.py`, apoi `suprapunere.py` și **`scurgeri_examen.py` cu R1 ascuns (`lucru/romana_raspunsuri/ascuns.jsonl`)**,
   care nu e în repo-ul public — eu nu l-am putut măsura.
3. Scurgerile față de W2 (mai ales Tatoeba cu traducere engleză), ca să nu numărăm de două ori același text.
