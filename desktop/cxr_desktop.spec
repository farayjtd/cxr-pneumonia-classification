# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller Windows onedir spec; execute from the repository root.

Spec intentionally EXCLUDES .pth checkpoints. The Windows build script copies
private checkpoint copies as external files into dist/.../models afterwards.
"""
from pathlib import Path
import importlib.util
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

ROOT = Path(SPECPATH).resolve().parent
APP = "CXR Pneumonia Comparison Demo"

# Resolve the native Windows operator directly from the same Python package
# used by the working local website. PyInstaller's collect_dynamic_libs()
# can omit package-root .pyd files, so don't rely on its discovery for _C.pyd.
vision_spec = importlib.util.find_spec("torchvision")
if vision_spec is None or vision_spec.origin is None:
    raise RuntimeError("torchvision tidak ditemukan pada Python yang dipilih.")

vision_dir = Path(vision_spec.origin).resolve().parent
native_ops = sorted(vision_dir.glob("_C*.pyd"))
if not native_ops:
    raise RuntimeError(
        "Operator native torchvision tidak ditemukan di folder paket: "
        f"{vision_dir}. Periksa isi folder tersebut; jangan instal ulang PyTorch "
        "sebelum diketahui masalahnya."
    )

# The destination is relative to PyInstaller's _internal directory.
# _C.pyd must be located at _internal/torchvision/_C.pyd when frozen.
vision_binaries = collect_dynamic_libs("torchvision")
existing_sources = {Path(source).resolve() for source, _ in vision_binaries}
for native in native_ops:
    if native.resolve() not in existing_sources:
        vision_binaries.append((str(native), "torchvision"))
    print(f"Included native torchvision op: {native}")

a = Analysis(
    [str(ROOT / "desktop" / "desktop_app.py")],
    pathex=[str(ROOT)],
    binaries=(collect_dynamic_libs("torch") + vision_binaries),
    datas=(
        [(str(ROOT / "frontend"), "frontend")]
        + collect_data_files("torchvision")
        + collect_data_files("webview")
    ),
    hiddenimports=[
        "clr",                 # pythonnet / pywebview on Windows
        "pythonnet",
        "webview.platforms.winforms",
        "webview.platforms.edgechromium",
        "uvicorn.loops.asyncio",
        "uvicorn.protocols.http.h11_impl",
        "uvicorn.lifespan.off",
        "multipart.multipart",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PyQt5", "PyQt6", "PySide2", "PySide6",
        "tkinter", "IPython", "notebook", "jupyterlab",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
)
coll = COLLECT(
    exe, a.binaries, a.datas,
    strip=False, upx=False, name=APP,
)
