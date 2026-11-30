# Install on Windows

## 1. Download

Open [the project's GitHub Releases](https://github.com/farayjtd/cxr-pneumonia-classification/releases) and select the latest release. Download `CXR_Pneumonia_Comparison_Demo_Setup.exe`.

If the installer is not available yet, it has not been published. Do not download executables from unofficial mirrors.

## 2. Check compatibility

- Windows 10 or 11, 64-bit.
- NVIDIA graphics card and compatible NVIDIA driver/CUDA support. The software was tested on an RTX 3050 Laptop GPU with 4 GB VRAM; other GPUs need validation.
- Microsoft Edge WebView2 Runtime to display the app interface. Windows 11 often includes it.
- Disk space: several GB may be needed for the embedded PyTorch/CUDA libraries; actual size varies by release.

## 3. Install

1. Close any older running version.
2. Run the downloaded `Setup.exe` from a trusted source.
3. Follow the setup wizard, then launch the application from Start Menu.
4. If an older installation causes issues, uninstall it via **Windows Settings → Apps → Installed apps**, then install the new version.

**Security:** If Windows displays a reputation warning for an unsigned installer, verify the release source and any published SHA-256 checksum before deciding whether to run it. Never disable antivirus or system protections just to install an unknown file.

## 4. Quick test

1. Click the image area and select a built-in **Normal** example.
2. Click **Analisis empat skenario** and confirm S1–S4 predictions and Grad-CAM appear.
3. Repeat with a **Pneumonia** example.

## Troubleshooting

| Problem | What to check |
| :--- | :--- |
| Window does not open | Ensure Microsoft Edge WebView2 Runtime is installed; try reopening the app. |
| CUDA unavailable | Update a compatible NVIDIA driver; check GPU support and GPU selection for the application. |
| Crash when opening the app | Make sure you installed the current Release, not an older `Setup.exe`. |
| Missing images in sample gallery | Reinstall the release containing bundled sample images. |
| Unable to analyze | Use a supported image (`.jpg`, `.png`, `.webp`) no larger than 10 MB and inspect any application error shown. |

This is an offline research demonstration and is not intended for clinical diagnosis.
