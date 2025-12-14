# mydetect_coco.py
import torch

COCO_WEIGHTS = r"E:/Drowsiness detection/weights/yolov5s.pt"  # your downloaded file

# use remote repo, no source='local'
coco_model = torch.hub.load(
    'ultralytics/yolov5',   # remote Ultralytics repo
    'custom',
    path=COCO_WEIGHTS,      # local weights
    force_reload=False
)

INTEREST = {"cell phone", "bottle"}  # add more if needed

def predict(frame):
    results = coco_model(frame, size=640)
    dets = []
    for *xyxy, conf, cls in results.xyxy[0]:
        name = coco_model.names[int(cls)]
        if name in INTEREST:
            dets.append((name, float(conf), xyxy))
    return dets
