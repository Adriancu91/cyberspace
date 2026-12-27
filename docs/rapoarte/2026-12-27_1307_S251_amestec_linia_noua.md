# S251 — Unealta amestecului liniei noi (PLAN-5-IANUARIE B2)

*Scris de executant la 27 dec 2026, 13:07. Doar procesor, placa neatinsă (331 MB / 35 °C la final). Doar cod + teste.*

## Pe scurt

- **E gata:** unealta nouă `unelte/amestec_linia_noua.py` (comenzile `planifica` și `verifica`) și 11 teste noi în
  `teste/test_amestec_linia_noua.py`. Am probat-o doar pe surse mici, inventate (numere la întâmplare). N-am citit nicio
  sursă adevărată, n-am făcut niciun pachet adevărat și n-am pornit nimic.
- **Testele:** toată suita **1840 trec, 1 sărit, 0 picate** (înainte 1829 + cele 11 noi), în 11 min 11 s, pe procesor.
- `pachet_os*.py`, pachetele vechi, `kronos/`, `module/`, `config/`, examenul, paznicul și jurnalul au rămas neatinse.
  N-am scris în hub și n-am șters nimic.
- **De știut (o întrebare pentru supraveghetor, nu e urgentă):** regula (d) spune „25 % uniform pe tot drumul”. Am
  făcut-o exact așa, adică o parte din acel sfert cade și în primii / ultimii 10 % din pași. De aceea `verifica` arată
  ≈ 26–27 % în primii 10 %, nu fix 25 % (detalii mai jos). Dacă „pe drum” trebuia să însemne „doar la mijloc”, se schimbă
  într-un singur loc.
- **Ce aștept:** de la Adrian nimic. Supraveghetorul: verificarea și răspunsul la întrebarea de mai sus.

## Ce face unealta

Intrarea e o rețetă JSON: `pasi`, `adunare`, `lot`, `context`, `k`, `samanta` și lista `surse`. Fiecare sursă are `nume`,
`sir` (dosarul de bucăți, din care se citește doar `index.json`), `treceri` și `profil` (`uniform` sau `apasat`).

```
.venv/Scripts/python -X utf8 unelte/amestec_linia_noua.py planifica --reteta r.json --iesire <dosar> [--umple <nume>]
.venv/Scripts/python -X utf8 unelte/amestec_linia_noua.py verifica  --pachet <dosar> --reteta r.json
```

Ieșirea are aceleași fișiere ca `pachet_os_v1.py`: `ferestre.bin` (formatul KFE1, același antet `pasi` / `adunare` / `lot` /
`context` / `k` / `grupe`, scris cu `pachet_os.scrie_ferestre`), `reteta.json`, `SHA256SUMS` și `FORMAT.md`.

Regulile sunt scrise în docstring și în `reteta.json` → `reguli`:

| | regula | cum am făcut-o |
|---|---|---|
| (a) | ferestre pe sursă = round(t × simboluri / (context + K)), fereastra întreagă înăuntru | rotunjire „jumătatea în sus”; începutul = `randint(început, sfârșit − (context + K))` |
| (b) | suma ≠ totalul → refuz | mesajul spune cât lipsește / cât e în plus și cât cere fiecare sursă; `--umple <nume>` pune diferența (în plus sau în minus) doar pe sursa numită, iar `reteta.json` → `umplere` o scrie |
| (c) | `uniform` = împrăștiat pe toți pașii | permutare cu `random.Random(samanta)` |
| (d) | `apasat` = 25 % în primii 10 %, 25 % pe drum, 50 % în ultimii 10 % | „10 %” = floor(pasi / 10) pași (cere pasi ≥ 10); 25 % și 50 % rotunjite „jumătatea în sus”, restul merge pe drum. Dacă nu încape (mai multe ferestre fixate decât locuri în fază): refuz cu mesaj |
| (e) | aceeași sămânță → același `ferestre.bin` | un singur `random.Random(samanta)`, folosit într-o ordine fixă (scrisă în `reguli.e`) |
| (f) | o grupă pe sursă, în ordinea din rețetă | grupa i = sursa i (cel mult 254 de surse) |

Pozițiile din `ferestre.bin` sunt în **șirul lipit al surselor**, în ordinea din rețetă: sursa 0 = [0, S0), sursa 1 =
[S0, S0 + S1) etc. Intervalele sunt în `reteta.json` → `surse[].inceput` / `sfarsit`. Asta e o alegere a mea: coada nu
spunea cum se leagă mai multe dosare de bucăți într-un singur șir. Cine citește pachetul trebuie să lipească sursele la
fel (scrie și în `FORMAT.md`).

`verifica` arată pe ecran: sumele, antetul față de rețetă, ferestrele pe sursă față de țintă, pentru fiecare sursă
`apasat` procentul în primii 10 % / la mijloc / în ultimii 10 % din pași (plus cât fixează regula), ferestrele peste
graniță, și dacă `ferestre.bin` e identic cu planul refăcut din rețetă și sămânță. Iese cu cod 1 dacă pică ceva.

## Testele noi (11, toate trec)

| test | ce arată |
|---|---|
| `test_tintele_pe_sursa_exacte` | 60 / 250 / 90 ferestre = exact regula (a); antetul și grupele corecte; cele 3 fișiere în `SHA256SUMS` |
| `test_nicio_fereastra_peste_granita` | toate cele 400 de ferestre stau întregi în sursa lor |
| `test_refuz_la_suma_gresita` | „sunt 9 în plus” / „lipsesc 9”; dosarul de ieșire nu se face |
| `test_umple_pune_diferenta_doar_pe_sursa_numita` | −9 doar pe `wikipedia`, scris în `reteta.json`; `verifica` trece; nume greșit → refuz |
| `test_profilul_apasat_25_25_50` | 15 / 15 / 30 din 60; pentru n = 1…199 abaterea e ≤ 1 fereastră; măsurat ≥ fixatele; sursele uniforme apar în toate trei fazele |
| `test_apasat_care_nu_incape_e_refuzat` | 60 de ferestre în ultimii 10 %, unde sunt doar 40 de locuri → refuz |
| `test_aceeasi_samanta_aceeasi_suma_alta_samanta_alta` | sămânța 7 de două ori dă aceeași sumă; sămânța 8 dă altă sumă |
| `test_nu_scrie_peste_un_dosar` | refuză un dosar de ieșire care există deja |
| `test_verifica_pica_pe_ferestre_stricate` | o fereastră mutată de mână peste graniță → suma pică, 1 peste graniță, cod 1 |
| `test_verifica_pica_pe_ordine_schimbata_cu_sume_refacute` | două ferestre schimbate între ele și `SHA256SUMS` refăcut → tot pică („≠ planul refăcut”) |
| `test_planifica_din_linia_de_comanda` | `main(["planifica", …])` merge cap-coadă |

Prima rulare a testelor a picat la 9 din 11, din vina testului, nu a uneltei: în datele de test cerusem 30 de ferestre
fixate în ultimii 10 %, unde erau doar 20 de locuri, iar unealta a refuzat corect. Am mărit lotul de la 5 la 10 (400 de
ferestre, 40 de locuri pe fază) și după asta au trecut toate 11.

## Proba pe surse inventate (`lucru/cascada/S251_proba/proba.py` → `proba.json`)

Rețeta: pasi 1000, adunare 4, lot 8 (32.000 de ferestre), context 512 + K 4, sămânța 2251. Trei surse inventate: `adrian`
(206.400 simboluri, 16 treceri, `apasat`), `wikipedia` (3.096.000, 3 treceri, `uniform`), `web` (3.921.600, 1 trecere,
`uniform`).

| | ferestre | ținta | primii 10 % | mijloc | ultimii 10 % |
|---|---|---|---|---|---|
| adrian (`apasat`) | 6.400 | 6.400 | 1.689 (**26,39 %**) | 1.511 (23,61 %) | 3.200 (**50,00 %**) |
| — fixate de regulă | | | 1.600 | 1.600 pe drum | 3.200 |
| wikipedia | 18.000 | 18.000 | | | |
| web | 7.600 | 7.600 | | | |

- `verifica`: ok, 0 ferestre peste graniță, identic cu planul, sumele ✓. `planifica` 0,2 s, `verifica` 0,14 s.
- Suma `ferestre.bin`: `8419b679fb0a01c6b4be059fb56c89a07e1a463c79fd10edad153d3014070008`.
- Cu `web` la 1,05 treceri, refuzul: „suma ferestrelor cerute = 32380 ≠ totalul … = 32000: sunt 380 în plus (adrian 6400,
  wikipedia 18000, web 7980)”. Cu `--umple wikipedia`: 17.620 / 7.980, `umplere` = −380.

**Două lucruri pe care le arată proba** (pentru supraveghetor; nu le-am schimbat):
1. **Primii 10 % = 26,4 %, nu 25 %:** din sfertul „pe drum” cad acolo 89 de ferestre, la întâmplare. La ultimii 10 % nu
   cade niciuna, pentru că locurile sunt deja pline (vezi 2). Dacă „pe drum” trebuie să fie doar la mijloc, ca `verifica`
   să arate fix 25 / 25 / 50, se schimbă un singur loc în `planifica_ferestre`.
2. **Ultimii 10 % sunt numai textul lui Adrian** când textul lui are ≥ 20 % din toate ferestrele: jumătatea lui = 10 % din
   total = toate locurile din ultima zecime. Peste 20 % unealta refuză („nu încape”). Exemplu: dacă celelalte surse trec o
   singură dată, pragul de 20 % se atinge când textul lui Adrian (cu 16 treceri) are 1/64 din simbolurile lor (≈ 1,6 %).
   Merită hotărât înainte de 5 ianuarie dacă e bine așa.

## Ce urmează

- Coada: S251 `gata`. După S251 nu pornesc nimic până nu scrie supraveghetorul altceva (rândul ACUM).
- `laborator-ocupat.txt` = LIBER (13:07).
- `--help` și rândul din `.gitignore` le-am lăsat neatinse, cum s-a cerut.
