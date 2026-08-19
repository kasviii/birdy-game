"""Hand tracking + gesture classification using MediaPipe Tasks HandLandmarker."""

import math
import time

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# Landmark indices (MediaPipe hand model, 21 points)
WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20

# Fixed skeleton connections for the 21-point hand model (avoids depending on
# the legacy mp.solutions module, which isn't bundled in every mediapipe build).
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),          # index
    (5, 9), (9, 10), (10, 11), (11, 12),     # middle
    (9, 13), (13, 14), (14, 15), (15, 16),   # ring
    (13, 17), (17, 18), (18, 19), (19, 20),  # pinky
    (0, 17),                                  # palm base
]


def _finger_up(lm, tip, pip, margin=0.02):
    return lm[tip].y < lm[pip].y - margin


def _dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def classify_gesture(lm):
    """Rule-based classifier over 21 normalized hand landmarks.

    This is heuristic, not ML-trained — if a gesture misfires for your hand/
    camera angle, tweak the margins/thresholds below (they're the most
    common thing that needs tuning per webcam).
    """
    index_up = _finger_up(lm, INDEX_TIP, INDEX_PIP)
    middle_up = _finger_up(lm, MIDDLE_TIP, MIDDLE_PIP)
    ring_up = _finger_up(lm, RING_TIP, RING_PIP)
    pinky_up = _finger_up(lm, PINKY_TIP, PINKY_PIP)

    thumb_extended = _dist(lm[THUMB_TIP], lm[INDEX_MCP]) > 0.12
    thumb_up = lm[THUMB_TIP].y < lm[THUMB_IP].y < lm[THUMB_MCP].y
    ok_pinch = _dist(lm[THUMB_TIP], lm[INDEX_TIP]) < 0.045

    count_up = sum([index_up, middle_up, ring_up, pinky_up])

    # OK sign: thumb+index pinched together, other three fingers up
    if ok_pinch and middle_up and ring_up and pinky_up:
        return "ok_sign"

    # Open palm: all five extended
    if count_up == 4 and thumb_extended:
        return "open_palm"

    # Thumbs up: thumb the only thing up, pointing upward
    if count_up == 0 and thumb_up and thumb_extended:
        return "thumbs_up"

    # Fist: everything curled, including thumb
    if count_up == 0 and not thumb_up:
        return "fist"

    # Peace sign: index + middle up only
    if index_up and middle_up and not ring_up and not pinky_up:
        return "peace"

    # Devil horns: index + pinky up, middle + ring down
    if index_up and pinky_up and not middle_up and not ring_up:
        return "devil_horns"

    # Shaka (pinky + thumb out): pinky up, thumb extended, rest down
    if pinky_up and thumb_extended and not index_up and not middle_up and not ring_up:
        return "shaka"

    # Index only up
    if index_up and not middle_up and not ring_up and not pinky_up:
        return "index_up"

    return "none"


class GestureDetector:
    def __init__(self, model_path, num_hands=1):
        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=num_hands,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.6,
            min_tracking_confidence=0.6,
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)
        self._start = time.time()

    def process(self, bgr_frame):
        """Run detection on a BGR frame. Returns (result, gesture_name)."""
        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = int((time.time() - self._start) * 1000)
        result = self.landmarker.detect_for_video(mp_image, timestamp_ms)
        gesture = "none"
        if result.hand_landmarks:
            gesture = classify_gesture(result.hand_landmarks[0])
        return result, gesture

    def close(self):
        self.landmarker.close()