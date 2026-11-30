CXR Desktop UI - Hapus Panel Duplikat + 4 Contoh per Kategori
=============================================================

Yang berubah HANYA desktop:
- Panel "Buka contoh gambar" di kolom kanan dihapus.
- Area "Tarik gambar ke sini" menampilkan petunjuk jelas:
  "Belum punya gambar? Klik untuk pilih contoh Normal atau Pneumonia".
- Klik area utama membuka popup yang sama (tab Normal/Pneumonia).
- Maksimal 4 contoh Normal dan 4 Pneumonia tampil di galeri.
- Drag-and-drop gambar sendiri dan pemilihan via popup tetap berjalan.
- Selama rebuild, 4+4 gambar contoh dari dist dicadangkan ke
  build/_cxr_selected_samples/ lalu dikembalikan otomatis.
- TIDAK lagi mengambil foto otomatis dari D:/Jupyter.
- frontend/, backend/ dan web Vercel TIDAK berubah.

CARA MEMASANG
1. Pastikan folder dist punya 4 gambar tiap kategori:
   dist/CXR Pneumonia Comparison Demo/samples/normal/contoh_01.png ... contoh_04.png
   dist/CXR Pneumonia Comparison Demo/samples/pneumonia/contoh_01.png ... contoh_04.png
   Jika ada contoh_05.png, abaikan/hapus. Tidak ikut hasil rebuild.
2. Tutup .exe lama.
3. Ekstrak ZIP patch ini ke D:/Projects/cxr-pneumonia-comparison-demo/
   dan Replace file dalam desktop/ saja.
4. Buka CMD di root proyek dan jalankan:
   desktop\rebuild_test_only.bat
   Tunggu Preflight PASSED.
5. Buka dist/CXR Pneumonia Comparison Demo/CXR Pneumonia Comparison Demo.exe.
   Cek popup, 4 gambar/tab, prediksi dan Grad-CAM.
6. Kalau sudah aman, baru buat installer:
   desktop\build_installer_from_dist.bat

PERHATIAN: Backup gambar hanya dijalankan kalau 4+4 file yang sudah ada
bernama contoh_01.png sampai contoh_04.png. Jangan sekadar mengganti
nama ekstensi JPG menjadi PNG. Gunakan PNG yang benar.
Jangan hapus folder build/_cxr_selected_samples/ jika ingin menyimpan
pilihan contoh untuk build selanjutnya. Folder build/ sudah di-ignore Git.
