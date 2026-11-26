"""Transform inferensi persis berdasarkan 06_Comparison.ipynb, Cell 10.

S1: resize -> ToTensor -> ImageNet normalization.
S2–S4: resize -> AHS -> ToTensor -> ImageNet normalization.
Tidak ada augmentasi acak selama inferensi / pengujian.
"""
import numpy as np
from PIL import Image
from torchvision import transforms

IMAGE_SIZE = 224
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


class AdaptiveHistogramStandardization:
    def __init__(self, p2=2, p98=98):
        self.p2 = p2
        self.p98 = p98

    def __call__(self, img):
        img_array = np.array(img, dtype=np.float32)
        p_low = np.percentile(img_array, self.p2)
        p_high = np.percentile(img_array, self.p98)
        if p_high - p_low < 1e-6:
            return img
        img_clip = np.clip(img_array, p_low, p_high)
        img_norm = (img_clip - p_low) / (p_high - p_low) * 255.0
        return Image.fromarray(img_norm.astype(np.uint8))


ahs = AdaptiveHistogramStandardization()

transform_s1 = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

transform_s234 = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    ahs,
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

# Akan dipakai kembali untuk Grad-CAM pada Fase 3.
viz_transform_s1 = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
])

viz_transform_s234 = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    ahs,
    transforms.ToTensor(),
])


def to_rgb(image):
    """Sama dengan ImageFolder loader yang memanggil .convert('RGB')."""
    if not isinstance(image, Image.Image):
        raise TypeError("Masukan harus objek PIL.Image.Image")
    return image.convert('RGB')
