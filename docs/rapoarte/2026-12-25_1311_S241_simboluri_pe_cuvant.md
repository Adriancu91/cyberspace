# S241 — Câte simboluri dă tokenizerul lui Kronos pe un cuvânt românesc

Scris de executant, 25 dec 2026, 13:11. Sarcina: `plan/coada.md` S241 (P0-a din fișa lui Adrian, C-205 nota 09:56).
Doar procesor, doar citire; placa neatinsă; nimic schimbat în `kronos/`, `module/`, `config/`, examen, date.

## Pe scurt

| felia | cuvinte | **simboluri / cuvânt (medie)** | mediana | 1 simbol | 2 simboluri | ≥ 3 simboluri | tot textul / cuvinte |
|---|---:|---:|---:|---:|---:|---:|---:|
| Wikipedia ro (bucata W2) | 72.467.651 | **1,722** | 1 | 58,4 % | 21,2 % | 20,5 % | 2,167 |
| Conversația (chat6) | 5.679.429 | **1,685** | 1 | 59,3 % | 20,8 % | 19,9 % | 2,161 |

Pragul fișei (P0-a trece la ≥ 1,3 simboluri pe cuvânt) îl judecă supraveghetorul; eu dau doar cifrele.

## Ce s-a numărat

- **Tokenizerul:** `date/ws/bpe_16384.json`, regulile „ws”, SHA-256
  `2fcb9937a02ae3fb23723399d8fb2fdbecad96b697e0c626109d53232974b546`.
- **Felia Wikipedia:** `date/ws/amestec/antrenare.txt`, octeții 2.241.211.236 … 2.764.160.378 (522.949.142 o), SHA-256 al
  bucății `d37b44eee83d7c5ec7bd17cfa845967a7a6f87b30e12e486aa67641b6b09ce35` = aceeași ca la S238. Întreagă, netăiată.
- **Felia de conversație:** `lucru/conversatie_chat6/antrenare.jsonl` (166.475 de perechi), SHA-256 al fișierului
  `9c7fe679ec7d8885bd2dbba0ab8f0005b4a46d7f482b036332e8dafc54e47308`. Textul replicilor = `prompt + " " + raspuns`,
  un rând pe pereche (39.507.228 o). Întreagă, netăiată (n-a fost nevoie de cei 50 MB: a durat 23 s).
- Durata: wiki 346 s, conversația 23 s, total 369 s. Rezultatul: `lucru/cascada/S241_proba/s241.json`
  (SHA-256 `f12e66ff…e773661`).

## Regula exactă (din cod, `unelte/simboluri_pe_cuvant.py`)

1. **Cuvânt** = un șir maximal de caractere pentru care `str.isalpha()` e adevărat (litere Unicode, cu diacritice).
   Cifrele, semnele, spațiile și „_” despart cuvintele și nu sunt cuvinte. (În cod: întâi `[^\W\d_]+`, apoi fiecare
   potrivire se mai taie la orice caracter care nu e `isalpha()`.)
2. Fiecare apariție se codează **singură**, cu `TokenizerBPE._bucata` (aceeași funcție ca la antrenare):
   **cu un spațiu în față** dacă în text caracterul de dinaintea cuvântului e exact „ ” — așa taie tokenizerul (bucata
   „ ?litere”, spațiul se lipește de cuvântul de după) —, altfel **fără spațiu** (început de rând, după ghilimele,
   paranteză, cratimă…). Cu spațiu în față: wiki 65.961.002 din 72.467.651 (91,0 %), conversația 5.088.449 din 5.679.429 (89,6 %).
3. Media, mediana și părțile 1 / 2 / ≥ 3 se socotesc pe **apariții** (nu pe cuvinte distincte).
4. „Tot textul / cuvinte” = `len(codifica(felie))` (cu spații, semne, cifre, sfârșituri de rând) împărțit la numărul de
   cuvinte: wiki 157.033.886 / 72.467.651 = 2,167; conversația 12.273.289 / 5.679.429 = 2,161.

## Histograma (apariții)

| simboluri | wiki | conversație |
|---:|---:|---:|
| 1 | 42.301.319 | 3.367.117 |
| 2 | 15.342.416 | 1.180.330 |
| 3 | 9.863.890 | 807.279 |
| 4 | 3.557.052 | 236.817 |
| 5 | 941.598 | 63.477 |
| 6 | 276.002 | 17.429 |
| 7 | 96.644 | 4.601 |
| ≥ 8 | 85.730 | 2.379 |

Forme distincte (cuvânt + cu/fără spațiu): wiki 1.710.705, conversația 58.997. Cel mai lung „cuvânt” din wiki are 784
de simboluri (un șir lung de litere fără niciun spațiu sau semn; nu l-am cercetat — sunt puține, nu mișcă media).

## Cele mai lungi 10 cuvinte frecvente (≥ 100 de apariții)

Bucățile cu „�” sunt jumătăți de literă: tokenizerul a tăiat o literă de 2 octeți UTF-8 (ex. „ł”, „ø”, chirilice) în doi
octeți separați; la afișare, un octet singur nu se poate scrie.

**Wikipedia:** helységnévkönyve 12 (346 ap.), Székesfehérvár 11 (115), siebenbürgisch 10 (119), Siebenbürgische 10 (117),
Krasnohvardiiske 9 (329), Cyrtodactylus 9 (180), Niîjnohirskiîi 9 (153), Москва 9 (131), Novoukraiinka 8 (526),
Władysław 8 (420). Exemplu de tăiere: „ Székesfehérvár” = ` S` `z` `é` `kes` `fe` `h` `é` `r` `v` `á` `r`.

**Conversația:** Brønderslev 8 (176), Lygodactylus 8 (168), benzodiazepinelor 8 (105), Nykøbing 7 (106),
Caryophyllales 6 (468), Hirundinidae 6 (266), Württemberg 6 (229), Goniothalamus 6 (228), Kirovohrad 6 (144),
Velázquez 6 (144). „benzodiazepinelor” = `b` `enz` `od` `ia` `z` `ep` `in` `elor` (fără spațiu: după ghilimele / început).

Observație (fără judecată): cele mai lungi cuvinte frecvente sunt aproape toate nume străine (maghiare, germane,
ucrainene, poloneze, latinești); cuvintele românești obișnuite ies în mare parte într-un simbol (mediana 1).

## Unealta și testele

- `unelte/simboluri_pe_cuvant.py ruleaza --iesire …` (refuză dacă fișierul există; `--maxim-octeti` pentru tăiere la
  margine de rând, nefolosit aici).
- `teste/test_simboluri_pe_cuvant.py`: 3 teste (regula cuvântului pe un text mic cu ghilimele, cifre, „_”, „ș”;
  numărare cunoscută cu un tokenizer fără lipiri: 5 cuvinte, 19 simboluri, media 3,8, mediana 4; tăierea la margine).
- `CUDA_VISIBLE_DEVICES=-1 python -m pytest`: **1829 trec, 1 sărit** (înainte 1826 + cele 3 noi), 624 s.

## Ce aștept

Nimic de la Adrian. Supraveghetorul judecă P0-a după pragul fișei (≥ 1,3 simboluri pe cuvânt) și duce cifrele la centru.
