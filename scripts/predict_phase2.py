"""Fase 2 — Prediksi satu citra CXR dengan keempat checkpoint S1–S4.

Mengikuti 06_Comparison.ipynb Cells 10–11:
- S1: Resize -> ToTensor -> ImageNet normalization, FP32.
- S2/S3: Resize -> AHS -> ToTensor -> ImageNet normalization, FP32.
- S4: Transform S2/S3, model FP16 dan input FP16 (CUDA).
- Sigmoid(logit) > 0.5 => Pneumonia, selainnya Normal.

Contoh:
  python scripts/predict_phase2.py --models-dir "D:\\Jupyter\\CXR_Pneumonia\\models" --test-dir "D:\\Jupyter\\Dataset\\Testing"
  python scripts/predict_phase2.py --models-dir "D:\\Jupyter\\CXR_Pneumonia\\models" --image "D:\\contoh.jpg"

Tidak mengubah checkpoint, tidak melatih model, dan tidak menyimpan citra.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import torch
from PIL import Image, UnidentifiedImageError

from backend.checkpoints import MODEL_FILENAMES, load_state_dict_safely
from backend.model import build_model
from backend.preprocessing import to_rgb, transform_s1, transform_s234

VALID_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}


def choose_image(args):
    if args.image:
        p = args.image
        if not p.is_file():
            raise FileNotFoundError(f'Citra tidak ditemukan: {p}')
        if p.suffix.lower() not in VALID_EXTENSIONS:
            raise ValueError(f'Format gambar tidak didukung: {p.suffix}')
        return p

    folder = args.test_dir
    if not folder.is_dir():
        raise FileNotFoundError(f'Folder testing tidak ditemukan: {folder}')
    # Pilih satu citra pertama sesuai urutan kelas dan nama file (ImageFolder).
    files = sorted(
        (p for p in folder.rglob('*') if p.is_file() and p.suffix.lower() in VALID_EXTENSIONS),
        key=lambda p: str(p.relative_to(folder)).lower()
    )
    if not files:
        raise FileNotFoundError(f'Tidak ada gambar JPG/PNG di {folder}')
    return files[0]


def predict_one(scenario, checkpoint_path, image, device):
    obj, state = load_state_dict_safely(checkpoint_path)
    model = build_model()
    model.load_state_dict(state, strict=True)
    del state, obj

    if scenario == 'S4':
        if device.type != 'cuda':
            raise RuntimeError('S4 FP16 membutuhkan CUDA untuk pengujian sesuai notebook. Jalankan dengan GPU NVIDIA.')
        model = model.half()
    model = model.to(device).eval()

    transformer = transform_s1 if scenario == 'S1' else transform_s234
    tensor = transformer(image).unsqueeze(0)
    if scenario == 'S4':
        tensor = tensor.half()
    tensor = tensor.to(device)

    with torch.inference_mode():
        logit = model(tensor)
        probability = torch.sigmoid(logit.float()).item()
    if not (0.0 <= probability <= 1.0):
        raise ValueError(f'Probabilitas di luar rentang [0,1]: {probability}')

    del model, tensor, logit
    if device.type == 'cuda':
        torch.cuda.empty_cache()
    # Notebook menggunakan > 0.5, bukan >= 0.5.
    return 'Pneumonia' if probability > 0.5 else 'Normal', probability


def main():
    parser = argparse.ArgumentParser(description='Fase 2: prediksi satu citra dengan S1–S4')
    parser.add_argument('--models-dir', required=True, type=Path, help='Folder induk s1_baseline, s2_full_prep, dst.')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--image', type=Path, help='Path satu berkas JPG/PNG')
    group.add_argument('--test-dir', type=Path, help='Folder data Testing; otomatis pilih satu citra pertama')
    parser.add_argument('--device', choices=['auto', 'cuda'], default='auto', help='Gunakan GPU NVIDIA jika tersedia')
    args = parser.parse_args()

    if not torch.cuda.is_available():
        print('GAGAL — PyTorch tidak mendeteksi CUDA. Aktifkan .venv GPU terlebih dahulu.', file=sys.stderr)
        return 2
    device = torch.device('cuda')
    print('=== Fase 2: Prediksi Komparasi S1–S4 ===')
    print(f'PyTorch : {torch.__version__}')
    print(f'GPU     : {torch.cuda.get_device_name(0)}')
    try:
        image_path = choose_image(args)
        with Image.open(image_path) as raw:
            image = to_rgb(raw)
            image.load()
        print(f'Citra   : {image_path}')
        print(f'Ukuran  : {image.size[0]} x {image.size[1]} (RGB, sebelum transform)')
        print('\nHasil prediksi (probabilitas = kelas Pneumonia):')
        print('Skenario   | Prediksi   | Probabilitas Pneumonia')
        print('-----------+------------+-----------------------')
        for scenario, relative_path in MODEL_FILENAMES.items():
            checkpoint_path = args.models_dir / relative_path
            if not checkpoint_path.is_file():
                raise FileNotFoundError(f'Checkpoint {scenario} tidak ditemukan: {checkpoint_path}')
            label, probability = predict_one(scenario, checkpoint_path, image, device)
            print(f'{scenario:<10} | {label:<10} | {probability * 100:>7.3f}%')
    except (FileNotFoundError, UnidentifiedImageError, OSError, ValueError, RuntimeError) as exc:
        print(f'GAGAL — {type(exc).__name__}: {exc}', file=sys.stderr)
        return 2
    print('\nSELESAI — prediksi empat skenario berhasil. Kesesuaian dengan notebook belum diverifikasi.')
    print('Catatan: Probabilitas Pneumonia adalah skor model, bukan kepastian diagnosis klinis.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
