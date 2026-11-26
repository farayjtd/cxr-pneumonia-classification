"""Grad-CAM untuk MobileNetV2 S1-S4, berdasar 06_Comparison.ipynb Cell 13.

Penting: logit Pneumonia dipakai untuk semua kasus, termasuk hasil prediksi Normal.
Tidak menyimpan atau mengubah bobot model; semua hook dilepas setelah penggunaan.
"""

import numpy as np
from PIL import Image
import torch
import torch.nn.functional as F
from torchvision import transforms

from .preprocessing import IMAGE_SIZE, IMAGENET_MEAN, IMAGENET_STD


class GradCAM:
    """Grad-CAM pada model.features[-1], mengikuti notebook komparasi."""

    def __init__(self, model, fp16=False):
        self.model = model
        self.fp16 = fp16
        self.activations = None
        self.gradients = None
        self._handles = [
            model.features[-1].register_forward_hook(self._save_activation),
            model.features[-1].register_full_backward_hook(self._save_gradient),
        ]
        self._normalize = transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD)

    def _save_activation(self, module, inputs, output):
        self.activations = output.detach().float()

    def _save_gradient(self, module, grad_inputs, grad_outputs):
        self.gradients = grad_outputs[0].detach().float()

    def generate(self, image_tensor, device):
        """Terima tensor visualisasi CHW [0,1]; kembalikan CAM [224,224] dan p(Pneumonia)."""
        self.model.eval()
        self.activations = None
        self.gradients = None
        inp = self._normalize(image_tensor).unsqueeze(0).to(device)
        if self.fp16:
            if device.type != 'cuda':
                raise RuntimeError('Grad-CAM S4 FP16 membutuhkan CUDA seperti pada notebook.')
            inp = inp.half()
        inp.requires_grad_(True)

        with torch.enable_grad():
            self.model.zero_grad(set_to_none=True)
            out = self.model(inp)
            # Positif logit Pneumonia, termasuk saat kelas prediksi adalah Normal.
            out.float().backward()

        if self.activations is None or self.gradients is None:
            raise RuntimeError('Grad-CAM hook tidak menghasilkan aktivasi/gradien.')

        weights = self.gradients.mean(dim=(2, 3), keepdim=True)
        cam = F.relu((weights * self.activations).sum(dim=1, keepdim=True))
        cam = F.interpolate(cam, size=(IMAGE_SIZE, IMAGE_SIZE),
                            mode='bilinear', align_corners=False)
        cam = cam.squeeze().cpu().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)
        prob = torch.sigmoid(out.float()).item()
        return cam, prob

    def close(self):
        for h in self._handles:
            h.remove()
        self._handles.clear()


def jet_palette():
    """Palette 256 warna setara titik kontrol colormap 'jet' Matplotlib."""
    x = np.linspace(0.0, 1.0, 256)
    red = np.interp(x, [0.00, 0.35, 0.66, 0.89, 1.00], [0, 0, 1, 1, 0.5])
    green = np.interp(x, [0.00, 0.125, 0.375, 0.64, 0.91, 1.00], [0, 0, 1, 1, 0, 0])
    blue = np.interp(x, [0.00, 0.11, 0.34, 0.65, 1.00], [0.5, 1, 1, 0, 0])
    return np.stack([red, green, blue], axis=-1)


_PALETTE = jet_palette()


def render_visual_and_overlay(image_tensor, cam, alpha=0.4):
    """Hasilkan PIL RGB sebelum overlay dan setelah overlay Jet alpha=0.4."""
    visual = np.clip(image_tensor.permute(1, 2, 0).detach().cpu().numpy(), 0, 1)
    index = np.minimum((np.clip(cam, 0, 1) * 256).astype(np.int32), 255)
    heatmap = _PALETTE[index]
    overlay = np.clip((1.0 - alpha) * visual + alpha * heatmap, 0, 1)
    return (
        Image.fromarray(np.round(visual * 255).astype('uint8'), mode='RGB'),
        Image.fromarray(np.round(overlay * 255).astype('uint8'), mode='RGB'),
    )
