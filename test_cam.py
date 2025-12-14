import cv2

for idx in range(4):
    cap = cv2.VideoCapture(idx)
    if cap.isOpened():
        print(f"Camera index {idx} works")
        cap.release()
    else:
        print(f"Camera index {idx} not available")
