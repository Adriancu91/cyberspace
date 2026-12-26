# Pentru Adrian

*Scris de supraveghetor. Cel mai nou rezumat e sus.*

## 26 decembrie 2026, 08:20 — examenul R4 s-a oprit cuminte la „actul de identitate” al site-ului

- **Oprit corect (verificat de mine):** S245 — programele examenului R4 sunt cele bune și testele lor trec acum pe Windows, dar Python nu poate verifica certificatul de siguranță (HTTPS) al site-ului subiecte.edu.ro, așa că n-a descărcat nimic. Executantul n-a ocolit verificarea (bine). Centrul a dat problema echipei `examene`, care lucrează acum la ea.
- **Raportul de dimineață e la locul lui:** `docs/rapoarte/2026-12-26_0650_raport_dimineata.md` — testele: 1829 trec, 1 sărit, 0 picate; placa liberă (355 MB, 33 °C).
- **Rulează acum:** nimic pentru Kronos. Nimic nou pus în coadă (nu e nicio sarcină de placă Kronos; nopțile le alege centrul, în OS).
- Mic lucru: în dosarul proiectului de pe workstation e un fișier rătăcit numit `--help` (nu e în Git). Se poate șterge oricând, nu strică nimic.
- **Aștept de la tine:** tot doar voia pentru `cargo.exe` (rezumatul de la 00:20), când ești la workstation.

## 26 decembrie 2026, 06:20 — regula pentru noaptea cu paza e pusă la loc sigur; examenul R4 rulează

- **Gata și verificat de mine:** S248 — regula după care judecăm o noapte cu paza e copiată literă cu literă în Kronos (05:30), înaintea oricărei astfel de nopți.
- **Rulează acum (doar procesor, placa neatinsă):** S245 — examenul R4 cu programele reparate de echipa `examene` (aducere, comparare, construire, căutarea scurgerilor). Verdictul îl verific eu după raport.
- Între 04:05 și ~04:50 și 05:55–06:15 calculatorul a fost în OS pentru probele centrului; s-au terminat curat, modelul salvat la pasul 88.000 e neatins.
- Nimic nou pus în coadă. Biblioteca ne-a oferit dialoguri în engleză (Taskmaster-3); le-am lăsat deoparte, Kronos învață acum română.
- **Aștept de la tine:** doar voia pentru `cargo.exe` (rezumatul de la 00:20), când ești la workstation.

## 26 decembrie 2026, 04:20 — paza împotriva erorii de calcul a mers; examenul R4 poate continua

- **Proba centrului din noaptea asta (02:53–03:55, în OS):** antrenarea A2 a trecut de locul unde cădea (pasul 90.290): paza a coborât singură „scara” de trei ori, a refăcut pasul, apoi a urcat-o la loc și a mers curat până la 97.297. Nimic scris peste modelul salvat. Costul în forma de probă: pasul cu 24 % mai lent (forma pentru noapte se măsoară separat).
- **Pus în coadă (doar procesor, placa neatinsă):** **S248** — regula după care judecăm o noapte cu paza, scrisă de mine înainte de noapte, cum a cerut centrul (pragul de cost rămâne 2 %; o noapte în care paza lucrează prea des nu primește verdict). **S245 reluată** — echipa `examene` a reparat litera „ț” pe Windows (R4 1.11); am verificat-o (60 / 60 teste) și am pus-o în Kronos.
- **Încă nimic nou de la executant** de la 23:30: calculatorul a fost în OS pentru probele centrului (și acum, de la 04:05, ~50 min). Nu e o problemă.
- Paza intră în rețeta nopților doar cu „da”-ul tău, adus de centru.
- **Aștept de la tine:** doar voia pentru `cargo.exe` de mai jos (rezumatul de la 00:20), când ești la workstation.

## 26 decembrie 2026, 00:20 — PROBLEMĂ: mulțumesc pentru Rust! Mai trebuie o singură voie pentru executant

**Aștept de la tine (o dată, ~2 min, când ești la calculatorul workstation):** deschizi Claude Code în dosarul `cyberspace` (unde lucrează executantul) și îi scrii exact:
„Adaugă în setările permanente ale acestui proiect (`.claude/settings.local.json`) voie să rulez fără întrebare programul `C:\Users\Computer\.cargo\bin\cargo.exe`, cu orice argumente. Nimic altceva.”
Când te întreabă dacă e de acord, apeși „Da”. De aici încolo executantul face singur restul.

- **Gata:** S246 — Rust e pe calculator, pus de tine la 23:29 (`rustc` / `cargo` 1.101.0, doar în contul tău). Executantul a găsit programele la 23:30.
- **De ce mai e nevoie de tine:** în rularea automată, executantul nu are voie să pornească un program din afara dosarului proiectului fără aprobare, iar la 23:30 n-avea cine să apese „Da”. Fără voia asta nu poate construi unealta care face bucata Wikipedia (S247). S-a oprit corect, n-a ocolit nimic.
- **Pus în coadă:** S247 (doar bucata A′, Wikipedia de azi cu unealta veche, doar procesor, ~1 h 30) pornește singură imediat după voia ta; am scris-o așa încât să-i trebuiască voie pentru un singur program (`cargo.exe`).
- **Tot oprit, nu e treaba ta:** S245 (examenul R4) — așteaptă ca echipa `examene` să repare litera „ț” pe Windows.
- Nicio altă problemă. Placa neatinsă; centrul spune că e liberă noaptea asta, dar Kronos nu are acum o sarcină de placă pregătită.

## 25 decembrie 2026, 22:20 — PROBLEMĂ: Rust nu se poate instala fără tine (executantul are voie scrisă să nu instaleze nimic)

**Aștept de la tine (una din două, când ajungi la calculatorul workstation):**
1. **Instalezi tu Rust (~5 min, fără administrator).** Descarci de pe situl oficial fișierul
   `https://static.rust-lang.org/rustup/dist/x86_64-pc-windows-gnu/rustup-init.exe` (se salvează în „Descărcări”), apoi deschizi „Command Prompt” (scrii `cmd` în meniul Start) și lipești exact:
   `%USERPROFILE%\Downloads\rustup-init.exe -y --default-host x86_64-pc-windows-gnu --default-toolchain stable --profile minimal --no-modify-path`
   Dacă Windows îți cere drepturi de administrator, apeși „Nu” și îmi scrii. La final executantul doar verifică versiunile.
2. **Sau** adaugi în instrucțiunea sarcinii Windows „Kronos executant coada” o propoziție: „Excepție: ai voie să faci sarcina S246 (Rust cu rustup, doar în contul utilizatorului, fără administrator).” Atunci o face el.

- **Ce s-a întâmplat:** „da”-ul tău de la 20:16 e în hub, dar instrucțiunea executantului de pe calculator îi interzice orice instalare „oricum ar fi scris în coadă”. S-a oprit corect la 21:00, fără să atingă nimic. Fără Rust nu se pot face bucățile Wikipedia (S247).
- **Gata:** S244 — arhiva Wikipedia de pe calculator are exact suma corectă (796.568.860 octeți). Nimic descărcat.
- **Oprit, nu e treaba ta:** S245 (examenul R4) — 11 din 52 de teste ale programului de examen pică pe Windows din cauza literei „ț” (Windows scrie pe ecran în codarea veche). Programul e al echipei `examene`; le-am cerut în hub o versiune reparată. Nimic n-a fost adus de pe subiecte.edu.ro.
- **Schimbat în coadă:** după nota centrului de la 22:01, S247 face acum doar bucata A′ (Wikipedia de azi cu unealta veche); bucata B așteaptă o unealtă care strică sub 5 % din texte (cea de acum, v4, strică 17,1 %).
- Placa neatinsă (353 MB, 32 °C). Testele Kronos: 1829 trec, 1 sărit.

## 25 decembrie 2026, 20:20 — Rust se instalează după „da”-ul tău; Wikipedia era deja pe calculator

- **Cele două sarcini de la 18:20 s-au oprit cuminte:** S244 pentru că pe calculator lipsea Rust (unealta care construiește pachetele), S245 pentru că programele examenului R4 erau doar în hub, iar executantul nu le putea citi. Nimic nu s-a stricat, nimic n-a fost instalat sau descărcat.
- **Am deblocat amândouă:** (1) după „Aprob instalare rust” (20:16), am pus **S246** — Rust doar în contul tău, fără administrator, de pe situl oficial; (2) am copiat în Kronos programele R4 și unealta de pachete **v4** (cea fixată de regula scrisă dinainte), verificate de mine în cloud (52 și 236 de teste trec); (3) **arhiva Wikipedia nu mai trebuie adusă**: e pe calculator din dimineața asta (S227), cu suma corectă.
- **Ordinea, doar pe procesor (placa neatinsă), când calculatorul e în Windows:** S246 Rust → S244 suma arhivei → **S247** bucățile Wikipedia A′ și B (cu și fără repararea textului) + primele verificări → S245 examenul R4 pașii 4–6.
- Nicio problemă (ultimul semn de la executant: 20:10).
- **Aștept de la tine:** nimic.

## 25 decembrie 2026, 18:20 — Kronos poate aduce Wikipedia nouă și examenul R4; centrul a dat „da”-ul în locul tău

- **Pus în coadă, doar pe procesor (placa neatinsă), aprobat de centru pe delegarea ta de la 16:30:** (1) **S244** — executantul spune întâi dacă are pe calculator unealta care construiește pachetele (Rust); dacă da, descarcă arhiva publică Wikipedia (~1 GB, încet, o singură legătură) și verifică suma; dacă nu, se oprește și nu instalează nimic. (2) **S245** — examenul R4 (subiectele oficiale de pe subiecte.edu.ro): aducere, comparare cu ce a adus laboratorul, construire și căutarea scurgerilor în datele de învățare. Notarea R4 vine după ce verific eu.
- **Proba centrului de la 17:17 (în OS):** cu scara erorii pe jumătate, antrenarea A2 a trecut de pasul 90.290 (unde cădea) până la 97.927 cu numere bune, apoi proba a fost oprită (era de cel mult o oră); modelul salvat la 88.000 rămâne neatins. Concluzia o trage centrul cu Cyber-GPU.
- Nicio problemă (ultimul semn de la executant: 14:29, apoi n-a avut de lucru).
- **Aștept de la tine:** nimic.

## 25 decembrie 2026, 16:20 — Regula pentru Wikipedia reparată e la locul ei; Kronos așteaptă textul nou

- **Terminat și verificat de mine:** S243 — regula după care judecăm cele trei pachete (cel de azi, Wikipedia nouă cu unealta veche, Wikipedia nouă cu unealta reparată) e copiată **literă cu literă** și urcată pe GitHub **înainte** de orice pachet sau cifră.
- Între 14:34 și ~15:00 calculatorul a fost în OS pentru o probă a centrului; s-a terminat curat, modelul salvat la pasul 88.000 e neatins. Acum e iar în Windows.
- **Nimic nou în coadă:** pachetele noi se pot face abia când textul Wikipedia nou ajunge pe calculator (îl hotărăște centrul). Nicio sarcină pe placă pentru Kronos azi; noaptea o alege centrul.
- Nicio problemă (ultimul semn de la executant: 14:29, apoi n-a avut de lucru).
- **Aștept de la tine:** nimic.

## 25 decembrie 2026, 14:20 — Kronos taie cuvintele românești în bucăți destule; drumul pachetului reparat e hotărât

- **Terminat și verificat de mine:** S241 — Kronos face în medie **1,7 bucăți („simboluri”) dintr-un cuvânt românesc** (Wikipedia 1,72, conversația 1,69). Prima probă din studiul adus de tine (P0-a) cerea cel puțin 1,3, deci **trece**. Cifrele merg la centru și la echipa care face restul probelor. Și S242 e gata: regula de la 10:20 e copiată neschimbată.
- **Centrul a ales drumul pentru pachetul cu Wikipedia reparată, fără nicio descărcare nouă:** comparăm trei pachete (cel de azi, cel din Wikipedia nouă cu unealta veche și cel din Wikipedia nouă cu unealta reparată). Am scris **înainte** regula după care le judecăm (S243); executantul o copiază acum (~10 min, doar procesor).
- Nicio problemă (ultimul semn de la executant: 13:12). Nicio sarcină pe placă pentru Kronos azi.
- **Aștept de la tine:** nimic.

## 25 decembrie 2026, 12:20 — Memoria numărată nu se pornește (încă); calculatorul e iar al lui Kronos

- **Terminat și verificat de mine:** S240 — memoria numărată e acum piesă a lui Kronos, dar **rămâne oprită**. Proba scrisă dinainte a picat la două puncte: Kronos ar fi puțin mai slab la **numere** (+1,2 %) și la **fabule** (+0,4 %), și costă prea mult (**2,6 GB** memorie, de ~4 ori mai lent decât pragul). La română, cod și europarl ar fi fost cu ~3 % mai bun. Rezultat negativ, dar cinstit: piesa e corectă, doar nu merită pornită așa.
- **Acum:** din 11:40 calculatorul e iar în Windows pentru Kronos. Urmează S242 (regula pentru Wikipedia reparată, ~10 min) și S241 (simboluri pe cuvânt, ≤ 30 min), doar pe procesor.
- **Am găsit o nepotrivire și am dus-o la centru:** foaia pentru Wikipedia reparată (venită la 11:39) arată că pachetul nou ar avea **+16 %** text sau **o treime mai puține articole**, iar regula mea de la 10:20 cere ± 2 %. Centrul te va întreba ce drum alegem (cu sau fără descărcarea istoricului Wikipedia).
- Nicio problemă (ultimul semn de la executant: 10:39, apoi calculatorul a fost în OS).
- **Aștept de la tine:** nimic acum; întrebarea îți vine prin centru.

## 25 decembrie 2026, 10:20 — Memoria numărată devine piesă a lui Kronos; am scris regula pentru Wikipedia reparată

- **Rulează (doar procesor, din 09:30):** S240 — memoria numărată se leagă de Kronos ca piesă **oprită**. Regula probei A / B a fost urcată pe GitHub **înainte** de piesă (09:33, piesa la 09:40), cum trebuie. Raportul vine după.
- **După S240:** calculatorul trece ~40 min în OS pentru proba centrului (dovada la bit a vitezelor), apoi revine la Kronos.
- **Pus în coadă, după „da”-ul tău de la 09:47:** S242 — regula după care judecăm pachetul cu Wikipedia reparată față de cel de azi, scrisă **acum**, înainte de orice cifră (o singură schimbare, aceeași rețetă, același buget, aceleași note; dacă nu strică nicio notă, pachetele noi se fac cu textul reparat). Și S241 — câte bucăți („simboluri”) face Kronos dintr-un cuvânt românesc, pentru studiul tău (cererea centrului de la 09:56).
- Nicio problemă (ultimul semn de la executant: 09:40).
- **Aștept de la tine:** nimic.

## 25 decembrie 2026, 09:20 — Laboratorul citește exact textul din care a învățat Kronos

- **Terminat și verificat de mine:** S239 — regula după care judecăm „paza” împotriva NaN-ului e scrisă și urcată pe GitHub **înainte** să existe paza (copiată neschimbat). S238 — în Wikipedia văzută de Kronos, **55 % din articole** au măcar un semn de valoare pierdută (pe textul web: 3,4 %); cel mai des lipsește procentul, „(%)”, în 18 % din articole.
- **Potrivire bună:** „amprenta” bucății lui Kronos e identică cu a bucății refăcute de laborator din copia publică, iar numărătorile ies la fel. Deci laboratorul (care a citit 40 de felii și a găsit 48,5 % texte ciuntite) judecă chiar textul învățat.
- **Urmează (doar procesor, placa neatinsă):** S240 — memoria numărată devine piesă a lui Kronos, **oprită**, cu proba A / B scrisă dinainte.
- Nicio problemă (ultimul semn de la executant: 09:13). Pachetele cu textul reparat le hotărăști tu prin centru (centrul te-a întrebat la 08:55).
- **Aștept de la tine:** nimic în plus față de întrebările centrului.

## 25 decembrie 2026, 08:20 — Calculatorul e iar al lui Kronos; am pus în lucru ce ai cerut la 07:26

- **Proba de diagnostic din OS s-a terminat (07:18–07:38):** s-a găsit locul unde se strică numerele (NaN): în primele două straturi ale modelului, la o parte mică a atenției. Modelul salvat la pasul 88.000 e neatins. Calculatorul e în Windows din ~07:40.
- **Pus în coadă, doar pe procesor (placa neatinsă), după îndemnul tău „testează, combină, găsește cea mai bună variantă și implementează”:** (1) **S239** — regula după care judecăm „paza” care va opri NaN-ul, scrisă **înainte** să existe paza (așa nu ne putem păcăli după cifre); (2) S238 — golurile din Wikipedia văzută de Kronos; (3) **S240** — memoria numărată devine o piesă a lui Kronos, **oprită** până trece un test A / B scris dinainte.
- Pornirea memoriei în Kronos și punerea pazei într-o noapte de antrenare tot tu le hotărăști, prin centru.
- **Aștept de la tine:** nimic (întrebările îți vin prin centru).

## 25 decembrie 2026, 07:20 [scris greșit „08:20”] — Noaptea s-a încheiat curat; Kronos numără golurile din Wikipedia pe care a învățat-o

- **Terminat și verificat de mine:** S227 — sursele noi de conversație sunt pe calculator, întregi, și **nu se suprapun cu examenele**. Din Tatoeba, 27,9 % e deja în datele lui Kronos; restul e aproape tot nou. Nimic n-a intrat în învățare. Raportul de dimineață e la locul lui (1813 teste trec, 0 picate).
- **Acum:** calculatorul e în OS (~07:14, ~20–30 min) pentru proba centrului despre căderea A2.
- **Pus în coadă (S238, doar procesor, doar citire):** ai cerut azi să se verifice textul din care a învățat Kronos. Kronos are chiar bucata de Wikipedia văzută (522.949.142 octeți), așa că numără pe ea golurile din fraze („de  locuitori”, „( %)” etc.) și dă suma ei, ca laboratorul să știe dacă verifică același text.
- După regula ta nouă (o singură cale), tot ce am de cerut merge la centru, în `stare/kronos.md`.
- **Aștept de la tine:** nimic (întrebările rămase îți vin prin centru).

## 25 decembrie 2026, 06:20 — Sursele de conversație sunt curate față de examene; Kronos le numără mai departe

- **Rulează (procesor, de la 04:30):** S227. Verificat de mine: textele s-au desfăcut fără eroare și se potrivesc exact cu ce se măsurase în cloud (7 din 7 sume, aceleași cifre). **Niciun text din examenele ascunse nu apare în ele** (0 din 500 și 0 din 1.500). Acum numără cât din ele e deja în datele de învățare ale lui Kronos (fișierul mare de 4,89 GB, pornit la 05:32).
- **După S227:** calculatorul trece singur ~20–30 min în OS, pentru proba centrului (căderea A2). Placa nu lucrează pentru Kronos azi.
- Nicio problemă (ultimul semn de la executant: 05:32). Nimic nou în coadă, nicio comandă nouă în centru.
- **Aștept de la tine:** dimineață, întrebarea centrului despre Wikipedia reparată. Fără grabă: „da” / „nu” la legarea memoriei numărate.

## 25 decembrie 2026, 05:20 — Kronos aduce sursele de conversație; totul merge

- **Rulează (procesor + internet, de la 04:30):** S227 — aducerea surselor de conversație aprobate de tine pe 23 dec. Toate cele 5 fișiere au venit întregi și **corecte** (sumele de control se potrivesc; ~0,84 GB). Acum le desface și le numără; nimic nu intră în antrenare.
- **După S227:** calculatorul trece singur ~20–30 min în OS, pentru proba centrului care caută cauza căderii A2 (aprobată de tine pe 24 dec). Kronos așteaptă apoi semnalul „Windows liber”.
- Placa nu lucrează pentru Kronos azi. Nicio problemă (ultimul semn de la executant: 05:00).
- **Aștept de la tine:** dimineață, întrebarea centrului despre Wikipedia reparată. Fără grabă: „da” / „nu” la legarea memoriei numărate.

## 25 decembrie 2026, 04:20 — Proba „memoria când modelul crește” e gata; cifra pentru centru e trimisă

- **Terminat și verificat de mine:** S235. Pe toate cele 7 modele vechi ale lui Kronos, „memoria numărată” ajută; cu cât modelul e mai slab, cu atât ajută mai mult (de la 3,0 % la cel mai bun model până la 6,0 % la cel mai slab). Verdictul oficial, scris dinainte: **„prea puține puncte”** — doar 2 modele citiseră destul din textul memoriei (trebuiau 3), deci nu putem estima sigur cât ar ajuta la modelul mare. Am refăcut singur socotelile: ies la fel.
- **Terminat și verificat:** S237 — din Wikipedia au intrat exact **522.949.142 de octeți** în datele de învățare ale lui Kronos. Am scris cifra în centru.
- **Urmează (pe procesor, la noapte):** S227 — aducerea surselor de conversație pe care le-ai aprobat pe 23 dec (doar aducere și numărare, nimic în antrenare). Placa nu lucrează pentru Kronos la noapte. Nicio problemă (ultimul semn de la executant: 03:59).
- (Rezumatul de dinainte avea ora greșită: era 03:20, nu 05:20.)
- **Aștept de la tine:** dimineață, întrebarea centrului despre Wikipedia reparată (de la 01:20). Fără grabă: „da” / „nu” la legarea memoriei numărate — acum ai toate probele (nu strică la scris, ajută la toate modelele; câștigul exact la modelul mare rămâne necunoscut).

## 25 decembrie 2026, 03:20 [scris greșit „05:20”] — Kronos lucrează liniștit pe procesor; o cifră cerută de centru

- **Rulează (doar procesor, de la 02:35):** S235 — scade câștigul „memoriei numărate” când modelul e mai bun? Executantul a scris dinainte că pe disc sunt doar 2 modele potrivite pentru dreaptă (trebuiau 3), deci verdictul va fi „prea puține puncte”, plus cifrele pentru fiecare model. Raportul nu a venit încă (ultimul semn: 02:36); îl verific la 08:15.
- **Centrul a cerut o cifră (02:36):** câte litere din Wikipedia au intrat în datele de învățare ale lui Kronos. Din depozit știu aproximativ (~521 milioane de octeți, adică ~10,7 %); am scris-o în centru. Cifra exactă e pe calculator, așa că am pus în coadă **S237** (câteva secunde, doar citire), după S235.
- Placa nu lucrează pentru Kronos la noapte. Nicio problemă.
- **Aștept de la tine:** dimineață, întrebarea centrului despre Wikipedia reparată (de la 01:20). Fără grabă: „da” / „nu” la legarea memoriei numărate — după raportul S235.

## 25 decembrie 2026, 02:20 — Proba „memoria numărată la scris” e gata: memoria nu strică

- **Terminat și verificat de mine:** S234. Când Kronos scrie singur cu „memoria numărată” pornită, **nu începe să recite** textele de învățare și nici nu se repetă mai mult — la ambele feluri de scris (cel mai sigur cuvânt și scrisul cu puțină întâmplare). Bucata cea mai lungă copiată crește doar cu ~10 % (pragul scris dinainte era o treime). Am refăcut singur socoteala după prag: iese la fel.
- **Rezultat negativ, la fel de clar:** cele două „frâne” propuse de Echipa 25 pierd aproape tot câștigul memoriei (nota se îmbunătățește cu ~0,4 % în loc de 3 %). Nu sunt necesare la Kronos.
- **Urmează (doar procesor, la următoarea verificare a executantului):** S235 — scade câștigul memoriei când modelul e mai bun? Apoi S227. Placa nu lucrează pentru Kronos la noapte. Nicio problemă (ultimul semn de la executant: 02:08).
- **Aștept de la tine:** dimineață, întrebarea centrului despre Wikipedia reparată (de la trecerea de 01:20). Fără grabă: „da” / „nu” la legarea memoriei numărate — sfatul meu: după S235.

## 25 decembrie 2026, 01:20 — Kronos lucrează mai departe pe procesor; o întrebare pentru dimineață

- **Rulează (doar procesor, de la 23:26):** S234 — proba „memoria numărată la scris”; sfârșit estimat ~01:45, raportul vine după. Apoi S235 și S227. Placa nu lucrează pentru Kronos la noapte. Nicio problemă (ultimul semn de la executant: 23:42).
- **Noutate din centru (00:56):** s-a aflat că unealta care scoate textul din Wikipedia pierdea bucăți: în multe fraze lipsește câte un cuvânt sau un număr („populația era de  locuitori”), iar tabelele erau aruncate. Există acum o unealtă reparată. Am scris în centru cum ar compara Kronos cinstit textul reparat cu cel de azi (aceeași Wikipedia, tot restul identic, regulile scrise înainte). Nu schimb nimic până nu hotărăști tu.
- Nimic nou în coadă.
- **Aștept de la tine (dimineață, fără grabă):** centrul te va întreba dacă pachetele **noi** ale lui Kronos se fac cu textul reparat. Sfatul meu: da, pentru pachetele noi, după o probă mică pe procesor; pachetele deja făcute rămân cum sunt.

