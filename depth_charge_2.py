import random
import tkinter as tk


class AtariDepthCharge:
    def __init__(self, root):
        self.root = root
        self.root.title("DEPTH CHARGE")

        # Retro-ish window sizing
        self.screen_width = 800
        self.screen_height = 620

        # Game area
        self.ocean_left = 40
        self.ocean_top = 140
        self.cell_w = 48
        self.cell_h = 28
        self.cols = 12
        self.rows = 12
        self.ocean_width = self.cols * self.cell_w
        self.ocean_height = self.rows * self.cell_h

        # Atari-ish color palette
        self.bg_color = "#001848"
        self.panel_color = "#102060"
        self.water_color = "#0048A8"
        self.grid_color = "#2A6FD6"
        self.text_color = "#A8E0FF"
        self.highlight_color = "#FFD800"
        self.ship_color = "#FFFFFF"
        self.sub_color = "#00FF66"
        self.explosion_color = "#FFAA00"
        self.danger_color = "#FF6060"

        # Fonts
        self.title_font = ("Courier", 24, "bold")
        self.main_font = ("Courier", 14, "bold")
        self.small_font = ("Courier", 11, "bold")

        # Game stats
        self.max_shots = 8
        self.total_score = 0
        self.wins = 0
        self.losses = 0

        self.build_ui()
        self.new_round()

    def build_ui(self):
        self.root.configure(bg=self.bg_color)

        self.title_label = tk.Label(
            self.root,
            text="DEPTH CHARGE",
            font=self.title_font,
            fg=self.highlight_color,
            bg=self.bg_color
        )
        self.title_label.pack(pady=(10, 4))

        self.info_label = tk.Label(
            self.root,
            text="",
            font=self.main_font,
            fg=self.text_color,
            bg=self.bg_color
        )
        self.info_label.pack()

        self.status_label = tk.Label(
            self.root,
            text="",
            font=self.main_font,
            fg=self.highlight_color,
            bg=self.bg_color
        )
        self.status_label.pack(pady=(4, 10))

        self.canvas = tk.Canvas(
            self.root,
            width=self.screen_width,
            height=self.screen_height,
            bg=self.bg_color,
            highlightthickness=0
        )
        self.canvas.pack()

        # Control panel
        control_frame = tk.Frame(self.root, bg=self.bg_color)
        control_frame.pack(pady=10)

        tk.Label(
            control_frame,
            text="DISTANCE:",
            font=self.main_font,
            fg=self.text_color,
            bg=self.bg_color
        ).grid(row=0, column=0, padx=6)

        self.distance_var = tk.StringVar(value="0")
        self.distance_entry = tk.Entry(
            control_frame,
            textvariable=self.distance_var,
            width=4,
            font=self.main_font,
            justify="center",
            bg="black",
            fg=self.highlight_color,
            insertbackground=self.highlight_color
        )
        self.distance_entry.grid(row=0, column=1, padx=6)

        tk.Label(
            control_frame,
            text="DEPTH:",
            font=self.main_font,
            fg=self.text_color,
            bg=self.bg_color
        ).grid(row=0, column=2, padx=6)

        self.depth_var = tk.StringVar(value="6")
        self.depth_entry = tk.Entry(
            control_frame,
            textvariable=self.depth_var,
            width=4,
            font=self.main_font,
            justify="center",
            bg="black",
            fg=self.highlight_color,
            insertbackground=self.highlight_color
        )
        self.depth_entry.grid(row=0, column=3, padx=6)

        self.fire_button = tk.Button(
            control_frame,
            text="DROP CHARGE",
            command=self.drop_charge,
            font=self.main_font,
            bg=self.panel_color,
            fg=self.highlight_color,
            activebackground=self.highlight_color,
            activeforeground="black",
            relief=tk.RAISED,
            bd=4
        )
        self.fire_button.grid(row=0, column=4, padx=12)

        self.new_button = tk.Button(
            control_frame,
            text="NEW ROUND",
            command=self.new_round,
            font=self.main_font,
            bg=self.panel_color,
            fg=self.text_color,
            activebackground=self.text_color,
            activeforeground="black",
            relief=tk.RAISED,
            bd=4
        )
        self.new_button.grid(row=0, column=5, padx=6)

        self.root.bind("<Return>", lambda event: self.drop_charge())

    def new_round(self):
        self.destroyer_col = self.cols // 2

        # Hidden submarine position
        self.sub_col = random.randint(0, self.cols - 1)
        self.sub_row = random.randint(3, self.rows - 1)

        self.shots_left = self.max_shots
        self.round_over = False
        self.reveal_sub = False
        self.last_blast = None

        self.update_labels("ENTER DISTANCE AND DEPTH, THEN PRESS DROP CHARGE")
        self.draw_screen()

    def update_labels(self, status_text):
        self.info_label.config(
            text=(
                f"SHOTS {self.shots_left}   "
                f"SCORE {self.total_score}   "
                f"WINS {self.wins}   "
                f"LOSSES {self.losses}"
            )
        )
        self.status_label.config(text=status_text)

    def draw_screen(self):
        self.canvas.delete("all")

        # Top info panel
        self.canvas.create_rectangle(
            20, 20, 780, 110,
            fill=self.panel_color,
            outline=self.text_color,
            width=3
        )

        self.canvas.create_text(
            400, 45,
            text="DESTROYER ABOVE / SUBMARINE BELOW",
            font=self.main_font,
            fill=self.text_color
        )
        self.canvas.create_text(
            400, 78,
            text="DISTANCE = HORIZONTAL OFFSET FROM SHIP   DEPTH = WATER LEVEL",
            font=self.small_font,
            fill=self.text_color
        )

        # Ocean
        self.canvas.create_rectangle(
            self.ocean_left,
            self.ocean_top,
            self.ocean_left + self.ocean_width,
            self.ocean_top + self.ocean_height,
            fill=self.water_color,
            outline=self.text_color,
            width=3
        )

        # Grid
        for c in range(self.cols + 1):
            x = self.ocean_left + c * self.cell_w
            self.canvas.create_line(
                x, self.ocean_top, x, self.ocean_top + self.ocean_height,
                fill=self.grid_color
            )

        for r in range(self.rows + 1):
            y = self.ocean_top + r * self.cell_h
            self.canvas.create_line(
                self.ocean_left, y, self.ocean_left + self.ocean_width, y,
                fill=self.grid_color
            )

        # Surface line
        self.canvas.create_line(
            self.ocean_left,
            self.ocean_top,
            self.ocean_left + self.ocean_width,
            self.ocean_top,
            fill=self.highlight_color,
            width=4
        )

        # Column numbers
        for c in range(self.cols):
            x = self.ocean_left + c * self.cell_w + self.cell_w // 2
            self.canvas.create_text(
                x,
                self.ocean_top - 18,
                text=str(c),
                font=self.small_font,
                fill=self.text_color
            )

        # Depth numbers
        for r in range(self.rows):
            y = self.ocean_top + r * self.cell_h + self.cell_h // 2
            self.canvas.create_text(
                self.ocean_left - 18,
                y,
                text=str(r),
                font=self.small_font,
                fill=self.text_color
            )

        self.draw_destroyer()

        if self.last_blast is not None:
            self.draw_blast(*self.last_blast)

        if self.reveal_sub:
            self.draw_submarine()

        self.draw_legend()

    def draw_destroyer(self):
        x = self.ocean_left + self.destroyer_col * self.cell_w + self.cell_w // 2
        y = self.ocean_top - 28

        # chunky retro ship
        self.canvas.create_rectangle(
            x - 26, y + 8, x + 26, y + 18,
            fill=self.ship_color, outline="black", width=2
        )
        self.canvas.create_rectangle(
            x - 8, y - 2, x + 8, y + 8,
            fill=self.ship_color, outline="black", width=2
        )
        self.canvas.create_line(
            x, y - 16, x, y - 2,
            fill=self.ship_color, width=2
        )
        self.canvas.create_polygon(
            x, y - 16,
            x + 14, y - 10,
            x, y - 4,
            fill=self.highlight_color, outline="black"
        )

    def draw_submarine(self):
        cx = self.ocean_left + self.sub_col * self.cell_w + self.cell_w // 2
        cy = self.ocean_top + self.sub_row * self.cell_h + self.cell_h // 2

        self.canvas.create_rectangle(
            cx - 18, cy - 6, cx + 18, cy + 6,
            fill=self.sub_color, outline="black", width=2
        )
        self.canvas.create_rectangle(
            cx - 5, cy - 12, cx + 5, cy - 6,
            fill=self.sub_color, outline="black", width=2
        )

    def draw_blast(self, blast_col, blast_row, result_text):
        cx = self.ocean_left + blast_col * self.cell_w + self.cell_w // 2
        cy = self.ocean_top + blast_row * self.cell_h + self.cell_h // 2

        size = 16
        self.canvas.create_oval(
            cx - size, cy - size, cx + size, cy + size,
            fill=self.explosion_color, outline=self.highlight_color, width=3
        )
        self.canvas.create_line(cx - 24, cy, cx + 24, cy, fill=self.highlight_color, width=3)
        self.canvas.create_line(cx, cy - 24, cx, cy + 24, fill=self.highlight_color, width=3)
        self.canvas.create_line(cx - 18, cy - 18, cx + 18, cy + 18, fill=self.highlight_color, width=2)
        self.canvas.create_line(cx - 18, cy + 18, cx + 18, cy - 18, fill=self.highlight_color, width=2)

        self.canvas.create_text(
            400,
            self.ocean_top + self.ocean_height + 26,
            text=f"LAST SHOT: {result_text}",
            font=self.main_font,
            fill=self.highlight_color
        )

    def draw_legend(self):
        base_y = self.ocean_top + self.ocean_height + 56
        self.canvas.create_text(
            400,
            base_y,
            text="ENTER DISTANCE RELATIVE TO SHIP: NEGATIVE = LEFT, POSITIVE = RIGHT",
            font=self.small_font,
            fill=self.text_color
        )
        self.canvas.create_text(
            400,
            base_y + 20,
            text="EXAMPLE: DISTANCE -2, DEPTH 7",
            font=self.small_font,
            fill=self.text_color
        )

    def drop_charge(self):
        if self.round_over:
            return

        try:
            distance = int(self.distance_var.get())
            depth = int(self.depth_var.get())
        except ValueError:
            self.update_labels("ENTER WHOLE NUMBERS ONLY")
            return

        if not (-self.cols <= distance <= self.cols):
            self.update_labels(f"DISTANCE MUST BE BETWEEN {-self.cols} AND {self.cols}")
            return

        if not (0 <= depth < self.rows):
            self.update_labels(f"DEPTH MUST BE BETWEEN 0 AND {self.rows - 1}")
            return

        blast_col = self.destroyer_col + distance
        blast_row = depth

        self.shots_left -= 1

        # Off-board shot
        if blast_col < 0 or blast_col >= self.cols:
            self.last_blast = (
                max(0, min(self.cols - 1, blast_col)),
                blast_row,
                "CHARGE FELL OFF SCREEN"
            )
            self.move_submarine()
            self.after_shot("YOU FIRED BEYOND THE OCEAN GRID")
            return

        col_diff = abs(blast_col - self.sub_col)
        row_diff = abs(blast_row - self.sub_row)

        if col_diff == 0 and row_diff == 0:
            self.last_blast = (blast_col, blast_row, "DIRECT HIT")
            self.total_score += 100 + (self.shots_left * 10)
            self.wins += 1
            self.round_over = True
            self.reveal_sub = True
            self.update_labels("DIRECT HIT! SUBMARINE DESTROYED")
            self.draw_screen()
            return

        if col_diff == 0 and row_diff == 1:
            result = "TOO SHALLOW" if blast_row < self.sub_row else "TOO DEEP"
            self.last_blast = (blast_col, blast_row, result)
            self.move_submarine()
            self.after_shot(f"VERY CLOSE - {result}")
            return

        if row_diff == 0 and col_diff == 1:
            result = "ONE COLUMN OFF"
            self.last_blast = (blast_col, blast_row, result)
            self.move_submarine()
            self.after_shot(f"CLOSE - {result}")
            return

        if blast_col == self.sub_col:
            result = "RIGHT COLUMN, WRONG DEPTH"
            self.last_blast = (blast_col, blast_row, result)
            self.move_submarine()
            self.after_shot(result)
            return

        if blast_row == self.sub_row:
            if blast_col < self.sub_col:
                result = "RIGHT DEPTH, SUB IS FARTHER RIGHT"
            else:
                result = "RIGHT DEPTH, SUB IS FARTHER LEFT"
            self.last_blast = (blast_col, blast_row, result)
            self.move_submarine()
            self.after_shot(result)
            return

        horizontal_hint = "RIGHT" if blast_col < self.sub_col else "LEFT"
        vertical_hint = "DEEPER" if blast_row < self.sub_row else "SHALLOWER"

        result = f"SUB IS {horizontal_hint} AND {vertical_hint}"
        self.last_blast = (blast_col, blast_row, result)
        self.move_submarine()
        self.after_shot(result)

    def after_shot(self, message):
        if self.shots_left <= 0:
            self.losses += 1
            self.round_over = True
            self.reveal_sub = True
            self.update_labels(
                f"OUT OF SHOTS! SUBMARINE WAS AT DISTANCE {self.sub_col - self.destroyer_col}, DEPTH {self.sub_row}"
            )
            self.draw_screen()
        else:
            self.update_labels(message)
            self.draw_screen()

    def move_submarine(self):
        # Old-school simple movement: sub drifts 0 or 1 step horizontally and vertically
        self.sub_col += random.choice([-1, 0, 1])
        self.sub_row += random.choice([-1, 0, 1])

        self.sub_col = max(0, min(self.cols - 1, self.sub_col))
        self.sub_row = max(2, min(self.rows - 1, self.sub_row))


def main():
    root = tk.Tk()
    game = AtariDepthCharge(root)
    root.mainloop()


if __name__ == "__main__":
    main()