"""S277 pașii 1, 2, 2b, 2c: arhiva nopții 3 — sume, desfacere, SOSIRE.tsv, articole.jsonl din .gz, copia Dialog a
chatului scris de Adrian. Doar procesor + disc, fără rețea. Nu tipărește text, doar numere și sume. Refuză a doua rulare.
"""
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAD = Path(__file__).resolve().parents[3]
AICI = Path(__file__).resolve().parent
IES = AICI / "pasi12.json"
ARHIVA = Path(r"C:\Users\Computer\Downloads\pachet-20270102.tar")
OCT_A, SHA_A = 127109120, "8bd2a9fd7e94a76ee42f22f0d93e120fa144a492055f362ef586d21524014465"
N3 = RAD / "plan" / "hub_mutare_statie" / "n3"
DEST = Path(r"C:\Kronos\biblioteca\noaptea_3_20270102")
TAR = r"C:\Windows\System32\tar.exe"
CHAT = Path(r"C:\Kronos\cyber-test\pentru-kronos\chat-scris-de-adrian-v1.txt")
OCT_C, SHA_C = 25696, "6bd27143be354efbb3cfb8822a2d45fc88b2f592088d88baa8a45964a291127d"
COPIE = DEST / "chat-adrian-corectat" / "chat-scris-de-adrian-v1.txt"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def tsv(p):
    r = Path(p).read_bytes().decode("utf-8").splitlines()
    cap = r[0].split("\t")
    return [dict(zip(cap, x.split("\t"))) for x in r[1:] if x.strip()]


def main():
    if IES.exists():
        print("pasi12.json există: refuz a doua rulare")
        return 2
    j = {"inceput": time.strftime("%Y-%m-%dT%H:%M:%S"), "pasi": {}}

    def scrie():
        IES.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8")

    def oprit(pas, motiv):
        j["oprit"] = {"pas": pas, "motiv": motiv}
        j["sfarsit"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        scrie()
        print("OPRIT", pas, motiv)
        return 1

    # pasul 1: arhiva
    t0 = time.time()
    o, s = ARHIVA.stat().st_size, sha(ARHIVA)
    j["pasi"]["1"] = {"octeti": o, "sha256": s, "egal_semnal": o == OCT_A and s == SHA_A,
                      "arhiva_txt_sha": sha(N3 / "ARHIVA.txt"), "secunde": round(time.time() - t0, 1)}
    scrie()
    if not j["pasi"]["1"]["egal_semnal"]:
        return oprit("1", f"arhiva {o} octeți, SHA-256 {s} (aștept {OCT_A}, {SHA_A})")

    # pasul 2: desfacerea
    t0 = time.time()
    liber = shutil.disk_usage("C:\\").free
    if liber < 5 * 2**30:
        return oprit("2", f"C: are {liber / 2**30:.1f} GiB liberi (< 5)")
    if DEST.exists():
        return oprit("2", "dosarul de desfacere există deja")
    DEST.mkdir(parents=True)
    r = subprocess.run([TAR, "-xf", str(ARHIVA), "-C", str(DEST)], capture_output=True, text=True)
    toate = sorted(p.relative_to(DEST).as_posix() for p in DEST.rglob("*") if p.is_file())
    j["pasi"]["2"] = {"dosar": str(DEST), "cod_tar": r.returncode, "stderr": r.stderr[-1500:], "fisiere": toate,
                      "c_liber_inainte_gib": round(liber / 2**30, 2), "secunde": round(time.time() - t0, 1)}
    scrie()
    if r.returncode != 0:
        return oprit("2", f"tar cod {r.returncode}")
    # PLECARE / DESFACUT din arhivă = copiile din repo (la octet), dacă sunt în arhivă
    for nume in ("PLECARE.tsv", "DESFACUT.tsv"):
        gas = [c for c in toate if c.split("/")[-1] == nume]
        j["pasi"]["2"][nume] = {"in_arhiva": gas, "egal_la_octet_cu_repo":
                                [(DEST / c).read_bytes() == (N3 / nume).read_bytes() for c in gas]}
    plecare = tsv(N3 / "PLECARE.tsv")
    linii = ["cale\toctetii\tsha256\tcale_pe_statie\toctetii_sosire\tsha256_sosire\trezultat"]
    egale, dif = 0, []
    for p in plecare:
        cand = [c for c in toate if c == p["cale"] or c.endswith("/" + p["cale"])]
        f = DEST / cand[0] if len(cand) == 1 else None
        oo, ss = (f.stat().st_size, sha(f)) if f else (-1, "LIPSA" if not cand else "DUBLU")
        ok = oo == int(p["octetii"]) and ss == p["sha256"]
        egale += ok
        if not ok:
            dif.append(p["cale"])
        linii.append("\t".join([p["cale"], p["octetii"], p["sha256"], cand[0] if len(cand) == 1 else "",
                                str(oo), ss, "egal" if ok else "DIFERIT"]))
    linii.append(f"{egale} / {len(plecare)} egale")
    text = "\n".join(linii) + "\n"
    (DEST / "SOSIRE.tsv").write_bytes(text.encode("utf-8"))
    (AICI / "SOSIRE.tsv").write_bytes(text.encode("utf-8"))
    cunoscute = {l.split("\t")[3] for l in linii[1:-1]}
    j["pasi"]["2"].update({"egale": egale, "total": len(plecare), "diferite": dif,
                           "sosire_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                           "in_afara_listei": [c for c in toate if c not in cunoscute]})
    scrie()
    if egale != len(plecare) or len(plecare) != 6:
        return oprit("2", f"{egale} / {len(plecare)} egale; diferite: {dif}")

    # pasul 2b: articole.jsonl din .gz
    t0 = time.time()
    des = tsv(N3 / "DESFACUT.tsv")[0]
    gz = [c for c in toate if c.endswith("wikipedia-ro-domenii/articole.jsonl.gz")][0]
    iesire = DEST / gz[:-3]
    with gzip.open(DEST / gz, "rb") as fi, open(iesire, "wb") as fo:
        shutil.copyfileobj(fi, fo, 1 << 22)
    o, s = iesire.stat().st_size, sha(iesire)
    j["pasi"]["2b"] = {"cale": iesire.relative_to(DEST).as_posix(), "octeti": o, "sha256": s,
                       "egal_desfacut": o == int(des["octetii"]) and s == des["sha256"], "gz_ramas": (DEST / gz).exists(),
                       "secunde": round(time.time() - t0, 1)}
    scrie()
    if not j["pasi"]["2b"]["egal_desfacut"]:
        return oprit("2b", f"articole.jsonl {o} octeți, {s} (aștept {des['octetii']}, {des['sha256']})")

    # pasul 2c: chatul scris de Adrian (doar raftul ăsta se oprește dacă ceva nu bate)
    t0 = time.time()
    o, s = CHAT.stat().st_size, sha(CHAT)
    c = {"octeti": o, "sha256": s, "egal": o == OCT_C and s == SHA_C}
    j["pasi"]["2c"] = c
    if c["egal"]:
        b = CHAT.read_bytes()
        bom = b.startswith(b"\xef\xbb\xbf")
        t = b.decode("utf-8")
        randuri = t.splitlines(keepends=True)
        nou, schimbate, nicio, goale, intrebari, raspunsuri = [], 0, [], 0, 0, 0
        perechi, astept_raspuns = 0, False
        for k, r in enumerate(randuri, 1):
            pre = "\ufeff" if (k == 1 and r.startswith("\ufeff")) else ""
            corp = r[len(pre):]
            if corp.startswith("Adrian: "):
                nou.append(pre + "Întrebare: " + corp[len("Adrian: "):])
                schimbate += 1
                intrebari += 1
                astept_raspuns = True
            elif corp.startswith("Kronos: "):
                nou.append(pre + "Răspuns: " + corp[len("Kronos: "):])
                schimbate += 1
                raspunsuri += 1
                if astept_raspuns:
                    perechi += 1
                astept_raspuns = False
            else:
                nou.append(r)
                if corp.strip():
                    nicio.append(k)
                else:
                    goale += 1
        c.update({"bom": bom, "randuri": len(randuri), "randuri_goale": goale, "perechi": perechi,
                  "intrebari": intrebari, "raspunsuri": raspunsuri, "randuri_schimbate": schimbate,
                  "randuri_fara_niciuna": len(nicio), "numerele_lor": nicio[:200], "crlf": "\r\n" in t})
        if nicio:
            c["oprit"] = "rânduri care nu încep nici cu „Adrian: ”, nici cu „Kronos: ”"
        else:
            COPIE.parent.mkdir(parents=True, exist_ok=True)
            COPIE.write_bytes("".join(nou).encode("utf-8"))
            c.update({"copie": str(COPIE), "copie_octeti": COPIE.stat().st_size, "copie_sha256": sha(COPIE),
                      "original_dupa_sha256": sha(CHAT)})
    else:
        c["oprit"] = "alt fișier decât cel din coadă"
    c["secunde"] = round(time.time() - t0, 2)
    j["gata"] = j["sfarsit"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    j["c_liber_dupa_gib"] = round(shutil.disk_usage("C:\\").free / 2**30, 2)
    scrie()
    print(json.dumps({"1": j["pasi"]["1"]["egal_semnal"], "2": f"{egale}/{len(plecare)}",
                      "2b": j["pasi"]["2b"]["egal_desfacut"],
                      "2c": {k: c.get(k) for k in ("egal", "perechi", "randuri_schimbate", "randuri_fara_niciuna", "oprit")}},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
