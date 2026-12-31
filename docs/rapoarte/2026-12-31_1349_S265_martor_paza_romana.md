# S265 — martorul 513 renotat pe validările curate (paza română a liniei noi): OPRIT la verificarea pasului 4

*Executant, 31 decembrie 2026, 13:49. Doar procesor (`CUDA_VISIBLE_DEVICES=-1`, `cpu`), placa neatinsă, fără rețea.*

## Pe scurt

- **Stare: `oprit`.** Verificarea obligatorie de la pasul 4 („media pe octeți a celor trei validări **ne-curate** = 1,144049 ± 0,00001”)
  **nu trece**: ne-curatele dau **1,160366** (diferență +0,016317). După regula sarcinii, **pragul pazei nu l-am scris**.
- **De ce, cel mai probabil:** cifra 1,144049 a S228 este media pe cele trei validări **curate** (`romana_bpb` din `examen_romana`
  = `bpb_romana_curat`; în `lucru/os/S228_bratA/note.json`: Wikipedia curat 0,940105 · web curat 1,241846 · cărți curat 1,287157).
  Renotarea de azi pe cele trei **curate** dă **1,1440495** (diferență **+0,0000005**, adică aceeași mașină de notat, la a șaptea
  zecimală). Deci notarea e bună; textul pasului 4 pune 1,144049 pe validările greșite.
- **Ce aștept:** supraveghetorul (sau Adrian) îndreaptă pasul 4 (de exemplu „media celor trei **curate** = 1,144049 ± 0,00001”) și
  redeschide S265. Atunci pragul se scrie din cifrele de mai jos, fără o rulare nouă (rularea durează 2,3 min, deci se poate și repeta).

## Ce a rulat

| pas | ce | rezultat |
|---|---|---|
| 0 | `laborator-ocupat.txt` = OCUPAT „S265 paza romana” (~13:45, era LIBER de la 13:10; înapoi LIBER 13:50) | ✓ |
| 0 | SHA-256 `lucru/os/S228_bratA/model.pt` = `b10f71f0a7a7c7265a8c5e11e92143211867db969f098681393517ee1527b901` (raportul S228) | ✓ |
| 1 | script nou `lucru/cascada/S265/s265.py`: `unelte/martori_date.incarca` (ModelTrepte, ca la S228 / `noteaza.py`), `masoara` din `unelte/examen_validari_ws.py`, `inceput_de_text(cale, 100_000)` | nimic schimbat în `unelte/`, `kronos/`, `module/`, examen |
| 2 | sumele bucăților tăiate (din `LISTA_CYBERDATE_S181.md` §3) | ambele ✓ (tabelul de mai jos) |
| 2–5 | notarea pe șase validări | 2,3 min în total |
| 4 | verificarea „aceeași mașină de notat” pe ne-curate | **NU trece** → `oprit`, prag nescris |
| 6 | SHA-256 `model.pt` după = înainte | ✓ `b10f71f0…b901` |

Comanda: `CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -X utf8 lucru/cascada/S265/s265.py` (13:46:50 → 13:49:06; jurnal
`lucru/cascada/S265/s265.log`, cifrele întregi în `lucru/cascada/S265/s265.json`; scriptul refuză a doua rulare cât există json-ul).

## Sumele bucăților tăiate (pasul 2)

| validare | fișier | octeți | SHA-256 al bucății | față de §3 |
|---|---|---:|---|---|
| `romana_wikipedia_curat` | `date/ws/curat/wikipedia_ro/validare_curata.txt` | 103.501 | `21b6681e7df86b4ea7bf61ef034081d73b76a2fcf0080793f0740c4195420179` | ✓ |
| `romana_carti_curat` | `date/ws/curat/wikisource_ro/validare_curata.txt` | 80.259 | `9922ef8ea92486d677142ffa3e8191f1ca46eb80bf048b738442510d91504fdd` | ✓ |

## Cifrele (martorul 513, S228 brațul A)

| validare | octeți | bpb (azi) | S228 |
|---|---:|---:|---:|
| `romana_wikipedia_curat` | 103.501 | 0,940105 | 0,940105 |
| `romana_web_curat` | 98.395 | 1,241846 | 1,241846 |
| `romana_carti_curat` | 80.259 | 1,287157 | 1,287157 |
| **media celor trei curate** | 282.155 | **1,144049** (1,1440495) | **1,144049** |
| `romana_wikipedia` (ne-curat) | 99.583 | 0,862021 | — |
| `romana_web` (ne-curat) | 99.271 | 1,368845 | — |
| `romana_carti` (ne-curat) | 104.592 | 1,246549 | — |
| **media celor trei ne-curate** (verificarea pasului 4) | 303.446 | **1,160366** | cerut 1,144049 ± 0,00001 → **nu trece** |
| informativ: Wikipedia + cărți ne-curate | 204.175 | 1,059002 | — |

**Paza (`bpb_paza_martor`) și pragul pazei: nescrise**, după regula pasului 4. Ele se calculează direct din rândurile
`romana_wikipedia_curat` și `romana_carti_curat` de mai sus (biți = bpb × octeți), după ce se îndreaptă verificarea.

Observație (informativă, nu intră în nimic): Wikipedia ne-curată (0,862) e mult mai ușoară pentru martor decât cea curată (0,940),
ceea ce se potrivește cu §16.2 al ciornei (28,6 % din textele ne-curate sunt aproape copiate în W2).

## Teste

Nu am schimbat nimic în afara lui `lucru/` (doar `plan/coada.md` și acest raport) → suita: **neschimbat** (ultima rulare: 1872 trec /
1 sărit, S264 (b)).

## Ce NU am făcut

Placa, antrenări, stick-ul, `punct.ck`, notele pe linia nouă, hub-ul: neatinse. Laboratorul: pus înapoi **LIBER**.

## Ce urmează

S265 rămâne `oprit` până când supraveghetorul îndreaptă pasul 4 și o pune iar `aprobat`. Nimic altceva `aprobat` în coadă.
