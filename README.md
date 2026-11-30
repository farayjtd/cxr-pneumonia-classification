<div align="center">

# CXR Pneumonia Comparison Demo

**Satu citra X-ray. Empat skenario MobileNetV2. Satu tampilan perbandingan.**

Aplikasi Windows untuk mengeksplorasi hasil klasifikasi **Normal / Pneumonia**, membandingkan empat skenario pemrosesan model, dan melihat visualisasi **Grad-CAM** secara langsung.

<p>
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%2F%2011-0E7490?style=for-the-badge" />
  <img alt="NVIDIA CUDA" src="https://img.shields.io/badge/NVIDIA-CUDA-0E7490?style=for-the-badge" />
  <img alt="MobileNetV2" src="https://img.shields.io/badge/Model-MobileNetV2-0E7490?style=for-the-badge" />
  <img alt="Grad-CAM" src="https://img.shields.io/badge/XAI-Grad--CAM-0E7490?style=for-the-badge" />
</p>

### [⬇️ DOWNLOAD APLIKASI WINDOWS](https://github.com/farayjtd/cxr-pneumonia-classification/releases/latest)

[**Panduan Instalasi**](docs/INSTALLATION.md) · [**Cara Menggunakan**](docs/USER_GUIDE.md) · [**Video Demo**](#-video-demo)

<sub>Jalankan langsung di komputer Windows dengan GPU NVIDIA yang kompatibel. Analisis tidak memerlukan koneksi internet.</sub>

</div>

---

## ✨ Kenalan dengan aplikasinya

![Tampilan utama CXR Pneumonia Comparison Demo](docs/images/aplikasi-utama.jpg)

Pilih satu gambar chest X-ray, jalankan analisis, lalu lihat bagaimana **S1, S2, S3, dan S4** menghasilkan prediksi dan peta perhatian model. Anda bisa memakai gambar sendiri atau memilih contoh **Normal** dan **Pneumonia** yang tersedia di aplikasi.

**Yang bisa dilakukan:**

- **Bandingkan 4 skenario sekaligus** dengan input citra yang sama.
- **Lihat prediksi Normal/Pneumonia** dan skor untuk kelas yang diprediksi.
- **Amati Grad-CAM** masing-masing model untuk memahami area yang menjadi perhatian model.
- **Ikuti alur citra** dari Resize hingga AHS sesuai skenario.
- **Pilih contoh gambar atau drag-and-drop** citra JPG, PNG, dan WEBP.
- **Gunakan secara offline** setelah aplikasi terinstal pada komputer dengan GPU NVIDIA CUDA yang didukung.

## 🎬 Video Demo

<div align="center">
  <a href="docs/video/CXR_Pneumonia_Comparison_Demo_Showcase.mp4">
    <img src="docs/images/video-preview.jpg" width="920" alt="Cuplikan video showcase CXR Pneumonia Comparison Demo; klik untuk menonton video MP4" />
  </a>
  <p><strong>▶ <a href="docs/video/CXR_Pneumonia_Comparison_Demo_Showcase.mp4">Tonton Video Showcase (MP4)</a></strong></p>
</div>

Video memperlihatkan pemilihan citra, prapemrosesan, prediksi empat skenario, dan perbandingan Grad-CAM menggunakan rekaman aplikasi. Klik gambar atau tautan di atas untuk membuka file video.

## 📸 Application Preview

<table>
  <tr>
    <td width="50%" align="center"><strong>Pilih contoh citra</strong><br/><br/><img src="docs/images/pilih-contoh.jpg" alt="Pop-up pilihan contoh Normal dan Pneumonia" /></td>
    <td width="50%" align="center"><strong>Hasil prediksi Normal</strong><br/><br/><img src="docs/images/hasil-normal.jpg" alt="Hasil Normal pada empat skenario MobileNetV2" /></td>
  </tr>
</table>

**Hasil Pneumonia dan perbandingan empat Grad-CAM**

![Hasil prediksi Pneumonia dan visualisasi Grad-CAM S1–S4](docs/images/hasil-pneumonia-gradcam.jpg)

<sub>Screenshot berasal dari aplikasi. Skor prediksi bergantung pada citra dan model; bukan tingkat kepastian diagnosis medis.</sub>

## 🧠 Empat skenario yang dibandingkan

| Skenario | Pendekatan | Presisi saat inferensi |
| :--- | :--- | :--- |
| **S1 · Baseline** | Resize 224 × 224 dan normalisasi ImageNet, tanpa AHS | FP32 |
| **S2 · Full Preprocessing** | Resize, Adaptive Histogram Stretching (AHS), dan normalisasi ImageNet | FP32 |
| **S3 · AMP** | Prapemrosesan seperti S2; *Automatic Mixed Precision* digunakan selama pelatihan | FP32 |
| **S4 · FP16 Conversion** | Model dilatih terpisah menggunakan AMP, lalu bobot dikonversi ke FP16 setelah pelatihan | FP16 · CUDA |

Pada pelatihan, skenario S2–S4 juga menggunakan augmentasi data. Augmentasi acak tidak diterapkan pada gambar yang dipilih ketika aplikasi melakukan inferensi. Grad-CAM dihitung terhadap *logit* kelas Pneumonia.

## 📥 Download & Instalasi

**[Unduh installer terbaru melalui GitHub Releases](https://github.com/farayjtd/cxr-pneumonia-classification/releases/latest)**

1. Buka halaman **Releases** melalui tautan di atas.
2. Pada bagian **Assets**, unduh `CXR_Pneumonia_Comparison_Demo_Setup.exe`.
3. Jalankan installer Windows, lalu ikuti petunjuk hingga selesai.
4. Buka **CXR Pneumonia Comparison Demo** dari Start Menu atau shortcut desktop.

> **Perhatian:** Installer berukuran besar karena menyertakan pustaka PyTorch/CUDA dan model yang diperlukan. Unduh hanya melalui halaman rilis repository ini.

### Persyaratan sistem

| Komponen | Keterangan |
| :--- | :--- |
| **Sistem operasi** | Windows 10/11 64-bit |
| **GPU** | NVIDIA yang kompatibel dengan CUDA dan paket PyTorch yang dibundel |
| **Driver** | Driver NVIDIA yang mendukung runtime CUDA aplikasi |
| **Memori GPU** | Diuji pada RTX 3050 Laptop GPU dengan VRAM 4 GB; GPU lain perlu diuji kompatibilitasnya |
| **Tampilan aplikasi** | Microsoft Edge WebView2 Runtime |
| **Internet** | Tidak diperlukan untuk analisis setelah instalasi |

## 🚀 Cara Menggunakan

1. Buka aplikasi dan **klik area pilih gambar**.
2. Pilih contoh dari tab **Normal** atau **Pneumonia**, atau gunakan file X-ray sendiri melalui pemilih file / drag-and-drop.
3. Klik **Analisis empat skenario**.
4. Perhatikan proses Resize dan AHS, lalu bandingkan hasil S1–S4 yang muncul.
5. Lihat prediksi, skor model, dan visualisasi Grad-CAM pada setiap skenario.

Format gambar: **JPG, PNG, WEBP** dengan ukuran maksimal **10 MB**.

Panduan lengkap: **[Installation](docs/INSTALLATION.md)** · **[User Guide](docs/USER_GUIDE.md)**

## 🧩 Struktur Proyek

```text
cxr-pneumonia-classification/
├── backend/                # FastAPI, inferensi MobileNetV2, preprocessing, Grad-CAM
├── desktop/                # Launcher desktop, galeri contoh, PyInstaller, Inno Setup
├── frontend/               # UI HTML/CSS/JavaScript yang digunakan aplikasi
├── scripts/                # Utilitas pemeriksaan dan pengujian
├── tests/                  # Pengujian backend
├── docs/
│   ├── images/             # Screenshot aplikasi dan cuplikan video
│   ├── video/              # Video showcase MP4
│   ├── INSTALLATION.md
│   ├── USER_GUIDE.md
│   ├── BUILD.md
│   └── RELEASE_GUIDE.md
└── README.md
```

Kode sumber tidak menyertakan checkpoint `.pth` secara terpisah. Installer pada **GitHub Releases** menyertakan salinan model yang diperlukan aplikasi. Folder environment Python, hasil build, dan installer tidak disimpan sebagai file Git biasa.

## 📚 Dokumentasi

- 📖 [Panduan instalasi](docs/INSTALLATION.md)
- 🧭 [Panduan penggunaan](docs/USER_GUIDE.md)
- 🛠️ [Build aplikasi dari source](docs/BUILD.md)
- 📦 [Panduan membuat GitHub Release](docs/RELEASE_GUIDE.md)

---

<div align="center">

### Dibuat untuk demonstrasi dan penelitian

**CXR Pneumonia Comparison Demo** dirancang untuk membandingkan skenario MobileNetV2 dan memvisualisasikan Grad-CAM pada citra X-ray dada.

<sub>⚠️ Bukan perangkat diagnosis medis. Hasil prediksi dan Grad-CAM tidak boleh dijadikan dasar diagnosis atau tindakan klinis. Gunakan hanya citra yang tidak memuat identitas pasien dan diizinkan untuk digunakan.</sub>

</div>
