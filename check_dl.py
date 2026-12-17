"""Verifies the deep learning environment: PyTorch, GPU, timm, and a 4-channel EfficientNet-B0."""
import sys

import torch
import timm
import sklearn

print(f"Python {sys.version.split()[0]}")
print(f"torch {torch.__version__} | timm {timm.__version__} | scikit-learn {sklearn.__version__}")
if torch.cuda.is_available():
    device = "cuda"
    print(f"GPU: {torch.cuda.get_device_name(0)} (CUDA {torch.version.cuda})")
elif getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
    device = "mps"
    print("GPU: Apple Metal (MPS)")
else:
    device = "cpu"
    print("GPU: none found, training will run on CPU")

# Same architecture as the project: EfficientNet-B0 with 4 input channels (RGB + DFT).
model = timm.create_model("efficientnet_b0", pretrained=False, num_classes=1, in_chans=4).to(device).eval()
with torch.no_grad():
    out = model(torch.randn(2, 4, 224, 224, device=device))
print(f"EfficientNet-B0 (4 channels) forward pass OK on {device}: output {tuple(out.shape)}")
print("\nDeep learning environment OK")
