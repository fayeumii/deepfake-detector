"""FastAPI backend for the deepfake detector (EfficientNet-B0, 4-channel RGB+DFT, ONNX)."""
from __future__ import annotations

import base64
import json
import logging
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from knn import SourceBank
from preprocess import build_input

BASE = Path(__file__).parent
MODEL_PATH = BASE / "models" / "backbone_efficientnet_b0.onnx"
THRESHOLD = 0.5          # report: image is Fake when p >= 0.5
MAX_BYTES = 10 * 1024 * 1024
MAX_SIDE = 4096
FACE_MARGIN = 0.30       # extra context around the detected face box

# Privacy: log latency and predictions only, never the uploaded images (report, Section 6).
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger("deepfake")

session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
# Cascade file is bundled because OpenCV 5 no longer ships it.
face_cascade = cv2.CascadeClassifier(str(BASE / "models" / "haarcascade_frontalface_default.xml"))
if face_cascade.empty():
    raise RuntimeError("Could not load models/haarcascade_frontalface_default.xml")

# Optional reference bank for "most similar source" (built with build_knn_bank.py).
bank = SourceBank.load(BASE / "models" / "knn_bank.npz", BASE / "models" / "source_names.json")
log.info("k-NN source bank: %s", f"{len(bank.labels)} fake embeddings" if bank else "not installed")

app = FastAPI(title="VeriFace")


def find_face(bgr: np.ndarray):
    """Largest frontal face as (x, y, w, h) in original pixels, or None."""
    h, w = bgr.shape[:2]
    scale = 640 / max(h, w) if max(h, w) > 640 else 1.0
    small = cv2.resize(bgr, None, fx=scale, fy=scale) if scale < 1 else bgr
    gray = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
    min_side = max(30, int(min(gray.shape) * 0.08))
    faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(min_side, min_side))
    if len(faces) == 0:
        return None
    x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
    return tuple(int(v / scale) for v in (x, y, fw, fh))


def square_crop(bgr: np.ndarray, box, margin: float):
    """Square crop around the box with margin, clipped to the image. Returns crop and its box."""
    h, w = bgr.shape[:2]
    x, y, fw, fh = box
    cx, cy = x + fw / 2, y + fh / 2
    side = max(fw, fh) * (1 + 2 * margin)
    x0, y0 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
    x1, y1 = int(min(w, cx + side / 2)), int(min(h, cy + side / 2))
    return bgr[y0:y1, x0:x1], (x0, y0, x1 - x0, y1 - y0)


def png_b64(arr: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", arr)
    return "data:image/png;base64," + base64.b64encode(buf).decode()


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_PATH.name}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    t0 = time.perf_counter()
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image is larger than 10 MB. Upload a smaller file.")
    bgr = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if bgr is None:
        raise HTTPException(415, "Could not read this file as an image. Use a JPG, PNG or WebP.")
    h, w = bgr.shape[:2]
    if max(h, w) > MAX_SIDE:
        raise HTTPException(413, f"Image is larger than {MAX_SIDE}px on its longest side.")
    if min(h, w) < 32:
        raise HTTPException(422, "Image is too small to analyse.")

    box = find_face(bgr)
    if box is not None:
        crop, crop_box = square_crop(bgr, box, FACE_MARGIN)
    else:
        crop, crop_box = bgr, (0, 0, w, h)

    x, dft = build_input(crop)
    t1 = time.perf_counter()
    feats, e2e = session.run(None, {"image": x})
    infer_ms = (time.perf_counter() - t1) * 1000
    p_fake = float(np.clip(e2e[0], 0.0, 1.0))
    label = "Fake" if p_fake >= THRESHOLD else "Real"
    similar = bank.query(feats[0]) if (bank is not None and label == "Fake") else None

    total_ms = (time.perf_counter() - t0) * 1000
    log.info("predict label=%s p_fake=%.4f face=%s infer_ms=%.1f total_ms=%.1f",
             label, p_fake, box is not None, infer_ms, total_ms)

    spectrum = cv2.applyColorMap((dft * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    preview = cv2.resize(crop, (224, 224), interpolation=cv2.INTER_AREA)
    return {
        "label": label,
        "p_fake": round(p_fake, 4),
        "threshold": THRESHOLD,
        "similar_source": similar,
        "face_found": box is not None,
        "image_size": [w, h],
        "crop_box": list(crop_box),
        "face_box": list(box) if box else None,
        "crop_png": png_b64(preview),
        "spectrum_png": png_b64(spectrum),
        "inference_ms": round(infer_ms, 1),
        "total_ms": round(total_ms, 1),
    }


PAGES = {"/": "index.html", "/saved": "saved.html", "/how-it-works": "how-it-works.html", "/about": "about.html"}


def _page(name: str):
    def handler():
        return FileResponse(BASE / "static" / name)
    return handler


for route, filename in PAGES.items():
    app.add_api_route(route, _page(filename), methods=["GET"], include_in_schema=False)


@app.get("/detect", include_in_schema=False)
def old_detect_url():
    return RedirectResponse("/")


@app.get("/samples")
def samples():
    """Sample images listed in static/samples/samples.json (empty list if none were added)."""
    folder = BASE / "static" / "samples"
    manifest = folder / "samples.json"
    if not manifest.exists():
        return []
    try:
        items = json.loads(manifest.read_text(encoding="utf-8"))
    except ValueError:
        return []
    out = []
    for it in items:
        name = Path(str(it.get("file", ""))).name
        if name and (folder / name).is_file():
            out.append({"title": it.get("title", name), "subtitle": it.get("subtitle", ""),
                        "url": f"/static/samples/{name}"})
    return out


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
