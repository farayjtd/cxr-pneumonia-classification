@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

echo =====================================================
echo CXR Pneumonia Comparison Demo - Build Windows Desktop
echo =====================================================
echo.

rem Use the existing CUDA-enabled environment so no multi-GB torch reinstall.
set "PY="
if defined CXR_PYTHON if exist "%CXR_PYTHON%" set "PY=%CXR_PYTHON%"
if not defined PY if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"
if not defined PY if exist "D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe" set "PY=D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe"
if not defined PY set "PY=python"
echo Python: %PY%
"%PY%" -c "import torch, torchvision; print('PyTorch:',torch.__version__); print('CUDA:', torch.cuda.is_available()); assert torch.cuda.is_available(), 'CUDA belum tersedia'"
if errorlevel 1 goto :error

rem Fail before packaging a 2GB app if any checkpoint is missing.
if not exist "backend\models\s1_baseline\best_model.pth" goto :missing
if not exist "backend\models\s2_full_prep\best_model.pth" goto :missing
if not exist "backend\models\s3_amp\best_model.pth" goto :missing
if not exist "backend\models\s4_quantized\best_model_fp16.pth" goto :missing

echo.
echo [1/4] Installing Windows packaging tools into the selected CUDA environment...
"%PY%" -m pip install "pyinstaller>=6.15,<7" "pyinstaller-hooks-contrib>=2025.5" "pywebview>=5,<7"
if errorlevel 1 goto :error

echo.
echo Backing up selected 4+4 image samples before dist is rebuilt...
"%PY%" "desktop\prepare_samples.py" --backup
if errorlevel 1 goto :error
echo.
echo [2/4] Building desktop application (onedir)...
"%PY%" -m PyInstaller --clean --noconfirm "desktop\cxr_desktop.spec"
if errorlevel 1 goto :error

set "OUT=dist\CXR Pneumonia Comparison Demo"
if not exist "%OUT%\CXR Pneumonia Comparison Demo.exe" goto :error

echo.
echo [3/4] Copying CHECKPOINT COPIES to desktop distribution...
if not exist "%OUT%\models\s1_baseline" mkdir "%OUT%\models\s1_baseline"
if not exist "%OUT%\models\s2_full_prep" mkdir "%OUT%\models\s2_full_prep"
if not exist "%OUT%\models\s3_amp" mkdir "%OUT%\models\s3_amp"
if not exist "%OUT%\models\s4_quantized" mkdir "%OUT%\models\s4_quantized"
copy /Y "backend\models\s1_baseline\best_model.pth" "%OUT%\models\s1_baseline\best_model.pth" >nul
if errorlevel 1 goto :error
copy /Y "backend\models\s2_full_prep\best_model.pth" "%OUT%\models\s2_full_prep\best_model.pth" >nul
if errorlevel 1 goto :error
copy /Y "backend\models\s3_amp\best_model.pth" "%OUT%\models\s3_amp\best_model.pth" >nul
if errorlevel 1 goto :error
copy /Y "backend\models\s4_quantized\best_model_fp16.pth" "%OUT%\models\s4_quantized\best_model_fp16.pth" >nul
if errorlevel 1 goto :error

echo.
echo Preparing offline Normal/Pneumonia examples for the installer...
"%PY%" "desktop\prepare_samples.py"
if errorlevel 1 goto :error

echo.
echo Test the app by double-clicking:
echo "%CD%\%OUT%\CXR Pneumonia Comparison Demo.exe"
echo.
echo [4/4] Looking for Inno Setup compiler...
set "ISCC="
for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"
if not defined ISCC if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "C:\Program Files (x86)\Inno Setup 7\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "C:\Program Files\Inno Setup 7\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 7\ISCC.exe"
if not defined ISCC (
    echo.
    echo Inno Setup was not found. The desktop EXE is READY for local testing.
    echo Install Inno Setup from https://jrsoftware.org/isinfo.php
    echo Then re-run this script OR compile desktop\installer.iss directly.
    goto :success
)
"%ISCC%" "desktop\installer.iss"
if errorlevel 1 goto :error
echo.
echo SETUP READY: "%CD%\releases\CXR_Pneumonia_Comparison_Demo_Setup.exe"

:success
echo.
echo Done. Keep dist/, releases/, and checkpoint copies out of GitHub.
pause
exit /b 0

:missing
echo ERROR: Some checkpoint copies are missing under backend\models\.
echo Copy them from your EXISTING WEB DEMO project (never move originals).
:error
echo.
echo BUILD FAILED. See messages above. Nothing was changed in D:\Jupyter.
pause
exit /b 1
