import cv2
import mydetect          # your custom ADAS/drowsiness model (if still used)
import mydetect_coco     # new COCO model
import myfatigue
import time
import numpy as np


def frametest(frame):
    ret = []
    labellist = []
    tstart = time.time()

    # Guard: invalid / empty frame
    if frame is None:
        return [labellist, 0.0, 0.0], frame
    frame = np.asarray(frame)
    if frame.size == 0:
        return [labellist, 0.0, 0.0], frame

    # --------------------------------------------------
    # 1) Fatigue metrics (eyes / mouth) from your code
    # --------------------------------------------------
    frame, eye, mouth = myfatigue.detfatigue(frame)

    # --------------------------------------------------
    # 2) Your existing YOLO actions (if still needed)
    #    This is your custom best.pt model.
    # --------------------------------------------------
    action = mydetect.predict(frame)
    for label, prob, xyxy in action:
        labellist.append(label)
        left = int(xyxy[0])
        top = int(xyxy[1])
        right = int(xyxy[2])
        bottom = int(xyxy[3])
        text = f"{label} {prob:.2f}"
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 1)
        cv2.putText(frame, text, (left, top - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 1)

    # --------------------------------------------------
    # 3) COCO YOLOv5s actions (phone, bottle, etc.)
    # --------------------------------------------------
    coco_actions = mydetect_coco.predict(frame)
    for label, prob, xyxy in coco_actions:
        labellist.append(label)
        left = int(xyxy[0])
        top = int(xyxy[1])
        right = int(xyxy[2])
        bottom = int(xyxy[3])
        text = f"{label} {prob:.2f}"
        # draw in different color to distinguish (blue)
        cv2.rectangle(frame, (left, top), (right, bottom), (255, 0, 0), 1)
        cv2.putText(frame, text, (left, top - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 1)

    # --------------------------------------------------
    # 4) Pack return values
    # --------------------------------------------------
    ret.append(labellist)
    ret.append(round(eye, 3))
    ret.append(round(mouth, 3))

    tend = time.time()
    fps = 1 / (tend - tstart + 1e-6)
    fps_txt = f"{fps:.2f} fps"
    cv2.putText(frame, fps_txt, (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 1)

    return ret, frame
