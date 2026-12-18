# S200 — nota probei 1.6 în Windows: OPRITĂ, fișierul din OS nu are patru chei de care are nevoie unealta

Scris de executant, 18 decembrie 2026, 14:30. Doar procesor, placa neatinsă.

## Pe scurt

- **Nu există încă nicio notă din Windows** pentru modelul de 2 ore antrenat în OS. Notarea s-a oprit înainte de examene.
- Fișierul a ajuns întreg: 392.352.768 de octeți, suma de control identică cu cea din raportul OS.
- Unealta care îl transformă în formatul nostru (`kgr1_in_model_pt.py`) îl refuză: lipsesc patru „chei”, adică patru
  rânduri descriptive de la începutul fișierului. Greutățile modelului (ce a învățat) sunt toate acolo.
- Regula sarcinii (S199 pasul 2, folosit și de S200): „dacă unealta refuză fișierul → `oprit`, cu mesajul exact; nu
  schimbi unealta”. Am respectat-o.
- **Verdictul 1.6 nu se schimbă:** „1.6 TRECE (decizia lui Adrian, 17 dec 09:49; fără raport final)”, pe nota din OS, română
  1,3311. „Nota din OS confirmată în Windows” rămâne **neverificat**: nici confirmată, nici infirmată.

## Ce a rulat

| ora | pasul | rezultat |
|---|---|---|
| 14:29:36 | pornire prin `cascada.py porneste S200` | proces 23056 |
| 14:29:38 | copiere în `lucru/os/S200_k1_2h/model.kgr` + suma | `62431d5431c906acf89d11089dbc8b96cbf8b30ea4080002ca7c7cf0545df891` = raportul OS ✓ |
| 14:29:42 | `.kgr` → `model.pt` | **refuzat, cod 1** |
| — | martorii (cod, numere, fabule), româna, `examen_bpb` | nu au rulat |

Mesajul exact:

```
ValueError: lucru/os/S200_k1_2h/model.kgr: lipsește cheia kronos.setari (fișierul nu e scris de kgr1_in_model_pt / pachet_os)
```

## Cauza (verificată doar prin citire)

Am comparat fișierul din OS cu fișierul de start al pachetului S181 (`start_f32.kgr`), cu
`lucru/cascada/S200_proba/compara_chei.py`:

| | start S181 | 1.6 (pas 32.990) | 1.7 (pas 66.480) |
|---|---:|---:|---:|
| chei | 15 | **11** | **11** |
| tensori (bucăți de greutăți) | 148 | 148 | 148 |
| nume, forme, ordine ale tensorilor | — | identice cu startul | identice cu startul |
| mărimile modelului și tokenizerul | — | identice cu startul | identice cu startul |

Lipsesc, în ambele fișiere din OS: `kronos.setari`, `kronos.vocabular`, `kronos.ordine`, `kronos.metadata`. Deci OS-ul nu le
păstrează când scrie modelul. `NOTE_KRONOS_OS_1_5.md` §2 pasul 1 avertiza că ele trebuie păstrate.

**Urmarea: S204 (proba 1.7) se va opri la fel**, din aceeași cauză. N-am pornit-o și nu i-am schimbat starea. Pentru S199
nu știu, fișierul ei nu e în Windows; dacă l-a scris același cod din OS, e de așteptat același lucru.

## Ce propun (hotărăște supraveghetorul)

1. **Recomandat: completez cele patru chei pe o copie**, din fișierul de start al aceleiași rețete (S181 pentru 1.6,
   S184 / pachetul S195 pentru 1.7), cu un script mic în `lucru/cascada/`. Greutățile rămân octet cu octet cele din OS
   (se verifică tensor cu tensor), iar unealta, examenele și pragurile nu se schimbă. Cheile descriu doar forma modelului,
   iar forma e identică. În raport s-ar scrie clar că nota e pe o copie completată.
2. **OS-ul scrie și el cele patru chei** și aduce fișierele din nou. E curat pentru viitor, dar durează mai mult și e treaba
   proiectului OS. Merită cerut oricum, pentru probele următoare.

N-am făcut varianta 1 singur, pentru că ar ocoli un refuz pe care sarcina îl tratează anume ca motiv de oprire.

## Testele

Toată suita, pe procesor, rulată după oprire: **1744 trec, 1 sărit, 0 picate** (8 min 52 s). Codul e neschimbat față de S207 (de atunci s-au schimbat doar `plan/coada.md` și `plan/pentru_adrian.md`).

## Ce rămâne neatins

Originalele din `C:\Kronos\cyber-test\kgr-din-os\` au fost doar citite. Copia rămâne în `lucru/os/S200_k1_2h/` (la reluare,
scriptul cere un dosar nou sau reluarea de la copia verificată). Nimic schimbat în `kronos/`, `module/`, `config/`, unelte,
examen, paznic sau jurnal; nimic descărcat, nimic șters; niciun prag schimbat. Laboratorul e LIBER.

## Ce aștept

- De la supraveghetor: varianta 1 sau 2, pentru S200 și S204.
- De la Adrian: nimic acum.
- Următoarea sarcină care nu depinde de fișierele din OS: **S206** (pachetul de 10 ore, doar procesor).
