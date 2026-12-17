"""Verifies the web app environment: packages, model files and one real inference."""
import importlib
import sys
from pathlib import Path

ok = True


def check(name, import_name=None):
    global ok
    try:
        m = importlib.import_module(import_name or name)
        print(f"  ok   {name} {getattr(m, '__version__', '')}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"  FAIL {name}: {e}")


print(f"Python {sys.version.split()[0]}")
for pkg, mod in [("fastapi", None), ("uvicorn", None), ("python-multipart", "multipart"),
                 ("onnxruntime", None), ("opencv", "cv2"), ("numpy", None)]:
    check(pkg, mod)

base = Path(__file__).parent
for f in ["models/backbone_efficientnet_b0.onnx", "models/haarcascade_frontalface_default.xml"]:
    exists = (base / f).exists()
    ok &= exists
    print(f"  {'ok  ' if exists else 'FAIL'} {f}")

if ok:
    import numpy as np
    import onnxruntime as ort
    from preprocess import build_input
    s = ort.InferenceSession(str(base / "models/backbone_efficientnet_b0.onnx"), providers=["CPUExecutionProvider"])
    x, _ = build_input(np.random.RandomState(0).randint(0, 255, (256, 256, 3), dtype=np.uint8))
    feats, prob = s.run(None, {"image": x})
    print(f"  ok   model inference: features {feats.shape}, p_fake={float(prob[0]):.3f}")

print("\nEnvironment OK" if ok else "\nEnvironment has problems, see FAIL lines above.")
sys.exit(0 if ok else 1)
