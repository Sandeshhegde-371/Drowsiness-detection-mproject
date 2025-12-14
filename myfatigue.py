from scipy.spatial import distance as dist
from imutils import face_utils  # kept for compatibility, not strictly required
import numpy as np
import cv2
import mediapipe as mp


def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    ear = (A + B) / (2.0 * C)
    return ear


def mouth_aspect_ratio(mouth):
    A = np.linalg.norm(mouth[2] - mouth[10])
    B = np.linalg.norm(mouth[4] - mouth[8])
    C = np.linalg.norm(mouth[0] - mouth[6])
    mar = (A + B) / (2.0 * C)
    return mar


print("[INFO] loading MediaPipe Face Mesh...")

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
)

# Landmark indices for EAR/MAR with MediaPipe Face Mesh
# Taken from common examples. [web:86][web:93]
RIGHT_EYE_IDS = [33, 159, 158, 133, 153, 145]
LEFT_EYE_IDS  = [362, 380, 374, 263, 386, 385]
MOUTH_IDS     = [78, 308, 13, 14, 82, 87, 312, 317, 0, 17, 61, 291]


def detfatigue(frame):
    if frame is None:
        return frame, 0.0, 0.0

    frame = np.asarray(frame)
    if frame.size == 0:
        return frame, 0.0, 0.0

    if frame.dtype != np.uint8:
        frame = cv2.normalize(
            frame, None, alpha=0, beta=255,
            norm_type=cv2.NORM_MINMAX
        ).astype(np.uint8)

    bgr = frame
    h, w = bgr.shape[:2]

    # MediaPipe expects RGB
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    eyear = 0.0
    mouthar = 0.0

    if results.multi_face_landmarks:
        face_landmarks = results.multi_face_landmarks[0]
        pts = np.array(
            [
                [lm.x * w, lm.y * h]
                for lm in face_landmarks.landmark
            ],
            dtype=np.float32,
        )

        # Eyes
        right_eye = pts[RIGHT_EYE_IDS]
        left_eye = pts[LEFT_EYE_IDS]

        leftEAR = eye_aspect_ratio(left_eye)
        rightEAR = eye_aspect_ratio(right_eye)
        eyear = (leftEAR + rightEAR) / 2.0

        # Mouth (use 12 points mapped to 13 points formula style)
        mouth = pts[MOUTH_IDS]
        # Reorder to match original MAR function needs (0..11)
        # indices: 0‑11 already; we just pass them
        mouthar = mouth_aspect_ratio(mouth)

        # Draw landmarks and hulls
        for p in np.vstack([left_eye, right_eye, mouth]).astype(int):
            cv2.circle(bgr, tuple(p), 1, (0, 255, 0), -1)

    return bgr, eyear, mouthar
