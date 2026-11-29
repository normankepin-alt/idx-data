# idx-data

Data harga harian semua saham Bursa Efek Indonesia untuk Dashboard Saham Indonesia.

- `fetch.py` mengambil harga dari Yahoo Finance (tertunda sekitar 15 menit) dan menulis tiga CSV.
- `.github/workflows/update.yml` menjalankannya tiap jam selama jam bursa (09.37–15.37 WIB) dan sekali setelah penutupan (16.21 WIB), Senin–Jumat.
- Hasilnya disimpan di cabang `data`, yang ditimpa setiap kali sehingga riwayat repo tidak membengkak.
- `data/idx_emiten_lengkap.csv` berisi daftar emiten, sektor, LQ45 dan IDX SMC Liquid. Perbarui file ini saat ada IPO, delisting, atau evaluasi indeks.

Jalankan manual: tab **Actions** → **Perbarui data IDX** → **Run workflow**.

Bukan saran investasi.
