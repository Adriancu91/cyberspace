# S261 — Primirea arhivei cu textul bibliotecii (A + B + C)

Scris de executant, 30 decembrie 2026, 20:33. Doar procesor și disc; placa n-a fost atinsă. Nimic șters, nimic scris în hub.

## Pe scurt

**Text sosit curat.** Arhiva de pe stație are exact suma și mărimea scrise de Laborator în hub. Am desfăcut-o, iar
toate cele **50 / 50** de fișiere au aceeași sumă și aceiași octeți ca la plecare. Fișierele `DOAR-PENTRU-MASURARE` stau
numai în `masurare/`, separat de cele de învățare.

## Ce a rulat

Scriptul `lucru/cascada/S261/s261.py` (în afara git; refuză a doua rulare), pornit direct la 20:30:13, încheiat la
20:33:45 (~3,5 min, din care 206,5 s desfacerea cu `tar.exe -xf`). Jurnalul pașilor: `lucru/cascada/S261/s261.json`.

| pas | ce | rezultat |
|---|---|---|
| 0 | `laborator-ocupat.txt` | OCUPAT la 20:31, LIBER la final |
| 1 | `PLECARE.tsv` (copia din hub pusă de supraveghetor în `plan/hub_mutare_statie/`) | sha256 `7168be2e…203fce` = cel din coadă; 50 de rânduri |
| 2 | arhiva | `C:\Users\Computer\Downloads\mutare-20261230.tar` (sosită la ~19:55) |
| 3 | sumele arhivei | 1.004.369.920 octeți, sha256 `1d301fbc50af6e59a154f5ca9a30d3dcf38c73179f2b6f571c6ee6da039c74c9` = hub `ARHIVA.txt` ✓ |
| 4 | desfacerea | `D:\kronos\biblioteca\linia_noua_20261230\` (dosar nou, în afara oricărui depozit git); `tar` cod 0; 53 de fișiere: `A/`, `B/`, `C/`, `masurare/`, `CAI.tsv`, `PLECARE.tsv`, `ATRIBUIRI.md` |
| 4 | `PLECARE.tsv` din arhivă | egal la octet cu copia din hub ✓ |
| 5 | `SOSIRE.tsv` | **50 / 50 egale**; 0 diferite; niciun fișier în plus față de listă |
| 5 | separarea `masurare/` | cele 4 fișiere `DOAR-PENTRU-MASURARE` (rândurile 11, 13, 15, 17) sunt doar în `masurare/<raft>/`; niciun fișier de învățare acolo ✓ |
| 6 | arhiva | neștearsă, rămâne în Descărcări |

Locul liber pe D: înainte de desfacere 18.425.937.920 octeți (17,16 GiB), după 17.420.353.536 octeți (16,22 GiB).

## Sumele

- arhiva: `1d301fbc50af6e59a154f5ca9a30d3dcf38c73179f2b6f571c6ee6da039c74c9` (1.004.369.920 octeți)
- `PLECARE.tsv`: `7168be2ed471d0739055ce8433f8ca679b52e1240d5ca17ae4d0e1d497203fce`
- `SOSIRE.tsv`: `6a37be0715974632d8ef70cd20fffc61770e6408abb96497d31a84eb49cebbeb`. Originalul stă lângă text,
  copia la octet e în `docs/rapoarte/2026-12-30_2033_S261_SOSIRE.tsv` (doar căi relative, octeți și sume, niciun rând de text).

Partea B (textul lui Adrian) a rămas doar pe disc. Aici apar doar căile, octeții și sumele ei.

## Verdictul

Arhiva = suma din hub **și** 50 / 50 egale **și** `masurare/` separat → **„text sosit curat”**.

## Teste

N-am atins cod din repo (doar scripturi în `lucru/`), deci n-am rulat pytest pentru S261.

## Ce urmează

După SEMNAL-ul condiționat din coadă, S259 devine `aprobat` (sumele, `surse_zero.json`, scurgerile; doar procesor,
până la 4 h). Nu pornește în rularea asta: are pași lungi și trebuie pornită prin cascadă, deci o ia trecerea următoare.
S260 tot nu pornește fără semnalul supraveghetorului. De la Adrian nu aștept nimic.
