# S275 — pachetul „prieteni-whatsapp-v2” de pe stație spre laptopul TUF (doar copiere) — GATA

*Executantul, 2 ianuarie 2027, 11:40. Doar disc + legătura privată; placa neatinsă, chatul de pe 8788 neatins.*

## Pe scurt

Fișierul `prieteni-whatsapp-v2.zip` a plecat spre laptopul TUF pe legătura privată, **cod 0**. Mărimea și suma dinainte
sunt cele din coadă, iar suma de după trimitere e aceeași (fișierul n-a fost schimbat).

## Ce a rulat

| pas | ora | ce |
|---|---|---|
| 0 | 11:28–11:29 | `git pull --ff-only` (a adus S275, 11:15); `laborator-ocupat.txt` LIBER (09:27), lăsat LIBER, cum cere sarcina; niciun `porneste-test.txt`; `urmatorul-test.txt` e cel vechi din 25 dec → nimic nou după 11:15 |
| 1 | 11:29:37 | `lucru/cascada/S275/verifica.py inainte`: mărimea și SHA-256 |
| — | 11:30 | coada `in_lucru`, commit dadc35d + push, înainte de trimitere |
| 2 | 11:30:01–11:30:01 | `lucru/cascada/S275/trimite.py` → `tailscale file cp <fișierul din pentru-tuf> <laptopul TUF>:` — **cod 0**, nimic pe ecran |
| 3 | 11:30:02 | `lucru/cascada/S275/verifica.py dupa`: SHA-256 din nou |
| 4 | 11:30–11:39 | toată suita de teste |

## Fișierul

- **Nume:** `prieteni-whatsapp-v2.zip` din `C:\Kronos\cyber-test\pentru-tuf\` (ora fișierului 10:02:43)
- **Octeți:** 7.698 (= ce era așteptat)
- **SHA-256 înainte:** `8c6178e81e7b444f5cb16c868360704fdd24d07b30c213f95906ed1399e103d9` (= cea din coadă)
- **SHA-256 după:** `8c6178e81e7b444f5cb16c868360704fdd24d07b30c213f95906ed1399e103d9` (aceeași)
- Nu l-am desfăcut, nu l-am citit și nu l-am copiat nicăieri altundeva. Nu l-am șters, mutat sau redenumit.

## Trimiterea

- Pe legătura privată apare un singur laptop TUF și e conectat. Nu s-a cerut nicio parolă, n-am schimbat nicio setare, n-am instalat nimic.
- Început 11:30:01, sfârșit 11:30:01 (sub o secundă), **cod 0**.
- Suma la primire o verifică singur laboratorul TUF (M-112). În hub n-am scris nimic.

## Testele

`CUDA_VISIBLE_DEVICES=-1 python -m pytest -q`: **1942 trec, 1 sărit** (9 min 30 s). S275 n-a schimbat cod.

## Starea stației

Placa are 1.587 MB ocupați și 31 °C (doar chatul). Chatul de pe 8788 rulează, iar laboratorul e LIBER.

## Aștept de la Adrian

Nimic.
