"""Endless runner game logic and rendering, all pygame primitives (no images)."""

import json
import os
import random

import pygame

import config as C

HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.json")


def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE) as f:
                return json.load(f).get("highscore", 0)
        except Exception:
            return 0
    return 0


def save_highscore(value):
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump({"highscore": value}, f)


class Duck:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = C.DUCK_X
        self.y = C.GROUND_Y - C.DUCK_H
        self.vel_y = 0.0
        self.jumps_used = 0
        self.max_jumps = 1
        self.ducking = False
        self.on_ground = True
        self.anim_t = 0.0

    @property
    def height(self):
        return C.DUCK_CROUCH_H if self.ducking else C.DUCK_H

    @property
    def rect(self):
        h = self.height
        y = self.y + (C.DUCK_H - h) if self.ducking else self.y
        return pygame.Rect(int(self.x), int(y), C.DUCK_W, h)

    def jump(self, double=False):
        if self.on_ground:
            self.vel_y = C.JUMP_VELOCITY
            self.on_ground = False
            self.jumps_used = 1
        elif double and self.jumps_used < 2:
            self.vel_y = C.DOUBLE_JUMP_VELOCITY
            self.jumps_used = 2

    def start_duck(self):
        if self.on_ground:
            self.ducking = True

    def stop_duck(self):
        self.ducking = False

    def update(self, dt):
        self.anim_t += dt
        if not self.on_ground:
            self.vel_y += C.GRAVITY * dt
            self.y += self.vel_y * dt
            ground_top = C.GROUND_Y - C.DUCK_H
            if self.y >= ground_top:
                self.y = ground_top
                self.vel_y = 0
                self.on_ground = True
                self.jumps_used = 0

    def draw(self, surf, palette, night):
        r = self.rect
        body_color = palette["duck_body"]
        beak_color = palette["duck_beak"]
        bob = 0
        if self.on_ground and not self.ducking:
            bob = int(2 * abs((self.anim_t * 8) % 2 - 1))
        cx, cy = r.centerx, r.centery - bob
        w, h = r.width, r.height

        # body
        pygame.draw.ellipse(surf, body_color, (r.x, r.y - bob, w, h))
        # wing
        wing_rect = (r.x + w * 0.15, r.y - bob + h * 0.35, w * 0.4, h * 0.35)
        pygame.draw.ellipse(surf, C.GOLD, wing_rect)
        # head
        head_r = max(8, h // 3)
        head_x = r.right - head_r // 2
        head_y = r.y - bob + (0 if self.ducking else -head_r // 3)
        pygame.draw.circle(surf, body_color, (head_x, head_y + head_r), head_r)
        # beak
        pygame.draw.polygon(surf, beak_color, [
            (head_x + head_r - 2, head_y + head_r),
            (head_x + head_r + 12, head_y + head_r - 3),
            (head_x + head_r + 12, head_y + head_r + 5),
        ])
        # eye
        eye_color = C.BLACK
        pygame.draw.circle(surf, eye_color, (head_x + 3, head_y + head_r - 4), 2)
        # feet (only when on ground and not ducking)
        if self.on_ground:
            foot_y = r.bottom - bob
            leg_off = 2 if int(self.anim_t * 10) % 2 == 0 else -2
            pygame.draw.line(surf, C.BROWN, (r.x + 10, foot_y), (r.x + 10 + leg_off, foot_y + 6), 3)
            pygame.draw.line(surf, C.BROWN, (r.x + w - 12, foot_y), (r.x + w - 12 - leg_off, foot_y + 6), 3)
        # shield glow
        if night:
            pass


class Obstacle:
    KIND_BIRD = "bird"
    KIND_ROCK = "rock"
    KIND_PUDDLE = "puddle"

    def __init__(self, kind, x):
        self.kind = kind
        self.x = x
        self.passed = False
        if kind == self.KIND_BIRD:
            self.w, self.h = 40, 28
            self.y = C.GROUND_Y - C.DUCK_H - 46  # flies at duck-head height when standing
            self.flap_t = random.random() * 10
        elif kind == self.KIND_ROCK:
            self.w, self.h = 34, 30
            self.y = C.GROUND_Y - self.h
        else:  # puddle
            self.w, self.h = 54, 10
            self.y = C.GROUND_Y - self.h

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, dt, speed):
        self.x -= speed * dt
        if self.kind == self.KIND_BIRD:
            self.flap_t += dt

    def draw(self, surf):
        r = self.rect
        if self.kind == self.KIND_BIRD:
            flap = abs((self.flap_t * 6) % 2 - 1)
            wing_y = r.y - int(flap * 8)
            pygame.draw.ellipse(surf, (90, 90, 100), r)
            pygame.draw.polygon(surf, (60, 60, 70), [
                (r.x, r.centery), (r.x - 14, wing_y), (r.x + 6, r.centery - 4)
            ])
            pygame.draw.polygon(surf, (60, 60, 70), [
                (r.right, r.centery), (r.right + 14, wing_y), (r.right - 6, r.centery - 4)
            ])
            pygame.draw.polygon(surf, C.RED, [(r.right - 4, r.centery - 2), (r.right + 8, r.centery), (r.right - 4, r.centery + 2)])
        elif self.kind == self.KIND_ROCK:
            pygame.draw.polygon(surf, C.GREY, [
                (r.x, r.bottom), (r.x + r.w * 0.2, r.y), (r.x + r.w * 0.6, r.y + 2),
                (r.right, r.bottom), (r.x, r.bottom)
            ])
            pygame.draw.polygon(surf, (90, 90, 90), [
                (r.x + r.w * 0.2, r.y), (r.x + r.w * 0.5, r.y + 6), (r.x + r.w * 0.35, r.y + 12)
            ])
        else:
            pygame.draw.ellipse(surf, (70, 130, 200), r)
            pygame.draw.ellipse(surf, (140, 190, 230), r.inflate(-r.w * 0.4, -r.h * 0.4))


class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.r = 9
        self.collected = False
        self.t = random.random() * 10

    @property
    def rect(self):
        return pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r * 2, self.r * 2)

    def update(self, dt, speed, magnet_target=None):
        self.x -= speed * dt
        self.t += dt
        if magnet_target:
            tx, ty = magnet_target
            dx, dy = tx - self.x, ty - self.y
            dist = max(1.0, (dx ** 2 + dy ** 2) ** 0.5)
            if dist < 220:
                pull = 480 * dt
                self.x += dx / dist * pull
                self.y += dy / dist * pull

    def draw(self, surf):
        squash = abs((self.t * 4) % 2 - 1)
        w = max(4, int(self.r * 2 * (0.5 + 0.5 * squash)))
        pygame.draw.ellipse(surf, C.GOLD, (int(self.x - w / 2), int(self.y - self.r), w, self.r * 2))


class Game:
    def __init__(self):
        self.font = pygame.font.SysFont("consolas", 22, bold=True)
        self.small_font = pygame.font.SysFont("consolas", 15)
        self.big_font = pygame.font.SysFont("consolas", 40, bold=True)
        self.highscore = load_highscore()
        self.reset()

    def reset(self):
        self.duck = Duck()
        self.obstacles = []
        self.coins = []
        self.speed = C.BASE_SCROLL_SPEED
        self.distance = 0.0
        self.score = 0
        self.coin_count = 0
        self.spawn_timer = 1.2
        self.coin_spawn_timer = 1.5
        self.night = False
        self.game_over = False
        self.ground_scroll = 0.0

        self.cooldowns = {k: 0.0 for k in C.COOLDOWNS}
        self.active = {k: 0.0 for k in C.POWERUP_DURATIONS}

    # ---- power-up helpers ----
    def _try_activate(self, name):
        if self.cooldowns[name] <= 0:
            self.cooldowns[name] = C.COOLDOWNS[name]
            self.active[name] = C.POWERUP_DURATIONS[name]
            return True
        return False

    def handle_action(self, action):
        if self.game_over or action is None:
            return
        if action == "jump":
            self.duck.jump(double=False)
        elif action == "double_jump":
            self.duck.jump(double=True)
        elif action == "duck":
            self.duck.start_duck()
        elif action == "sprint":
            self._try_activate("sprint")
        elif action == "slow_motion":
            self._try_activate("slow_motion")
        elif action == "shield":
            self._try_activate("shield")
        elif action == "coin_magnet":
            self._try_activate("coin_magnet")
        elif action == "night_toggle":
            if self.cooldowns["night_toggle"] <= 0:
                self.cooldowns["night_toggle"] = C.COOLDOWNS["night_toggle"]
                self.night = not self.night

    def stop_duck_if_no_gesture(self, gesture):
        if gesture != "fist":
            self.duck.stop_duck()

    def update(self, dt, action):
        if self.game_over:
            self.handle_action(action)
            if action:
                pass
            return

        self.handle_action(action)

        for k in self.cooldowns:
            if self.cooldowns[k] > 0:
                self.cooldowns[k] = max(0.0, self.cooldowns[k] - dt)
        for k in self.active:
            if self.active[k] > 0:
                self.active[k] = max(0.0, self.active[k] - dt)

        time_scale = 0.45 if self.active["slow_motion"] > 0 else 1.0
        sim_dt = dt * time_scale

        speed_mult = 1.6 if self.active["sprint"] > 0 else 1.0
        self.speed = min(C.MAX_SCROLL_SPEED, self.speed + C.SPEEDUP_PER_SEC * sim_dt)
        eff_speed = self.speed * speed_mult * time_scale

        self.duck.update(sim_dt)
        self.distance += eff_speed * dt
        self.ground_scroll = (self.ground_scroll + eff_speed * dt) % 40

        # spawn obstacles
        self.spawn_timer -= sim_dt
        if self.spawn_timer <= 0:
            kind = random.choice([Obstacle.KIND_BIRD, Obstacle.KIND_ROCK, Obstacle.KIND_PUDDLE])
            self.obstacles.append(Obstacle(kind, C.GAME_W + 20))
            self.spawn_timer = max(0.55, random.uniform(1.0, 1.8) - self.speed / 900.0)

        # spawn coins
        self.coin_spawn_timer -= sim_dt
        if self.coin_spawn_timer <= 0:
            y = C.GROUND_Y - random.choice([40, 80, 120])
            self.coins.append(Coin(C.GAME_W + 20, y))
            self.coin_spawn_timer = random.uniform(0.9, 1.6)

        magnet_target = None
        if self.active["coin_magnet"] > 0:
            magnet_target = (self.duck.x + C.DUCK_W / 2, self.duck.y + C.DUCK_H / 2)

        for o in self.obstacles:
            o.update(dt, eff_speed)
        for c in self.coins:
            c.update(dt, eff_speed, magnet_target)

        self.obstacles = [o for o in self.obstacles if o.x + o.w > -10]
        self.coins = [c for c in self.coins if not c.collected and c.x + c.r > -10]

        duck_rect = self.duck.rect
        shield_up = self.active["shield"] > 0
        for o in self.obstacles:
            if duck_rect.colliderect(o.rect):
                if shield_up:
                    o.x = -9999  # consumed by shield
                else:
                    self._end_game()
                    return

        for c in self.coins:
            if not c.collected and duck_rect.colliderect(c.rect):
                c.collected = True
                self.coin_count += 1
                self.score += 10

        self.score = int(self.distance // 10) + self.coin_count * 10

    def _end_game(self):
        self.game_over = True
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)

    # ---- drawing ----
    def draw(self, surf):
        palette = C.NIGHT if self.night else C.DAY
        self._draw_sky(surf, palette)
        self._draw_ground(surf, palette)
        for o in self.obstacles:
            o.draw(surf)
        for c in self.coins:
            c.draw(surf)

        shield_up = self.active["shield"] > 0
        if shield_up:
            r = self.duck.rect.inflate(14, 14)
            pygame.draw.ellipse(surf, C.BLUE, r, 3)
        self.duck.draw(surf, palette, self.night)

        self._draw_hud(surf, palette)

        if self.game_over:
            self._draw_gameover(surf, palette)

    def _draw_sky(self, surf, palette):
        top, bottom = palette["sky_top"], palette["sky_bottom"]
        h = C.GROUND_Y
        for y in range(0, h, 4):
            t = y / h
            color = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            pygame.draw.rect(surf, color, (0, y, C.GAME_W, 4))
        if self.night:
            rnd = random.Random(42)
            for _ in range(40):
                x = rnd.randint(0, C.GAME_W)
                y = rnd.randint(0, C.GROUND_Y - 40)
                pygame.draw.circle(surf, (255, 255, 255), (x, y), 1)

    def _draw_ground(self, surf, palette):
        pygame.draw.rect(surf, palette["ground"], (0, C.GROUND_Y, C.GAME_W, C.GAME_H - C.GROUND_Y))
        pygame.draw.line(surf, palette["ground_line"], (0, C.GROUND_Y), (C.GAME_W, C.GROUND_Y), 3)
        x = -int(self.ground_scroll)
        while x < C.GAME_W:
            pygame.draw.line(surf, palette["ground_line"], (x, C.GROUND_Y + 6), (x + 18, C.GROUND_Y + 6), 3)
            x += 40

    def _draw_hud(self, surf, palette):
        text_color = palette["text"]
        score_surf = self.font.render(f"Score: {self.score}", True, text_color)
        hi_surf = self.small_font.render(f"High: {self.highscore}", True, text_color)
        surf.blit(score_surf, (16, 12))
        surf.blit(hi_surf, (16, 40))

        # power-up cooldown bars, bottom-left stacked
        bar_w, bar_h, gap = 130, 10, 6
        labels = [
            ("sprint", "Sprint", C.GOLD),
            ("slow_motion", "Slow-Mo", C.BLUE),
            ("shield", "Shield", C.GREEN),
            ("coin_magnet", "Magnet", (200, 120, 255)),
        ]
        base_y = C.GAME_H - (bar_h + gap) * len(labels) - 12
        for i, (key, label, color) in enumerate(labels):
            y = base_y + i * (bar_h + gap)
            cooldown = C.COOLDOWNS[key]
            remaining = self.cooldowns[key]
            ready = remaining <= 0
            frac = 0.0 if ready else 1 - remaining / cooldown
            pygame.draw.rect(surf, (0, 0, 0, 0), (12, y, bar_w, bar_h), 0)
            pygame.draw.rect(surf, (60, 60, 60), (12, y, bar_w, bar_h), border_radius=4)
            fill_color = color if ready else tuple(c // 2 for c in color)
            pygame.draw.rect(surf, fill_color, (12, y, int(bar_w * (1 if ready else frac)), bar_h), border_radius=4)
            state = "READY" if ready else f"{remaining:0.1f}s"
            lab = self.small_font.render(f"{label} [{state}]", True, palette["text"])
            surf.blit(lab, (12 + bar_w + 8, y - 2))
            if self.active.get(key, 0) > 0:
                pygame.draw.rect(surf, (255, 255, 255), (12, y, bar_w, bar_h), 2, border_radius=4)

        mode = "NIGHT" if self.night else "DAY"
        mode_surf = self.small_font.render(f"Mode: {mode}", True, text_color)
        surf.blit(mode_surf, (C.GAME_W - 110, 12))

    def _draw_gameover(self, surf, palette):
        overlay = pygame.Surface((C.GAME_W, C.GAME_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surf.blit(overlay, (0, 0))
        title = self.big_font.render("GAME OVER", True, C.RED)
        sub = self.font.render(f"Score: {self.score}   High: {self.highscore}", True, C.WHITE)
        hint = self.small_font.render("Press R to restart", True, C.WHITE)
        surf.blit(title, title.get_rect(center=(C.GAME_W // 2, C.GAME_H // 2 - 40)))
        surf.blit(sub, sub.get_rect(center=(C.GAME_W // 2, C.GAME_H // 2 + 6)))
        surf.blit(hint, hint.get_rect(center=(C.GAME_W // 2, C.GAME_H // 2 + 36)))