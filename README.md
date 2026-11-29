# Shadow Ninja: Escape the Castle

A graphical, turn-based stealth game built in Python for **Stanford's Code in Place X**, featuring a 2D castle room grid, clickable buttons, emoji characters/props, and guard flashlight mechanics powered by `pygame-ce`.

## How to Play
1. Choose **Easy** or **Normal** mode from the top-right buttons.
2. Move your ninja (`🥷`) across the castle room using **↑ Up**, **↓ Down**, **← Left**, and **→ Right** to grab the **Golden Crown (`👑`)** first, then sneak to the **Exit (`🚪`)**.
3. Watch out for patrolling guards (`💂`) and their **flashlight tiles** (gold-highlighted cells).
4. Use stealth actions when needed:
   * **🛢️ Hide Barrel:** Stay hidden inside a barrel (`🛢️`) when standing on a barrel tile.
   * **🪨 Throw Pebble:** Toss a noise (`🔊`) to lure nearby guards away.
   * **💨 Smoke Bomb:** Cloak yourself in smoke (`💨`) for the turn so flashlight beams don't spot you.
   * **👀 Peek Slice:** Preview a slice of room rows ahead without ending your turn.
5. Click **🔄 Restart** anytime to start a fresh run.


## Setup & Run
1. Install dependencies from `requirements.txt`:
   * **Windows:**
     ```bash
     py -m pip install -r requirements.txt
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m pip install -r requirements.txt
     ```
2. Run the game:
   * **Windows:**
     ```bash
     py game.py
     ```
   * **macOS / Linux:**
     ```bash
     python3 game.py
     ```
