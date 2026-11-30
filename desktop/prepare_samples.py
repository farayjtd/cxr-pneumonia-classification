"""Keep manually selected offline sample images across PyInstaller rebuilds.

Four files per category, always:
  dist/CXR Pneumonia Comparison Demo/samples/{normal,pneumonia}/contoh_01..04.png

When run with --backup, preserve the existing dist samples before PyInstaller
removes dist/. The preserved copies live in build/_cxr_selected_samples/, which
is ignored by Git. Ordinary invocation copies those saved examples back.

No reads from D:/Jupyter, no modification of original checkpoints or web files.
"""
from __future__ import annotations
import argparse
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
APP = 'CXR Pneumonia Comparison Demo'
OUT = ROOT / 'dist' / APP / 'samples'
SAVED = ROOT / 'build' / '_cxr_selected_samples'
KINDS = ('normal','pneumonia')
NAMES = tuple(f'contoh_{i:02d}.png' for i in range(1,5))


def validate_image(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError(f'Gambar contoh belum ada: {path}')
    with Image.open(path) as image:
        image.verify()


def backup() -> None:
    # Save only after validating BOTH categories; no partial backup.
    current = [OUT / kind / name for kind in KINDS for name in NAMES]
    if all(path.is_file() for path in current):
        for path in current:
            validate_image(path)
        for kind in KINDS:
            folder = SAVED / kind
            folder.mkdir(parents=True, exist_ok=True)
            for name in NAMES:
                shutil.copy2(OUT / kind / name, folder / name)
            for extra in folder.glob('contoh_*.png'):
                if extra.name not in NAMES:
                    extra.unlink()
        print('BACKUP OK: 4 Normal + 4 Pneumonia saved before rebuild.')
    elif all((SAVED / kind / name).is_file() for kind in KINDS for name in NAMES):
        print('Existing backup available. No changes needed.')
    else:
        raise RuntimeError(
            'Contoh manual belum lengkap. Siapkan contoh_01.png sampai contoh_04.png '
            'di dist/.../samples/normal dan samples/pneumonia SEBELUM rebuild. '
            'Gambar pilihan Anda tidak diambil otomatis dari D:/Jupyter.'
        )


def restore() -> None:
    for kind in KINDS:
        folder = OUT / kind
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob('contoh_*.png'):
            old.unlink()
        for name in NAMES:
            source = SAVED / kind / name
            validate_image(source)
            shutil.copy2(source, folder / name)
            print(f'[{kind}] {name} -> samples/{kind}/{name}')
    print('READY: 4 Normal + 4 Pneumonia (manual), no Jupyter access.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--backup', action='store_true')
    args = parser.parse_args()
    backup() if args.backup else restore()
