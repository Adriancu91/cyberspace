## 8. Îndreptare ÎNAINTEA PORNIRII (supraveghetor, 1 ian 2027, trecerea de 08:15 pornită de centru la 08:03)

Scrisă înaintea oricărui pas al nopții 2: nicio cifră a nopții 2 nu există, notele lui N1 nu sunt făcute. Pragurile (§3),
verdictul (§4) și predicția (§6) rămân **exact** cum sunt. Se schimbă doar forma rețetei, fiindcă OS-ul de pe `cc24ac5` nu
primește forma scrisă la §2.3–§2.4.

**De ce:** `antrenare verifica-pachet` refuză orice rețetă diferită de 1 (`pachet_kronos/src/noapte.rs`, „noaptea
(--faza-bucati) cere rețeta 1”), iar la rețeta 0 cere K 1, pe când ferestrele au K 4. Găsit de revizia motorului
(hub `echipa-25/e25-revizie-motor/RETETA-N2.md` §1, cod + simulare) și confirmat de sesiunea OS
(hub `integrare/cyber-universe/C-216/LISTA-NOAPTEA-2-CONTINUARE.md` §0). Am citit și eu regula în cod. Greșeala e a mea:
am ales forma fără s-o trec prin verificarea OS-ului.

**Ce înlocuiește (forma „A-scurt”, singura care trece azi fără cod nou):**
1. **§2.3 Ceasul:** `reteta` **1**, `k` **4**, `minute` **720**, `minute_bucati` **1** (o fază pe bucăți de un minut, ~500 de
   pași, toată în primul minut al încălzirii, cu rata ≤ ~2,8 % din vârf: greutățile abia se mișcă). Rata vârf 3e-4, încălzirea
   36 min, răcirea 180 min, sămânța, ferestrele (`9352609e…144a`), startul și `index.json` rămân aceleași. Blocul `ceas` din
   `plan/linia_noua/reteta_noaptea_2.json` (rețeta 0) e înlocuit de acest punct; fișierul rămâne neschimbat.
   Aștept **~123.950 de pași** (~0,3495 s / pas fără „fără acc”; CALCUL al OS-ului și al reviziei), ~98,0 % din 126.500.
2. **§2.4 Motorul:** varianta A a OS-ului, lista `integrare/cyber-universe/C-216/LISTA-NOAPTEA-2-CONTINUARE.txt`
   (SHA-256 `cd0e7b02d05c7322fec64b2065036a2744606791a9cf761a6ff5b165b113251c`): două rânduri ale plăcii, cu `--faza-bucati`,
   **fără** `--adunare-fara-acc` (OS-ul îl refuză lângă bucăți), paza `--garda-scara --garda-creste 250` neschimbată,
   `ore-max` 15. Proba de 200 de pași nu mai e cerută: verificarea OS a `reteta.json` pe procesor prinde ce ar fi prins ea.
3. **§5.2 Valabilitatea (dovada startului):** pierderea de judecat e **primul pas al rândului 2 (faza pe simboluri)**, nu
   primul pas al rândului 1 (acela e pe bucăți și nu se compară). Intervalul rămâne **2,0–3,0**; peste 9 → nevalid (startul
   greșit), oprim și citim. Alături: rândul OS „startul din pachetul Kronos … start_f32.kgr 505773728 octeti, SHA-256
   7dd7f930…”. Pierderea rândului 1 e doar informativă.
4. **§5.1:** „oprită la bugetul rețetei” rămâne criteriul; ~123.950 < 126.500, deci se oprește ceasul, nu ferestrele.
5. **§5.4:** sumele de pe disc sunt cele din raportul S268 (se schimbă doar `reteta.json` și `SHA256SUMS`; celelalte 42 de
   fișiere ale pachetului rămân cele din S267).
