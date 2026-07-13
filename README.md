# Neon Space Shooter 🚀

A single‑file, dependency‑free arcade game built with Python's built-in `tkinter` — no external packages required.

python neon_space_shooter.py

## Features

- Dark neon‑style UI with animated starfield background
- 3 difficulty levels (Easy / Medium / Hard) with separate high‑score tracking
- 3 enemy types: **Chaser** (fast triangle), **Zagger** (rotating diamond), **Tank** (tough rectangle)
- Particle explosion effects on hit / destruction
- Health power‑ups that restore lives
- HUD with score, high score, level, and lives display
- Start menu, pause overlay, and game‑over / restart screen
- Local high‑score persistence per difficulty (`highscore_easy.txt`, `highscore_med.txt`, `highscore_hard.txt`)

## Controls

| Action     | Keys                        |
|------------|-----------------------------|
| Move       | `← →` or `A / D`           |
| Shoot      | `Space` (hold to auto‑fire) |
| Pause      | `P`                         |
| Restart    | `R` (on game over)          |
| Quit       | `Esc`                       |

## Difficulty Levels

| Setting              | Easy  | Medium | Hard  |
|----------------------|-------|--------|-------|
| Player speed         | 1.4×  | 1.0×   | 0.75× |
| Enemy speed          | 0.7×  | 1.0×   | 1.4×  |
| Spawn frequency      | Slower| Normal | Faster|
| Lives                | 5     | 3      | 2     |
| Bullet cooldown (s)  | 0.13  | 0.18   | 0.23  |
| Power‑up chance      | 18 %  | 8 %    | 3 %   |
| Level‑up threshold   | 200   | 250    | 400   |

## How to Run

```bash
python neon_space_shooter.py
Python 3.8+ required (tkinter is included in the standard library).


