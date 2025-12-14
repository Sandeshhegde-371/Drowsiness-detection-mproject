import sys
from pathlib import Path
import torch

# ------------------------------------------------------------------
# 1) Add local YOLOv5 repo (yolo_code) to Python path
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
YOLO_ROOT = ROOT / "yolo_code"          # this folder contains models/, utils/, etc.
sys.path.insert(0, str(YOLO_ROOT))

# Import YOLOv5 DetectionModel so 'models.yolo.DetectionModel' exists
from models.yolo import DetectionModel  # noqa: F401

# ------------------------------------------------------------------
# 2) Load original checkpoint and save clean state_dict
# ------------------------------------------------------------------
src = ROOT / "weights" / "best.pt"
dst = ROOT / "weights" / "best_clean.pt"

print("Loading:", src)
ckpt = torch.load(src, map_location="cpu", weights_only=False)
print("Checkpoint type:", type(ckpt))
print("Checkpoint keys:", ckpt.keys())

if "model" in ckpt and hasattr(ckpt["model"], "state_dict"):
    state = ckpt["model"].state_dict()
elif "ema" in ckpt and hasattr(ckpt["ema"], "state_dict"):
    state = ckpt["ema"].state_dict()
else:
    state = ckpt

torch.save(state, dst)
print("Saved cleaned weights to:", dst)
