import numpy as np
import cv2
import torch
from numpy import random
from pathlib import Path
import sys

# ---------------------------------------------------------------------
# Add local YOLOv5 repo (yolo_code) to path
# ---------------------------------------------------------------------
YOLO_ROOT = Path(__file__).resolve().parent / "yolo_code"
sys.path.insert(0, str(YOLO_ROOT))

from utils.general import (
    check_img_size,
    non_max_suppression,
    scale_boxes,
    set_logging,
)
from utils.torch_utils import select_device, time_sync
from models.common import DetectMultiBackend


def scale_coords(img1_shape, coords, img0_shape, ratio_pad=None):
    # Backwards‑compat alias for old code
    return scale_boxes(img1_shape, coords, img0_shape, ratio_pad)


def time_synchronized():
    return time_sync()


def letterbox(img, new_shape=(640, 640), color=(114, 114, 114),
              auto=True, scaleFill=False, scaleup=True):
    shape = img.shape[:2]  # current shape [h, w]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)

    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    if not scaleup:
        r = min(r, 1.0)

    ratio = (r, r)
    new_unpad = (int(round(shape[1] * r)), int(round(shape[0] * r)))
    dw, dh = new_shape[1] - new_unpad[0], new_shape[0] - new_unpad[1]
    if auto:
        dw, dh = np.mod(dw, 32), np.mod(dh, 32)
    elif scaleFill:
        dw, dh = 0.0, 0.0
        new_unpad = (new_shape[1], new_shape[0])
        ratio = (new_shape[1] / shape[1], new_shape[0] / shape[0])

    dw /= 2
    dh /= 2

    if shape[::-1] != new_unpad:
        img = cv2.resize(img, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    img = cv2.copyMakeBorder(
        img, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color
    )
    return img, ratio, (dw, dh)


# ---------------------------------------------------------------------
# Model configuration and loading (YOLOv5)
# ---------------------------------------------------------------------
weights = r"weights/best.pt"   # YOLOv5 model trained in Colab
opt_device = ""                # auto CPU / GPU
imgsz = 640
opt_conf_thres = 0.35
opt_iou_thres = 0.45

set_logging()
device = select_device(opt_device)
half = device.type != "cpu"

model = DetectMultiBackend(weights, device=device, dnn=False, data=None, fp16=half)
stride, names, pt = model.stride, model.names, model.pt
imgsz = check_img_size(imgsz, s=stride)
colors = [[random.randint(0, 255) for _ in range(3)] for _ in names]


# ---------------------------------------------------------------------
# Inference
# ---------------------------------------------------------------------
def predict(im0s):
    """Run YOLOv5 detection on a single BGR image and return [label, prob, xyxy] list."""
    if im0s is None:
        return []

    # Warmup once
    img = torch.zeros((1, 3, imgsz, imgsz), device=device)
    _ = model(img.half() if half else img)

    # Letterbox
    img = letterbox(im0s, new_shape=imgsz)[0]

    # BGR -> RGB, CHW
    img = img[:, :, ::-1].transpose(2, 0, 1)
    img = np.ascontiguousarray(img)

    img = torch.from_numpy(img).to(device)
    img = img.half() if half else img.float()
    img /= 255.0
    if img.ndimension() == 3:
        img = img.unsqueeze(0)

    with torch.no_grad():
        pred = model(img)[0]

    pred = non_max_suppression(pred, opt_conf_thres, opt_iou_thres)

    ret = []
    for det in pred:
        if len(det):
            det[:, :4] = scale_coords(img.shape[2:], det[:, :4], im0s.shape).round()
            for *xyxy, conf, cls in reversed(det):
                label = names[int(cls)]
                prob = round(float(conf) * 100.0, 2)
                ret.append([label, prob, xyxy])

    return ret
