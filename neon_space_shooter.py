"""
Neon Space Shooter
A single-file, dependency-free arcade game built with Python's built-in tkinter.

How to run:
    python neon_space_shooter.py

Controls:
    Left / Right Arrows  or  A / D  -> Move
    Space                            -> Shoot
    P                                -> Pause
    R (while game over)              -> Restart
    Escape                           -> Quit
"""

import math
import os
import random
import time
from tkinter import Tk, Canvas, Frame, Label, Button, font as tkfont


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WIDTH = 900
HEIGHT = 650
FPS = 60
DT = 1.0 / FPS

BG_COLOR = "#0b0f19"
HUD_BG = "#111827"
TEXT_COLOR = "#e2e8f0"
ACCENT = "#06b6d4"          # cyan
ACCENT2 = "#d946ef"         # magenta
ACCENT3 = "#22c55e"         # green
DANGER = "#ef4444"          # red

PLAYER_SIZE = 22
PLAYER_Y = HEIGHT - 70
PLAYER_SPEED = 380
PLAYER_COLOR = "#38bdf8"

BULLET_SPEED = 700
BULLET_COOLDOWN = 0.18      # seconds between shots when holding space

ENEMY_BASE_SPEED = 120
ENEMY_SPAWN_COOLDOWN = 0.55 # seconds
ENEMY_SIZE = 24

HIGH_SCORE_FILE_PREFIX = "highscore"

DIFFICULTIES = {
    "EASY": {
        "player_speed": 1.4,
        "enemy_speed": 0.7,
        "spawn_cooldown": 1.4,
        "lives": 5,
        "bullet_cooldown": 0.13,
        "powerup_chance": 0.18,
        "level_threshold": 200,
    },
    "MEDIUM": {
        "player_speed": 1.0,
        "enemy_speed": 1.0,
        "spawn_cooldown": 1.0,
        "lives": 3,
        "bullet_cooldown": 0.18,
        "powerup_chance": 0.08,
        "level_threshold": 250,
    },
    "HARD": {
        "player_speed": 0.75,
        "enemy_speed": 1.4,
        "spawn_cooldown": 0.65,
        "lives": 2,
        "bullet_cooldown": 0.23,
        "powerup_chance": 0.03,
        "level_threshold": 400,
    },
}


# ---------------------------------------------------------------------------
class SpaceShooter:
    def __init__(self, root: Tk):
        self.root = root
        self.root.title("Neon Space Shooter")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        # Fonts
        self.font_huge = tkfont.Font(family="Helvetica", size=42, weight="bold")
        self.font_large = tkfont.Font(family="Helvetica", size=24, weight="bold")
        self.font_medium = tkfont.Font(family="Helvetica", size=16, weight="bold")
        self.font_small = tkfont.Font(family="Helvetica", size=12)

        # Canvas ----------------------------------------------------------------
        self.canvas = Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        # HUD -------------------------------------------------------------------
        self.hud_frame = Frame(root, bg=HUD_BG, height=45)
        self.hud_frame.pack(fill="x")
        self.hud_frame.pack_propagate(False)

        self.score_label = Label(
            self.hud_frame, text="Score: 0", bg=HUD_BG, fg=ACCENT,
            font=self.font_medium
        )
        self.score_label.pack(side="left", padx=15)

        self.highscore_label = Label(
            self.hud_frame, text="High: 0", bg=HUD_BG, fg=ACCENT2,
            font=self.font_medium
        )
        self.highscore_label.pack(side="left", padx=15)

        self.lives_label = Label(
            self.hud_frame, text="♥ ♥ ♥", bg=HUD_BG, fg=DANGER,
            font=self.font_medium
        )
        self.lives_label.pack(side="right", padx=15)

        self.level_label = Label(
            self.hud_frame, text="Level 1", bg=HUD_BG, fg=ACCENT3,
            font=self.font_medium
        )
        self.level_label.pack(side="right", padx=15)

        # Difficulty & game state ------------------------------------------------
        self.difficulty = "MEDIUM"
        self.diff = DIFFICULTIES[self.difficulty]
        self.max_lives = self.diff["lives"]
        self.high_score_file = "highscore_med.txt"
        self.high_score = self.load_high_score()

        self.game_active = False
        self.paused = False
        self.last_time = None
        self.score = 0
        self.level = 1
        self.lives = 0
        self.player_id = None
        self.bullets = []
        self.enemies = []
        self.particles = []
        self.powerups = []
        self.fire_timer = 0.0
        self.enemy_spawn_timer = 0.0
        self.invincible_timer = 0.0
        self.flash_state = False

        # Overlay (menu / game over)
        self.overlay = Frame(root, bg=HUD_BG)
        self.overlay.place(relx=0.5, rely=0.45, anchor="center", width=520)
        self.overlay.lift()

        self.overlay_title = Label(
            self.overlay, text="NEON SPACE\nSHOOTER", bg=HUD_BG, fg=ACCENT,
            font=self.font_huge, justify="center"
        )
        self.overlay_title.pack(pady=(28, 10))

        self.overlay_info = Label(
            self.overlay, text="Pick a difficulty and start.",
            bg=HUD_BG, fg=TEXT_COLOR, font=self.font_small
        )
        self.overlay_info.pack(pady=(0, 12))

        # Difficulty buttons
        self.diff_frame = Frame(self.overlay, bg=HUD_BG)
        self.diff_frame.pack(pady=(0, 10))

        self.diff_buttons = {}
        diff_colors = {"EASY": ACCENT3, "MEDIUM": "#f59e0b", "HARD": DANGER}
        for label in ("EASY", "MEDIUM", "HARD"):
            btn = Button(
                self.diff_frame, text=label,
                command=lambda l=label: self.set_difficulty(l),
                bg=diff_colors[label], fg=BG_COLOR,
                activebackground=diff_colors[label],
                activeforeground=BG_COLOR, font=self.font_small,
                relief="flat", cursor="hand2", padx=12, pady=4,
                width=7, bd=2
            )
            btn.pack(side="left", padx=5)
            self.diff_buttons[label] = btn

        self.overlay_btn = Button(
            self.overlay, text="START GAME", command=self.start_game,
            bg=ACCENT, fg=BG_COLOR, activebackground="#22d3ee",
            activeforeground=BG_COLOR, font=self.font_medium,
            relief="flat", cursor="hand2", padx=16, pady=8
        )
        self.overlay_btn.pack(pady=10)

        self.overlay_hint = Label(
            self.overlay,
            text="Move: ← →  or  A D    |    Shoot: SPACE    |    Pause: P    |    Quit: ESC",
            bg=HUD_BG, fg="#94a3b8", font=self.font_small
        )
        self.overlay_hint.pack(pady=(14, 0))

        # Set initial difficulty highlight
        self.set_difficulty("MEDIUM")

        # Bindings --------------------------------------------------------------
        self.keys = {"left": False, "right": False, "fire": False}
        root.bind("<Left>", lambda e: self.set_key("left", True))
        root.bind("<KeyRelease-Left>", lambda e: self.set_key("left", False))
        root.bind("<Right>", lambda e: self.set_key("right", True))
        root.bind("<KeyRelease-Right>", lambda e: self.set_key("right", False))
        root.bind("<a>", lambda e: self.set_key("left", True))
        root.bind("<A>", lambda e: self.set_key("left", True))
        root.bind("<KeyRelease-a>", lambda e: self.set_key("left", False))
        root.bind("<KeyRelease-A>", lambda e: self.set_key("left", False))
        root.bind("<d>", lambda e: self.set_key("right", True))
        root.bind("<D>", lambda e: self.set_key("right", True))
        root.bind("<KeyRelease-d>", lambda e: self.set_key("right", False))
        root.bind("<KeyRelease-D>", lambda e: self.set_key("right", False))
        root.bind("<space>", lambda e: self.set_key("fire", True))
        root.bind("<KeyRelease-space>", lambda e: self.set_key("fire", False))
        root.bind("<p>", lambda e: self.toggle_pause())
        root.bind("<P>", lambda e: self.toggle_pause())
        root.bind("<r>", lambda e: self.restart_from_key())
        root.bind("<R>", lambda e: self.restart_from_key())
        root.bind("<Escape>", lambda e: root.destroy())

        # Starfield background --------------------------------------------------
        self.stars = []
        for _ in range(90):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            size = random.choice([1, 1, 2, 2, 3])
            speed = random.uniform(20, 90)
            star_id = self.canvas.create_oval(
                x, y, x + size, y + size, fill="#64748b", outline=""
            )
            self.stars.append({"id": star_id, "x": x, "y": y,
                               "size": size, "speed": speed})

        self.canvas.focus_set()
        self.tick()

    # -----------------------------------------------------------------------
    def set_key(self, key: str, value: bool):
        self.keys[key] = value
        if key == "fire" and value and not self.game_active and not self.paused:
            # Space from menu starts the game too
            self.start_game()

    # -----------------------------------------------------------------------
    def restart_from_key(self):
        if not self.game_active and self.overlay.winfo_viewable() and \
           self.overlay_btn["text"] in ("PLAY AGAIN", "RESTART"):
            self.start_game()

    # -----------------------------------------------------------------------
    def set_difficulty(self, level: str):
        self.difficulty = level
        self.diff = DIFFICULTIES[self.difficulty]
        self.max_lives = self.diff["lives"]

        suffix = self.difficulty.lower()[:3]
        self.high_score_file = f"{HIGH_SCORE_FILE_PREFIX}_{suffix}.txt"
        self.high_score = self.load_high_score()
        self.update_hud()

        orig_colors = {"EASY": ACCENT3, "MEDIUM": "#f59e0b", "HARD": DANGER}
        for lvl, btn in self.diff_buttons.items():
            if lvl == level:
                btn.config(relief="solid", bg="white", fg=BG_COLOR)
            else:
                btn.config(relief="flat", bg=orig_colors[lvl], fg=BG_COLOR)

    # -----------------------------------------------------------------------
    def load_high_score(self) -> int:
        if not os.path.exists(self.high_score_file):
            return 0
        try:
            with open(self.high_score_file, "r") as f:
                return int(f.read().strip())
        except (ValueError, OSError):
            return 0

    def save_high_score(self):
        try:
            with open(self.high_score_file, "w") as f:
                f.write(str(self.high_score))
        except OSError:
            pass

    # -----------------------------------------------------------------------
    def update_hud(self):
        self.score_label.config(text=f"Score: {self.score}")
        self.highscore_label.config(text=f"High: {self.high_score}")
        self.level_label.config(text=f"Level {self.level}")
        hearts = "♥ " * self.lives + "♡ " * (self.max_lives - self.lives)
        self.lives_label.config(text=hearts.strip())

    # -----------------------------------------------------------------------
    def start_game(self):
        self.overlay.place_forget()
        self.reset_game()
        self.game_active = True
        self.paused = False
        self.last_time = time.perf_counter() * 1000.0
        self.canvas.focus_set()

    def reset_game(self):
        # Clean old entities
        for item in self.bullets:
            self.canvas.delete(item["id"])
        for item in self.enemies:
            self.canvas.delete(item["id"])
        for item in self.particles:
            self.canvas.delete(item["id"])
        for item in self.powerups:
            self.canvas.delete(item["id"])
        if self.player_id:
            self.canvas.delete(self.player_id)

        self.score = 0
        self.level = 1
        self.lives = self.diff["lives"]
        self.max_lives = self.diff["lives"]
        self.bullets = []
        self.enemies = []
        self.particles = []
        self.powerups = []
        self.fire_timer = 0.0
        self.enemy_spawn_timer = 0.0
        self.invincible_timer = 0.0
        self.flash_state = False

        self.player_x = WIDTH / 2
        self.player_id = self.canvas.create_polygon(
            self.ship_points(self.player_x),
            fill=PLAYER_COLOR, outline="#7dd3fc", width=2
        )

        self.update_hud()

    # -----------------------------------------------------------------------
    def ship_points(self, x: float):
        """Return flat list of triangle coordinates for the player ship."""
        y = PLAYER_Y
        s = PLAYER_SIZE
        return [x, y - s, x - s * 0.8, y + s * 0.3, x + s * 0.8, y + s * 0.3]

    # -----------------------------------------------------------------------
    def toggle_pause(self):
        if not self.game_active:
            return
        self.paused = not self.paused
        if self.paused:
            self.overlay_title.config(text="PAUSED", fg=ACCENT3)
            self.overlay_info.config(text="Press P to resume")
            self.overlay_btn.config(text="RESUME", command=self.toggle_pause)
            self.overlay_hint.config(text="")
            self.diff_frame.pack_forget()
            self.overlay.place(relx=0.5, rely=0.45, anchor="center", width=520)
        else:
            self.overlay.place_forget()
            self.last_time = time.perf_counter() * 1000.0

    # -----------------------------------------------------------------------
    def game_over(self):
        self.game_active = False
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
        self.update_hud()

        self.overlay_title.config(text="GAME OVER", fg=DANGER)
        self.overlay_info.config(text=f"Final Score: {self.score}")
        self.overlay_btn.config(text="PLAY AGAIN", command=self.start_game)
        self.overlay_hint.config(
            text="Press R or click the button to restart")
        self.diff_frame.pack_forget()
        self.overlay.place(relx=0.5, rely=0.45, anchor="center", width=520)

    # -----------------------------------------------------------------------
    def spawn_enemy(self):
        size = ENEMY_SIZE + random.randint(-4, 8)
        x = random.randint(size, WIDTH - size)
        kind = random.choice(["chaser", "zagger", "tank"])

        if kind == "chaser":
            color = ACCENT2
            outline = "#f0abfc"
            shape = [x - size, -size, x + size, -size,
                     x, -size + size * 1.6]
        elif kind == "zagger":
            color = "#f59e0b"       # amber
            outline = "#fcd34d"
            shape = [x - size, -size, x, -size + size,
                     x + size, -size, x, -size - size]
        else:  # tank
            color = DANGER
            outline = "#fca5a5"
            shape = [x - size, -size, x + size, -size,
                     x + size * 0.8, -size + size * 1.4,
                     x - size * 0.8, -size + size * 1.4]

        enemy_id = self.canvas.create_polygon(shape, fill=color,
                                              outline=outline, width=2)
        speed = (ENEMY_BASE_SPEED + (self.level - 1) * 28) * self.diff["enemy_speed"] + random.randint(-20, 40)
        hp = 1 if kind != "tank" else 2
        self.enemies.append({
            "id": enemy_id, "x": x, "y": -size, "size": size,
            "speed": speed, "kind": kind, "hp": hp,
            "vx": 0 if kind != "zagger" else random.choice([-1, 1]) * 40,
            "angle": 0,
        })

    # -----------------------------------------------------------------------
    def spawn_particles(self, x: float, y: float, color: str, count: int = 10):
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(60, 180)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            size = random.randint(2, 4)
            p_id = self.canvas.create_oval(
                x - size, y - size, x + size, y + size, fill=color, outline=""
            )
            self.particles.append({
                "id": p_id, "x": x, "y": y, "vx": vx, "vy": vy,
                "life": random.uniform(0.25, 0.65), "size": size
            })

    # -----------------------------------------------------------------------
    def spawn_powerup(self, x: float, y: float):
        size = 12
        p_id = self.canvas.create_oval(
            x - size, y - size, x + size, y + size,
            fill=ACCENT3, outline="#86efac", width=2
        )
        self.powerups.append({"id": p_id, "x": x, "y": y,
                              "size": size, "speed": 100})

    # -----------------------------------------------------------------------
    def check_distance(self, x1, y1, x2, y2):
        return math.hypot(x1 - x2, y1 - y2)

    # -----------------------------------------------------------------------
    def tick(self):
        now = time.perf_counter() * 1000.0
        if self.last_time is None:
            self.last_time = now
        dt = min((now - self.last_time) / 1000.0, 0.05)  # clamp big frames
        self.last_time = now

        # Always animate background stars
        self.update_stars(dt)

        if self.game_active and not self.paused:
            self.update_game(dt)

        self.root.after(max(1, int(1000 / FPS - dt * 1000)), self.tick)

    # -----------------------------------------------------------------------
    def update_stars(self, dt: float):
        for star in self.stars:
            star["y"] += star["speed"] * dt
            if star["y"] > HEIGHT:
                star["y"] = 0
                star["x"] = random.randint(0, WIDTH)
            size = star["size"]
            self.canvas.coords(
                star["id"],
                star["x"], star["y"], star["x"] + size, star["y"] + size
            )

    # -----------------------------------------------------------------------
    def update_game(self, dt: float):
        # Move player
        dx = 0
        if self.keys["left"]:
            dx -= PLAYER_SPEED * self.diff["player_speed"] * dt
        if self.keys["right"]:
            dx += PLAYER_SPEED * self.diff["player_speed"] * dt
        self.player_x = max(PLAYER_SIZE, min(WIDTH - PLAYER_SIZE,
                                              self.player_x + dx))
        self.canvas.coords(self.player_id, self.ship_points(self.player_x))

        # Invincibility flash
        if self.invincible_timer > 0:
            self.invincible_timer -= dt
            self.flash_state = not self.flash_state
            fill = "#334155" if self.flash_state else PLAYER_COLOR
            self.canvas.itemconfig(self.player_id, fill=fill)
        else:
            self.canvas.itemconfig(self.player_id, fill=PLAYER_COLOR)

        # Shooting
        self.fire_timer -= dt
        if self.keys["fire"] and self.fire_timer <= 0:
            self.fire_timer = self.diff["bullet_cooldown"]
            bx = self.player_x
            by = PLAYER_Y - PLAYER_SIZE
            b_id = self.canvas.create_oval(
                bx - 4, by - 10, bx + 4, by,
                fill="#facc15", outline="#fef08a"
            )
            self.bullets.append({"id": b_id, "x": bx, "y": by,
                                 "dy": -BULLET_SPEED})

        # Move bullets
        for bullet in self.bullets[:]:
            bullet["y"] += bullet["dy"] * dt
            self.canvas.coords(bullet["id"],
                               bullet["x"] - 4, bullet["y"] - 10,
                               bullet["x"] + 4, bullet["y"])
            if bullet["y"] < -20:
                self.canvas.delete(bullet["id"])
                self.bullets.remove(bullet)

        # Spawn enemies
        self.enemy_spawn_timer -= dt
        if self.enemy_spawn_timer <= 0:
            self.spawn_enemy()
            self.enemy_spawn_timer = max(0.18, (ENEMY_SPAWN_COOLDOWN - self.level * 0.05) * self.diff["spawn_cooldown"])

        # Move enemies
        for enemy in self.enemies[:]:
            enemy["y"] += enemy["speed"] * dt
            enemy["x"] += enemy["vx"] * dt if enemy["kind"] == "zagger" else 0
            if enemy["kind"] == "zagger":
                if enemy["x"] <= enemy["size"]:
                    enemy["vx"] = abs(enemy["vx"])
                elif enemy["x"] >= WIDTH - enemy["size"]:
                    enemy["vx"] = -abs(enemy["vx"])
            enemy["angle"] += 120 * dt

            size = enemy["size"]
            # use a simple rotating polygon per kind
            if enemy["kind"] == "chaser":
                coords = [enemy["x"], enemy["y"] - size,
                          enemy["x"] - size, enemy["y"] + size * 0.3,
                          enemy["x"] + size, enemy["y"] + size * 0.3]
            elif enemy["kind"] == "zagger":
                coords = self.rotated_rect(enemy["x"], enemy["y"], size,
                                           enemy["angle"])
            else:
                coords = [enemy["x"] - size, enemy["y"] - size * 0.7,
                          enemy["x"] + size, enemy["y"] - size * 0.7,
                          enemy["x"] + size * 0.8, enemy["y"] + size * 0.7,
                          enemy["x"] - size * 0.8, enemy["y"] + size * 0.7]

            self.canvas.coords(enemy["id"], *coords)

            # Reached bottom
            if enemy["y"] - size > HEIGHT:
                self.canvas.delete(enemy["id"])
                self.enemies.remove(enemy)
                self.take_damage()
                continue

            # Collision with player
            dist = self.check_distance(enemy["x"], enemy["y"],
                                       self.player_x, PLAYER_Y)
            if dist < size + PLAYER_SIZE * 0.6:
                self.spawn_particles(enemy["x"], enemy["y"],
                                     self.canvas.itemcget(enemy["id"], "fill"))
                self.canvas.delete(enemy["id"])
                self.enemies.remove(enemy)
                self.take_damage()

        # Powerups
        for p in self.powerups[:]:
            p["y"] += p["speed"] * dt
            self.canvas.coords(p["id"],
                               p["x"] - p["size"], p["y"] - p["size"],
                               p["x"] + p["size"], p["y"] + p["size"])
            if p["y"] > HEIGHT + 20:
                self.canvas.delete(p["id"])
                self.powerups.remove(p)
                continue
            dist = self.check_distance(p["x"], p["y"],
                                       self.player_x, PLAYER_Y)
            if dist < p["size"] + PLAYER_SIZE:
                self.lives = min(self.max_lives, self.lives + 1)
                self.spawn_particles(p["x"], p["y"], ACCENT3, 12)
                self.canvas.delete(p["id"])
                self.powerups.remove(p)
                self.update_hud()

        # Bullet vs enemy collisions
        for bullet in self.bullets[:]:
            hit = False
            for enemy in self.enemies[:]:
                if abs(bullet["x"] - enemy["x"]) < enemy["size"] + 4 and \
                   abs(bullet["y"] - enemy["y"]) < enemy["size"] + 10:
                    enemy["hp"] -= 1
                    hit = True
                    self.spawn_particles(bullet["x"], bullet["y"], "#fef08a", 5)
                    if enemy["hp"] <= 0:
                        color = self.canvas.itemcget(enemy["id"], "fill")
                        self.spawn_particles(enemy["x"], enemy["y"], color)
                        self.canvas.delete(enemy["id"])
                        self.enemies.remove(enemy)
                        self.score += 10
                        # Level up
                        new_level = 1 + self.score // self.diff["level_threshold"]
                        if new_level != self.level:
                            self.level = new_level
                        # Random health powerup chance
                        if random.random() < self.diff["powerup_chance"]:
                            self.spawn_powerup(enemy["x"], enemy["y"])
                    break
            if hit:
                self.canvas.delete(bullet["id"])
                self.bullets.remove(bullet)
                self.update_hud()

        # Particles
        for p in self.particles[:]:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt
            if p["life"] <= 0:
                self.canvas.delete(p["id"])
                self.particles.remove(p)
                continue
            alpha = p["life"] / 0.65
            size = max(0, p["size"] * alpha)
            self.canvas.coords(p["id"],
                               p["x"] - size, p["y"] - size,
                               p["x"] + size, p["y"] + size)

    # -----------------------------------------------------------------------
    def rotated_rect(self, cx: float, cy: float, size: float, angle: float):
        """Return diamond-ish coordinates for the zagger enemy."""
        rad = math.radians(angle)
        points = []
        for i in range(4):
            a = math.radians(45 + i * 90)
            r = size * 1.4
            px = cx + math.cos(a + rad) * r
            py = cy + math.sin(a + rad) * r
            points.extend([px, py])
        return points

    # -----------------------------------------------------------------------
    def take_damage(self):
        if self.invincible_timer > 0:
            return
        self.lives -= 1
        self.invincible_timer = 1.2
        self.spawn_particles(self.player_x, PLAYER_Y, PLAYER_COLOR, 18)
        self.update_hud()
        self.canvas.itemconfig(self.player_id, fill="#334155")
        if self.lives <= 0:
            self.game_over()


# ---------------------------------------------------------------------------
def main():
    root = Tk()
    SpaceShooter(root)
    root.mainloop()


if __name__ == "__main__":
    main()
