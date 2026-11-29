# idx-data

Data harga harian saham Bursa Efek Indonesia untuk Dashboard Saham Indonesia.

**Dijalankan dari komputer Anda sendiri** (gratis). Server GitHub diblokir oleh Yahoo,
jadi `fetch.py` dijalankan di komputer Anda lewat `run.bat` + Task Scheduler.
Lihat **SETUP.md** untuk panduan pemasangan.

- `fetch.py` mengambil riwayat harga ~900 saham + IHSG + LQ45 dari Yahoo Finance, lalu
  menyegarkan harga hari berjalan dari TradingView (delay ~10 menit), dan menulis tiga
  CSV ke folder `data/`. Kalau TradingView gagal, cukup pakai Yahoo (delay ~15 menit).
- `run.bat` menjalankan `fetch.py` lalu mengirim hasilnya ke GitHub.
- `data/idx_emiten_lengkap.csv` berisi daftar emiten, sektor, LQ45 dan IDX SMC Liquid.
- Dashboard disinkronkan dari folder `data/` oleh tugas terjadwal Claude.

Data intraday dari Yahoo tertunda ~15 menit. Bukan saran investasi.
