@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

echo =========================================================
echo CXR Desktop - Rebuild + NMS / CUDA smoke test (NO Setup)
echo =========================================================
echo Website, GitHub, original checkpoints: NOT CHANGED.
echo.

set "PY="
if defined CXR_PYTHON if exist "%CXR_PYTHON%" set "PY=%CXR_PYTHON%"
if not defined PY if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"
if not defined PY if exist "D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe" set "PY=D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe"
if not defined PY (
    echo ERROR: Python environment not found; no changes made.
    goto :failed
)

echo Python: %PY%
"%PY%" -c "import torch, torchvision, PyInstaller; print('CUDA:',torch.cuda.is_available()); print('torch:',torch.__version__); print('torchvision:',torchvision.__version__); assert torch.cuda.is_available()"
if errorlevel 1 goto :failed

for %%F in (
    "backend\models\s1_baseline\best_model.pth"
    "backend\models\s2_full_prep\best_model.pth"
    "backend\models\s3_amp\best_model.pth"
    "backend\models\s4_quantized\best_model_fp16.pth"
) do (
    if not exist "%%~F" (
        echo MISSING checkpoint copy: %%~F
        goto :failed
    )
)

echo.
echo Backing up selected 4+4 image samples before dist is rebuilt...
"%PY%" "desktop\prepare_samples.py" --backup
if errorlevel 1 goto :failed

echo.
echo [1/4] Rebuilding frozen desktop application, NOT installer...
"%PY%" -m PyInstaller --clean --noconfirm "desktop\cxr_desktop.spec"
if errorlevel 1 goto :failed

set "OUT=dist\CXR Pneumonia Comparison Demo"
set "EXE=%CD%\%OUT%\CXR Pneumonia Comparison Demo.exe"
if not exist "%EXE%" goto :failed

echo.
echo [2/4] Copying checkpoint COPIES to dist...
if not exist "%OUT%\models\s1_baseline" mkdir "%OUT%\models\s1_baseline"
if not exist "%OUT%\models\s2_full_prep" mkdir "%OUT%\models\s2_full_prep"
if not exist "%OUT%\models\s3_amp" mkdir "%OUT%\models\s3_amp"
if not exist "%OUT%\models\s4_quantized" mkdir "%OUT%\models\s4_quantized"
copy /Y "backend\models\s1_baseline\best_model.pth" "%OUT%\models\s1_baseline\best_model.pth" >nul
if errorlevel 1 goto :failed
copy /Y "backend\models\s2_full_prep\best_model.pth" "%OUT%\models\s2_full_prep\best_model.pth" >nul
if errorlevel 1 goto :failed
copy /Y "backend\models\s3_amp\best_model.pth" "%OUT%\models\s3_amp\best_model.pth" >nul
if errorlevel 1 goto :failed
copy /Y "backend\models\s4_quantized\best_model_fp16.pth" "%OUT%\models\s4_quantized\best_model_fp16.pth" >nul
if errorlevel 1 goto :failed

echo.
echo [3/4] Copying offline Normal/Pneumonia example images into dist...
"%PY%" "desktop\prepare_samples.py"
if errorlevel 1 goto :failed

echo.
echo [4/4] Launching diagnostic preflight on the NEW dist executable...
start "" /wait "%EXE%" --check
if errorlevel 1 (
    echo.
    echo Preflight FAILED; do not compile installer yet.
    echo Please send the latest entries in:
    echo %%LOCALAPPDATA%%\CXR Pneumonia Comparison Demo\logs\desktop.log
    goto :failed
)

echo.
echo Preflight PASSED. Now open this EXE manually and test Normal/Pneumonia:
echo "%EXE%"
echo If ALL results and Grad-CAM work, build installer with Inno Setup.
pause
exit /b 0

:failed
echo.
echo STOPPED safely. Existing web project, checkpoints, and old installer are unchanged.
pause
exit /b 1
