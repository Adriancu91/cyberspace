# Copia R4 așezată ca în hub (pentru CM-1)

Copiat de supraveghetor, 27 dec 2026 18:20, din hub `examene/r4/zero/` și `examene/r4/program/` (hub commit `c914e0b2a`).
De ce: `plan/hub_cm1/program/scurgeri_cm.py` caută `parents[2] / "r4"` = `plan/r4/` (S253 oprit la pasul 0b).
`program/` e identic la octet cu `plan/hub_r4/program/`; `zero/` lipsea din repo. Sumele: `SHA256SUMS_COPIE`
și `zero/SHA256SUMS` (al echipei `examene`). Probat în cloud: `test_cm` 12 / 12 OK, `test_scurgeri_zero` 11 / 11 OK.
Nu se schimbă nimic aici; o versiune nouă vine tot din hub, copiată întreagă.

**30 dec 2026, 17:20:** `zero/` înlocuit întreg cu versiunea **zero-1.1** din hub (`examene/r4/zero/`, hub `a712c16c4`; felul `wiki`), verificat: `sha256sum -c zero/SHA256SUMS` OK, `test_scurgeri_zero` 13 / 13 OK; `SHA256SUMS_COPIE` refăcut. `program/` neschimbat (identic cu hub-ul).
