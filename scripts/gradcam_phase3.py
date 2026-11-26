"""Fase 3: jalankan Grad-CAM dari SATU citra untuk empat model S1-S4.

File penelitian asli tidak disentuh: checkpoint dibaca (read-only) dari
backend/models, citra dibaca, hasil PNG hanya disimpan di outputs/gradcam.

Contoh penggunaan (CMD Windows, dari akar proyek):
  python scripts/gradcam_phase3.py --image "D:\\Jupyter\\Dataset\\Testing\\pneumonia\\pneumonia-5105.jpg"

Tidak memerlukan matplotlib/cv2. Untuk menjaga hasil dekat notebook:
- Grad-CAM menggunakan layer features[-1], gradien logit kelas Pneumonia.
- Per skenario menggunakan transform visualisasi yang sama dengan notebook.
- Warna heatmap 'jet' (palette setara titik kontrol) dan transparansi alpha 0.4.
"""

import argparse
from pathlib import Path
import sys
import gc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import torch
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

from backend.checkpoints import MODEL_FILENAMES, load_state_dict_safely
from backend.model import build_model
from backend.preprocessing import to_rgb, viz_transform_s1, viz_transform_s234
from backend.gradcam import GradCAM, render_visual_and_overlay


SCENARIO_NAMES = {
    'S1': 'Baseline (FP32)',
    'S2': 'Full Preprocessing (FP32)',
    'S3': 'AMP (FP32)',
    'S4': 'FP16 (FP16)',
}


def font(size):
    # Windows, Linux, atau fallback bawaan PIL. Tidak mengunduh font.
    for path in ('C:/Windows/Fonts/arial.ttf',
                 '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_comparison(panels, path):
    """4 kolom x 2 baris: citra prapemrosesan + overlay Grad-CAM."""
    w, h = 224, 224
    margin, gap, title_h, row_label_h, footer_h = 18, 12, 68, 27, 45
    canvas_w = 2 * margin + 4 * w + 3 * gap
    canvas_h = 2 * margin + title_h + 2 * (row_label_h + h) + footer_h
    canvas = Image.new('RGB', (canvas_w, canvas_h), (250, 251, 253))
    draw = ImageDraw.Draw(canvas)
    bold_font = font(14)
    normal_font = font(12)
    draw.text((margin, 12), 'CXR Grad-CAM - Perbandingan S1-S4',
              fill=(25, 36, 55), font=font(21))
    draw.text((margin, 44), 'Skor adalah probabilitas Pneumonia; tidak untuk diagnosis klinis',
              fill=(85, 95, 110), font=normal_font)
    row_start = margin + title_h
    for column, (scenario, prediction, probability, visual, overlay) in enumerate(panels):
        x = margin + column * (w + gap)
        y1 = row_start
        draw.text((x, y1), f'{scenario}: {SCENARIO_NAMES[scenario]}',
                  fill=(25, 36, 55), font=bold_font)
        draw.text((x, y1 + 16), f'{prediction} | P(Pneumonia) {probability*100:.3f}%',
                  fill=(70, 80, 90), font=normal_font)
        # Header occupies 27 px; predictions line may be a few px below due to font.
        canvas.paste(visual, (x, y1 + row_label_h + 10))
        y2 = y1 + row_label_h + 10 + h + 7
        draw.text((x, y2), 'Grad-CAM overlay (alpha = 0.4)',
                  fill=(50, 60, 75), font=normal_font)
        canvas.paste(overlay, (x, y2 + row_label_h - 4))
    # Derive enough canvas space for both images and labels (avoid clipping).
    # Image dimensions are fixed to original notebook 224x224.
    bottom = row_start + row_label_h + 10 + h + 7 + row_label_h - 4 + h
    if bottom > canvas.height:
        raise RuntimeError('Internal: ukuran kanvas Grad-CAM tidak cukup.')
    canvas.save(path)


def main():
    parser = argparse.ArgumentParser(description='Fase 3: Grad-CAM empat model, satu gambar')
    parser.add_argument('--image', type=Path, required=True, help='Berkas citra JPG/JPEG/PNG')
    parser.add_argument('--models-dir', type=Path, default=Path('backend/models'),
                        help='Default: backend/models (SALINAN, bukan folder Jupyter)')
    parser.add_argument('--output-dir', type=Path, default=Path('outputs/gradcam'),
                        help='Default: outputs/gradcam; folder baru khusus hasil web')
    args = parser.parse_args()

    if not torch.cuda.is_available():
        print('GAGAL: CUDA tidak aktif pada .venv. S4 FP16 membutuhkan GPU.', file=sys.stderr)
        return 2
    if not args.image.is_file():
        print(f'GAGAL: file citra tidak ditemukan: {args.image}', file=sys.stderr)
        return 2
    if args.image.suffix.lower() not in {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}:
        print(f'GAGAL: ekstensi citra tidak didukung: {args.image.suffix}', file=sys.stderr)
        return 2
    model_paths = {name: args.models_dir / rel for name, rel in MODEL_FILENAMES.items()}
    missing = [str(path) for path in model_paths.values() if not path.is_file()]
    if missing:
        print('GAGAL: checkpoint salinan belum lengkap:\n' + '\n'.join(missing), file=sys.stderr)
        return 2

    try:
        with Image.open(args.image) as im:
            image = to_rgb(im)
            image.load()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        print(f'GAGAL: citra tidak bisa dibaca ({exc})', file=sys.stderr)
        return 2

    device = torch.device('cuda')
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print('=== Fase 3: Grad-CAM Komparasi S1-S4 ===')
    print(f'GPU    : {torch.cuda.get_device_name(0)}')
    print(f'Model  : {args.models_dir.resolve()} (salinan)')
    print(f'Citra  : {args.image} ({image.width}x{image.height})')
    print(f'Output : {args.output_dir.resolve()}')

    panels = []
    for scenario, checkpoint_path in model_paths.items():
        model = None
        gc_hook = None
        try:
            _, state = load_state_dict_safely(checkpoint_path)
            model = build_model()
            model.load_state_dict(state, strict=True)
            del state
            if scenario == 'S4':
                model = model.half()
            model = model.to(device).eval()
            transform = viz_transform_s1 if scenario == 'S1' else viz_transform_s234
            image_tensor = transform(image)
            gc_hook = GradCAM(model, fp16=(scenario == 'S4'))
            cam, probability = gc_hook.generate(image_tensor, device)
            visual, overlay = render_visual_and_overlay(image_tensor, cam, alpha=0.4)
            prediction = 'Pneumonia' if probability > 0.5 else 'Normal'
            visual.save(args.output_dir / f'{scenario.lower()}_input.png')
            overlay.save(args.output_dir / f'{scenario.lower()}_gradcam.png')
            panels.append((scenario, prediction, probability, visual, overlay))
            print(f'  {scenario}: {prediction:<10} | P(Pneumonia): {probability*100:7.3f}% | Grad-CAM: OK')
        except Exception as exc:
            print(f'GAGAL pada {scenario}: {type(exc).__name__}: {exc}', file=sys.stderr)
            return 2
        finally:
            if gc_hook is not None:
                gc_hook.close()
            del gc_hook, model
            gc.collect()
            torch.cuda.empty_cache()

    out = args.output_dir / 'gradcam_comparison.png'
    make_comparison(panels, out)
    print(f'\nSELESAI — 4 visualisasi dan 1 gambar perbandingan: {out}')
    print('Catatan: belum diverifikasi kesetaraan peta dengan Jupyter; notebook utama tidak dijalankan.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
