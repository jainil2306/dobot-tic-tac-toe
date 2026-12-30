
import customtkinter as ctk
import pyttsx3
import threading
import socket

# ==========================================
# NEXUS ROBOTICS - ROBOT ARENA V1.4
# HUMAN = O | ROBOT = X
# ==========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# COLORS
BG = "#080D1B"
PANEL = "#151F35"
CARD = "#19263F"
CELL = "#263650"
BLUE = "#2458BD"
CYAN = "#55C9FF"
PURPLE = "#B49AFF"
WHITE = "#F5F7FC"
MUTED = "#A0AEC8"
GREEN = "#35D49A"
ORANGE = "#FF984D"
WIN_COLOR = "#35D49A"

ROBOT_HOST = "127.0.0.1"
ROBOT_PORT = 5005
CELL_NAMES = (
    "top_left", "top_middle", "top_right",
    "middle_left", "center", "middle_right",
    "bottom_left", "bottom_middle", "bottom_right"
)


class RobotArena:

    def __init__(self, root):

        self.root = root
        self.root.title("NEXUS | Robot Arena")

        self.root.geometry("1400x900")
        self.root.minsize(1000, 750)
        self.root.state("zoomed")
        self.root.configure(fg_color=BG)

        # GAME VARIABLES

        self.board = [""] * 9
        self.buttons = []

        self.game_over = False
        self.robot_thinking = False
        self.command_active = False
        self.connection_ok = False

        # SCORES

        self.human_score = 0
        self.robot_score = 0
        self.draw_score = 0

        # WINNING LINE

        self.winning_line = None

        self.build_gui()

    # ======================================
    # VOICE
    # ======================================

    def speak(self, message):

        def voice_worker():

            try:
                engine = pyttsx3.init()
                engine.setProperty("rate", 165)
                engine.setProperty("volume", 1.0)

                engine.say(message)
                engine.runAndWait()
                engine.stop()

            except Exception as error:
                print("Voice error:", error)

        threading.Thread(
            target=voice_worker,
            daemon=True
        ).start()

    # ======================================
    # MAIN GUI
    # ======================================

    def build_gui(self):

        self.main = ctk.CTkFrame(
            self.root,
            fg_color=BG,
            corner_radius=0
        )

        self.main.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=12
        )

        # HEADER

        ctk.CTkLabel(
            self.main,
            text="Robot Arena",
            font=("Arial", 32, "bold"),
            text_color=WHITE
        ).pack(anchor="w", pady=(5, 0))

        ctk.CTkLabel(
            self.main,
            text="HUMAN VS AUTONOMOUS ROBOT",
            font=("Arial", 15, "bold"),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 14))

        # PLAYERS

        self.create_players()

        # SCOREBOARD

        self.create_scoreboard()

        # BOARD

        self.create_board()

        # CONTROLS

        self.create_controls()

        # DOBOT

        self.create_connection_panel()

        # PREDICTION

        self.create_prediction_panel()

    # ======================================
    # PLAYER CARDS
    # ======================================

    def create_players(self):

        players = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        players.pack(fill="x", pady=(0, 10))

        players.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        # HUMAN = O

        self.player_card(
            players, 0,
            "PLAYER 01",
            "O",
            "HUMAN",
            "You place O",
            PURPLE
        )

        # ROBOT = X

        self.player_card(
            players, 1,
            "PLAYER 02",
            "X",
            "ROBOT AI",
            "Dobot draws X",
            CYAN
        )

    def player_card(
        self, parent, column,
        label, symbol, name,
        description, color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=18
        )

        card.grid(
            row=0,
            column=column,
            sticky="nsew",
            padx=6
        )

        ctk.CTkLabel(
            card,
            text=label,
            font=("Arial", 14, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=18,
            pady=(10, 0)
        )

        ctk.CTkLabel(
            card,
            text=symbol,
            font=("Arial", 38, "bold"),
            text_color=color
        ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            card,
            text=name,
            font=("Arial", 21, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            card,
            text=description,
            font=("Arial", 14, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=18,
            pady=(2, 10)
        )

    # ======================================
    # SCOREBOARD
    # ======================================

    def create_scoreboard(self):

        panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            corner_radius=18
        )

        panel.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            panel,
            text="MATCH SCOREBOARD",
            font=("Arial", 15, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=16,
            pady=(10, 5)
        )

        scores = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        scores.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        scores.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        self.human_score_label = self.score_column(
            scores, 0, "HUMAN (O)", PURPLE
        )

        self.draw_score_label = self.score_column(
            scores, 1, "DRAW", WHITE
        )

        self.robot_score_label = self.score_column(
            scores, 2, "ROBOT (X)", CYAN
        )

    def score_column(
        self, parent, column,
        title, color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=12
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 13, "bold"),
            text_color=color
        ).pack(pady=(7, 0))

        label = ctk.CTkLabel(
            card,
            text="0",
            font=("Arial", 28, "bold"),
            text_color=color
        )

        label.pack(pady=(0, 7))

        return label

    def update_scores(self):

        self.human_score_label.configure(
            text=str(self.human_score)
        )

        self.draw_score_label.configure(
            text=str(self.draw_score)
        )

        self.robot_score_label.configure(
            text=str(self.robot_score)
        )

    # ======================================
    # GAME BOARD
    # ======================================

    def create_board(self):

        self.board_panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            corner_radius=22
        )

        self.board_panel.pack(
            fill="both",
            expand=True,
            pady=4
        )

        header = ctk.CTkFrame(
            self.board_panel,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=18,
            pady=(12, 8)
        )

        ctk.CTkLabel(
            header,
            text="GAME BOARD",
            font=("Arial", 21, "bold"),
            text_color=WHITE
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="3 × 3 GRID",
            font=("Arial", 14, "bold"),
            text_color="#45A5FF",
            fg_color="#17345A",
            corner_radius=18,
            padx=12,
            pady=5
        ).pack(side="right")

        grid = ctk.CTkFrame(
            self.board_panel,
            fg_color="transparent"
        )

        grid.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 14)
        )

        grid.grid_columnconfigure(
            (0, 1, 2),
            weight=1,
            uniform="column"
        )

        grid.grid_rowconfigure(
            (0, 1, 2),
            weight=1,
            uniform="row"
        )

        for i in range(9):

            button = ctk.CTkButton(
                grid,
                text="·",
                corner_radius=18,
                fg_color=CELL,
                hover_color="#354968",
                text_color=PURPLE,
                font=("Arial", 38, "bold"),
                command=lambda i=i: self.player_move(i)
            )

            button.grid(
                row=i // 3,
                column=i % 3,
                sticky="nsew",
                padx=5,
                pady=5
            )

            self.buttons.append(button)

    # ======================================
    # CONTROLS
    # ======================================

    def create_controls(self):

        controls = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )

        controls.pack(fill="x", pady=10)

        controls.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        ctk.CTkButton(
            controls,
            text="NEW GAME",
            height=55,
            corner_radius=16,
            fg_color=BLUE,
            hover_color="#326CD5",
            font=("Arial", 20, "bold"),
            command=self.new_game
        ).grid(
            row=0, column=0,
            sticky="ew", padx=(0, 7)
        )

        ctk.CTkButton(
            controls,
            text="RESET",
            height=55,
            corner_radius=16,
            fg_color=CELL,
            hover_color="#354968",
            font=("Arial", 20, "bold"),
            command=self.reset_game
        ).grid(
            row=0, column=1,
            sticky="ew", padx=(7, 0)
        )

    # ======================================
    # DOBOT CONNECTION
    # ======================================

    def create_connection_panel(self):

        panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            corner_radius=16
        )

        panel.pack(fill="x", pady=4)

        header = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=18,
            pady=(10, 3)
        )

        ctk.CTkLabel(
            header,
            text="DOBOT CONNECTION",
            font=("Arial", 14, "bold"),
            text_color=MUTED
        ).pack(side="left")

        self.connection_badge = ctk.CTkLabel(
            header,
            text="NOT CONNECTED",
            text_color=ORANGE,
            fg_color="#38251F",
            corner_radius=15,
            font=("Arial", 12, "bold"),
            padx=10,
            pady=5
        )

        self.connection_badge.pack(side="right")

        self.connection_status = ctk.CTkLabel(
            panel,
            text="Waiting for robot connection...",
            font=("Arial", 13),
            text_color=WHITE
        )

        self.connection_status.pack(
            anchor="w",
            padx=18,
            pady=(3, 10)
        )

    # ======================================
    # AI PREDICTION
    # ======================================

    def create_prediction_panel(self):

        panel = ctk.CTkFrame(
            self.main,
            fg_color=PANEL,
            corner_radius=16
        )

        panel.pack(fill="x", pady=(5, 0))

        ctk.CTkLabel(
            panel,
            text="AI MOVE PREDICTION",
            font=("Arial", 13, "bold"),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=18,
            pady=(9, 2)
        )

        self.prediction = ctk.CTkLabel(
            panel,
            text="Waiting for next move",
            font=("Arial", 17, "bold"),
            text_color=CYAN
        )

        self.prediction.pack(
            anchor="w",
            padx=18,
            pady=(2, 9)
        )

    # ======================================
    # DOBOTLAB TCP BRIDGE
    # ======================================

    def send_robot_command(self, symbol, position, on_success):
        """Run blocking network I/O off the Tkinter UI thread."""
        self.command_active = True
        self.robot_thinking = True
        cell = CELL_NAMES[position]
        command = f"DRAW_{symbol},{cell}"
        self.prediction.configure(text=f"Dobot drawing {symbol}: {cell}...", text_color=CYAN)
        self.connection_status.configure(text=f"Sending {command}")

        def worker():
            try:
                with socket.create_connection((ROBOT_HOST, ROBOT_PORT), timeout=8) as client:
                    client.settimeout(120)
                    client.sendall(command.encode("utf-8"))
                    reply = client.recv(4096).decode("utf-8", errors="replace").strip()
                # The DobotLab server must send an acknowledgement ONLY after
                # the physical drawing operation has actually completed.
                if not reply or reply.upper().startswith(("ERROR", "ERR", "FAIL")):
                    raise RuntimeError(reply or "No acknowledgement from DobotLab")
                self.root.after(0, lambda: self.robot_command_done(on_success, reply))
            except Exception as error:
                message = str(error)
                self.root.after(0, lambda: self.robot_command_failed(message))

        threading.Thread(target=worker, daemon=True).start()

    def robot_command_done(self, on_success, reply):
        self.command_active = False
        self.connection_ok = True
        self.connection_badge.configure(text="CONNECTED", text_color=GREEN)
        self.connection_status.configure(text=f"DobotLab: {reply[:100]}")
        on_success()

    def robot_command_failed(self, message):
        self.command_active = False
        self.robot_thinking = False
        self.connection_ok = False
        self.connection_badge.configure(text="CONNECTION ERROR", text_color=ORANGE)
        self.connection_status.configure(text=message[:120])
        self.prediction.configure(
            text="Robot command not confirmed. Check physical board before retrying.",
            text_color=ORANGE
        )

    # ======================================
    # HUMAN PLAYS O
    # ======================================

    def player_move(self, position):
        if self.game_over or self.robot_thinking or self.command_active:
            return
        if self.board[position] != "":
            return

        # Show O immediately, then ask the Dobot to draw it.
        self.board[position] = "O"
        self.update_board()
        self.send_robot_command(
            "O",
            position,
            lambda: self.finish_player_move(position)
        )

    def finish_player_move(self, position):
        # O is already displayed; continue only after the Dobot confirms drawing.
        self.board[position] = "O"
        self.update_board()
        if self.check_winner("O"):
            self.human_score += 1
            self.update_scores()
            self.end_game("YOU WON!", "You won!", "O")
            self.robot_thinking = False
            return
        if "" not in self.board:
            self.draw_score += 1
            self.update_scores()
            self.end_game("DRAW!", "Draw!", None)
            self.robot_thinking = False
            return
        self.prediction.configure(text="Robot calculating next move...", text_color=PURPLE)
        self.root.after(600, self.robot_move)

    # ======================================
    # ROBOT PLAYS X
    # ======================================

    def robot_move(self):
        if self.game_over:
            self.robot_thinking = False
            return
        position = self.best_move()
        if position is None:
            self.robot_thinking = False
            return
        self.send_robot_command("X", position, lambda: self.finish_robot_move(position))

    def finish_robot_move(self, position):
        self.board[position] = "X"
        self.update_board()
        self.robot_thinking = False
        if self.check_winner("X"):
            self.robot_score += 1
            self.update_scores()
            self.end_game("ROBOT WON!", "Robot won!", "X")
        elif "" not in self.board:
            self.draw_score += 1
            self.update_scores()
            self.end_game("DRAW!", "Draw!", None)
        else:
            self.prediction.configure(text="Your turn! Place O.", text_color=CYAN)

    # ======================================
    # MINIMAX AI
    # ROBOT = X (MAXIMIZING)
    # HUMAN = O (MINIMIZING)
    # ======================================

    def best_move(self):

        best_score = -100
        best_position = None

        for i in range(9):

            if self.board[i] == "":

                self.board[i] = "X"
                score = self.minimax(False)
                self.board[i] = ""

                if score > best_score:
                    best_score = score
                    best_position = i

        return best_position

    def minimax(self, maximizing):

        if self.check_winner("X"):
            return 10

        if self.check_winner("O"):
            return -10

        if "" not in self.board:
            return 0

        if maximizing:

            best = -100

            for i in range(9):

                if self.board[i] == "":

                    self.board[i] = "X"

                    best = max(
                        best,
                        self.minimax(False)
                    )

                    self.board[i] = ""

            return best

        else:

            best = 100

            for i in range(9):

                if self.board[i] == "":

                    self.board[i] = "O"

                    best = min(
                        best,
                        self.minimax(True)
                    )

                    self.board[i] = ""

            return best

    # ======================================
    # WINNER DETECTION
    # ======================================

    def check_winner(self, symbol):

        wins = [
            (0, 1, 2),
            (3, 4, 5),
            (6, 7, 8),
            (0, 3, 6),
            (1, 4, 7),
            (2, 5, 8),
            (0, 4, 8),
            (2, 4, 6)
        ]

        for line in wins:

            if all(
                self.board[i] == symbol
                for i in line
            ):

                self.winning_line = line
                return True

        return False

    # ======================================
    # UPDATE BOARD
    # ======================================

    def update_board(self):

        for i, button in enumerate(self.buttons):

            symbol = self.board[i]

            if symbol == "O":

                color = PURPLE
                text = "O"

            elif symbol == "X":

                color = CYAN
                text = "X"

            else:

                color = PURPLE
                text = "·"

            button.configure(
                text=text,
                text_color=color,
                state="disabled" if symbol else "normal"
            )

    # ======================================
    # GAME END
    # ======================================

    def end_game(self, message, voice_message, winner):

        self.game_over = True

        self.prediction.configure(
            text=message,
            text_color=GREEN
        )

        if winner:
            self.draw_winning_line()

        self.speak(voice_message)

        # Start the next round automatically after the result is shown.
        self.root.after(2500, self.new_game)

    # ======================================
    # WINNING LINE
    # ======================================

    def draw_winning_line(self):

        if not self.winning_line:
            return

        for i in self.winning_line:

            self.buttons[i].configure(
                fg_color="#285B4B",
                hover_color="#285B4B"
            )

    # ======================================
    # VOICE
    # ======================================

    def speak(self, message):

        def worker():

            try:

                engine = pyttsx3.init()
                engine.setProperty("rate", 165)
                engine.setProperty("volume", 1.0)

                engine.say(message)
                engine.runAndWait()
                engine.stop()

            except Exception as error:

                print("Voice error:", error)

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # ======================================
    # NEW GAME
    # ======================================

    def new_game(self):

        if self.command_active or self.robot_thinking:
            self.prediction.configure(text="Wait for robot to finish before starting a new game.", text_color=ORANGE)
            return

        self.board = [""] * 9
        self.game_over = False
        self.robot_thinking = False
        self.winning_line = None

        for button in self.buttons:

            button.configure(
                text="·",
                text_color=PURPLE,
                fg_color=CELL,
                hover_color="#354968",
                state="normal"
            )

        self.prediction.configure(
            text="Your turn! Place O.",
            text_color=CYAN
        )

    # ======================================
    # RESET SCORES
    # ======================================

    def reset_game(self):

        if self.command_active or self.robot_thinking:
            self.prediction.configure(text="Wait for robot to finish before resetting.", text_color=ORANGE)
            return

        self.new_game()

        self.human_score = 0
        self.robot_score = 0
        self.draw_score = 0

        self.update_scores()

        self.prediction.configure(
            text="Game and scores reset",
            text_color=GREEN
        )


# ==========================================
# START
# ==========================================

if __name__ == "__main__":

    root = ctk.CTk()

    app = RobotArena(root)

    root.mainloop()
