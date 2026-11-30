CXR Pneumonia Comparison Demo — PERBAIKAN TORCHVISION NMS
=========================================================

Masalah: setelah installer berhasil dikompilasi, aplikasi menampilkan
"operator torchvision::nms does not exist".

Dugaan utama: ekstensi native torchvision/_C.pyd tidak terkumpul oleh
PyInstaller. File .pyd tidak termasuk pola default collect_dynamic_libs.

PERIKSA CEPAT TANPA REBUILD (yang direkomendasikan pertama):
1. Ekstrak patch ini ke D:\Projects\cxr-pneumonia-comparison-demo\
   dan pilih Replace untuk tiga file desktop yang berubah.
2. Tutup aplikasi desktop yang sedang berjalan.
3. Di folder proyek, jalankan: desktop\quick_fix_nms.bat
4. Buka file aplikasi dari dist, BUKAN aplikasi yang telah di-install:
   dist\CXR Pneumonia Comparison Demo\CXR Pneumonia Comparison Demo.exe
5. Jika berhasil dibuka dan prediksi berjalan, gunakan:
   desktop\build_windows.bat
   agar Setup.exe baru menyertakan operator native tersebut.
6. Jalankan Setup.exe BARU untuk memperbarui aplikasi terpasang.

Skrip quick_fix_nms.bat hanya menyalin ekstensi dari environment Python
CUDA lokal ke dist. Tidak menyentuh backend website atau checkpoint.

Perbaikan permanen di spec: menyertakan *.pyd pada koleksi binary
vision. Skrip build akan membatalkan proses jika _C.pyd tidak ditemukan,
dan menjalankan preflight frozen app sebelum membangun installer.

Catatan: Ini memperbaiki penyebab yang paling mungkin. Jika muncul error
DLL lain atau NMS masih gagal, kirim desktop.log dan output quick fix
untuk diperiksa. Belum teruji langsung pada Windows/GPU user.
