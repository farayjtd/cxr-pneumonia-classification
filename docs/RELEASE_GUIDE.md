# Publish a GitHub Release

## Before publishing

1. Test the desktop application from `dist/` and from the newly installed `Setup.exe`.
2. Confirm all 4 scenario predictions and Grad-CAM images work for both Normal and Pneumonia test cases.
3. Verify that bundled sample images are suitable for redistribution.
4. Check the installer size. GitHub Releases' individual asset limit is under 2 GiB; an oversized installer needs a different delivery strategy (e.g., split package or external hosting).
5. Optionally generate a SHA-256 digest with Windows PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 "releases\CXR_Pneumonia_Comparison_Demo_Setup.exe"
```

## Create the release

1. Open [Releases](https://github.com/farayjtd/cxr-pneumonia-classification/releases) → **Draft a new release**.
2. Create a tag such as `v1.0.0`.
3. Title it `CXR Pneumonia Comparison Demo v1.0.0`.
4. Upload `CXR_Pneumonia_Comparison_Demo_Setup.exe` as a **Release asset** (not a file committed to the repo).
5. Add a changelog, tested environment, and optional SHA-256 digest. Mark it as the latest release and publish.
6. Test the public release link in a private/incognito window. The README's **Download Windows Installer** link points to the latest release.

## Release notes template

```markdown
## CXR Pneumonia Comparison Demo v1.0.0

### What's included
- Windows installer with offline CUDA inference
- MobileNetV2 scenarios S1–S4
- Resize/AHS visualization, Normal/Pneumonia predictions and Grad-CAM
- Built-in example images (Normal and Pneumonia)

### Tested environment
- Windows 11, NVIDIA GeForce RTX 3050 Laptop GPU
- CUDA-enabled PyTorch distribution

### Installation
1. Download the Setup.exe asset below.
2. Run the installer and open the application.
3. Choose a sample image and click **Analisis empat skenario**.

### Notes
For research demonstration only; not for clinical diagnosis.
```

## Video

Once the edited video is final, upload it as a GitHub-supported README video attachment or host it externally and add its link beneath **Video showcase** in `README.md`. Do not check large video files into Git history unnecessarily.

## Git safety check

Before pushing source updates:

```bat
git status --short
git diff --cached --name-only
git ls-files
```

Verify that no checkpoint, installer, `dist/`, `build/`, patient images, or environments are tracked.
