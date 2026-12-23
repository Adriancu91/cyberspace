# Riscurile surselor de conversație, valul doi (pasul 8)

Scris 23 dec 2026, agentul `examene`. Pentru fiecare: ce poate merge prost și ce face programul împotriva lui.

## 1. Scurgeri sursă ↔ examen
- **EC-1, faptele noi (N2 a):** sunt despre cele 1.773 de articole Wikipedia ținute deoparte. Orice text nou care
  vorbește despre ele ar „învăța examenul”. `suprapunere.py` scoate înregistrările în care apare întreg un titlu
  ținut deoparte sau un subiect EC-1 (cifrele în `SUPRAPUNERE_EC1.json`). Titlurile dintr-un singur cuvânt se caută
  doar cu majusculă, în mijlocul propoziției: prima rulare (pliat, oriunde) prindea cuvinte obișnuite — „aceasta” în
  314 itemi XQuAD. Ambele cifre stau în ieșire (`cu_titlu_deoparte` și `cu_titlu_deoparte_pliat_orice_loc`), ca
  supraveghetorul să poată alege regula mai strictă. Printre titlurile ținute deoparte e și **„Limba română”** —
  singur scoate ~880 de fire din Cafenea și 67 din Oracol (orice discuție care pomenește limba). E regula, deci rămâne;
  dacă supraveghetorul vrea înapoi firele acelea, o hotărăște el (N2 întreabă doar „Ce este limba română?”).
- **EC-1, formulările (N2 b, N4) și calculele (N3):** bucăți de 6 cuvinte și de 50 de litere. Bucățile de 6 cuvinte
  care apar în ≥ 20 de înregistrări ale aceleiași surse sunt formule ale limbii și nu se numără (câte: în ieșire).
- **EC-1 N5 (R1, cele 500 ascunse, `lucru/romana_raspunsuri/ascuns.jsonl`)** nu e în repo-ul public → **nu l-am putut
  măsura**. Trebuie rulat `suprapunere.py` pe workstation cu acel fișier adăugat (sau `scurgeri_examen.py` al Kronos)
  înainte de orice antrenare.
- **Examenele mele (CTX-1, RAT-1, PLAN-1, COD-1, R4):** sursele de aici nu le ating (alte texte: XQuAD vine din
  Wikipedia engleză tradusă; Belebele, Global PIQA, GSM8K, ARC, PlanBench, HumanEval, MBPP nu sunt folosite).
- **XQuAD ro devine „văzut”:** după antrenare, Kronos nu mai poate fi notat corect pe XQuAD ro. E un examen public
  cunoscut — îl dăm ca hrană doar dacă supraveghetorul acceptă pierderea (altfel rămâne examen, nu dată).

## 2. Licențe
- **XQuAD ro — CC BY-SA 4.0:** cere atribuirea și aceeași licență pentru ce se face *din text* (derivate). Greutățile
  unui model nu sunt clar „derivate” — întrebare juridică deschisă, aceeași ca pentru Wikipedia (deja în W2).
- **Tatoeba — CC BY 2.0 FR:** cere **numele autorului fiecărei propoziții** → `extrage.py` îl păstrează în câmpul
  `autor` (pe workstation, nu în hub). Un pseudonim, nu un nume real, dar tot nu intră în hub.
- **MASSIVE — CC BY 4.0:** atribuire (Amazon, FitzGerald et al. 2022). Câmpul `worker_id` nu se păstrează.
- **Wikipedia RO (copia 20261201) — CC BY-SA 4.0 + GFDL:** ca grupa `wiki` din W2.
- Respinse pentru licență: OpenLLM-Ro (CC BY-NC 4.0), OpenSubtitles (drepturile filmelor), TED2020 (CC BY-NC-ND),
  RoMath (NC, din pasul 3). Detaliile în `SURSE.md`.

## 3. Text scris de mașini, strecurat
- **Tatoeba:** regulile site-ului interzic traducerea automată, dar nu e garantat; unele propoziții sunt traduceri
  din engleză (făcute de oameni). Risc mic; fără un detector (care ar fi tot un AI) nu se poate scoate mai mult.
- **Wikipedia, discuțiile:** după 2023 unii utilizatori pot lipi text făcut cu un model. Propunere: doar arhivele
  **până la 2022 inclusiv** (câmpul `titlu` are anul; `PROPUNERE_AMESTEC.md`).
- **XQuAD ro:** „professionally translated” (README la sursă) — traducători, nu mașină.
- **MASSIVE:** localizat de oameni (MTurk); ~1 / 3 din sloturi „translation”, restul „localization” — tot oameni.
- Respinse pentru mașină: OpenLLM-Ro (Systran peste Alpaca / UltraChat, care sunt scrise de GPT).

## 4. Date personale
- Discuțiile Wikipedia: semnăturile, numele de utilizator, adresele IP și orele se scot; o replică ce pomenește în
  text un utilizator al paginii se lasă deoparte întreagă, la fel replicile cu e-mail, telefon sau „@” (chemarea pe
  nume a unui utilizator), și cele care nu sunt în română (teste în `test_conversatie2.py`). **Rămâne un risc mic:**
  un om chemat în text cu alt nume decât cel de utilizator (de ex. „D-le X”) nu e prins; la o verificare de mână pe
  câteva fire am văzut un singur caz. Rămân și nume de persoane publice despre care se discută (ca în articole).
  Propunere: Kronos trece fișierele `wiki_*` și prin unealta lui de date personale, dacă are una. Nimic din aceste
  texte nu intră în hub.
- Tatoeba: propozițiile sunt exemple de limbă; pseudonimul autorului stă doar pe disc, pentru atribuire.

## 5. Părtiniri
- **Discuțiile Wikipedia** sunt despre Wikipedia (cum muți o pagină, ce sursă e bună): ton politicos, dar subiecte
  înguste; Oracolul e mai larg (întrebări de cultură generală). Nu sunt „dialog de zi cu zi”.
- **XQuAD** vine din Wikipedia engleză (fotbal american, California, Tesla): fapte americane, nu românești.
- **MASSIVE** = comenzi către un asistent vocal (alarme, vremea, muzică), scrise mic, fără diacritice uneori, fără
  răspunsuri → nu învață răspunsuri, doar felul în care oamenii cer ceva.
- **Tatoeba** = propoziții scurte, multe traduse din engleză (nume ca „Tom” și „Mary” des).

## 6. Ce nu rezolvă sursele astea (de spus cinstit)
Faptele noi la EC-1 (9 / 150, „inventează”) cer ca modelul să **știe** faptul sau să **spună că nu știe**. Sursele de
aici dau forma întrebare → răspuns scris de oameni (XQuAD: răspunsul e în text; Oracolul: oamenii răspund din ce
știu), nu faptele celor 1.773 de articole (acelea le-am scos dinadins). „Nu știu” la locul lui nu se poate lua din
texte de oameni pentru *cunoștințele lui Kronos*: e o chestiune de rețetă (treaba supraveghetorului), nu de sursă.
