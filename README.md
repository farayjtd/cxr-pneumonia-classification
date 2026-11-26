# CXR Pneumonia Comparison Demo

Demo akademik empat skenario klasifikasi Normal/Pneumonia menggunakan MobileNetV2, AHS, AMP, konversi FP16 pascapelatihan, dan Grad-CAM.
**Bukan alat diagnosis klinis.** Gunakan hanya gambar uji yang layak dan tidak memuat identitas pasien.

## Isi paket

- `frontend/`: HTML, CSS, JavaScript, diagram alur bercabang, pratinjau gambar utuh, dan kartu hasil.
- `backend/`: FastAPI, MobileNetV2, prapemrosesan, checkpoint loader, Grad-CAM.
- `backend/models/`: empat folder kosong untuk **salinan** `.pth` (sengaja tidak disertakan dalam ZIP).
- `scripts/`: skrip audit/prediksi/Grad-CAM dari fase sebelumnya; bisa digunakan lagi.
- `tests/`: tes audit modul dasar.

## Cara paling cepat melanjutkan dari proyek lama (direkomendasikan)

1. Ekstrak ZIP sehingga muncul `D:\Web Demo\cxr-pneumonia-comparison-demo\`.
2. **COPY** seluruh empat subfolder model dari `D:\Web Demo\cxr-comparison-fase1\backend\models` ke `backend\models` pada folder baru. Jangan pindahkan atau menghapus salinan lama.
3. Hentikan Uvicorn proyek lama jika masih hidup (`Ctrl+C`).
4. Klik dua kali **`run_local.bat`** pada folder proyek baru. Skrip akan memakai `.venv` lama yang sudah terbukti mendukung CUDA bila `.venv` baru belum ada, **tanpa mengubah file proyek lama maupun notebook Jupyter**.
5. Buka **http://127.0.0.1:8000/demo/**.

Anda **tidak harus mengunduh ulang PyTorch 2 GB** jika virtual environment proyek web sebelumnya masih tersedia. Skrip hanya memakai interpreter Python-nya, sementara kode dan bobot diambil dari proyek baru.

## 1. Setup Windows alternatif (environment baru, CMD, bukan PowerShell)

Buka CMD dan masuk ke folder baru (jangan jalankan dari folder proyek lama):

```bat
cd /d "D:\Web Demo\cxr-pneumonia-comparison-demo"
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
```

Untuk GPU RTX 3050 dan environment Python 3.10 yang telah diuji sebelumnya, instal PyTorch CUDA:

```bat
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu130
python -m pip install -r requirements-web.txt
```

Jika sudah punya environment CUDA dari proyek lama, **boleh salin hanya bobot** dan buat `.venv` baru sesuai langkah di atas; jangan salin keseluruhan virtual environment yang mungkin memiliki path absolut.

Cek GPU:

```bat
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

`True` diperlukan agar S4 FP16 berjalan sesuai implementasi GPU. CPU-only tidak didukung untuk model S4 dalam demo ini.

## 2. Salin empat checkpoint demo (tidak menyentuh aslinya)

Dari proyek web lama **atau** folder hasil penelitian, COPY (jangan MOVE) file:

```text
backend/models/
  s1_baseline/best_model.pth
  s2_full_prep/best_model.pth
  s3_amp/best_model.pth
  s4_quantized/best_model_fp16.pth
```

Contoh sumber dari proyek web lama:

```text
D:\Web Demo\cxr-comparison-fase1\backend\models\
```

Seluruh inferensi membaca file dari folder proyek **baru**, tidak akan menulis ke checkpoint lama ataupun notebook `D:\Jupyter`.

## 3. Jalankan website lokal

Dari direktori proyek baru, dengan `(.venv)` aktif:

```bat
python -m uvicorn backend.local_server:app --reload
```

Buka:

- **Website:** http://127.0.0.1:8000/demo/
- **API docs:** http://127.0.0.1:8000/docs
- **Health:** http://127.0.0.1:8000/api/health

**Jangan buka frontend/index.html melalui `file://`** untuk inferensi lokal.
Jika port 8000 dipakai oleh proyek sebelumnya, hentikan server lama (`Ctrl+C`) atau gunakan `--port 8001` dan buka URL dengan port yang sama.

## 4. Alur yang ditampilkan

```text
Gambar CXR asli (RGB)
         │
         ▼
Resize 224 × 224 (sesuai penelitian, tanpa preserve aspect ratio)
         │
         ├── S1: Tanpa AHS ── Normalisasi ImageNet ── S1 FP32 ────────┐
         │                                                              │
         └── S2–S4: AHS ── Normalisasi ImageNet ──┬─ S2 FP32 ────────────┤
                                                ├─ S3 dilatih AMP/FP32 ┤
                                                └─ S4 dilatih AMP →   ┤
                                                   konversi FP16       │
                                                                       ▼
                                                         Prediksi + Grad-CAM
```

**Augmentasi hanya pada proses pelatihan S2–S4, bukan pada upload/inferensi**. Pipeline menampilkan ini secara eksplisit agar tidak keliru menafsirkan urutan eksperimen.

- Input asli ditampilkan utuh dengan rasio aslinya.
- Resize (224×224) dan AHS ditampilkan **sebelum** hasil Grad-CAM.
- Semua gambar hasil model dan overlay Grad-CAM ditampilkan utuh, tanpa `object-fit: cover`.
- Grad-CAM menunjukkan aktivasi **logit Pneumonia**, bukan lokasi diagnosis klinis.
- Probabilitas model dapat berbeda pada gambar yang berbeda; bukan angka akurasi uji skripsi.

## 5. Struktur dan deployment Vercel

Frontend dapat di-host statis di Vercel: **Root Directory = `frontend`** pada repository Git. Berkas `frontend/config.js` secara default menggunakan URL API asal yang sama (`API_BASE: ''`) untuk demo lokal; pada Vercel, isi `API_BASE` dengan URL HTTPS backend FastAPI yang benar.

Backend **tidak bisa menjalankan S4 FP16 di CPU-only sesuai desain ini**. Sebelum membuat demo publik, pilih host Python yang mendukung CUDA dan memori memadai, lalu uji kembali performanya. Empat model dibaca **bergantian** untuk menghemat VRAM. Atur CORS di lingkungan backend, misalnya:

```bat
set CXR_ALLOWED_ORIGINS=https://nama-project.vercel.app
```

Jangan menganggap speedup penelitian pada RTX 3050 otomatis berlaku pada server lain. Jangan mengunggah file `.pth` ke folder frontend maupun commit checkpoint/unggahan beridentitas pasien ke repo publik.

## 6. Pengujian

```bat
python -m pytest tests -q
```

Uji unggah Normal dan Pneumonia, gambar rusak, file >10 MB, gambar sangat besar, dan hasil pratinjau Original / Resize / AHS / Grad-CAM. Validasi kesetaraan numerik dengan notebook **belum dikerjakan** karena proyek penelitian utama sengaja tidak disentuh.
