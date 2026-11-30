@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

echo ===========================================================
echo CXR Desktop - Build Setup.exe FROM TESTED dist ONLY
echo ===========================================================
echo This does NOT rebuild PyTorch/PyInstaller or modify the website.
echo.

set "OUT=dist\CXR Pneumonia Comparison Demo"
set "EXE=%CD%\%OUT%\CXR Pneumonia Comparison Demo.exe"
if not exist "%EXE%" (
  echo ERROR: Desktop EXE not found. Run desktop\rebuild_test_only.bat first.
  goto :failed
)
for %%F in (
  "s1_baseline\best_model.pth"
  "s2_full_prep\best_model.pth"
  "s3_amp\best_model.pth"
  "s4_quantized\best_model_fp16.pth"
) do (
  if not exist "%OUT%\models\%%~F" (
    echo ERROR: Missing checkpoint copy: %%~F
    goto :failed
  )
)

for %%K in (normal pneumonia) do (
  if not exist "%OUT%\samples\%%K\contoh_01.png" (
    echo ERROR: Missing offline %%K samples. Run desktop\rebuild_test_only.bat first.
    goto :failed
  )
)

echo Checking the TESTED dist executable before packaging...
start "" /wait "%EXE%" --check
if errorlevel 1 (
  echo ERROR: Desktop preflight failed. No installer was compiled.
  goto :failed
)

set "ISCC="
for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"
if not defined ISCC if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "C:\Program Files (x86)\Inno Setup 7\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "C:\Program Files\Inno Setup 7\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 7\ISCC.exe"
if not defined ISCC (
  echo ERROR: Inno Setup compiler ISCC.exe not found.
  goto :failed
)

echo Compiling setup from dist...
"%ISCC%" "desktop\installer.iss"
if errorlevel 1 goto :failed

echo.
echo INSTALLER READY:
echo "%CD%\releases\CXR_Pneumonia_Comparison_Demo_Setup.exe"
echo.
echo To update the Start Menu application, run the new Setup.exe.
echo The website/Vercel/GitHub are not changed.
pause
exit /b 0

:failed
echo.
echo Build stopped. Original models and website were not modified.
pause
exit /b 1
