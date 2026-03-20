import random
import tkinter as tk
from tkinter import messagebox


class DepthChargeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Depth Charge")

        # Board settings
        self.cols = 10
        self.rows = 12
        self.cell_size = 40
        self.top_margin = 50

        self.canvas_width = self.cols * self.cell_size
        self.canvas_height = self.top_margin + self.rows * self.cell_size

        # Game settings
        self.max_charges = 8
        self.score = 0
        self.games_won = 0
        self.games_lost = 0

        # UI
        self.status_var = tk.StringVar()
        self.info_var = tk.StringVar()

        self.build_ui()
        self.new_round()

    def build_ui(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(padx=10, pady=10)

        tk.Label(top_frame, text="Depth Charge", font=("Arial", 18, "bold")).pack()

        tk.Label(top_frame, textvariable=self.info_var, font=("Arial", 11)).pack(pady=(5, 0))
        tk.Label(top_frame, textvariable=self.status_var, font=("Arial", 11), fg="navy").pack()

        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_width,
            height=self.canvas_height,
            bg="light sky blue",
            highlightthickness=1,
            highlightbackground="black"
        )
        self.canvas.pack(padx=10, pady=10)

        self.canvas.bind("<Button-1>", self.on_canvas_click)

        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=(0, 10))

        self.restart_button = tk.Button(control_frame, text="New Round", command=self.new_round)
        self.restart_button.pack(side=tk.LEFT, padx=5)

        self.quit_button = tk.Button(control_frame, text="Quit", command=self.root.destroy)
        self.quit_button.pack(side=tk.LEFT, padx=5)

    def new_round(self):
        self.destroyer_col = self.cols // 2
        self.sub_col = random.randint(0, self.cols - 1)
        self.sub_row = random.randint(4, self.rows - 1)
        self.charges_left = self.max_charges
        self.round_over = False
        self.last_explosion = None

        self.info_var.set(
            f"Charges Left: {self.charges_left}    "
            f"Score: {self.score}    Wins: {self.games_won}    Losses: {self.games_lost}"
        )
        self.status_var.set(
            "Click a column in the water to drop a depth charge."
        )
        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")

        # Water background
        self.canvas.create_rectangle(
            0, self.top_margin, self.canvas_width, self.canvas_height,
            fill="deep sky blue", outline=""
        )

        # Grid
        for c in range(self.cols + 1):
            x = c * self.cell_size
            self.canvas.create_line(x, self.top_margin, x, self.canvas_height, fill="white")

        for r in range(self.rows + 1):
            y = self.top_margin + r * self.cell_size
            self.canvas.create_line(0, y, self.canvas_width, y, fill="white")

        # Column labels
        for c in range(self.cols):
            x = c * self.cell_size + self.cell_size // 2
            self.canvas.create_text(x, 20, text=str(c), font=("Arial", 12, "bold"))

        # Surface line
        self.canvas.create_line(0, self.top_margin, self.canvas_width, self.top_margin, width=3)

        # Destroyer
        self.draw_destroyer()

        # Explosion marker, if any
        if self.last_explosion is not None:
            col, row, hit_strength = self.last_explosion
            self.draw_explosion(col, row, hit_strength)

        # Reveal submarine only if round is over and player lost
        if self.round_over and self.charges_left == 0:
            self.draw_submarine(revealed=True)

    def draw_destroyer(self):
        x1 = self.destroyer_col * self.cell_size + 5
        x2 = (self.destroyer_col + 1) * self.cell_size - 5
        y1 = 10
        y2 = self.top_margin - 10

        self.canvas.create_rectangle(x1, y1 + 10, x2, y2, fill="gray25", outline="black")
        self.canvas.create_polygon(
            x1, y1 + 10,
            x2, y1 + 10,
            x2 - 8, y1,
            x1 + 8, y1,
            fill="gray40",
            outline="black"
        )

    def draw_submarine(self, revealed=False):
        if not revealed:
            return

        x1 = self.sub_col * self.cell_size + 6
        x2 = (self.sub_col + 1) * self.cell_size - 6
        y1 = self.top_margin + self.sub_row * self.cell_size + 12
        y2 = y1 + 14

        self.canvas.create_oval(x1, y1, x2, y2, fill="dark green", outline="black")
        self.canvas.create_rectangle(
            x1 + 10, y1 - 6, x1 + 20, y1 + 2,
            fill="dark green", outline="black"
        )

    def draw_explosion(self, col, row, hit_strength):
        cx = col * self.cell_size + self.cell_size // 2
        cy = self.top_margin + row * self.cell_size + self.cell_size // 2

        radius = 10 + (2 - min(hit_strength, 2)) * 6
        self.canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius,
            fill="yellow", outline="orange", width=2
        )
        self.canvas.create_oval(
            cx - radius // 2, cy - radius // 2, cx + radius // 2, cy + radius // 2,
            fill="orange", outline="red", width=2
        )

    def on_canvas_click(self, event):
        if self.round_over:
            return

        if event.y < self.top_margin:
            return

        col = event.x // self.cell_size
        if not (0 <= col < self.cols):
            return

        self.drop_charge(col)

    def drop_charge(self, col):
        # Charge falls to a random target depth chosen by player estimate mechanics:
        # for simplicity, charge explodes near the submarine depth with some randomness,
        # but mainly based on hidden submarine location and the column selected.
        target_row = self.estimate_explosion_depth(col)

        self.charges_left -= 1

        col_diff = abs(col - self.sub_col)
        row_diff = abs(target_row - self.sub_row)

        # Hit logic
        if col_diff == 0 and row_diff == 0:
            self.last_explosion = (col, target_row, 0)
            self.score += 100
            self.games_won += 1
            self.round_over = True
            self.info_var.set(
                f"Charges Left: {self.charges_left}    "
                f"Score: {self.score}    Wins: {self.games_won}    Losses: {self.games_lost}"
            )
            self.status_var.set("Direct hit! You destroyed the submarine!")
            self.draw_board()
            self.draw_submarine(revealed=True)
            self.canvas.update()
            messagebox.showinfo("Victory", "Direct hit! The submarine has been destroyed.")
            return

        # Near miss scoring / feedback
        if col_diff <= 1 and row_diff <= 1:
            self.last_explosion = (col, target_row, 1)
            self.status_var.set("Near miss! Sonar reports heavy disturbance nearby.")
        elif col_diff <= 2 and row_diff <= 2:
            self.last_explosion = (col, target_row, 2)
            self.status_var.set("Close! The submarine may still be in the area.")
        else:
            self.last_explosion = (col, target_row, 3)
            self.status_var.set("Missed. No serious damage detected.")

        # Move submarine after each shot if still alive
        self.move_submarine()

        if self.charges_left <= 0:
            self.games_lost += 1
            self.round_over = True
            self.info_var.set(
                f"Charges Left: {self.charges_left}    "
                f"Score: {self.score}    Wins: {self.games_won}    Losses: {self.games_lost}"
            )
            self.status_var.set("Out of charges! The submarine escaped.")
            self.draw_board()
            self.draw_submarine(revealed=True)
            messagebox.showinfo(
                "Defeat",
                f"Out of charges.\nThe submarine was at column {self.sub_col}, depth {self.sub_row}."
            )
            return

        self.info_var.set(
            f"Charges Left: {self.charges_left}    "
            f"Score: {self.score}    Wins: {self.games_won}    Losses: {self.games_lost}"
        )
        self.draw_board()

    def estimate_explosion_depth(self, col):
        """
        A gamey compromise between user control and old-school mystery:
        the closer the chosen column is to the submarine, the more likely
        the depth charge reaches near the submarine depth.
        """
        col_diff = abs(col - self.sub_col)

        if col_diff == 0:
            variation = random.randint(-1, 1)
        elif col_diff == 1:
            variation = random.randint(-2, 2)
        else:
            variation = random.randint(-4, 4)

        target_row = self.sub_row + variation

        # Add a little randomness so the game feels more like estimation
        target_row += random.choice([-1, 0, 0, 1])

        return max(0, min(self.rows - 1, target_row))

    def move_submarine(self):
        # Move 0, 1, or 2 columns left/right and maybe change depth slightly
        self.sub_col += random.choice([-2, -1, 0, 1, 2])
        self.sub_row += random.choice([-1, 0, 1])

        self.sub_col = max(0, min(self.cols - 1, self.sub_col))
        self.sub_row = max(3, min(self.rows - 1, self.sub_row))


def main():
    root = tk.Tk()
    game = DepthChargeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()