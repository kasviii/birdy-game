"""Run just the game with keyboard controls, no webcam/MediaPipe needed.
Useful for testing game logic while you sort out the camera/model setup.

Controls: UP/SPACE=jump, D=double jump, DOWN(hold)=duck,
          S=sprint, O=slow motion, H=shield, M=coin magnet, N=night toggle, R=restart
"""

import sys
import pygame

import config as C
from game import Game


def main():
    pygame.init()
    screen = pygame.display.set_mode((C.GAME_W, C.GAME_H))
    pygame.display.set_caption("Duck Runner (keyboard test mode)")
    clock = pygame.time.Clock()
    game = Game()

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        action = None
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
        if keys[pygame.K_DOWN]:
            action = "duck"
        else:
            game.duck.stop_duck()

        game.update(dt, action)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
