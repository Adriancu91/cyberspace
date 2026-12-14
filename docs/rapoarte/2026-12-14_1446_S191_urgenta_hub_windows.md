# S191 — Oprirea de urgență din hub, partea Windows (C-200)

Scris de executant, 14 decembrie 2026, 14:46 (rularea programată de la 14:28). Sarcina: `plan/coada.md`, S191,
aprobată de Adrian prin hub `COMENZI.md` C-200 (14 dec 07:45).

## Pe scurt

- `unelte/live_hub.py` (care rulează deja lângă orice antrenare Kronos, la ~60 s) citește acum, **la fiecare a doua
  tură (~2 min)**, fișierul `live/urgenta-windows.md` de pe `main` din `Adriancu91/cyber-hub` — **doar GET**.
- Se acceptă **doar** rânduri exact `- <nr> · nou · opreste · <motiv>`. Un număr se execută **o singură dată**
  (jurnalul `lucru/urgenta/luate.json`) și numai dacă e **mai mare decât toate cele luate**.
- Răspunsul apare în `live/kronos.json` (ramura `kronos/live`), în câmpul nou
  `"urgenta": {"nr", "stare": "preluat" | "gata" | "refuzat", "ora", "ce"}`. În `live/urgenta-windows.md` nu scriu nimic.
- Proba fără placă: **a mers** (două procese de probă oprite, al doilea rând identic ignorat). Citirea reală din hub:
  **„nicio cerere”** (fișierul are 334 de octeți, nicio cerere în el).
- Ceva nu se potrivește cu ce cerea sarcina: o oprire prin procesul rulării durează **~4 minute**, nu 2–3. Explicația
  și propunerea sunt mai jos.

## Cum funcționează

1. **Unde.** În `unelte/live_hub.py`, pornit implicit când live_hub are `--pid` (se poate opri cu `--fara-urgenta`).
   La prima tură și apoi la fiecare a doua: GET pe API-ul GitHub (`contents/live/urgenta-windows.md?ref=main`), cu tokenul
   pe care îl folosește deja live_hub. Dacă hub-ul nu răspunde sau dă eroare, tura e sărită (se scrie „urgență: citirea a
   căzut … sar tura”) și nu se oprește nimic. Un 404 (fișierul lipsește) înseamnă „nicio cerere”.
2. **Ce se acceptă.** Doar rândurile de listă (care încep cu „-”) pot fi cereri. Unul care nu se potrivește exact
   (alt nivel decât `nou`, altă comandă decât `opreste`, fără număr, fără motiv, alt fel de scris) este **refuzat**: apare
   „urgență: refuzat: <rândul>” în ieșirea live_hub și `"stare": "refuzat"` în `live/kronos.json`. Titlurile și textul
   liber („Încă nicio cerere.”) nu sunt cereri și se ignoră fără zgomot.
3. **O singură dată.** Înainte de oprire, numărul se scrie în `lucru/urgenta/luate.json` (numărul, ora, motivul, rândul,
   ce s-a făcut). Același număr sau unul mai mic nu se mai execută niciodată. Dacă apar mai multe numere noi deodată,
   se execută doar cel mai mare; celelalte se trec în jurnal ca „sărit”.
   **Instalarea:** jurnalul real a fost creat azi la 14:39 prin citirea reală din hub; atunci nu exista nicio cerere, deci
   jurnalul are lista goală. De acum orice număr ≥ 1 scris de centru se execută.
4. **Ce face `opreste`.** Pe rularea pe care o urmărește live_hub (`--pid`). Comanda rulării se află din
   `lucru/cascada/<nume>.json` după PID (sau din `--comanda-json`):
   - **(a) orchestratorul Kronos** — `unelte/antrenare_lunga.py` sau `unelte/antrenare_recalcul.py` cu `--config` (în
     comandă): `python -m kronos opreste --config <configurarea>`. Asta e butonul de oprire de azi: fișierul `STOP` din
     folderul de lucru al configurării. Rularea se oprește **la sfârșitul orei sau experimentului în lucru** (până la
     ~1 h), cu modelul orei salvat. Stările: „preluat” când e apăsat butonul și „gata” când se încheie rularea.
   - **(b) orice altceva**: oprirea procesului: `taskkill /PID <pid> /T` fără `/F`. Dacă după 2 min procesul încă
     trăiește, urmează `taskkill /PID <pid> /T /F`. Rularea e **nevalidă** și scrie asta. Nimic nu se șterge.
     Starea devine „gata” imediat ce procesul nu mai trăiește.
   - Dacă live_hub n-are `--pid`, sau oprirea dă greș, starea e „refuzat” și motivul e scris.

### Felul fiecărei rulări pornite prin `unelte/cascada.py`

| Rularea (comanda dată lui `cascada.py porneste`) | Felul | Ce face `opreste` |
|---|---|---|
| `unelte/antrenare_lunga.py --config …` (nopțile vechi, S38, S45, S89 …) | (a) | butonul Kronos, se oprește la sfârșitul orei |
| `unelte/antrenare_recalcul.py --config …` (Kronos mare, S77, S85 …) | (a) | butonul Kronos, se oprește la sfârșitul orei |
| `unelte/laborator_date.py …` (laboratorul, S16x–S19x, **S193 la noapte**) | (b) laborator | taskkill /T, apoi /F → **nevalidă** |
| lanțurile `lucru/cascada/S<n>_proba/s<n>.py` (care cheamă și antrenarea) | (b) alt program | taskkill pe tot lanțul → nevalid (live_hub nu vede configurarea din lanț) |
| alte unelte (examene, bancuri, descărcări) | (b) alt program | taskkill /T, apoi /F |
| comandă negăsită după PID | (b) necunoscut | taskkill /T, apoi /F |

Trei lucruri de știut:

- **La (b), PID-ul e cel al `cascada.py ruleaza`**, adică „ambalajul” care pornește comanda. `/T` oprește ambalajul și
  rularea. De aceea `lucru/cascada/<nume>.json` rămâne **fără cod**, iar `cascada.py sarcina` arată „merge: false, cod
  null”, ca la orice proces oprit din afară. În `<nume>.log` lipsește rândul „S-a încheiat”.
- **La (a), fișierul `STOP` rămâne pus.** Înainte de următoarea rulare pe aceeași configurare trebuie apăsat
  `python -m kronos porneste --config …` (resetarea butonului, care nu pornește nimic). live_hub nu face asta: sarcina
  interzice orice repornire.
- Procesele martor și live ale rulării se încheie singure când moare rularea, pentru că le urmăresc PID-ul.

## Proba (fără placă)

Fișierele sunt în `lucru/cascada/S191_proba/`: `dormi.py` e un proces care doarme 15 minute, iar `urgenta.md` e fișierul
local folosit în locul hub-ului. Jurnalul probei este `luate.json`, separat de cel real, ca numerele de probă să nu blocheze
numerele reale din hub. Rularea a fost pornită cu `--api http://127.0.0.1:9`, ca proba să nu scrie o „ANTRENARE” falsă în
hub. Trimiterile au fost deci „sărite” intenționat.

| Pas | Ora | Ce s-a întâmplat |
|---|---|---|
| `S191_dormi` (proces 30452) + `S191_live` cu `--pid 30452 --urgenta-local …` | 14:32:12 / 14:32:15 | live_hub a recunoscut rularea „(b) alt program” și a creat jurnalul („nicio cerere”) |
| scris `- 1 · nou · opreste · proba` | 14:32:20 | — |
| citirea următoare | 14:34:20 | „nr. 1 preluat” → `taskkill /T` |
| `/T` fără `/F` nu oprește procesul (n-are fereastră) → după 120 s `/F` | 14:36:30 | „nr. 1 gata: procesul 30452 oprit cu taskkill /T /F după 120 s — rularea e nevalidă”; live_hub a trimis LIBER și s-a încheiat (14:37:34, cod 0) |
| `S191_dormi2` (28856) + `S191_live2`, cu rândul `- 1 …` scris **de două ori** | 14:36:43 | citiri la 14:36:48, 14:38:52, 14:40:57: **nimic**, procesul a trăit mai departe |
| scris `- 2 · nou · opreste · sfârșitul probei` | 14:41:10 | citit 14:43:01 → `/F` după 120 s, oprit 14:45:12; live_hub încheiat 14:46:16, cod 0 |

**Durata, de la rândul scris până la procesul oprit: 4 min 10 s și 4 min 02 s.** Sarcina spunea „≤ 2–3 min”. Timpul are
două părți:

- până la ~2 min de așteptare până la citire (o dată la două ture);
- 2 min de așteptare după `taskkill /T` fără `/F`, cum cere chiar sarcina.

Pe Windows, `taskkill` fără `/F` cere închiderea frumos, printr-un mesaj către fereastra programului. Rulările pornite de
cascadă n-au fereastră, deci cererea nu ajunge la ele: în ambele probe **abia `/F` a oprit procesul**. Cel mai rău caz
pentru (b) e deci ~4 min 10 s. Pentru (a), butonul e apăsat în ≤ 2 min, dar rularea se oprește abia la sfârșitul orei.

**Propunere (nu am schimbat-o; o decide Adrian sau supraveghetorul):** așteptarea dintre `/T` și `/F` ar putea scădea de la
2 min la 15 s, sau urgența ar putea fi citită la fiecare tură, nu la fiecare a doua. Cu oricare dintre ele, oprirea ar
coborî sub 2–3 min. Rularea tot nevalidă iese, așa că așteptarea lungă nu salvează nimic.

**Citirea reală din hub** (14:39, doar GET, `python -X utf8 unelte/live_hub.py --doar-citeste-urgenta`): 334 de octeți,
`cereri: []`, `refuzate: []` → **nicio cerere**. Jurnalul real `lucru/urgenta/luate.json` a fost creat gol, ca „instalare”.

## Testele

- Teste noi: `teste/test_urgenta_hub.py`, 14 teste, fără rețea și cu procese false. Acoperă: rând bun → acțiune; același
  număr a doua oară → nimic; număr mai mic → nimic, iar unul mai mare se execută; alt nivel sau text străin → refuzat,
  fără acțiune; fișier gol, „Încă nicio cerere.” sau lipsă → nimic; hub care nu răspunde → nimic, iar bucla trimite mai
  departe; instalarea; mai multe numere deodată; alegerea (a)/(b) după felul rulării, cu „preluat” → „gata”; fără `--pid`
  → refuzat; comanda găsită după PID; `/T` apoi `/F`; răspunsul ajunge în `live/kronos.json`. Cele 8 teste vechi din
  `teste/test_live_hub.py` trec neschimbate (22/22).
- Toate testele: `CUDA_VISIBLE_DEVICES=-1 python -m pytest`: **1744 trec, 1 sărit** (549 s). Înainte erau 1730 / 1;
  diferența de +14 sunt testele noi.

## Ce NU face (cum cere sarcina)

- Nu scrie în hub nimic în afară de `live/kronos.json`: nici `live/urgenta-windows.md`, nici altceva.
- Nu face altă acțiune decât `opreste`: nu repornește, nu stinge calculatorul, nu schimbă setări Windows și nu creează
  sarcini programate. Nici butonul STOP nu-l resetează după oprire.
- Nu șterge nimic.
- Nu atinge `kronos/`, `module/`, `config/`, examenul, paznicul, jurnalul Kronos sau `laborator_date.py`. Butonul de oprire
  e chemat prin `python -m kronos opreste`, cel existent.
- Nu oprește nimic dacă hub-ul nu răspunde.
- Nu oprește dacă live_hub nu știe PID-ul rulării.
- Rândurile care nu se potrivesc exact sunt refuzate.

## Regula mea de acum înainte

Orice rulare pe placă pornește `live_hub.py` cu `--pid <procesul rulării>`. Cu `--pid`, citirea urgenței e pornită
implicit; nu folosesc `--fara-urgenta`. Dacă o rulare e oprită de urgență, scriu raportul ei cu „oprit de urgență din
hub, nr. N, motivul”, iar coada ei devine `oprit`. La (a) apăs apoi `python -m kronos porneste --config …` doar când
urmează o rulare nouă pe acea configurare.

## Ce aștept

- De la supraveghetor: să spună centrului că răspunsul e în `live/kronos.json` → `"urgenta"` și să treacă în
  `stare/kronos.md` cum și unde e pus (C-200 cere asta „în starea ta”).
- De la Adrian, doar dacă vrea: un „da” pentru oprirea mai rapidă de la (b) (vezi propunerea).

Fișiere: `unelte/live_hub.py`, `teste/test_urgenta_hub.py`, raportul acesta.
