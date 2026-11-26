"""CXR Pneumonia Comparison Demo — FastAPI.

Only reads demo checkpoint copies under backend/models. Never modifies the
original Jupyter directory. Produces intermediate image previews plus S1–S4
predictions and Grad-CAM overlays. No file uploads are persisted to disk.
"""
from __future__ import annotations

import base64
import gc
import json
import logging
import os
from io import BytesIO
from pathlib import Path
from threading import Lock

import torch
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from PIL import Image, UnidentifiedImageError
from torchvision import transforms

from .checkpoints import MODEL_FILENAMES, load_state_dict_safely
from .gradcam import GradCAM, render_visual_and_overlay
from .model import IMAGE_SIZE, build_model
from .preprocessing import ahs, to_rgb, viz_transform_s1, viz_transform_s234

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "backend" / "models"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
INFERENCE_LOCK = Lock()  # models run sequentially on the 4 GB GPU

app = FastAPI(
    title="CXR Pneumonia Comparison Demo API",
    description="Research demonstrator for MobileNetV2 S1–S4 and Grad-CAM; NOT a clinical diagnostic tool.",
    version="1.0.0",
)

# Set e.g. CXR_ALLOWED_ORIGINS=https://your-frontend.vercel.app in backend hosting.
# No permissive public CORS by default; same-origin /demo/ works without CORS.
allowed_origins = [s.strip() for s in os.getenv("CXR_ALLOWED_ORIGINS", "").split(",") if s.strip()]
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

@app.get("/")
def root():
    return {"message": "CXR Pneumonia Comparison Demo API aktif", "docs": "/docs", "demo": "/demo/"}

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "cuda_available": torch.cuda.is_available(),
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "checkpoints_available": {
            key: (MODELS_DIR / rel_path).is_file() for key, rel_path in MODEL_FILENAMES.items()
        },
        "models_loaded": False,
    }


def image_data_url(image: Image.Image) -> str:
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def run_one_model(name: str, path: Path, image: Image.Image, device: torch.device) -> dict:
    model = None
    hook = None
    state = None
    inp = None
    try:
        _, state = load_state_dict_safely(path)
        model = build_model()
        model.load_state_dict(state, strict=True)
        del state
        state = None
        fp16 = name == "S4"
        if fp16:
            model = model.half()
        model = model.to(device).eval()

        transform = viz_transform_s1 if name == "S1" else viz_transform_s234
        inp = transform(image)
        hook = GradCAM(model, fp16=fp16)
        cam, probability = hook.generate(inp, device)
        visual, overlay = render_visual_and_overlay(inp, cam, alpha=0.4)
        return {
            "prediction": "Pneumonia" if probability > 0.5 else "Normal",
            "pneumonia_probability": round(probability, 8),
            "pneumonia_probability_percent": round(probability * 100, 3),
            "input_image": image_data_url(visual),
            "gradcam_image": image_data_url(overlay),
            "precision": "FP16" if fp16 else "FP32",
        }
    finally:
        if hook is not None:
            hook.close()
        del hook, inp, model, state
        gc.collect()
        if device.type == "cuda":
            torch.cuda.empty_cache()


@app.post("/api/analyze")
def analyze(file: UploadFile = File(...)):
    """Receive one upload; respond with preprocessing stages and all four model results."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Gunakan JPG, PNG, atau WEBP.")

    try:
        data = file.file.read(MAX_UPLOAD_BYTES + 1)
    finally:
        file.file.close()

    if not data:
        raise HTTPException(status_code=400, detail="File gambar kosong.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 10 MB.")

    try:
        with Image.open(BytesIO(data)) as raw:
            if raw.width * raw.height > MAX_IMAGE_PIXELS:
                raise HTTPException(status_code=413, detail="Resolusi gambar terlalu besar.")
            image = to_rgb(raw)
            image.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Berkas tidak dapat dibaca sebagai gambar.") from None

    if not torch.cuda.is_available():
        raise HTTPException(status_code=503, detail="GPU CUDA diperlukan untuk model S4 FP16.")

    paths = {key: MODELS_DIR / rel_path for key, rel_path in MODEL_FILENAMES.items()}
    missing = [key for key, path in paths.items() if not path.is_file()]
    if missing:
        raise HTTPException(status_code=503, detail=f"Checkpoint salinan belum tersedia: {', '.join(missing)}")

    # Match notebook: PIL -> RGB -> Resize(224x224) -> optional AHS,
    # no random augmentation during test/inference.
    resized = transforms.Resize((IMAGE_SIZE, IMAGE_SIZE))(image)
    ahs_preview = ahs(resized)
    stages = {
        "resized_image": image_data_url(resized),
        "ahs_image": image_data_url(ahs_preview),
        "output_size": [IMAGE_SIZE, IMAGE_SIZE],
    }

    with INFERENCE_LOCK:
        results = {}
        try:
            for name, path in paths.items():
                results[name] = run_one_model(name, path, image, torch.device("cuda"))
        except (RuntimeError, ValueError, OSError) as exc:
            logging.getLogger("uvicorn.error").exception("Analisis model gagal: %s", type(exc).__name__)
            raise HTTPException(status_code=500, detail="Analisis model gagal. Periksa log server.") from None

    return {
        "image": {"width": image.width, "height": image.height},
        "stages": stages,
        "results": results,
        "disclaimer": "Prototipe penelitian. Bukan alat diagnosis medis.",
    }


@app.post("/api/analyze-stream")
def analyze_stream(file: UploadFile = File(...)):
    """Send real progress updates as newline-delimited JSON.

    The original /api/analyze remains available. This endpoint emits resized
    and AHS previews before model inference, then emits each Grad-CAM result
    immediately after its model finishes. No synthetic timer or fake progress.
    """
    # Decode the upload before starting StreamingResponse: upload files can be
    # closed by the request lifecycle while a stream is being consumed.
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Gunakan JPG, PNG, atau WEBP.")
    try:
        data = file.file.read(MAX_UPLOAD_BYTES + 1)
    finally:
        file.file.close()
    if not data:
        raise HTTPException(status_code=400, detail="File gambar kosong.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 10 MB.")
    try:
        with Image.open(BytesIO(data)) as raw:
            if raw.width * raw.height > MAX_IMAGE_PIXELS:
                raise HTTPException(status_code=413, detail="Resolusi gambar terlalu besar.")
            image = to_rgb(raw)
            image.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Berkas tidak dapat dibaca sebagai gambar.") from None

    if not torch.cuda.is_available():
        raise HTTPException(status_code=503, detail="GPU CUDA diperlukan untuk model S4 FP16.")
    paths = {key: MODELS_DIR / rel for key, rel in MODEL_FILENAMES.items()}
    missing = [key for key, path in paths.items() if not path.is_file()]
    if missing:
        raise HTTPException(status_code=503, detail=f"Checkpoint salinan belum tersedia: {', '.join(missing)}")

    def emit(event_type: str, **fields: object) -> str:
        return json.dumps({"type": event_type, **fields}, ensure_ascii=False) + "\n"

    def events():
        try:
            # Preview stages match PyTorch's torchvision/PIL preprocessing.
            resized = transforms.Resize((IMAGE_SIZE, IMAGE_SIZE))(image)
            yield emit("resize", image=image_data_url(resized), size=IMAGE_SIZE)

            processed = ahs(resized)
            yield emit("ahs", image=image_data_url(processed))

            with INFERENCE_LOCK:
                for name, path in paths.items():
                    yield emit("model_start", scenario=name)
                    outcome = run_one_model(name, path, image, torch.device("cuda"))
                    yield emit("model_result", scenario=name, result=outcome)

            yield emit("complete", processed_models=4)
        except Exception as exc:
            logging.getLogger("uvicorn.error").exception(
                "Analisis streaming gagal: %s", type(exc).__name__
            )
            yield emit("error", detail="Analisis gagal. Periksa log server FastAPI.")

    return StreamingResponse(
        events(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )
