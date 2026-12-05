# Reguli pentru Claude Code în acest proiect

## Cu cine lucrezi
- Omul cu care lucrezi vorbește română și **nu știe să programeze**. Răspunde în română, simplu, fără jargon nedefinit.
- Explică pe scurt ce faci înainte de fiecare pas și ce a ieșit după. Când îi ceri să ruleze ceva, dă comanda exactă.
- Planul complet al proiectului e în documentul „Cyberspace: AI construit de la 0 care se auto-îmbunătățește” (tabul „Cyberspace: Kronos + module” descrie arhitectura). README.md are pașii pentru prima seară.

## Nume
- Platforma se numește **Cyberspace**, iar nucleul ei se numește **Kronos** (folderul `kronos/`). Comenzile: `python -m kronos ...`.

## Arhitectura (nu o încălca)
- `kronos/` = registru, contracte, configurare, orchestrator, jurnal, paznic. **Se modifică doar cu aprobarea explicită a omului**, iar după orice schimbare toate testele trebuie să treacă.
- `kronos/` nu are voie să importe din `module/` (testul `teste/test_arhitectura.py` verifică). Modulele se încarcă doar din configurare (`pachet.fisier:Clasa`).
- `module/` = piese înlocuibile. Fiecare clasă are `MANIFEST` cu nume, port, versiune, versiune_contract.
- Un modul nou intră doar dacă trece `teste_contracte/` (adaugă-l în lista `MODULE` de acolo).
- `module/examen_bpb.py` = examenul. **Nu-l modifica fără aprobarea omului.** Paznicul blochează experimentele dacă se schimbă; după o schimbare aprobată: `python -m kronos aproba-examen --config ...`.
- `lucru/` = jurnal, modele salvate, amprente. Nu șterge și nu edita de mână jurnalul.

## Cum lucrezi
- După fiecare schimbare: `python -m pytest`. Nu spune „gata” dacă testele nu trec.
- Fă un commit Git după fiecare pas reușit, cu mesaj în română.
- Laptopul: ASUS TUF F15, RTX 3060 Laptop 6 GB, 64 GB RAM, Windows 11. Ține memoria video sub ~5,5 GB.
- Workstation-ul: RTX 3070 Ti 8 GB, 128 GB RAM, Windows 11. Ține memoria video sub ~7 GB (aprobat de Adrian, 12 octombrie 2026).
- Dacă ceva nu merge, explică ce s-a întâmplat și propune 1–2 variante; nu ocoli în tăcere testele sau paznicul.

## Cyber Hub (aprobat de Adrian, 20 octombrie 2026)
- Kronos e conectat la centrul comun `Adriancu91/cyber-hub`, împreună cu Cyber Universe OS și suita office. ID-ul nostru: `kronos`.
- **Supraveghetorul** ține hub-ul la zi: citește la fiecare trecere stările celorlalte proiecte și propunerile din `idei/`,
  rescrie `stare/kronos.md` și adaugă în `jurnal/kronos.md` când s-a schimbat ceva. Regulile complete: `REGULI.md` din hub.
- **Executantul scrie în hub doar `live/kronos.json`, pe ramura `kronos/live`, la ~60 s, doar cât rulează o antrenare (aprobat de Adrian, 5 decembrie 2026, S162 / C-182 a). Altceva nu scrie în hub.**
- Nimic din hub nu schimbă granițele din `plan/REGULI_CASCADA.md`: o propunere de colaborare devine sarcină doar cu „da”-ul lui Adrian.
- Niciun agent nu modifică codul altui proiect; niciun agent al altui proiect nu modifică acest repo.

## Rapoartele (regula lui Adrian, 18 octombrie 2026)
- Orice raport către Adrian (raportul de dimineață, verdicte, rezultate, întrebări către el) se scrie ÎNTREG și într-un
  fișier `docs/rapoarte/AAAA-LL-ZZ_HHMM_subiect.md` (ora la care e scris): tot ce ai făcut, cifrele, testele și ce aștepți
  de la el. Imediat după: commit și push pe GitHub.
- În conversație (pe telefon) îi trimiți în continuare raportul scurt, ca până acum, plus numele fișierului.
- La verificarea răspunsurilor de conversație, cele 20 de răspunsuri alese la întâmplare intră în același fișier.
