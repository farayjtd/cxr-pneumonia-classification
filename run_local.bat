@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
  set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
) else if exist "..\cxr-comparison-fase1\.venv\Scripts\python.exe" (
  set "PYTHON_EXE=%~dp0..\cxr-comparison-fase1\.venv\Scripts\python.exe"
) else (
  echo [ERROR] Python environment tidak ditemukan.
  echo Siapkan .venv dalam folder baru atau ikuti README.md.
  pause
  exit /b 1
)

echo =======================================================
echo CXR Pneumonia Comparison Demo
echo Server: http://127.0.0.1:8000/demo/
echo API docs: http://127.0.0.1:8000/docs
echo Tekan Ctrl+C untuk menghentikan.
echo =======================================================
"%PYTHON_EXE%" -m uvicorn backend.local_server:app --reload
pause
