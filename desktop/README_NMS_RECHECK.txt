CXR Desktop - Torchvision NMS diagnostic fix
===========================================

Log 2026-11-29 19:05 / 19:13 menunjukkan "CUDA ready" sebelum error
terjadi saat memuat backend/main.py. Artinya EXE yang dicoba masih
memakai launcher lama; perubahan desktop_app.py tidak otomatis masuk ke
EXE ketika hanya file _C.pyd disalin ke dist.

Patch ini:
- desktop_app.py: pada startup frozen mendeteksi ekstensi _C.pyd / _C_stable.pyd,
  menyiapkan pencarian DLL torch/lib, memuat operator native sebelum import
  torchvision, dan mencatat error DLL ASLI pada desktop.log jika gagal.
- cxr_desktop.spec: pengemasan operator .pyd dan DLL (dari patch sebelumnya).
- rebuild_test_only.bat: rebuild .exe di dist, lalu uji preflight TANPA
  kompilasi ulang Inno Setup. Model checkpoint hanya DISALIN.

Cara uji (CMD VS Code di akar proyek):
    desktop\rebuild_test_only.bat

Jika "Preflight PASSED", buka:
    dist\CXR Pneumonia Comparison Demo\CXR Pneumonia Comparison Demo.exe

Jangan buka dari Start Menu selama pengujian: Start Menu masih mengarah ke
versi hasil installer lama. Jangan build Setup.exe sebelum prediksi S1-S4
serta Grad-CAM berfungsi dalam dist.

Jika tes gagal, kirim traceback terbaru dari:
    %LOCALAPPDATA%\CXR Pneumonia Comparison Demo\logs\desktop.log

Tidak perlu mengganti backend, frontend, model, CUDA, atau notebook Jupyter.
Pengujian DLL asli hanya dapat dilakukan di Windows Anda.
