# Pre-înregistrare: S258 — „PLIN SAU FLĂMÂND” ×10 (urmarea lui S257, hub C-217 A): aceeași probă, cu 10 perechi, ca să despărțim zgomotul de semnal

<!-- scrisa: 2026-12-29T09:31 -->
*Scrisă de executant la 2026-12-29 09:31, înainte de prima pereche a pasului 3 (nicio cifră bpc / recitare a lui S258 nu
există încă). Întrebarea, modelul, intrările, regula și predicția sunt copiate **fără nicio schimbare** din `plan/coada.md`,
S258 (supraveghetor, 29 dec 2026 08:20). Adăugate de mine doar: N și sumele intrărilor (pasul 1), care nu sunt rezultate ale
măsurii. După prima pereche textul de mai jos nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit”
(`unelte/preinregistrare.py --inchide C217_plin_sau_flamand_x10`) și „Verdictul”.*

Aprobat de: supraveghetor, în granițe (granița 2: notări pe procesor; nimic antrenat). Temei: C-217 (A) al lui Adrian (29 dec 03:17); S257 a ieșit „neclar” cu perechile împrăștiate (0,21 / 9,18 / 8,84 %), deci trei perechi nu ajung ca să spunem ceva. **S257 rămâne „neclar”**; S258 e o probă nouă, cu regula ei scrisă acum, înaintea cifrelor ei.

## Întrebarea

*(Sarcina n-are un rând „întrebarea” separat; e titlul ei, copiat:)* „PLIN SAU FLĂMÂND” ×10 (urmarea lui S257, hub C-217 A): aceeași probă, cu 10 perechi, ca să despărțim zgomotul de semnal — doar procesor. Întrebarea de bază e cea a lui S257 (`2026-12-29_C217_plin_sau_flamand.md`): modelului îi lipsește text („flămând”) sau loc („plin”)?

## Modelul, unealta, raftul

exact ca la S257 (`lucru/os/S250_noaptea2/model.pt`, SHA-256 `566ca99c79a54f26c3b6284498f56cfec68285b9a2102d4397f7fb7ba8f8a8c0`; `unelte/masura_deoparte.py` neschimbată, valorile implicite; Wikipedia RO din W2). Altă sumă → `oprit`. Pasul 0 de la S257 (S / T = 2,67) nu se reface.

Verificat 09:30: 392.388.003 o, SHA-256 `566ca99c…a8c0` ✓.

## Ce se face

1. Intrările (script mic în `lucru/cascada/S258/`, poți porni de la `lucru/cascada/S257/intrari.py`): (a) **deoparte:** toate textele din `validare_curata.txt`, amestecate o dată cu `random.Random(2218)`, apoi luate pe rând în grupe **disjuncte** D1 … DN, fiecare cu texte întregi până trece de **150.000 de caractere**, cât timp ajung textele, **cel mult N = 10**. Dacă ies **mai puțin de 6** grupe → `oprit`, scrii câte caractere are tot setul deoparte, nimic notat. (b) **văzut:** un `.jsonl` cu **5.000** de texte din `antrenare.txt`, alese cu `random.Random(2218)` (fiecare ≥ 500 de caractere). Scrii N, numărul de texte și caractere pe grupă și sumele SHA-256 ale tuturor fișierelor; verifici 0 texte comune văzut / deoparte.
3. N rulări: perechea *k* = `--vazut vazut.jsonl --deoparte D<k>.jsonl --samanta <k>` (k = 1 … N), câte o ieșire JSON în `lucru/cascada/S258/`. Cod 1 → mesajul exact, `oprit`, nimic reparat.
4. Pentru fiecare pereche **dif_rel_k = (bpc_deoparte − bpc_vazut) / bpc_deoparte × 100 %** (2 zecimale, din cifrele întregi din JSON); apoi **M** (media), **mediana**, cea mai mică / mai mare și abaterea standard (n − 1).

### Pasul 1 — N și sumele intrărilor (`lucru/cascada/S258/`, scriptul `intrari.py`)

**N = 10.** „Văzut” se alege, ca la S257, doar din partea lui `antrenare.txt` care a intrat în amestec (primii
522.949.142 o: 200.326 de texte, din care 127.880 ≥ 500 de caractere). Deoparte: 1.668 de texte, 4.616.471 de caractere în
`validare_curata.txt` (SHA-256 `24916dc66a4ecbe738b05fd04060c4f31f73eab80c623d734f56f7cb8bb71054`); `antrenare.txt` întreg
SHA-256 `e27c66ba98b3df6838835ed594a6a76997cae841e19d56dce56d742669410353`. Texte comune văzut / deoparte: **0**.

| fișier | texte | caractere | SHA-256 |
|---|---:|---:|---|
| D1.jsonl | 68 | 150.541 | `a4521d7abdf8a834ff3ed6819901c8d328426b0bf3518bc46ead9c1bed87b57e` |
| D2.jsonl | 20 | 150.069 | `1b5dc931ebd2d48f135752af333f59fbf6b92e34602dcf22d425d62527428243` |
| D3.jsonl | 49 | 171.234 | `53019d5f83910c68cc877fcb354803c1597d75e7aa5bf5f6e2f0ccdc22ebe951` |
| D4.jsonl | 69 | 151.940 | `f4a9ed4ccd9d7d74a99f4e412955b844a1332541c4eeb716f88391eb8e1f8a30` |
| D5.jsonl | 61 | 157.401 | `a9f045c5ae6b14b8447faf9f8c5515376fdd0462ca457ea25dc9380da40e455d` |
| D6.jsonl | 56 | 178.081 | `2e0a88fc749cb48de109737651d4899fa0c50702f8fd1d5205b7c84127162630` |
| D7.jsonl | 50 | 155.670 | `ff65944c68604399c3029ed600c2dac59c492cee81f917e0a4c607c08b22f66d` |
| D8.jsonl | 53 | 170.339 | `64644f109c13485ee34b51d409f67ebc59f7f6a01ac329f71dbf795c1861dfbb` |
| D9.jsonl | 51 | 150.464 | `50d0faf60394e055a16237c5e38d8947dc57d6e04b32693630443926dde887d0` |
| D10.jsonl | 48 | 206.092 | `718da382cace67653daeb14d83f3e6a537724b4a85d8c71401308ee76b064c23` |
| vazut.jsonl | 5.000 | 17.838.006 | `22458087ad4dd5472605baba7a08d97a62c64aaa16cd1321e5a2ed9d2841d747` |

## Regula (fixată acum, 29 dec 08:20, înaintea oricărei cifre a lui S258; aceleași praguri ca la S257)

- **„plin”:** M ≤ **3,00 %** și cel puțin **80 %** din perechi (8 din 10; la N < 10, ⌈0,8 · N⌉) ≤ 3,00 %;
- **„flămând”:** M > **8,00 %** și cel puțin **80 %** din perechi > 8,00 %;
- altfel **„neclar”**; nu schimbă nimic.
- Informativ, alături: semnul „pe de rost” (ciornă §3.4) pe fiecare pereche; bpc deoparte pe grupe (cât de diferite sunt grupele între ele).
- **valabilă** dacă: suma modelului ✓, N ≥ 6, toate rulările cod 0, toate numerele finite, sumele intrărilor scrise. Altfel „nevalidă”, fără verdict.
- Citirea (a centrului, păstrată): „plin” spune doar „nu ține minte textul”; între „mai mulți pași” și „model mai mare” alege curba de la sfârșitul nopții. Verdictul îl scriu eu, din cifre.

## Predicția (supraveghetorul, scrisă înainte)

M ≈ **7 %** (între 4 și 10 %); „neclar” **55 %**, „flămând” **35 %**, „plin” **10 %**; perechi sub 3 % cel mult 2; „pe de rost” la nicio pereche.

## Să nu uit

- `masura_deoparte.py` nu se schimbă și nici modelul; un refuz (cod 1) = `oprit`, mesajul exact, nimic reparat.
- Placa neatinsă (`--dispozitiv cpu`, `CUDA_VISIBLE_DEVICES=-1`); în raport doar numere și sume, niciun text din surse.
- Dacă apare un semn nou în laborator cât lucrez: termin perechea curentă curat, urc ce am și las LIBER (restul pe rularea
  următoare, cu aceleași intrări).
- `laborator-ocupat.txt` = LIBER la sfârșit, și dacă pică ceva.

## Ce a ieșit

*Adăugat la închidere, 29 dec 2026 11:30 (perechile 09:31–11:15, cod 0 la toate zece). Raportul întreg:
`docs/rapoarte/2026-12-29_1130_S258_plin_sau_flamand_x10.md`.*

| pereche | bpc văzut | bpc deoparte | dif_rel | recită văzut / deoparte | „pe de rost” |
|---|---:|---:|---:|---|---|
| 1 (D1, sămânța 1) | 1,0337 | 1,1084 | 6,74 % | 2,5 % / 0,0 % | nu |
| 2 (D2, sămânța 2) | 1,0345 | 1,0758 | 3,84 % | 1,0 % / 0,0 % | nu |
| 3 (D3, sămânța 3) | 1,0793 | 1,1517 | 6,28 % | 2,0 % / 0,5 % | nu |
| 4 (D4, sămânța 4) | 1,0701 | 1,1847 | 9,68 % | 0,5 % / 0,5 % | nu |
| 5 (D5, sămânța 5) | 1,0936 | 1,1263 | 2,90 % | 1,5 % / 0,0 % | nu |
| 6 (D6, sămânța 6) | 1,1431 | 1,1385 | −0,40 % | 2,0 % / 0,5 % | nu |
| 7 (D7, sămânța 7) | 1,0749 | 1,1655 | 7,77 % | 0,0 % / 0,0 % | nu |
| 8 (D8, sămânța 8) | 1,1513 | 1,1531 | 0,16 % | 0,0 % / 0,0 % | nu |
| 9 (D9, sămânța 9) | 1,0992 | 1,2109 | 9,23 % | 1,5 % / 0,0 % | nu |
| 10 (D10, sămânța 10) | 1,0537 | 0,8975 | −17,40 % | 0,5 % / 7,5 % | nu |

M = **2,88 %**, mediana **5,06 %**, min −17,40 %, max 9,68 %, abaterea standard (n − 1) **7,94** puncte.
Perechi ≤ 3,00 %: **4 din 10**; perechi > 8,00 %: **2 din 10**. Predicția (M ≈ 7 %, între 4 și 10 %; cel mult 2
perechi sub 3 %) nu s-a potrivit: M 2,88 %, 4 perechi sub 3 %. „Pe de rost” la nicio pereche ✓ (cum s-a prezis).

## Verdictul

- **valabilă:** suma modelului ✓ (în toate cele 10 ieșiri), N = 10 ≥ 6 ✓, 10 × cod 0 ✓, toate numerele finite ✓, sumele
  intrărilor scrise ✓.
- „plin” cere M ≤ 3,00 % **și** ≥ 8 din 10 perechi ≤ 3,00 % → **nu** (M 2,88 % ✓, dar doar 4 din 10).
- „flămând” cere M > 8,00 % **și** ≥ 8 din 10 perechi > 8,00 % → **nu** (M 2,88 %; doar 2 din 10).
- → **„NECLAR”**. Nu schimbă nimic. Verdictul final îl scrie supraveghetorul.
