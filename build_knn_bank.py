"""Build the k-NN reference bank used for 'most similar source'.

Put your training images in one folder per source, for example:

    reference_images/
        real/            <- folders whose name starts with "real" are treated as real
        stylegan/
        pggan/
        starGAN/
        celeb_df/
        faceapp/

Then run (inside the activated environment):

    python build_knn_bank.py --root reference_images

The images should already be face crops, like the training data. Output: models/knn_bank.npz.
Optional: models/source_names.json maps folder names to display names, e.g. {"stylegan": "StyleGAN family"}.
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from preprocess import build_input

EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="folder that contains one sub-folder per source")
    ap.add_argument("--out", default="models/knn_bank.npz")
    ap.add_argument("--model", default="models/backbone_efficientnet_b0.onnx")
    ap.add_argument("--max-per-class", type=int, default=500, help="images sampled per source folder")
    ap.add_argument("--batch", type=int, default=32)
    args = ap.parse_args()

    root = Path(args.root)
    classes = sorted(p for p in root.iterdir() if p.is_dir())
    if not classes:
        raise SystemExit(f"No sub-folders found in {root}")
    session = ort.InferenceSession(args.model, providers=["CPUExecutionProvider"])
    rng = random.Random(0)

    feats, labels, is_fake = [], [], []
    for cls_dir in classes:
        files = [p for p in cls_dir.rglob("*") if p.suffix.lower() in EXT]
        rng.shuffle(files)
        files = files[: args.max_per_class]
        fake = not cls_dir.name.lower().startswith("real")
        print(f"{cls_dir.name:<25} {len(files):>5} images  ({'fake' if fake else 'real'})")
        batch = []

        def flush():
            if batch:
                f, _ = session.run(None, {"image": np.concatenate(batch)})
                feats.append(f.astype(np.float16))
                labels.extend([cls_dir.name] * len(f))
                is_fake.extend([fake] * len(f))
                batch.clear()

        for p in files:
            img = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)  # works with any path
            if img is None:
                continue
            batch.append(build_input(img)[0])
            if len(batch) == args.batch:
                flush()
        flush()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, features=np.concatenate(feats), labels=np.array(labels),
                        is_fake=np.array(is_fake, dtype=bool))
    print(f"\nSaved {len(labels)} embeddings to {out} ({out.stat().st_size / 1e6:.1f} MB). Restart the app to use it.")


if __name__ == "__main__":
    main()
