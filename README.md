<div align="center">

# CXR Pneumonia Comparison Demo

**One X-ray. Four MobileNetV2 scenarios. Clear visual comparisons.**

A Windows application for comparing Normal/Pneumonia predictions and Grad-CAM visualizations across four MobileNetV2 scenarios.

![Windows](https://img.shields.io/badge/Platform-Windows%2010%2F11-126782?style=flat-square)
![NVIDIA CUDA](https://img.shields.io/badge/Acceleration-NVIDIA%20CUDA-126782?style=flat-square)
![MobileNetV2](https://img.shields.io/badge/Model-MobileNetV2-126782?style=flat-square)
![Grad-CAM](https://img.shields.io/badge/Explainability-Grad--CAM-126782?style=flat-square)

### [⬇️ Download Windows Installer](https://github.com/farayjtd/cxr-pneumonia-classification/releases/latest)

**Install once · Run locally · No internet required for analysis**

<sub>The download link will work after the first GitHub Release is published.</sub>

</div>

![CXR Pneumonia Comparison Demo — main screen](docs/images/aplikasi-utama.jpg)

---

## At a glance

- **4 scenarios, 1 input:** view results from S1, S2, S3, and S4 side by side.
- **Normal / Pneumonia:** a prediction label and model score for each scenario.
- **Grad-CAM:** visualize the image regions contributing to the Pneumonia logit.
- **Visual preprocessing:** compare the original image, Resize, and AHS stages.
- **Built-in examples:** choose from Normal and Pneumonia image samples; you can also select or drag in your own CXR image.
- **GPU inference:** optimized for compatible NVIDIA CUDA hardware, including an FP16 model in S4.
- **Offline use:** model inference runs on the computer after installation.

## Application preview

<table>
  <tr>
    <td width="50%"><strong>Choose an image</strong><br/><img src="docs/images/pilih-contoh.jpg" alt="Normal/Pneumonia sample picker" /></td>
    <td width="50%"><strong>Normal result</strong><br/><img src="docs/images/hasil-normal.jpg" alt="Four MobileNetV2 predictions for a Normal X-ray" /></td>
  </tr>
</table>

**Pneumonia example — four Grad-CAM comparisons**

![Pneumonia predictions and Grad-CAM](docs/images/hasil-pneumonia-gradcam.jpg)

*Screenshots are from a working Windows build. Prediction scores depend on the image and model checkpoint; they are not clinical probabilities.*

## Video showcase

🎬 **Coming soon.** The edited demo video will be added directly to this README. For now, see the application screenshots above.

## Compare the four scenarios

| Scenario | Method | Model precision used for inference |
| :--- | :--- | :--- |
| **S1 — Baseline** | Resize 224 × 224 + ImageNet normalization | FP32 |
| **S2 — Full Preprocessing** | Resize + AHS + ImageNet normalization; augmentation during training | FP32 |
| **S3 — AMP** | S2 preprocessing with AMP during training | FP32 checkpoint |
| **S4 — FP16 Conversion** | Separately AMP-trained model with post-training FP16 conversion | FP16 on compatible NVIDIA CUDA |

AHS stands for *Adaptive Histogram Stretching*. Training-time augmentation is **not** applied randomly to uploaded images during inference. Grad-CAM is computed for the Pneumonia logit.

## Get started

1. Go to **[Releases](https://github.com/farayjtd/cxr-pneumonia-classification/releases)** and download `CXR_Pneumonia_Comparison_Demo_Setup.exe` from the latest release.
2. Install and open **CXR Pneumonia Comparison Demo** from the Windows Start Menu or desktop shortcut.
3. Click the image area to open the Normal/Pneumonia sample gallery, or drag in your own image (`.jpg`, `.png`, `.webp`, max. 10 MB).
4. Click **Analisis empat skenario**.
5. Compare the predictions, scores, and Grad-CAM maps for S1–S4.

For full instructions, see **[Installation](docs/INSTALLATION.md)** and **[User Guide](docs/USER_GUIDE.md)**.

## Requirements

| Component | Requirement |
| :--- | :--- |
| OS | Windows 10/11, 64-bit |
| GPU | Compatible NVIDIA GPU with CUDA support |
| GPU driver | NVIDIA driver compatible with the packaged PyTorch CUDA runtime |
| Memory | Sufficient RAM and VRAM for local model inference; 4 GB VRAM tested on an RTX 3050 Laptop GPU |
| UI runtime | Microsoft Edge WebView2 Runtime on Windows |
| Internet | Not needed for image analysis after installation |

**Tested environment:** Windows with NVIDIA GeForce RTX 3050 Laptop GPU; four predictions and Grad-CAM verified on Normal and Pneumonia samples. Other NVIDIA cards depend on CUDA/driver compatibility and should be tested individually.

## Project structure

```text
├── backend/          # FastAPI inference, preprocessing, MobileNetV2, Grad-CAM
├── desktop/          # Windows launcher, sample gallery, PyInstaller, Inno Setup
├── frontend/         # HTML/CSS/JavaScript UI reused in the desktop app
├── scripts/          # Utilities for local tests and inspection
├── tests/            # Backend tests
├── docs/
│   ├── images/       # Real application screenshots
│   ├── INSTALLATION.md
│   ├── USER_GUIDE.md
│   ├── BUILD.md
│   └── RELEASE_GUIDE.md
└── README.md
```

**Source repository ≠ installer.** The source code does not include the private/research model checkpoints. A released installer packages the model copies required by the application. The `dist/`, `build/`, `releases/`, environment folders, and standalone `.pth` files are intentionally excluded from Git history.

## Documentation

- [How to install](docs/INSTALLATION.md)
- [How to use](docs/USER_GUIDE.md)
- [Build from source](docs/BUILD.md)
- [Publish a new release](docs/RELEASE_GUIDE.md)

## Research and safety notice

This application is an **educational/research demonstration**, not a medical device or a diagnostic service. Predictions and Grad-CAM maps must not be used to diagnose pneumonia or determine clinical treatment. Use only de-identified images and images you have permission to process or distribute.
