# NEXUS Robot Arena — Tic-Tac-Toe vs a Dobot Magician Lite

Play tic-tac-toe against a real **Dobot Magician Lite**. You play **O** on a desktop app; the robot plays **X** and physically draws its moves on paper with a pen.

## How it works
- `main_with_dobot_continuous.py` — the game app (runs in VS Code on Windows). Dark CustomTkinter UI with scores and voice lines (pyttsx3). When the robot picks a move, it sends the cell name over a local socket (127.0.0.1:5005).
- `tick_tac_toe_dobot.json` — the Dobot side, made in DobotLab/DobotEDU. It listens on port 5005 and draws X / O at calibrated board coordinates.
- `dobot_controller.py` — the same Dobot script pulled out of the JSON as plain Python, for easy reading.

The two programs talk through a socket bridge — tested and working on the real robot.

## Run it
1. Open `tick_tac_toe_dobot.json` in DobotLab and run it (Dobot connected by USB).
2. On the laptop:
   ```bash
   pip install customtkinter pyttsx3
   python main_with_dobot_continuous.py
   ```
3. Make your move — the Dobot answers on paper.

Built by Jainil Jogi, Robotics & Automation, ASU (RAS 101).
