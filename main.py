"""Gesture-controlled Duck Runner.

Two windows:
  - "Hand Tracking" (OpenCV): webcam feed with hand skeleton + gesture label
  - "Duck Runner" (Pygame): the game itself

Run:  python main.py
Quit: press Q in the camera window, ESC in the game window, or close either.
Restart after game over: press R in the game window.

Keyboard fallback (in case webcam/gestures aren't available):
  UP/SPACE = jump, D = double jump, DOWN = duck (hold),
  S = sprint, O = slow motion, H = shield, M = coin magnet, N = night toggle
"""

import os

os.environ["SDL_VIDEO_WINDOW_POS"] = "560,60"

import sys

import cv2
import pygame

import config as C
from gesture_detector import GestureDetector, HAND_CONNECTIONS
from game import Game

CAM_WINDOW = "Hand Tracking"


def draw_landmarks(frame, hand_landmarks_list, gesture):
    h, w = frame.shape[:2]
    if hand_landmarks_list:
        lm = hand_landmarks_list[0]
        points = [(int(p.x * w), int(p.y * h)) for p in lm]
        for a, b in HAND_CONNECTIONS:
            cv2.line(frame, points[a], points[b], (0, 255, 120), 2)
        for p in points:
            cv2.circle(frame, p, 4, (0, 200, 255), -1)

    cv2.rectangle(frame, (0, 0), (w, 40), (20, 20, 20), -1)
    label = C.GESTURE_LABELS.get(gesture, gesture)
    cv2.putText(frame, f"Gesture: {label}", (10, 27),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 180), 2)
    return frame


def main():
    if not os.path.exists(C.MODEL_PATH):
        print(f"ERROR: '{C.MODEL_PATH}' not found. See README.md to download it.")
        sys.exit(1)

    cv2.namedWindow(CAM_WINDOW)
    cv2.moveWindow(CAM_WINDOW, 40, 60)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, C.CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, C.CAM_H)
    if not cap.isOpened():
        print("ERROR: could not open webcam (index 0).")
        sys.exit(1)

    detector = GestureDetector(C.MODEL_PATH)

    pygame.init()
    screen = pygame.display.set_mode((C.GAME_W, C.GAME_H))
    pygame.display.set_caption("Duck Runner")
    clock = pygame.time.Clock()

    game = Game()

    running = True
    last_gesture = "none"

    while running:
        dt = clock.tick(60) / 1000.0

        ok, frame = cap.read()
        gesture = "none"
        if ok:
            frame = cv2.flip(frame, 1)
            result, gesture = detector.process(frame)
            frame = draw_landmarks(frame, result.hand_landmarks, gesture)
            cv2.imshow(CAM_WINDOW, frame)

        action = None
        if gesture == "fist":
            action = "duck"
        elif gesture != "none" and gesture != last_gesture:
            action = C.GESTURE_ACTIONS.get(gesture)
        last_gesture = gesture

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r and game.game_over:
                    game.reset()
                key_map = {
                    pygame.K_UP: "jump", pygame.K_SPACE: "jump",
                    pygame.K_d: "double_jump",
                    pygame.K_s: "sprint",
                    pygame.K_o: "slow_motion",
                    pygame.K_h: "shield",
                    pygame.K_m: "coin_magnet",
                    pygame.K_n: "night_toggle",
                }
                if event.key in key_map:
                    action = key_map[event.key]
        keys = pygame.key.get_pressed()
        holding_duck = (gesture == "fist") or keys[pygame.K_DOWN]
        if holding_duck:
            action = "duck"
        else:
            game.duck.stop_duck()

        game.update(dt, action)
        game.draw(screen)
        pygame.display.flip()

        if cv2.waitKey(1) & 0xFF == ord("q"):
            running = False

    cap.release()
    cv2.destroyAllWindows()
    detector.close()
    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()