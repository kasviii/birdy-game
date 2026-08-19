# Gesture-Controlled Duck Runner

Endless runner controlled entirely by hand gestures via a webcam (MediaPipe),
rendered with pygame primitives (no image files yet — sprites come later).

## Setup

```bash
python3.11 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Download the hand landmark model

The game needs `hand_landmarker.task` in the project root (same model file
used by the finger-draw project).

```bash
curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

(Or download manually from the MediaPipe model page and place it next to `main.py`.)

## Run

```bash
python main.py
```

Two windows open side by side: **Hand Tracking** (left, webcam + skeleton +
gesture label) and **Duck Runner** (right, the game).

If your webcam is a different index than 0, edit `cv2.VideoCapture(0)` in `main.py`.

### Test without a webcam

While you're tuning game feel, you don't need the camera at all:

```bash
python test_keyboard_only.py
```

## Controls

| Gesture | Keyboard fallback | Action |
|---|---|---|
| ☝️ Index only up | ↑ / Space | Jump |
| ✌️ Peace sign | D | Double jump (mid-air) |
| ✊ Fist (hold) | ↓ (hold) | Duck / crouch |
| 🤙 Shaka (thumb+pinky) | S | Sprint boost (cooldown 6s) |
| 🖐️ Open palm | O | Slow motion (cooldown 8s) |
| 🤘 Devil horns | H | Shield — absorbs one hit (cooldown 12s) |
| 👌 OK sign | M | Coin magnet (cooldown 10s) |
| 👍 Thumbs up | N | Toggle night mode |

`R` restarts after game over. `Esc` quits the game window, `Q` quits the camera window.

## Known tuning notes

Gesture classification in `gesture_detector.py` is rule-based geometry (finger
up/down + distance thresholds), not a trained classifier — it's a good starting
point but webcam angle/lighting/hand size will affect it. If a gesture
misfires or won't trigger:

- Open `gesture_detector.py` → `classify_gesture()`
- The main knobs are the `margin=0.02` in `_finger_up()` (how far a fingertip
  must clear its knuckle to count as "up") and the `0.12` / `0.045` thresholds
  in `thumb_extended` / `ok_pinch`.
- Test one gesture at a time by temporarily printing `gesture` in `main.py`'s
  loop to see what's being detected.

## What's next (sprites)

Once the primitive version feels good, we'll swap `Duck.draw()`,
`Obstacle.draw()`, and `Coin.draw()` over to `pygame.image.load()` spritesheets
frame-by-frame — the game loop and collision logic won't need to change, only
the drawing calls. Let me know when you're ready and I'll walk you through it.

## Deployment

This is a native desktop app (webcam + native windows) so it can't go on
GitHub Pages or Streamlit as-is — see the earlier conversation for why. Two
realistic paths:

1. **Local project (recommended for now):** just commit this folder to
   GitHub. Anyone can `git clone`, `pip install -r requirements.txt`, download
   the model, and run it.
2. **Shareable executable (later, if you want):** once it's polished, package
   with PyInstaller (`pyinstaller --onefile main.py`) and upload the resulting
   binary to itch.io as a downloadable game — not one-click in-browser, but a
   simple download-and-run for players.
