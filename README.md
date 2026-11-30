<div align="center">

# CXR Pneumonia Comparison Demo

**Aplikasi klasifikasi citra X-ray dada dan perbandingan empat skenario MobileNetV2**

Aplikasi Windows untuk membandingkan hasil klasifikasi **Normal** dan **Pneumonia** berdasarkan empat skenario MobileNetV2, dilengkapi visualisasi **Gradient-weighted Class Activation Mapping (Grad-CAM)**.

<p>
  <img alt="Windows 10 dan 11" src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0E7490?style=for-the-badge" />
  <img alt="NVIDIA CUDA" src="https://img.shields.io/badge/Akselerasi-NVIDIA%20CUDA-0E7490?style=for-the-badge" />
  <img alt="MobileNetV2" src="https://img.shields.io/badge/Model-MobileNetV2-0E7490?style=for-the-badge" />
  <img alt="Grad-CAM" src="https://img.shields.io/badge/Visualisasi-Grad--CAM-0E7490?style=for-the-badge" />
</p>

### [Unduh Installer Windows](https://github.com/farayjtd/cxr-pneumonia-classification/releases/latest)

[**Panduan Instalasi**](docs/INSTALLATION.md) · [**Panduan Penggunaan**](docs/USER_GUIDE.md) · [**Video Demonstrasi**](#video-demonstrasi)

<sub>Aplikasi dijalankan secara lokal pada komputer Windows dengan GPU NVIDIA yang kompatibel. Analisis dapat dilakukan tanpa koneksi internet setelah instalasi.</sub>

</div>

---

## Tentang Aplikasi

![Tampilan utama CXR Pneumonia Comparison Demo](docs/images/aplikasi-utama.jpg)

**CXR Pneumonia Comparison Demo** dikembangkan untuk mendemonstrasikan perbandingan empat skenario MobileNetV2 dalam klasifikasi citra X-ray dada. Pengguna dapat memilih citra dari komputer atau menggunakan contoh citra berlabel **Normal** dan **Pneumonia** yang tersedia di dalam aplikasi.

Seluruh skenario menganalisis citra yang sama sehingga hasil prediksi dan visualisasi Grad-CAM dapat diamati secara berdampingan. Aplikasi ini ditujukan untuk **demonstrasi penelitian**, bukan penggunaan klinis.

### Fitur Utama

- **Perbandingan empat skenario:** S1 (Baseline), S2 (Full Preprocessing), S3 (AMP), dan S4 (FP16 Conversion).
- **Klasifikasi dua kelas:** menampilkan prediksi Normal atau Pneumonia beserta skor kelas yang diprediksi.
- **Visualisasi Grad-CAM:** menyajikan peta perhatian masing-masing model pada citra X-ray dada.
- **Alur prapemrosesan:** menampilkan tahapan Resize dan Adaptive Histogram Stretching (AHS) sesuai skenario.
- **Pilihan citra:** mendukung citra milik pengguna dan galeri contoh yang tersedia secara lokal.
- **Pengoperasian luring:** inferensi dilakukan pada komputer pengguna menggunakan GPU NVIDIA yang kompatibel dengan CUDA.

## Video Demonstrasi

<div align="center">
  <a href="https://youtu.be/S8AG6DbwZ3o">
    <img src="docs/images/video-preview.jpg" width="920" alt="Pratinjau video demonstrasi CXR Pneumonia Comparison Demo di YouTube" />
  </a>
  <p><strong><a href="https://youtu.be/S8AG6DbwZ3o">Tonton Video Demonstrasi di YouTube</a></strong></p>
</div>

Video memperlihatkan penggunaan aplikasi mulai dari pemilihan citra, tahapan prapemrosesan, perbandingan hasil klasifikasi S1–S4, hingga visualisasi Grad-CAM. Materi video menggunakan rekaman aplikasi yang dijalankan pada Windows.

## Pratinjau Aplikasi

<table>
  <tr>
    <td width="50%" align="center"><strong>Pemilihan Citra Contoh</strong><br/><br/><img src="docs/images/pilih-contoh.jpg" alt="Galeri contoh citra Normal dan Pneumonia" /></td>
    <td width="50%" align="center"><strong>Hasil Klasifikasi Normal</strong><br/><br/><img src="docs/images/hasil-normal.jpg" alt="Perbandingan hasil Normal pada empat skenario MobileNetV2" /></td>
  </tr>
</table>

**Hasil Klasifikasi Pneumonia dan Visualisasi Grad-CAM**

![Perbandingan hasil Pneumonia dan Grad-CAM pada empat skenario](docs/images/hasil-pneumonia-gradcam.jpg)

<sub>Cuplikan layar berasal dari aplikasi yang dijalankan. Skor model merupakan keluaran klasifikasi dan tidak menunjukkan tingkat kepastian diagnosis medis.</sub>

## Metode dan Skenario Model

| Skenario | Konfigurasi | Presisi inferensi |
| :--- | :--- | :--- |
| **S1 — Baseline** | Resize 224 × 224 dan normalisasi ImageNet, tanpa AHS | FP32 |
| **S2 — Full Preprocessing** | Resize, Adaptive Histogram Stretching (AHS), dan normalisasi ImageNet | FP32 |
| **S3 — AMP** | Prapemrosesan seperti S2 dengan *Automatic Mixed Precision* (AMP) pada tahap pelatihan | FP32 |
| **S4 — FP16 Conversion** | Model dilatih secara terpisah menggunakan AMP; bobot dikonversi menjadi FP16 setelah pelatihan | FP16 (CUDA) |

Skenario S2–S4 menggunakan augmentasi data pada tahap pelatihan. Augmentasi acak tidak diterapkan ketika aplikasi melakukan inferensi. Visualisasi Grad-CAM dihitung berdasarkan *logit* kelas Pneumonia.

## Unduh dan Instalasi

**[Unduh versi terbaru melalui GitHub Releases](https://github.com/farayjtd/cxr-pneumonia-classification/releases/latest)**

1. Buka halaman **GitHub Releases** melalui tautan di atas.
2. Unduh berkas `CXR_Pneumonia_Comparison_Demo_Setup.exe` pada bagian **Assets**.
3. Jalankan installer dan ikuti petunjuk instalasi Windows hingga selesai.
4. Jalankan **CXR Pneumonia Comparison Demo** melalui Start Menu atau pintasan desktop.

> **Catatan:** Installer berukuran besar karena menyertakan pustaka PyTorch, komponen CUDA, dan model yang diperlukan aplikasi. Gunakan berkas installer yang tersedia melalui halaman rilis resmi repository ini.

### Persyaratan Sistem

| Komponen | Persyaratan atau keterangan |
| :--- | :--- |
| **Sistem operasi** | Windows 10/11 64-bit |
| **GPU** | NVIDIA yang kompatibel dengan CUDA dan versi PyTorch pada paket aplikasi |
| **Driver** | Driver NVIDIA yang mendukung runtime CUDA aplikasi |
| **Memori GPU** | Telah diuji pada NVIDIA GeForce RTX 3050 Laptop GPU dengan VRAM 4 GB; GPU lain memerlukan verifikasi kompatibilitas |
| **Komponen antarmuka** | Microsoft Edge WebView2 Runtime |
| **Koneksi internet** | Tidak diperlukan untuk analisis lokal setelah instalasi |

## Panduan Penggunaan

1. Jalankan aplikasi dan pilih area pemilihan citra.
2. Pilih contoh citra melalui kategori **Normal** atau **Pneumonia**, atau gunakan citra dari komputer melalui pemilih berkas atau fitur seret dan lepas (*drag-and-drop*).
3. Pilih tombol **Analisis empat skenario**.
4. Amati tahap Resize dan AHS, kemudian bandingkan hasil klasifikasi S1–S4.
5. Tinjau skor prediksi dan visualisasi Grad-CAM pada setiap skenario.

Format citra yang didukung: **JPG, PNG, dan WEBP**, dengan ukuran berkas maksimal **10 MB**.

Panduan terperinci tersedia pada [Panduan Instalasi](docs/INSTALLATION.md) dan [Panduan Penggunaan](docs/USER_GUIDE.md).

## Struktur Repository

```text
cxr-pneumonia-classification/
├── backend/                # API lokal, inferensi MobileNetV2, prapemrosesan, dan Grad-CAM
├── desktop/                # Peluncur aplikasi, galeri citra, konfigurasi build, dan installer
├── frontend/               # Antarmuka HTML, CSS, dan JavaScript
├── scripts/                # Utilitas pemeriksaan dan pengujian
├── tests/                  # Pengujian backend
├── docs/
│   ├── images/             # Cuplikan layar aplikasi dan pratinjau video
│   ├── INSTALLATION.md
│   ├── USER_GUIDE.md
│   ├── BUILD.md
│   └── RELEASE_GUIDE.md
└── README.md
```

Checkpoint model `.pth` tidak didistribusikan sebagai berkas terpisah di source code. Installer yang tersedia pada **GitHub Releases** telah menyertakan salinan model yang digunakan aplikasi. Lingkungan Python, hasil kompilasi, dan installer tidak disimpan sebagai berkas Git biasa.

## Dokumentasi

- [Panduan Instalasi](docs/INSTALLATION.md)
- [Panduan Penggunaan](docs/USER_GUIDE.md)
- [Panduan Build Aplikasi](docs/BUILD.md)
- [Panduan Publikasi GitHub Release](docs/RELEASE_GUIDE.md)

---

<div align="center">

### Tujuan Pengembangan

**CXR Pneumonia Comparison Demo** merupakan perangkat demonstrasi penelitian untuk membandingkan konfigurasi MobileNetV2 dan menyajikan visualisasi Grad-CAM pada klasifikasi citra X-ray dada.

<sub><strong>Pernyataan penggunaan:</strong> Aplikasi ini bukan perangkat diagnosis medis. Hasil klasifikasi dan Grad-CAM tidak dapat digunakan sebagai dasar diagnosis atau keputusan klinis. Gunakan hanya citra yang tidak memuat identitas pasien dan memiliki izin penggunaan yang sesuai.</sub>

</div>
