# CXR Pneumonia Comparison Demo — aplikasi Windows NVIDIA CUDA

Paket ini menambahkan **aplikasi desktop** ke proyek web yang sudah berjalan, tanpa mengubah halaman, FastAPI, atau notebook penelitian. `.exe` final **dibangun pada laptop Windows** dengan environment Python yang memiliki PyTorch CUDA.

## Prasyarat

- Windows 10/11 **64-bit**, GPU NVIDIA dengan driver CUDA kompatibel, dan VRAM memadai.
- Environment Python CUDA yang sekarang telah berhasil menjalankan `backend.local_server:app`; skrip memprioritaskan `.venv` proyek, lalu environment lama `D:\Web Demo\cxr-comparison-fase1\.venv`.
- Salinan empat checkpoint harus berada di lokasi berikut pada proyek web:

```
backend/models/s1_baseline/best_model.pth
backend/models/s2_full_prep/best_model.pth
backend/models/s3_amp/best_model.pth
backend/models/s4_quantized/best_model_fp16.pth
```

- **Microsoft Edge WebView2 Runtime** tersedia pada komputer yang akan menjalankan aplikasi. Jika belum ada, instal dari <https://developer.microsoft.com/en-us/microsoft-edge/webview2/>.
- Untuk membuat installer *Setup.exe* (bukan hanya folder `.exe`): **Inno Setup** dari <https://jrsoftware.org/isinfo.php>.
- Internet diperlukan *saat build pertama* untuk memasang PyInstaller dan pywebview. Setelah terpasang, **prediksi bekerja offline**. Tautan contoh citra di Google Drive tetap membutuhkan internet jika diklik.

## Build di VS Code — satu perintah

1. Salin isi patch ini ke **root proyek yang sudah ada**: `D:\Projects\cxr-pneumonia-comparison-demo`. Pilih **Replace** jika diminta untuk `.gitignore`. Tidak ada file backend/frontend yang ditimpa.
2. Buka terminal **CMD** di VS Code pada root proyek.
3. Jalankan:

```bat
desktop\build_windows.bat
```

Skrip mengecek CUDA dan empat checkpoint, menginstal hanya tool build jika diperlukan, membuat aplikasi di `dist`, **menyalin** checkpoint ke folder `dist`, dan (jika Inno Setup tersedia) membuat installer.

**Hasil pertama yang bisa diuji:**

```text
dist\CXR Pneumonia Comparison Demo\CXR Pneumonia Comparison Demo.exe
```

**Hasil installer setelah Inno Setup:**

```text
releases\CXR_Pneumonia_Comparison_Demo_Setup.exe
```

Sebelum membagikan installer, **jalankan dulu `.exe` dalam `dist`** dan uji satu citra Normal serta satu citra Pneumonia. Pastikan keempat model dan Grad-CAM tampil, terutama S4 FP16. Jika gagal, buka log:

```text
%LOCALAPPDATA%\CXR Pneumonia Comparison Demo\logs\desktop.log
```

### Jika environment PyTorch ada di lokasi lain

Di CMD, atur lokasi Python yang sudah terbukti mendukung CUDA, lalu jalankan build:

```bat
set "CXR_PYTHON=C:\lokasi-env-anda\Scripts\python.exe"
desktop\build_windows.bat
```

Jangan memakai environment Python CPU-only. Skrip akan menghentikan build jika CUDA tidak tersedia.

## Cara kerja `.exe`

- Memakai **pywebview + Microsoft Edge WebView2** untuk menampilkan HTML/CSS/JS yang sama seperti website.
- Membuka FastAPI hanya pada alamat **127.0.0.1** dan port acak. Tidak perlu Vercel, tunnel, atau membuka CMD/server terpisah.
- Mengabaikan URL `trycloudflare.com` di `frontend/config.js` **hanya untuk aplikasi desktop**, tanpa mengubah file sumber.
- Memuat checkpoint salinan dari folder `models` di samping `.exe`, satu model per tahap (menghemat VRAM).
- S1–S3 inferensi FP32 dan S4 tetap **FP16 CUDA**. Grad-CAM dan pipeline bertahap tidak berubah.
- Saat jendela ditutup, server lokal ikut dihentikan.
- Folder proyek web dan `D:\Jupyter` tidak disentuh.

## Batasan dan keamanan

- Ini **versi NVIDIA CUDA**, bukan Radeon/CPU. Mesin lain harus punya driver NVIDIA dan kompatibilitas runtime yang sesuai.
- Installer mungkin berukuran **1–3 GB**, bergantung paket CUDA/PyTorch dan tingkat kompresi; angka sebenarnya baru diketahui setelah build.
- File `.pth` akan **termasuk dalam installer** sehingga siapa pun yang memperoleh installer dapat menyalin checkpoint tersebut. Jangan membagikan installer jika model belum boleh didistribusikan.
- Paket Inno Setup yang belum ditandatangani dapat memunculkan peringatan Windows SmartScreen.
- Folder `dist/`, `releases/`, dan `*.exe` sudah ditambahkan ke `.gitignore`. **Jangan paksa `git add -f`** untuk folder tersebut.
- Prototipe penelitian **bukan perangkat diagnosis medis**. Gunakan citra contoh non-identifikasi untuk demo.
- Pengujian Windows CUDA diperlukan sebelum installer disebut siap dibagikan. Paket patch ini tidak berisi `.exe` hasil kompilasi.
