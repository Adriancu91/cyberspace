# EC-1, nota N5: fișierele citite în afara manifestului

Scris de executant la 24 dec 2026, 06:05 (S223, nota supraveghetorului din 23 dec 19:30). `MANIFEST.json` al EC-1
rămâne neschimbat. N5 (`unelte/romana_raspunsuri.py noteaza`, nota „limbă curată”) citește prin
`unelte/ortografie_ro.py` încă două fișiere, care nu sunt în manifest:

| fișier | octeți | SHA-256 |
|---|---|---|
| `date/conversatie/cuvinte_ro.txt` | 7.988.797 | `9527ff0ce1091d62f90411a3ca5cedd3283a135410e1993d5fc26a3ab922c453` |
| `date/conversatie/exceptii_ortografie.txt` | — | **nu există pe disc** |

Cum se poartă N5 fără fișierul de excepții (citit din cod, nimic schimbat): `citeste_exceptii()`
(`unelte/ortografie_ro.py`, r. 76–80) întoarce o mulțime goală dacă fișierul lipsește, iar `noteaza`
(`unelte/romana_raspunsuri.py`, r. 612–619) folosește `exceptii or set()`. Deci „limbă curată” se judecă doar după
lista `cuvinte_ro.txt`, fără nicio excepție de termeni tehnici. Așa au fost notate toate rulările EC-1 de până acum
(fișierul n-a existat niciodată pe disc), deci notele N5 vechi rămân comparabile.

Regula de acum: la fiecare notare EC-1 se verifică aceste sume și se scriu în raport; dacă diferă (sau apare fișierul
de excepții), N5 se scrie „nevalid”, celelalte note rămân.
