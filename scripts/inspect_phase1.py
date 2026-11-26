"""Audit Fase 1: arsitektur, transform, dan kecocokan empat .pth.

Pemanggilan:
  python scripts/inspect_phase1.py --architecture-only
  python scripts/inspect_phase1.py
  python scripts/inspect_phase1.py --models-dir "D:/Jupyter/CXR_Pneumonia/models"

Tidak melakukan pelatihan, tidak menyimpan checkpoint, tidak memodifikasi bobot.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import torch
from PIL import Image
import numpy as np
import torchvision

from backend.model import build_model, count_parameters, EXPECTED_PARAMETERS, IMAGE_SIZE
from backend.preprocessing import transform_s1, transform_s234, to_rgb
from backend.checkpoints import MODEL_FILENAMES, load_state_dict_safely


def check_architecture():
    m = build_model().eval()
    n = count_parameters(m)
    print(f'  Parameter model : {n:,} (target: {EXPECTED_PARAMETERS:,})')
    if n != EXPECTED_PARAMETERS:
        raise AssertionError('Jumlah parameter berbeda dari skripsi / model notebook')
    assert m.classifier[-1].out_features == 1
    assert m.features[-1] is not None
    # Periksa transform memakai citra RGB agar masukan empat skenario valid.
    gradient = np.tile(np.arange(0, 255, 1, dtype=np.uint8), (224, 1))
    gradient = Image.fromarray(gradient, 'L')
    rgb = to_rgb(gradient)
    x1 = transform_s1(rgb)
    x234 = transform_s234(rgb)
    assert x1.shape == x234.shape == (3, IMAGE_SIZE, IMAGE_SIZE)
    assert x1.isfinite().all() and x234.isfinite().all()
    print('  Tensor S1, S2-S4 : (3, 224, 224)')
    print('  AHS + normalisasi: OK (pemeriksaan sintetik, bukan citra uji)')
    return m


def check_checkpoints(models_dir):
    all_ok = True
    for name, rel_path in MODEL_FILENAMES.items():
        path = models_dir / rel_path
        print(f'\n  [{name}] {path}')
        if not path.is_file():
            print('     BELUM ADA FILE — salin dari folder model penelitian')
            all_ok = False
            continue
        print(f'     Ukuran file : {path.stat().st_size / (1024**2):.2f} MiB')
        try:
            obj, state = load_state_dict_safely(path)
            keys = list(obj.keys())
            if 'model_state' in obj:
                print('     Format      : checkpoint dengan kunci model_state')
                print('     Metadata    : ' + ', '.join(map(str, keys[:10])))
            else:
                print('     Format      : state_dict langsung')
            dtypes = sorted({str(v.dtype) for v in state.values()})
            print('     Dtype bobot : ' + ', '.join(dtypes))
            m = build_model()
            m.load_state_dict(state, strict=True)
            print('     Arsitektur  : COCOK (strict=True)')
            # Perbandingan jumlah layer state_dict dan nilai numerik dasar.
            print(f'     Jumlah tensor: {len(state)}')
            if not all(torch.isfinite(v).all().item() for v in state.values() if v.is_floating_point()):
                raise ValueError('Ditemukan NaN / Inf pada bobot')
            print('     NaN / Inf   : tidak ditemukan')
            if name == 'S4':
                floating = {str(v.dtype) for v in state.values() if v.is_floating_point()}
                if 'torch.float16' in floating:
                    print('     S4 FP16     : bobot tersimpan mengandung FP16')
                else:
                    print('     S4 FP16     : file mungkin FP32, notebook akan .half() saat inferensi')
            del m, state, obj
        except Exception as exc:
            all_ok = False
            print(f'     GAGAL       : {type(exc).__name__}: {exc}')
            print('     Periksa file dan versi PyTorch. Jangan aktifkan unpickling berbahaya.')
    return all_ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--architecture-only', action='store_true', help='audit kode tanpa berkas .pth')
    ap.add_argument('--models-dir', type=Path, default=ROOT / 'backend' / 'models', help='lokasi folder induk S1–S4')
    args = ap.parse_args()
    print('=== CXR Comparison — Audit Fase 1 ===')
    print(f'Python       : {sys.version.split()[0]}')
    print(f'PyTorch      : {torch.__version__}')
    print(f'Torchvision  : {torchvision.__version__}')
    print(f'CUDA tersedia: {torch.cuda.is_available()}')
    if torch.cuda.is_available():
        print(f'GPU          : {torch.cuda.get_device_name(0)}')
    print('\n[1] Verifikasi arsitektur dan prapemrosesan')
    check_architecture()
    if args.architecture_only:
        print('\nSELESAI — audit kode sukses; file .pth belum diuji.')
        return 0
    print('\n[2] Verifikasi checkpoint asli')
    ok = check_checkpoints(args.models_dir)
    if not ok:
        print('\nBELUM SELESAI — ada checkpoint yang belum tersedia / gagal diverifikasi.')
        return 2
    print('\nLULUS — keempat checkpoint cocok dengan arsitektur (strict=True).')
    print('Catatan: kesetaraan probabilitas dan Grad-CAM baru diuji di Fase 2–3/6.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
