@echo off
REM Ambil data harga IDX lalu kirim ke GitHub. Dijalankan Task Scheduler.
REM Letakkan file ini di dalam folder repo idx-data.

cd /d "%~dp0"

echo [%date% %time%] Mengambil data...
python fetch.py
if errorlevel 1 (
  echo Gagal mengambil data. Berhenti, tidak mengirim ke GitHub.
  exit /b 1
)

echo [%date% %time%] Mengirim ke GitHub...
git add data/idx_tutup_1th.csv data/idx_ohl_6bln.csv data/idx_volume_25h.csv data/meta.json
git commit -m "Perbarui data %date% %time%" || echo (tidak ada perubahan untuk di-commit)
git push

echo [%date% %time%] Selesai.
