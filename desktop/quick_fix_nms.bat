@echo off
setlocal EnableExtensions
cd /d "%~dp0.."
echo =================================================
echo CXR Desktop - Quick test for torchvision NMS
echo =================================================
echo This copies ONLY the compiled torchvision native extension
echo into the existing dist folder. It does NOT touch the website,
echo GitHub, model checkpoints, or the installed Setup.exe.
echo.
set "PY="
if defined CXR_PYTHON if exist "%CXR_PYTHON%" set "PY=%CXR_PYTHON%"
if not defined PY if exist ".venv\Scripts\python.exe" set "PY=%CD%\.venv\Scripts\python.exe"
if not defined PY if exist "D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe" set "PY=D:\Web Demo\cxr-comparison-fase1\.venv\Scripts\python.exe"
if not defined PY (
  echo ERROR: No known Python environment found.
  goto :failed
)
echo Using: %PY%
"%PY%" -c "import importlib.util, pathlib, shutil; spec=importlib.util.find_spec('torchvision'); assert spec is not None, 'torchvision is not installed'; src=pathlib.Path(spec.origin).parent/'_C.pyd'; dst=pathlib.Path(r'dist\CXR Pneumonia Comparison Demo\_internal\torchvision\_C.pyd'); assert src.is_file(), f'Missing source {src}'; assert dst.parent.is_dir(), f'Missing built output {dst.parent}'; shutil.copy2(src,dst); print('OK copied:',src,'=>',dst)"
if errorlevel 1 goto :failed
echo.
echo Done. Test the DESKTOP EXE in dist folder now:
echo "%CD%\dist\CXR Pneumonia Comparison Demo\CXR Pneumonia Comparison Demo.exe"
echo.
echo If that works, run desktop\build_windows.bat again to rebuild Setup.exe.
pause
exit /b 0
:failed
echo.
echo Quick test failed. Please send the entire output.
pause
exit /b 1
