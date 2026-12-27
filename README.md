# 3d-racing-code
used in vscode or idle

# 🏎️ 3D Turtle Racer: Heist, Garage & Progression Edition

> **A complete 3D arcade racing game built from scratch using zero external 3D engines or game libraries—powered purely by Python's built-in `turtle` module and 3D perspective projection mathematics.**

---

## 📖 Table of Contents
1. [Project Overview](#-project-overview)
2. [Core Technical Architecture & 3D Engine](#-core-technical-architecture--3d-engine)
3. [Gameplay Modes & Boss Mechanics](#-gameplay-modes--boss-mechanics)
4. [Economy, Retention & Progression Systems](#-economy-retention--progression-systems)
5. [Camera Perspectives & Eye-Care Accessibility](#-camera-perspectives--eye-care-accessibility)
6. [Complete Controls Reference](#-complete-controls-reference)
7. [Installation & Execution](#-installation--execution)
8. [Repository Structure](#-repository-structure)

---

## 🌟 Project Overview

**3D Turtle Racer** demonstrates how classic 3D wireframe rendering, rigid-body AABB collision detection, particle physics, asynchronous audio synthesis, and full RPG-style live-ops progression (accounts, gacha crates, daily missions, cumulative login rewards, and ranked leaderboards) can be engineered solely with Python's standard library (`turtle`, `math`, `json`, `hashlib`, `threading`, `datetime`).

Unlike basic `turtle` demos that rely on flat 2D sprites, this project implements a real-time **3D-to-2D Perspective Projection pipeline** with dynamic camera transformations, Y-axis rotation matrices for showroom previews, multi-part 3D vehicle assemblies, and zero-flicker double-buffered rendering.

---

## ⚙️ Core Technical Architecture & 3D Engine

### 1. Mathematical 3D-to-2D Perspective Projection (`renderer.py`)
Every object in the game world—vehicles, wheels, spoilers, helicopter rotors, rotating coins, buildings, and projectiles—is defined in 3D Cartesian coordinates $(x_{3D}, y_{3D}, z_{3D})$. To map these vertices onto the 2D Turtle canvas, the engine applies the perspective projection equation:

$$x_{screen} = \frac{x_{3D} \times d}{z_{3D}}, \quad y_{screen} = \frac{y_{3D} \times d}{z_{3D}}$$

* **Focal Distance ($d = 400$)**: Controls the field of view (FOV) and depth foreshortening as objects approach the camera along the Z-axis.
* **Near-Plane Clipping Guard**: Clamps $z_{3D} \ge 1$ to prevent division-by-zero errors and inverted projection artifacts when objects pass behind the camera plane.
* **3D Y-Axis Rotation Matrix**: Used in the Garage Showroom and for spinning 3D coins:
  $$x' = c_x + (x - c_x)\cos\theta - (z - c_z)\sin\theta$$
  $$z' = c_z + (x - c_x)\sin\theta + (z - c_z)\cos\theta$$

### 2. Zero-Flicker Double Buffering & Physics Loop (`main.py`)
* **Manual Frame Synchronization**: `screen.tracer(0)` disables automatic stroke-by-stroke drawing. Every frame clears the buffer, computes physics, draws all 3D wireframes, and flushes to the display simultaneously via `screen.update()` at ~50 FPS.
* **Static Background Caching**: To eliminate Tkinter canvas flicker, `screen.bgcolor()` is invoked only upon initialization or when the user explicitly switches visual themes.
* **3D AABB Collision & Particle Physics**: Vehicles and projectiles use 3D bounding volumes $(\Delta x, \Delta y, \Delta z)$, allowing players to jump over low obstacles and ground lasers. Upon impact, a 35-particle 3D explosion spawns with gravity and floor-bounce restitution alongside procedural camera shake.

### 3. Non-Blocking Asynchronous Audio (`storage.py`)
* Sound effects (jumps, tiered coin chimes, nitro boosts, laser fire, shield impacts, and multi-tone crash explosions) execute on daemon threads (`threading.Thread(..., daemon=True)`) using `winsound.Beep`, ensuring audio playback never stalls the main rendering loop. Gracefully degrades to silent mode on macOS/Linux.

---

## 🏁 Gameplay Modes & Boss Mechanics

Players can switch between three distinct game modes directly from the lobby (`[4]` key):

### 1. Normal Mode (`normal`)
* Classic endless highway evasion. Speed scales smoothly as score increases, spawning civilian sports cars, police cruisers, and oversized semi-trucks.

### 2. Ranked Competitive Mode (`rank`)
* High-stakes leaderboard mode featuring a higher initial velocity, steeper acceleration curves, and separate **Top 5 Ranked Leaderboard** tracking.

### 3. Heist Chase Mode (`heist`)
* **Interactive Cutscene Intro**: Begins with a 3D animated sequence where the player steals gold sacks from a bank vault, boards their getaway vehicle, triggers the alarm, and is pursued by police cruisers. *(Note: Police car skins are restricted in this mode.)*
* **Escalating Police Alert Levels**: As score climbs, police cruisers fire **high-velocity bullets** and **wide ground laser beams** that must be dodged via lane switching or vertical jumps.
* **Dynamic Boss Encounters**: Every 300+ points, a heavy boss unit spawns with unique attack patterns:
  * **SWAT Armored Juggernaut (`swat`)**: Blocks two lanes simultaneously, tracks the player horizontally, and fires sweeping ground lasers. Can be smashed through using **Boost Invincibility** or survived for a **+150 Coin** bounty.
  * **Attack Helicopter (`chopper`)**: Hovers above the highway with rotating 3D main/tail rotors, strafing left and right while launching aerial missiles that descend toward the road.

---

## 💎 Economy, Retention & Progression Systems

### 1. Secure Account System & Persistence (`storage.py`)
* On launch, players log in or register a new account via modal dialogs.
* Passwords are hashed using **SHA-256** (`hashlib.sha256`) before being persisted to `racer_accounts.json`.
* Automatically saves coins, premium gems, unlocked vehicles/paints/wraps, tuning levels, timed crates, daily mission progress, and high scores.

### 2. Garage Customization & 3D Wraps (`config.py`)
* **4 Playable Vehicles**:
  * **Sports Car** *(Free)*: Balanced handling and jump capability.
  * **Police Cruiser** *(150 C)*: Features alternating red/blue 3D roof strobes.
  * **Heavy Truck** *(220 C)*: Massive 6-wheel rig with extended collision volume (cannot jump).
  * **F1 Race Car** *(350 C)*: Open-wheel aerodynamic chassis with front/rear wings, faster lateral steering, and higher jump impulse.
* **6 Paint Finishes**: Sky Blue, Pure White, Royal Gold, Neon Lime, Hot Pink, and Crimson Red.
* **7 3D Vinyl Wraps**: None, Racing Stripes, Checkered Flag, Cyber Neon (underglow + wireframe outline), Thunder Bolt, Flame Edition, and the **7-Day Attendance Exclusive Animated Hologram Wrap**.

### 3. Timed Gacha Crates & Part Tuning (`[G]` Key)
* Scoring 120+ points awards a **Rare Part Crate** (up to 3 storage slots) with a 15-second unlock timer (or instant unlock using **2 Gems**).
* Opening crates permanently upgrades three core vehicle stats (up to Lv.5) plus bonus coins:
  * **Engine Output**: Increases base top speed.
  * **Nitro Tank**: Reduces Shift-boost fuel drain and increases recharge rate.
  * **Magnet Core**: Expands coin-attraction radius and magnet duration.

### 4. Cumulative 7-Day Attendance & Comeback System (`[Q]` Key)
* **Non-Punitive Cumulative Tracking**: Missing a day never resets progress—players always pick up on their next reward tier (Coins, Gems, Rare Crates, and the **Day 7 Hologram Wrap**).
* **Welcome-Back Board**: Returning after 7+ days of inactivity automatically activates a Comeback Bonus (+200 Coins & +5 Gems per check-in for 3 days).
* **2x Reward Multiplier (`[X]` Key)**: Simulates an ad-rewarded double payout on daily check-in claims.

### 5. Daily Bonus Missions (`[J]` Key)
* Resets daily with trackable objectives such as *Perform 5 Nitro Drifts*, *Collect 10 Coins*, and *Defeat 1 Heist Boss* for instant Coin and Gem payouts.

---

## 🎥 Camera Perspectives & Eye-Care Accessibility

* **3 Real-Time Camera Angles (`[C]` Key)**:
  1. **3rd-Person Chase View**: Standard behind-the-car perspective.
  2. **1st-Person Bonnet View**: Low-to-the-ground cockpit/hood perspective for maximum speed sensation.
  3. **High Top-Down View**: Elevated tactical view for precise lane planning during boss fights.
* **Smart Auto-Pause & Visual Themes (`[S]` / `[P]` Keys)**:
  * Opening any modal menu (Attendance, Crates, Missions, Leaderboards, System Settings) during a race automatically freezes physics and timers.
  * Includes **Classic Dark**, **Eye-Care Sepia** (warm low-glare palette for extended sessions), and **Midnight Blue** themes.

---

## 🎮 Complete Controls Reference

### 📍 Lobby, Garage & Popups

| Key | Action |
| :--- | :--- |
| **`1` / `2` / `3`** | Cycle Vehicle Type / Paint Color / 3D Vinyl Wrap |
| **`4`** | Cycle Game Mode (`Normal` → `Ranked` → `Heist`) |
| **`Space` / `Enter`** | Purchase selected unowned items OR Launch Race (closes active popups) |
| **`Q`** | Open / Close **7-Day Cumulative Attendance** |
| **`G`** | Open / Close **Gacha Crates & Part Tuning** |
| **`J`** | Open / Close **Daily Bonus Missions** |
| **`T`** | Open / Close **Global Top 5 Leaderboards** |
| **`S`** | Open / Close **System & Eye-Care Theme Settings** |
| **`E`** | Claim Attendance / Open Ready Crate / Claim Completed Missions |
| **`X`** | Claim **2x Attendance Reward** / Instant-Open Crate (2 Gems) |
| **`B` / `M`** | Switch Eye-Care Display Theme (`B`) / Toggle Sound Effects (`M`) inside System Menu |

### 🏁 In-Game Racing Controls

| Key | Action |
| :--- | :--- |
| **`A` / `D` or `←` / `→`** | Steer Left / Right across the 3-lane highway |
| **`Space`** | Jump (dodges cars, missiles, and ground lasers; disabled for Heavy Truck) |
| **`Shift`** | Engage **Nitro Boost** (combine with Left/Right steering to execute **Drifts**) |
| **`C`** | Switch Camera Perspective (`3rd-Person` / `1st-Person` / `High Top-Down`) |
| **`P` / `S`** | Pause Game / Open System Settings |
| **`R` / `ESC`** | Return to Lobby (when Paused or Game Over) / Save & Exit Application |

---

## 🚀 Installation & Execution

