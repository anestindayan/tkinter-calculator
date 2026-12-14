import re
from tkinter import Tk, Frame, Label, Entry, Canvas, StringVar


class RoundButton(Canvas):
    """Custom Tkinter button with smooth rounded corners and hover/press states."""

    def __init__(self, master, text, bg, hover_bg, press_bg, fg, command, font=("Segoe UI", 18, "bold"), radius=18):
        super().__init__(
            master,
            width=1,
            height=1,
            bg=master["bg"],
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.text = text
        self.default_bg = bg
        self.hover_bg = hover_bg
        self.press_bg = press_bg
        self.fg = fg
        self.command = command
        self.font = font
        self.radius = radius

        self._shape_id = None
        self._text_id = None
        self._hovered = False

        self.bind("<Configure>", self._draw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set_theme(self, canvas_bg, bg, hover_bg, press_bg, fg, text=None):
        """Update button colors (and optionally label) for theme switching."""
        self.config(bg=canvas_bg)
        self.default_bg = bg
        self.hover_bg = hover_bg
        self.press_bg = press_bg
        self.fg = fg
        if text is not None:
            self.text = text

        if self._shape_id:
            self.itemconfig(self._shape_id, fill=self.hover_bg if self._hovered else self.default_bg)
        if self._text_id:
            self.itemconfig(self._text_id, fill=self.fg, text=self.text)

    def _draw(self, event=None):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return

        r = min(self.radius, w // 2, h // 2)
        x1, y1, x2, y2 = 2, 2, w - 2, h - 2

        points = [
            x1 + r, y1, x1 + r, y1,
            x2 - r, y1, x2 - r, y1,
            x2, y1, x2, y1 + r, x2, y1 + r,
            x2, y2 - r, x2, y2 - r,
            x2, y2, x2 - r, y2, x2 - r, y2,
            x1 + r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y2 - r,
            x1, y1 + r, x1, y1 + r,
            x1, y1,
        ]
        fill = self.hover_bg if self._hovered else self.default_bg
        self._shape_id = self.create_polygon(points, smooth=True, fill=fill, outline="")
        self._text_id = self.create_text(w / 2, h / 2, text=self.text, fill=self.fg, font=self.font)

    def _on_enter(self, _):
        self._hovered = True
        if self._shape_id:
            self.itemconfig(self._shape_id, fill=self.hover_bg)

    def _on_leave(self, _):
        self._hovered = False
        if self._shape_id:
            self.itemconfig(self._shape_id, fill=self.default_bg)

    def _on_press(self, _):
        if self._shape_id:
            self.itemconfig(self._shape_id, fill=self.press_bg)

    def _on_release(self, event):
        inside = 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height()
        if self._shape_id:
            self.itemconfig(self._shape_id, fill=self.hover_bg if inside else self.default_bg)
        if inside and self.command:
            self.command()


class Calculator:
    THEMES = {
        "dark": {
            "BG_MAIN": "#121214",
            "BG_DISPLAY": "#1A1A1E",
            "FG_DISPLAY": "#FFFFFF",
            "FG_HISTORY": "#8E8E93",
            "CURSOR_COLOR": "#FF9F0A",
            "num": ("#26262B", "#35353D", "#45454F", "#FFFFFF"),
            "func": ("#3A3A42", "#4C4C56", "#5E5E6A", "#F2F2F7"),
            "clear": ("#E5484D", "#F25D62", "#C7383D", "#FFFFFF"),
            "op": ("#FF9F0A", "#FFB340", "#D98200", "#FFFFFF"),
            "theme_btn": ("#3A3A42", "#4C4C56", "#5E5E6A", "#F2F2F7"),
            "toggle_text": "☀  Light",
        },
        "light": {
            "BG_MAIN": "#EBF5FA",
            "BG_DISPLAY": "#FFFFFF",
            "FG_DISPLAY": "#002636",
            "FG_HISTORY": "#5C8CA4",
            "CURSOR_COLOR": "#0096C7",
            "num": ("#FFFFFF", "#D6EAF5", "#B8DFF2", "#002636"),
            "func": ("#CAF0F8", "#ADE8F4", "#90E0EF", "#023E8A"),
            "clear": ("#E63946", "#F25461", "#C92A37", "#FFFFFF"),
            "op": ("#0096C7", "#00B4D8", "#0077B6", "#FFFFFF"),
            "theme_btn": ("#0096C7", "#00B4D8", "#0077B6", "#FFFFFF"),
            "toggle_text": "☾  Dark",
        },
    }

    def __init__(self, master):
        self.master = master
        self.current_theme = "dark"
        t = self.THEMES[self.current_theme]

        master.title("Calculator")
        master.geometry("360x575")
        master.config(bg=t["BG_MAIN"])
        master.resizable(width=False, height=False)

        self.equation = StringVar(master, value="0")
        self.history = StringVar(master, value="")
        self.entry_value = ""
        self.just_evaluated = False
        self.calc_buttons = []

        # Top bar with theme toggle
        self.top_bar = Frame(master, bg=t["BG_MAIN"], padx=14, pady=8)
        self.top_bar.pack(fill="x")

        self.theme_btn = RoundButton(
            self.top_bar,
            text=t["toggle_text"],
            bg=t["theme_btn"][0],
            hover_bg=t["theme_btn"][1],
            press_bg=t["theme_btn"][2],
            fg=t["theme_btn"][3],
            command=self.toggle_theme,
            font=("Segoe UI", 10, "bold"),
            radius=12,
        )
        self.theme_btn.config(width=92, height=30)
        self.theme_btn.pack(side="right")

        # Display panel
        self.display_frame = Frame(master, bg=t["BG_DISPLAY"], padx=20, pady=18)
        self.display_frame.pack(fill="x", padx=14, pady=(2, 6))

        self.history_label = Label(
            self.display_frame,
            textvariable=self.history,
            font=("Segoe UI", 13),
            bg=t["BG_DISPLAY"],
            fg=t["FG_HISTORY"],
            anchor="e",
        )
        self.history_label.pack(fill="x")

        # Interactive Entry with movable cursor (index bar)
        self.display_entry = Entry(
            self.display_frame,
            textvariable=self.equation,
            font=("Segoe UI", 38, "bold"),
            bg=t["BG_DISPLAY"],
            fg=t["FG_DISPLAY"],
            insertbackground=t["CURSOR_COLOR"],
            insertwidth=2,
            selectbackground=t["op"][0],
            selectforeground="#FFFFFF",
            justify="right",
            bd=0,
            highlightthickness=0,
        )
        self.display_entry.pack(fill="x", pady=6)
        self.display_entry.icursor("end")
        self.display_entry.focus_set()

        # Clicking inside the display lets you edit the result instead of wiping it
        self.display_entry.bind("<Button-1>", self._on_display_click)
        self.display_entry.bind("<Key>", self.handle_key)

        # Button grid
        self.grid_frame = Frame(master, bg=t["BG_MAIN"], padx=10, pady=10)
        self.grid_frame.pack(expand=True, fill="both")

        # (label, row, col, role, command)
        buttons = [
            ("AC",  0, 0, "clear", self.clear),
            ("⌫",   0, 1, "func",  self.backspace),
            ("( )", 0, 2, "func",  self.smart_parenthesis),
            ("÷",   0, 3, "op",    lambda: self.show("/")),

            ("7",   1, 0, "num",   lambda: self.show("7")),
            ("8",   1, 1, "num",   lambda: self.show("8")),
            ("9",   1, 2, "num",   lambda: self.show("9")),
            ("×",   1, 3, "op",    lambda: self.show("*")),

            ("4",   2, 0, "num",   lambda: self.show("4")),
            ("5",   2, 1, "num",   lambda: self.show("5")),
            ("6",   2, 2, "num",   lambda: self.show("6")),
            ("−",   2, 3, "op",    lambda: self.show("-")),

            ("1",   3, 0, "num",   lambda: self.show("1")),
            ("2",   3, 1, "num",   lambda: self.show("2")),
            ("3",   3, 2, "num",   lambda: self.show("3")),
            ("+",   3, 3, "op",    lambda: self.show("+")),

            ("%",   4, 0, "num",   lambda: self.show("%")),
            ("0",   4, 1, "num",   lambda: self.show("0")),
            (".",   4, 2, "num",   lambda: self.show(".")),
            ("=",   4, 3, "op",    self.solve),
        ]

        for i in range(5):
            self.grid_frame.rowconfigure(i, weight=1, uniform="row")
        for j in range(4):
            self.grid_frame.columnconfigure(j, weight=1, uniform="col")

        for text, row, col, role, cmd in buttons:
            bg, hover, press, fg = t[role]
            btn = RoundButton(
                self.grid_frame,
                text=text,
                bg=bg,
                hover_bg=hover,
                press_bg=press,
                fg=fg,
                command=cmd,
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)
            self.calc_buttons.append((btn, role))

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(self.current_theme)

    def apply_theme(self, theme_name):
        t = self.THEMES[theme_name]

        self.master.config(bg=t["BG_MAIN"])
        self.top_bar.config(bg=t["BG_MAIN"])
        self.grid_frame.config(bg=t["BG_MAIN"])
        self.display_frame.config(bg=t["BG_DISPLAY"])
        self.history_label.config(bg=t["BG_DISPLAY"], fg=t["FG_HISTORY"])
        self.display_entry.config(
            bg=t["BG_DISPLAY"],
            fg=t["FG_DISPLAY"],
            insertbackground=t["CURSOR_COLOR"],
            selectbackground=t["op"][0],
        )

        self.theme_btn.set_theme(
            canvas_bg=t["BG_MAIN"],
            bg=t["theme_btn"][0],
            hover_bg=t["theme_btn"][1],
            press_bg=t["theme_btn"][2],
            fg=t["theme_btn"][3],
            text=t["toggle_text"],
        )

        for btn, role in self.calc_buttons:
            bg, hover, press, fg = t[role]
            btn.set_theme(t["BG_MAIN"], bg, hover, press, fg)

    def _on_display_click(self, _):
        self.just_evaluated = False

    def _format_expression(self, expr):
        return expr.replace("*", "×").replace("/", "÷").replace("-", "−")

    def _update_display(self, cursor_pos=None):
        text = self._format_expression(self.entry_value) if self.entry_value else "0"
        self.equation.set(text)

        length = len(text)
        if length <= 9:
            size = 38
        elif length <= 13:
            size = 28
        else:
            size = 20
        self.display_entry.config(font=("Segoe UI", size, "bold"))

        if cursor_pos is None:
            cursor_pos = len(text)
        self.display_entry.icursor(cursor_pos)
        self.display_entry.xview(cursor_pos)
        self.display_entry.focus_set()

    def handle_key(self, event):
        # Allow cursor movement and modifier keys natively
        if event.keysym in ("Left", "Right", "Home", "End", "Shift_L", "Shift_R", "Control_L", "Control_R"):
            if event.keysym in ("Left", "Right", "Home", "End"):
                self.just_evaluated = False
            return None

        # Allow Ctrl+A (select all) and Ctrl+C (copy)
        if (event.state & 0x4) and event.keysym.lower() in ("a", "c"):
            return None

        if event.keysym in ("Return", "KP_Enter"):
            self.solve()
            return "break"
        if event.keysym == "BackSpace":
            self.backspace()
            return "break"
        if event.keysym == "Delete":
            self.delete_forward()
            return "break"
        if event.keysym == "Escape":
            self.clear()
            return "break"
        if event.char and event.char in "0123456789.+-*/()%":
            self.show(event.char)
            return "break"

        # Block letters and other invalid characters
        return "break"

    def show(self, value):
        value = str(value)
        if self.just_evaluated:
            if value not in "+-*/%":
                self.entry_value = ""
                self.history.set("")
            self.just_evaluated = False

        if not self.entry_value:
            self.entry_value = value
            self._update_display(cursor_pos=len(value))
            return

        if self.display_entry.selection_present():
            start = self.display_entry.index("sel.first")
            end = self.display_entry.index("sel.last")
            self.entry_value = self.entry_value[:start] + value + self.entry_value[end:]
            new_pos = start + len(value)
        else:
            pos = self.display_entry.index("insert")
            self.entry_value = self.entry_value[:pos] + value + self.entry_value[pos:]
            new_pos = pos + len(value)

        self._update_display(cursor_pos=new_pos)

    def smart_parenthesis(self):
        pos = self.display_entry.index("insert") if self.entry_value else 0
        prefix = self.entry_value[:pos]
        open_count = prefix.count("(")
        close_count = prefix.count(")")
        if open_count > close_count and prefix and prefix[-1] in "0123456789)%":
            self.show(")")
        else:
            self.show("(")

    def backspace(self):
        self.just_evaluated = False
        if not self.entry_value:
            return

        if self.display_entry.selection_present():
            start = self.display_entry.index("sel.first")
            end = self.display_entry.index("sel.last")
            self.entry_value = self.entry_value[:start] + self.entry_value[end:]
            self._update_display(cursor_pos=start)
        else:
            pos = self.display_entry.index("insert")
            if pos > 0:
                self.entry_value = self.entry_value[:pos - 1] + self.entry_value[pos:]
                self._update_display(cursor_pos=pos - 1)

    def delete_forward(self):
        self.just_evaluated = False
        if not self.entry_value:
            return

        if self.display_entry.selection_present():
            start = self.display_entry.index("sel.first")
            end = self.display_entry.index("sel.last")
            self.entry_value = self.entry_value[:start] + self.entry_value[end:]
            self._update_display(cursor_pos=start)
        else:
            pos = self.display_entry.index("insert")
            if pos < len(self.entry_value):
                self.entry_value = self.entry_value[:pos] + self.entry_value[pos + 1:]
                self._update_display(cursor_pos=pos)

    def clear(self):
        self.entry_value = ""
        self.history.set("")
        self.just_evaluated = False
        self._update_display(cursor_pos=1)

    def solve(self):
        if not self.entry_value:
            return
        try:
            expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", self.entry_value)
            result = eval(expr)

            if isinstance(result, float):
                result = round(result, 10)
                if result.is_integer():
                    result = int(result)

            self.history.set(f"{self._format_expression(self.entry_value)} =")
            self.entry_value = str(result)
            self.just_evaluated = True
            self._update_display(cursor_pos=len(self.entry_value))
        except Exception:
            self.history.set("")
            self.entry_value = ""
            self.just_evaluated = False
            self.equation.set("Error")
            self.display_entry.config(font=("Segoe UI", 38, "bold"))
            self.display_entry.icursor("end")


if __name__ == "__main__":
    root = Tk()
    calculator = Calculator(root)
    root.mainloop()