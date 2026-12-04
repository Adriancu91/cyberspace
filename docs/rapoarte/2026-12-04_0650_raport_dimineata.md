# Raportul de dimineață — joi, 4 decembrie 2026

*Scris automat de sarcina „Kronos raport dimineata”, la 06:50, doar din citirea jurnalelor (nu am pornit nimic pe placă).*

## Pe scurt

- **Noaptea:** a rulat **S157 (pasul D1 din planul D)**: patru antrenări de câte 42 de minute, între 00:43 și 04:12,
  în care s-a schimbat **doar din ce fel de texte învață modelul** (cât text românesc, cât englezesc și în ce ordine).
  **Toate patru s-au terminat bine** (fără erori, fără valori stricate, placa video cel mult **6.021 MB**, cel mult **64 °C**).
- **Verdictul:** prima rulare (m0, amestecul obișnuit) a ieșit cum trebuia — deci unealta e corectă. **Toate cele trei
  variante noi (A, C, B) „ajută”**: nota pe română scade (mai mic = mai bine) sub ținta de 1,5182. Cea mai bună e **C**
  („întâi mai multă engleză, spre final mai multă română”): **1,4869**, față de 1,5291 la amestecul obișnuit.
- **Pre-înregistrarea** `date_d1` era deja închisă de executant, cu verdictul scris. Am recitit-o: verdictul se potrivește
  cu pragurile scrise dinainte.
- **Examenul de conversație:** nu a fost noaptea asta, deci nu sunt cele 20 de răspunsuri de verificat.
- **Teste:** **1697 trec, 1 sărit, niciunul picat.**
- **Placa:** liberă acum (441 MB, 25 °C). CONTINUUM doar observă.

## Ce a rulat noaptea

Cuvinte folosite:
- **„română”** = nota modelului pe textele românești de examen (câți „biți” îi trebuie pe literă; **mai mic = mai bine**).
- **`examen_bpb`** = examenul fix cu texte englezești simple, cu care verificăm că modelul nu se strică pe engleză.
- **martorii** = câteva texte de control (cod, numere, fabule, Europarl), ca să vedem dacă ceva se strică pe lângă.

| rulare | ce s-a schimbat | română | `examen_bpb` | cod | numere | fabule | verdict |
|---|---|---:|---:|---:|---:|---:|---|
| m0 | nimic (amestecul obișnuit) | 1,5291 | 0,5260 | 1,0941 | 0,5836 | 0,1201 | **în bandă** (unealta e corectă) |
| A | jumătate din „alte texte românești” înlocuită cu română ca la examen | 1,5073 | 0,5271 | 1,0963 | 0,5874 | 0,1455 | **ajută** |
| C | engleza mai multă la început, româna mai multă spre final | **1,4869** | 0,5394 | 1,0877 | 0,5854 | 0,1200 | **ajută** (cea mai bună) |
| B | 5 puncte din engleză mutate la română de examen | 1,5006 | 0,5393 | 1,0972 | 0,5878 | 0,1208 | **ajută** |

Pragurile, scrise dinainte: română ≤ 1,5182; `examen_bpb` ≤ 0,5444; cod ≤ 1,1302; numere ≤ 0,6156; la A fabulele ≤ 0,1700.
Toate trei variantele le respectă pe toate.

Orele: m0 00:43 → 01:25; A 01:29 → 02:11; C 02:29 → 03:12; B 03:29 → 04:12. Executantul a închis sarcina la 04:38,
iar supraveghetorul a verificat-o la 05:15 (cifrele în praguri, verdictele corecte).

De reținut (nu schimbă verdictul): la C și B, nota pe engleză urcă la ~0,539 — sub limita de 0,5444, dar peste 0,535, așa
că regula scrisă dinainte **nu permite combinarea B + C**. A + C e permisă.

## Verdictul

Pre-înregistrarea `docs/preinregistrari/2026-12-03_date_d1.md` e închisă (secțiunile „Ce a ieșit” și „Verdictul” scrise
de executant la 04:29). Verdictul ei — **m0 în bandă; A, C, B toate „ajută”** — e corect după pragurile din ea; nu am
avut nimic de adăugat. Nicio altă pre-înregistrare nu a rămas deschisă.

Pe înțeles: **dacă alegem mai atent ce citește modelul și în ce ordine, învață româna mai bine în același timp** — cu
cea mai bună variantă, cam cât ar fi câștigat cu antrenare mai lungă.

## Ce urmează (deja aprobat)

Supraveghetorul a aprobat **S158** pentru **diseară (4→5 dec, de la 19:00)**: întâi A + C împreună la 42 de minute,
apoi încercarea cu 38 de minute pe cea mai bună variantă (să vedem dacă putem scurta antrenarea).

## Alte observații

- **Calculatorul a pornit de mai multe ori:** aseară la 19:32, 20:33 și 21:28, și azi-dimineață la **05:38**
  (după `lucru/dupa_logare.log`). Noaptea de lucru se terminase deja la 04:38, deci nu a fost afectată nimic.
  Dacă nu ai repornit tu calculatorul, merită aflat de ce (actualizări Windows sau curent).
- **Operația git rămasă din 17 noiembrie** e tot neîncheiată, așa că scriptul de dimineață nu a putut descărca de pe
  GitHub (copia locală e oricum la zi, ultimul commit e al supraveghetorului de la 05:17).
- În folderul proiectului e tot fișierul rătăcit `--help`.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` (doar pe procesor): **1697 trec, 1 sărit, 0 picate** (9 min 25 s).

## Ce aștept de la tine

**Nimic urgent.** Opțional:
1. Dacă nu tu ai repornit calculatorul azi la 05:38 (și de trei ori aseară), spune-mi — e bine de știut înainte de
   noaptea S158.
2. Să încheie operația git rămasă din 17 noiembrie. Comanda, în `C:\Kronos\cyberspace`:
   `git -c core.editor=true rebase --continue`
3. Să spui ce facem cu fișierul rătăcit `--help` din folderul proiectului (îl pot șterge la „da”).
