# Conversația română, valul doi — sursele (pasul 8 din `examene/COADA.md`)

Scris 23 dec 2026, agentul `examene`. Cerut de centru (23 dec 18:25): K-C1 a trecut EC-1, dar la **faptele noi e slab
(N2 a: 9 / 150, inventează)**. Aici: surse publice **scrise de oameni** de întrebări cu răspuns de fapt în română și de
dialog natural, cu licența citită la sursă azi, mărimea, suprapunerea cu EC-1 și o propunere de amestec
(`PROPUNERE_AMESTEC.md`). Nimic scris de un model, nimic scris de mine: programele doar aduc, despart și numără.
Textele **nu sunt în hub**; aici stau adresele, sumele și programele (`program/`).

## Acceptate (licența citită la sursă, 23 dec 2026)

Cifrele sunt măsurate aici, în cloud, pe fișierele aduse de `program/aduna.py` (sumele în `manifest_cloud_2026-12-23.json`),
după scoaterea a tot ce atinge EC-1 (`SUPRAPUNERE_EC1.json`, regula în `program/suprapunere.py`).

| # | sursa | ce e | licența (unde am citit-o) | înainte → după EC-1 | octeți rămași |
|---|---|---|---|---|---|
| 1 | **Wikipedia RO — Oracolul** (`Wikipedia:Oracol/Arhivă/…`, copia 20261201) | întrebări de cultură generală puse de oameni, răspunse de alți oameni (2008–2026) | CC BY-SA 4.0 + GFDL (`dumps.wikimedia.org/legal.html`) | 468 → **358** fire (335 până în 2022: 1.397 replici) | 571.865 (până în 2022: 541.784) |
| 2 | **XQuAD ro** (`google-deepmind/xquad`, commit `7d30520`) | 1.190 de întrebări cu răspunsul luat din text, 240 de paragrafe; „professionally translated to Romanian” | CC BY-SA 4.0 (README-ul depozitului, § License) | 1.190 → **1.069** | 1.133.930 |
| 3 | **Wikipedia RO — Cafeneaua** (`Wikipedia:Cafenea/Arhivă/…`) | discuții reale între oameni (cerere → răspuns → mulțumesc), mai ales despre Wikipedia | CC BY-SA 4.0 + GFDL (ca mai sus) | 6.609 → **5.308** fire (4.711 până în 2022: 20.607 replici) | 8.863.972 (până în 2022: 7.633.957) |
| 4 | **Tatoeba, propozițiile române** (`ron_sentences_detailed`, export 19 dec 2026) | 42.547 de propoziții scurte (5.499 de întrebări); **9.960 fără traducere engleză** (deci, foarte probabil, nu în W2) | CC BY 2.0 FR, cu autorul fiecărei propoziții (`tatoeba.org/en/downloads`, `terms_of_use`) | 42.547 → **42.478** | 1.652.018 |
| 5 | **MASSIVE 1.1, ro-RO** (Amazon) | 16.521 de cereri către un asistent vocal, localizate de oameni (MTurk) — **fără răspunsuri** | CC BY 4.0 (fișierul `LICENSE` de pe fișa HF a setului) | 16.521 → **16.493** | 631.709 |

Notă la Wikipedia: grupa `wiki` din W2 are **articolele** (copia 1 nov 2023); paginile de proiect (Oracol, Cafenea)
sunt alt spațiu de nume și, cel mai probabil, nu sunt în W2 — se confirmă cu `scurgeri_examen.py` pe workstation.
Din discuții se scot semnăturile, orele, adresele IP, replicile cu e-mail / telefon, replicile care pomenesc un
utilizator al paginii și replicile care nu sunt în română (`program/extrage.py`, testat).

## Căutate și respinse (cu motivul, citit la sursă azi)

| sursa | de ce nu |
|---|---|
| OpenAssistant oasst1 / oasst2 (Apache 2.0) | fișa are eticheta `language:ro`, dar în `oasst2_ready.messages` sunt **0** mesaje `ro` (numărat) |
| Aya dataset (CohereLabs, Apache 2.0) | **0** rânduri în română (numărat pe train și test) |
| INCLUDE (CohereLabs/include-base-44) | nicio parte română în fișiere |
| OpenLLM-Ro `ro_sft_alpaca`, `ro_sft_ultrachat` | **traduse automat** (Systran) din texte **scrise de GPT** + licență CC BY-NC 4.0 |
| ParlaMint-RO (CLARIN.SI, CC BY 4.0) | în ParlaMint 3.0 dosarul RO are doar taxonomii (fără ședințe); lipsește din 4.0 și 4.1 |
| „Știați că…” (Wikipedia RO) | arhiva nu există în copia 20261201 (`Format:Știați că` dă 1 rând) |
| OpenSubtitles, TED2020 | drepturile filmelor / CC BY-NC-ND |
| Belebele, Global PIQA, GSM8K, ARC, subiectele EN / Bac | sunt **examene** (CTX-1, RAT-1, R4) — nu intră în date |
| perechi „întrebare–răspuns” făcute din Wikidata (CC0) cu șabloane | ar fi șabloane scrise de cineva, nu de oameni pentru oameni; dacă se vrea, le face Kronos cu generatorul lui (ca `conversatie_chat6`), nu eu |

## Programele (`program/`, doar Python standard; 15 teste: `python -m unittest test_conversatie2`)
- `surse_lista.json` — adresele, octeții, SHA-256, licențele; gazdele permise.
- `aduna.py --dest <dosar>` — aduce doar de pe gazdele din listă, fără redirecționări spre alte gazde, cu plafoane
  (1,2 GB pe fișier, 2 GB total), pauză ≥ 2 s; verifică suma (Wikipedia: SHA-1 publicat + SHA-256), scrie
  `MANIFEST_DESCARCAT.json`; un fișier cu altă sumă rămâne `.respins` (nu se șterge nimic).
- `extrage.py --dest <dosar> --iesire <dosar>` — JSONL pe sursă: `xquad_ro`, `tatoeba_ron`, `massive_ro`,
  `wiki_oracol`, `wiki_cafenea`, `wiki_intrebari`, `wiki_stiati`. Nu adaugă niciun cuvânt (XQuAD doar se așază în
  formatul Kronos `Text: …⏎Întrebare: …⏎Răspuns:`).
- `suprapunere.py --ec1 <cyberspace>/docs/conversatie --surse … --iesire …` — suprapunerea cu EC-1 (verifică întâi
  sumele EC-1 din `ec1/MANIFEST.json`) și lista id-urilor de scos.
Timp în cloud: aducerea ~5 min (0,84 GB), extragerea ~7 min (copia Wikipedia citită în flux), suprapunerea ~40 s.
