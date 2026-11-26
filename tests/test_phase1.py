"""Tes otomatis fase 1, tidak memerlukan checkpoint asli."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from backend.model import build_model, count_parameters, EXPECTED_PARAMETERS
from backend.preprocessing import transform_s1, transform_s234, to_rgb
from backend.checkpoints import load_state_dict_safely


class TestPhase1(unittest.TestCase):
    def test_architecture(self):
        m = build_model()
        self.assertEqual(count_parameters(m), EXPECTED_PARAMETERS)
        self.assertEqual(m.classifier[-1].out_features, 1)

    def test_transforms(self):
        arr = np.arange(224 * 224, dtype=np.uint32).reshape(224, 224) % 256
        rgb = to_rgb(Image.fromarray(arr.astype(np.uint8), mode='L'))
        self.assertEqual(tuple(transform_s1(rgb).shape), (3, 224, 224))
        self.assertEqual(tuple(transform_s234(rgb).shape), (3, 224, 224))

    def test_checkpoint_loading_formats(self):
        m = build_model()
        state = m.state_dict()
        with tempfile.TemporaryDirectory() as tmp:
            for i, payload in enumerate([state, {'model_state': state, 'epoch': 4}]):
                f = Path(tmp) / f'synthetic_{i}.pth'
                torch.save(payload, f)
                _, restored = load_state_dict_safely(f)
                build_model().load_state_dict(restored, strict=True)


if __name__ == '__main__':
    unittest.main()
