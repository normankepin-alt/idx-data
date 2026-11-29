"""Ambil harga harian semua saham IDX dari Yahoo Finance dan tulis tiga CSV
untuk Dashboard Saham Indonesia.

Keluaran (folder out/):
  idx_tutup_1th.csv   - harga penutupan ~1 tahun (IHSG, LQ45, semua saham)
  idx_ohl_6bln.csv    - harga buka/tertinggi/terendah 127 hari bursa terakhir
  idx_volume_25h.csv  - volume 25 hari bursa terakhir
  meta.json           - waktu ambil, jumlah saham, saham yang gagal

Saat jam bursa, bar hari ini dari Yahoo berisi harga terakhir (tertunda
sekitar 15 menit), jadi dashboard ikut menampilkan pergerakan intraday.
"""
import csv
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).parent
OUT = ROOT / "data"
WIB = timezone(timedelta(hours=7))
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
INDEKS = [("IHSG", "^JKSE"), ("LQ45", "^JKLQ45")]


def daftar_kode():
    with open(ROOT / "data" / "idx_emiten_lengkap.csv", newline="", encoding="utf-8") as f:
        return [r["kode"].strip() for r in csv.DictReader(f) if r["kode"].strip()]


def ambil(sym, sesi):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(sym)}"
    for coba in range(3):
        try:
            r = sesi.get(url, params={"range": "1y", "interval": "1d"}, headers=UA, timeout=15)
            if r.status_code == 404:
                return None
            if r.status_code == 429:
                time.sleep(3 * (coba + 1))
                continue
            r.raise_for_status()
            res = r.json()["chart"]["result"][0]
            q = (res.get("indicators", {}).get("quote") or [{}])[0]
            return {
                "ts": res.get("timestamp") or [],
                "o": q.get("open") or [], "h": q.get("high") or [], "l": q.get("low") or [],
                "c": q.get("close") or [], "v": q.get("volume") or [],
            }
        except Exception:
            time.sleep(2 * (coba + 1))
    return None


def tgl(ts):
    return datetime.fromtimestamp(ts, WIB).strftime("%Y-%m-%d")


def refresh_tradingview(M, axis, urut):
    """Timpa baris hari terakhir dengan snapshot TradingView (delay ~10 menit).
    Hanya untuk saham (indeks tetap dari Yahoo). Aman: kalau gagal, lewati saja.
    """
    try:
        from tradingview_screener import Query
    except Exception:
        print("tradingview-screener belum terpasang; lewati penyegaran intraday.", file=sys.stderr)
        return 0
    try:
        _, df = (
            Query()
            .select("name", "open", "high", "low", "close", "volume")
            .set_markets("indonesia")
            .limit(5000)
            .get_scanner_data()
        )
    except Exception as e:
        print(f"TradingView gagal ({e}); pakai data Yahoo saja.", file=sys.stderr)
        return 0

    def angka(v):
        try:
            v = float(v)
        except (TypeError, ValueError):
            return None
        return v if (v == v and v > 0) else None  # tolak NaN dan non-positif

    snap = {}
    for _, row in df.iterrows():
        code = str(row.get("name") or "").strip().upper()
        if code:
            snap[code] = row

    last = len(axis) - 1
    n = 0
    for k in urut:
        if k in ("IHSG", "LQ45"):
            continue
        row = snap.get(k)
        if row is None:
            continue
        c = angka(row.get("close"))
        if c is None:
            continue
        M[k]["c"][last] = c
        for f, src in (("o", "open"), ("h", "high"), ("l", "low"), ("v", "volume")):
            val = angka(row.get(src))
            if val is not None:
                M[k][f][last] = val
        n += 1
    print(f"TradingView menyegarkan {n} saham untuk {axis[last]}.", flush=True)
    return n


def uji(sesi):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%5EJKSE"
    r = sesi.get(url, params={"range": "5d", "interval": "1d"}, headers=UA, timeout=20)
    print("Uji Yahoo:", r.status_code, r.headers.get("content-type"), r.text[:200].replace("\n", " "), flush=True)


def main():
    kode = daftar_kode()
    simbol = INDEKS + [(k, k + ".JK") for k in kode]
    data, gagal = {}, []
    sesi = requests.Session()
    uji(sesi)
    selesai = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        fut = {ex.submit(ambil, s, sesi): k for k, s in simbol}
        for f in as_completed(fut):
            k = fut[f]
            d = f.result()
            if d and d["ts"]:
                data[k] = d
            else:
                gagal.append(k)
            selesai += 1
            if selesai % 100 == 0:
                print(f"{selesai}/{len(simbol)} selesai, {len(gagal)} gagal", flush=True)

    if "IHSG" not in data:
        print("IHSG gagal diambil; berhenti tanpa menulis file.", file=sys.stderr)
        sys.exit(1)
    if len(data) < 0.8 * len(simbol):
        print(f"Hanya {len(data)} dari {len(simbol)} simbol berhasil; berhenti.", file=sys.stderr)
        sys.exit(1)

    axis = [tgl(t) for t in data["IHSG"]["ts"]]
    pos = {d: i for i, d in enumerate(axis)}
    urut = [k for k, _ in INDEKS if k in data] + [k for k in kode if k in data]

    M = {}
    for k in urut:
        d = data[k]
        kol = {f: [None] * len(axis) for f in "ohlcv"}
        for i, t in enumerate(d["ts"]):
            p = pos.get(tgl(t))
            if p is None:
                continue
            for f in "ohlcv":
                arr = d[f]
                kol[f][p] = arr[i] if i < len(arr) else None
        M[k] = kol

    refresh_tradingview(M, axis, urut)

    def fmt(k, v):
        if v is None:
            return ""
        return f"{v:.2f}" if k in ("IHSG", "LQ45") else str(round(v))

    OUT.mkdir(exist_ok=True)
    n = len(axis)
    with open(OUT / "idx_tutup_1th.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date"] + urut)
        for i in range(n):
            w.writerow([axis[i]] + [fmt(k, M[k]["c"][i]) for k in urut])
    with open(OUT / "idx_ohl_6bln.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date"] + [f"{k}_{s}" for k in urut for s in "ohl"])
        for i in range(max(0, n - 127), n):
            w.writerow([axis[i]] + [fmt(k, M[k][s][i]) for k in urut for s in "ohl"])
    vk = [k for k in urut if k not in ("IHSG", "LQ45")]
    with open(OUT / "idx_volume_25h.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date"] + vk)
        for i in range(max(0, n - 25), n):
            w.writerow([axis[i]] + ["" if M[k]["v"][i] is None else str(int(M[k]["v"][i])) for k in vk])

    meta = {
        "diambil_wib": datetime.now(WIB).strftime("%Y-%m-%d %H:%M"),
        "hari_bursa_terakhir": axis[-1],
        "jumlah_simbol": len(urut),
        "gagal": sorted(gagal),
    }
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
