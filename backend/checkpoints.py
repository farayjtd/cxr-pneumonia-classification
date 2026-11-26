"""Pemetaan checkpoint berdasarkan 06_Comparison.ipynb, Cell 10.

Penanganan pickle: hanya gunakan torch.load(weights_only=True), jangan
memuat checkpoint arbitrer dari sumber tidak terpercaya.
"""
from pathlib import Path
from collections.abc import Mapping
import torch

MODEL_FILENAMES = {
    'S1': Path('s1_baseline') / 'best_model.pth',
    'S2': Path('s2_full_prep') / 'best_model.pth',
    'S3': Path('s3_amp') / 'best_model.pth',
    'S4': Path('s4_quantized') / 'best_model_fp16.pth',
}


def load_state_dict_safely(path):
    """Baca .pth ke CPU dengan safe weights loader, tanpa eksekusi pickle bebas."""
    obj = torch.load(str(path), map_location='cpu', weights_only=True)
    if not isinstance(obj, Mapping):
        raise TypeError(f'Isi checkpoint bukan mapping/dict: {type(obj).__name__}')
    state = obj['model_state'] if 'model_state' in obj else obj
    if not isinstance(state, Mapping):
        raise TypeError('Checkpoint model_state bukan mapping/dict')
    if not state or not all(isinstance(k, str) and torch.is_tensor(v) for k, v in state.items()):
        raise ValueError('Isi bukan state_dict tensor yang sesuai notebook; periksa struktur checkpoint')
    return obj, state
