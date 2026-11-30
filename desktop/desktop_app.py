"""Windows desktop shell for the EXISTING CXR research demo.

PyWebView displays the same static frontend as the website. FastAPI runs only
on a random 127.0.0.1 port in this process. All four checkpoint copies remain
external to the executable and S4 still requires CUDA FP16.

No notebook, original checkpoint, or image in D:\\Jupyter is modified.
"""
from __future__ import annotations

import argparse
import ctypes
import logging
import multiprocessing
import os
import socket
import sys
import threading
import time
from pathlib import Path

APP_TITLE = "CXR Pneumonia Comparison Demo"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def frontend_dir() -> Path:
    # PyInstaller 6 puts --add-data assets inside dist/App/_internal/.
    if is_frozen():
        return Path(sys._MEIPASS) / "frontend"
    return project_root() / "frontend"


def models_dir() -> Path:
    # Keep private checkpoints OUTSIDE the PyInstaller embedded archive.
    if is_frozen():
        return Path(sys.executable).resolve().parent / "models"
    return project_root() / "backend" / "models"


def samples_dir() -> Path:
    """Example images are COPY-ONLY files beside the frozen .exe."""
    if is_frozen():
        return Path(sys.executable).resolve().parent / "samples"
    built_samples = project_root() / "dist" / APP_TITLE / "samples"
    if built_samples.is_dir():
        return built_samples
    return project_root() / "desktop" / "samples"


def log_file() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home())
    folder = base / "CXR Pneumonia Comparison Demo" / "logs"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "desktop.log"


def show_error(message: str) -> None:
    if os.name == "nt":
        ctypes.windll.user32.MessageBoxW(None, message, APP_TITLE, 0x10)
    else:
        print(message, file=sys.stderr)


# Keep DLL directory handles alive until the desktop process exits.
_DLL_DIRECTORY_HANDLES = []


def check_torchvision_native_ops(torch):
    """Load the packaged torchvision C++ operators and expose DLL errors.

    torchvision normally catches OSError when loading its native extension.
    Its subsequent meta-registration then reports a misleading `nms does not
    exist` instead of the original Windows DLL error. In the frozen app,
    explicitly load the same extension first so a missing dependency can be
    diagnosed. Do not change the model or inference precision.
    """
    if not is_frozen():
        return

    bundle = Path(sys._MEIPASS)
    for folder in (bundle, bundle / "torch" / "lib", bundle / "torchvision"):
        if folder.is_dir() and hasattr(os, "add_dll_directory"):
            _DLL_DIRECTORY_HANDLES.append(os.add_dll_directory(str(folder)))

    candidates = [
        bundle / "torchvision" / "_C_stable.pyd",
        bundle / "torchvision" / "_C.pyd",
    ]
    existing = [path for path in candidates if path.is_file()]
    if not existing:
        raise RuntimeError(
            "Ekstensi native torchvision tidak ikut terkemas di folder aplikasi. "
            "Diperiksa: " + ", ".join(str(path) for path in candidates)
        )

    errors = []
    for path in existing:
        try:
            torch.ops.load_library(str(path))
            logging.info("Native torchvision extension loaded: %s", path)
        except (OSError, RuntimeError, ImportError) as exc:
            logging.exception("Native torchvision extension failed: %s", path)
            errors.append(f"{path.name}: {type(exc).__name__}: {exc}")

    # Detect whether the actual NMS op was registered before torchvision's
    # Python-level fake/meta registration runs.
    try:
        torch._C._dispatch_has_kernel_for_dispatch_key("torchvision::nms", "Meta")
    except RuntimeError as exc:
        message = "\n".join(errors) or str(exc)
        raise RuntimeError(
            "Ekstensi CUDA/C++ torchvision belum berhasil didaftarkan.\n"
            f"Detail asli: {message}\n\n"
            "Periksa DLL dalam dist/..../_internal/torch/lib dan "
            "_internal/torchvision. Jangan instal ulang model .pth. "
            "Kirim desktop.log untuk menentukan dependensi yang hilang."
        ) from exc


def preflight() -> str:
    """Validate CUDA and external checkpoint copies before opening a window."""
    import torch
    check_torchvision_native_ops(torch)
    # In newer builds this check runs BEFORE `CUDA ready` is logged.
    import torchvision
    from backend.checkpoints import MODEL_FILENAMES

    if not torch.cuda.is_available():
        raise RuntimeError(
            "GPU NVIDIA CUDA tidak terdeteksi. Pastikan driver NVIDIA aktif "
            "dan paket PyTorch pada build menggunakan CUDA.\n\n"
            "Aplikasi ini sengaja tidak mengubah S4 menjadi FP32/CPU."
        )

    folder = models_dir()
    missing = [
        f"{key}: {filename}" for key, filename in MODEL_FILENAMES.items()
        if not (folder / filename).is_file()
    ]
    if missing:
        raise RuntimeError(
            "Checkpoint salinan belum tersedia di:\n"
            f"{folder}\n\nFile yang hilang:\n" + "\n".join(missing)
        )

    if not (frontend_dir() / "index.html").is_file():
        raise RuntimeError(f"Tampilan frontend tidak ditemukan:\n{frontend_dir()}")

    return torch.cuda.get_device_name(0)


def make_local_app(gpu_name: str = "GPU NVIDIA"):
    """Build a local-only ASGI app with a desktop-specific UI overlay."""
    from fastapi.responses import FileResponse, HTMLResponse, Response
    from fastapi.staticfiles import StaticFiles
    from backend import main as api
    from desktop.desktop_ui import render_desktop_html

    # backend.main reads its default path on import; override only for desktop.
    api.MODELS_DIR = models_dir()
    asgi_app = api.app

    # Only serve the two fixed classes and files copied for this demo.
    # Images remain local; no user-selected image is stored by these routes.
    @asgi_app.get("/desktop-api/samples", include_in_schema=False)
    def desktop_samples():
        listing = {}
        for kind, title in (("normal", "Normal"), ("pneumonia", "Pneumonia")):
            files = sorted((samples_dir() / kind).glob("contoh_*.png"))
            listing[kind] = [
                {
                    "filename": path.name,
                    "title": f"{title} {index}",
                    "url": f"/desktop-api/sample/{kind}/{path.name}",
                }
                for index, path in enumerate(files[:4], start=1)
            ]
        return listing

    @asgi_app.get("/desktop-api/sample/{kind}/{filename}", include_in_schema=False)
    def desktop_sample(kind: str, filename: str):
        from fastapi import HTTPException
        import re

        if kind not in {"normal", "pneumonia"} or not re.fullmatch(r"contoh_\d{2}\.png", filename):
            raise HTTPException(404, "Gambar contoh tidak ditemukan")
        target = samples_dir() / kind / filename
        if not target.is_file():
            raise HTTPException(404, "Gambar contoh tidak ditemukan")
        return FileResponse(target, media_type="image/png", headers={"Cache-Control": "no-store"})

    # Must be registered BEFORE the catch-all static mount. This makes even a
    # frontend/config.js pointing to trycloudflare.com use local inference.
    @asgi_app.get("/demo/config.js", include_in_schema=False)
    def desktop_config():
        return Response(
            "window.CXR_CONFIG = { API_BASE: '' };\n",
            media_type="application/javascript",
            headers={"Cache-Control": "no-store"},
        )

    # The website files remain untouched. Only the desktop shell intercepts
    # the home page and applies a local-only HTML/CSS/JS presentation overlay.
    @asgi_app.get("/demo/", include_in_schema=False)
    @asgi_app.get("/demo/index.html", include_in_schema=False)
    def desktop_index():
        source = (frontend_dir() / "index.html").read_text(encoding="utf-8")
        return HTMLResponse(
            render_desktop_html(source, gpu_name),
            headers={"Cache-Control": "no-store"},
        )

    asgi_app.mount(
        "/demo",
        StaticFiles(directory=str(frontend_dir()), html=True),
        name="desktop-demo",
    )
    return asgi_app


def open_server(app):
    """Use a bound localhost socket to avoid port 8000 conflicts or races."""
    import uvicorn

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", 0))
    sock.listen(128)
    port = sock.getsockname()[1]
    config = uvicorn.Config(
        app, host="127.0.0.1", port=port, log_level="warning",
        access_log=False, lifespan="off", loop="asyncio", http="h11",
    )
    server = uvicorn.Server(config)
    worker = threading.Thread(
        target=server.run,
        kwargs={"sockets": [sock]},
        name="cxr-local-api",
        daemon=True,
    )
    worker.start()

    for _ in range(150):
        if server.started:
            return server, worker, sock, f"http://127.0.0.1:{port}/demo/"
        if not worker.is_alive():
            sock.close()
            raise RuntimeError("FastAPI lokal gagal berjalan. Periksa desktop.log.")
        time.sleep(0.1)
    server.should_exit = True
    raise RuntimeError("FastAPI lokal tidak merespons saat startup.")


def main() -> int:
    multiprocessing.freeze_support()
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument(
        "--check", action="store_true",
        help="Only check CUDA / checkpoint files, do not open UI",
    )
    args = parser.parse_args()

    logging.basicConfig(
        filename=str(log_file()), level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    server = None
    worker = None
    sock = None
    try:
        gpu = preflight()
        logging.info("CUDA ready on: %s", gpu)
        if args.check:
            print(f"OK: GPU={gpu}; S1-S4 checkpoints complete; frontend ready")
            return 0

        # Import only at window startup so --check works in a headless test.
        import webview

        asgi_app = make_local_app(gpu)
        server, worker, sock, url = open_server(asgi_app)
        webview.create_window(
            APP_TITLE, url,
            width=1440, height=900, min_size=(970, 670),
            background_color="#f5f8fb",
        )
        # No fallback to Internet Explorer: the UI uses modern JS streaming.
        webview.start(gui="edgechromium", debug=False)
        return 0
    except Exception as exc:
        logging.exception("Desktop launch failed")
        show_error(
            f"Gagal menjalankan {APP_TITLE}.\n\n{exc}\n\n"
            f"Detail log: {log_file()}\n\n"
            "Jika jendela tidak terbuka, periksa Microsoft Edge WebView2 Runtime."
        )
        return 1
    finally:
        if server is not None:
            server.should_exit = True
        if worker is not None:
            worker.join(timeout=5)
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
