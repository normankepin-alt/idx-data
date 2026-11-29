# Panduan: perbarui data dari komputer Anda (gratis)

Skrip `fetch.py` mengambil harga semua saham IDX dari Yahoo Finance memakai koneksi
komputer Anda (tidak diblokir seperti server), lalu `run.bat` mengirimnya ke GitHub.
Dashboard membaca data dari sini.

Semua langkah di bawah gratis. Lakukan sekali untuk menyiapkan, setelah itu berjalan otomatis.

## 1. Pasang Python

1. Buka https://www.python.org/downloads/ lalu unduh Python terbaru untuk Windows.
2. Jalankan pemasangnya. **Centang "Add python.exe to PATH"** sebelum klik Install.
3. Buka Command Prompt, ketik `python --version`. Kalau muncul nomor versi, berhasil.

## 2. Pasang Git

1. Buka https://git-scm.com/download/win lalu pasang (pilihan bawaan sudah cukup).
2. Di Command Prompt, ketik `git --version` untuk memastikan.

## 3. Ambil repo ini ke komputer

1. Buat folder, misalnya `D:\idx-data`.
2. Di Command Prompt:
   ```
   cd /d D:\
   git clone https://github.com/normankepin-alt/idx-data.git
   cd idx-data
   ```
3. Saat pertama `git push` nanti, Git akan meminta login GitHub lewat browser. Login sekali,
   setelah itu diingat.

## 4. Pasang pustaka & uji sekali

Di dalam folder `idx-data`:
```
pip install requests tradingview-screener
run.bat
```
`tradingview-screener` dipakai untuk menyegarkan harga hari berjalan (delay ~10 menit).
Kalau pustaka ini tidak terpasang atau TradingView sedang gagal, skrip tetap jalan
memakai data Yahoo (delay ~15 menit), jadi tidak akan rusak.
Kalau berhasil, akan muncul data baru di folder `data\` dan terkirim ke GitHub.
Pengambilan pertama memakan beberapa menit karena menarik ~900 saham.

## 5. Jadwalkan otomatis (Task Scheduler)

1. Tekan tombol Windows, cari **Task Scheduler**, buka.
2. Klik **Create Basic Task**. Beri nama, misalnya "Update data IDX".
3. **Trigger:** pilih **Daily**, lalu nanti kita ubah jadi beberapa kali.
4. **Action:** **Start a program**. Di **Program/script**, isi dengan lokasi `run.bat`,
   misalnya `D:\idx-data\run.bat`.
5. Selesaikan. Lalu buka task itu, tab **Triggers** → **Edit** → centang
   **Repeat task every** dan pilih misalnya **1 hour**, **for a duration of** 8 jam,
   mulai pukul 09:00. Dengan begitu data diperbarui tiap jam selama bursa buka.
6. Di tab **Settings**, centang "Run task as soon as possible after a scheduled start is missed".

Catatan:
- Komputer harus menyala pada jam-jam itu agar pembaruan berjalan.
- Data intraday dari Yahoo tertunda sekitar 15 menit. Wajar, bukan real-time.
- Kalau internet sedang putus, skrip berhenti aman tanpa menimpa data lama.
