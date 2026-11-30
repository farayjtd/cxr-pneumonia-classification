# Build the Windows application (developer notes)

> End users should download a ready-made installer from GitHub Releases. These instructions are for maintainers building from source on Windows.

## Prerequisites

- Windows 64-bit and compatible NVIDIA CUDA GPU.
- Python 3.10 and a CUDA-capable PyTorch/torchvision installation matching the tested environment (do not randomly upgrade one package independently).
- PyInstaller, pywebview and Inno Setup installed in the build environment.
- Checkpoint **copies** in the expected project folders (do not modify the originals):

```text
backend/models/s1_baseline/best_model.pth
backend/models/s2_full_prep/best_model.pth
backend/models/s3_amp/best_model.pth
backend/models/s4_quantized/best_model_fp16.pth
```

These checkpoints are intentionally not present in the public Git repository.

## Build and test the EXE

Open CMD from the project root and run:

```bat
desktopebuild_test_only.bat
```

The script checks the selected Python CUDA environment, rebuilds the PyInstaller `--onedir` distribution into `dist/`, copies model checkpoints into the distribution, and runs a preflight test. **Verify `Preflight PASSED`**, then open:

```text
dist\CXR Pneumonia Comparison Demo\CXR Pneumonia Comparison Demo.exe
```

Manually test Normal/Pneumonia images and all four Grad-CAM results.

### Sample images

The desktop gallery ships with up to 4 Normal and 4 Pneumonia sample images. The current rebuild workflow can preserve selected samples already in `dist/`. Verify the `samples/normal` and `samples/pneumonia` folders before creating the installer. Only include images you have permission to redistribute, with all patient identifiers removed.

## Build installer from tested dist

```bat
desktopuild_installer_from_dist.bat
```

The installer will be generated at:

```text
releases\CXR_Pneumonia_Comparison_Demo_Setup.exe
```

Inno Setup must be installed and discoverable by the build script. For a final release, **install the generated Setup.exe and repeat the end-to-end test from the installed Start Menu application**, not only from `dist/`.

## Things never to commit

- `backend/models/**/*.pth` or other checkpoint files
- `dist/`, `build/`, `releases/`, environment folders (`.venv*`)
- any dataset, patient information, or sample image lacking redistribution permission
- `tools/cloudflared.exe`

Publishing source code and publishing a compiled installer are separate actions.
