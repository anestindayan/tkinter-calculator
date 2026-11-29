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
    # Modern dark theme palette
    BG_MAIN = "#121214"
    BG_DISPLAY = "#1A1A1E"
    FG_DISPLAY = "#FFFFFF"
    FG_HISTORY = "#8E8E93"
    CURSOR_COLOR = "#FF9F0A"

    BTN_NUM = "#26262B"
    BTN_NUM_HOVER = "#35353D"
    BTN_NUM_PRESS = "#45454F"
    FG_NUM = "#FFFFFF"

    BTN_FUNC = "#3A3A42"
    BTN_FUNC_HOVER = "#4C4C56"
    BTN_FUNC_PRESS = "#5E5E6A"
    FG_FUNC = "#F2F2F7"

    BTN_CLEAR = "#E5484D"
    BTN_CLEAR_HOVER = "#F25D62"
    BTN_CLEAR_PRESS = "#C7383D"
    FG_CLEAR = "#FFFFFF"

    BTN_OP = "#FF9F0A"
    BTN_OP_HOVER = "#FFB340"
    BTN_OP_PRESS = "#D98200"
    FG_OP = "#FFFFFF"

    def __init__(self, master):
        self.master = master
        master.title("Calculator")
        master.geometry("360x540")
        master.config(bg=self.BG_MAIN)
        master.resizable(width=False, height=False)

        self.equation = StringVar(master, value="0")
        self.history = StringVar(master, value="")
        self.entry_value = ""
        self.just_evaluated = False

        # Display panel
        display_frame = Frame(master, bg=self.BG_DISPLAY, padx=20, pady=18)
        display_frame.pack(fill="x", padx=14, pady=(14, 6))

        self.history_label = Label(
            display_frame,
            textvariable=self.history,
            font=("Segoe UI", 13),
            bg=self.BG_DISPLAY,
            fg=self.FG_HISTORY,
            anchor="e",
        )
        self.history_label.pack(fill="x")

        # Interactive Entry with movable cursor (index bar)
        self.display_entry = Entry(
            display_frame,
            textvariable=self.equation,
            font=("Segoe UI", 38, "bold"),
            bg=self.BG_DISPLAY,
            fg=self.FG_DISPLAY,
            insertbackground=self.CURSOR_COLOR,
            insertwidth=2,
            selectbackground=self.BTN_OP,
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
        grid_frame = Frame(master, bg=self.BG_MAIN, padx=10, pady=10)
        grid_frame.pack(expand=True, fill="both")

        # (label, row, col, bg, hover, press, fg, command)
        buttons = [
            ("AC",  0, 0, self.BTN_CLEAR, self.BTN_CLEAR_HOVER, self.BTN_CLEAR_PRESS, self.FG_CLEAR, self.clear),
            ("⌫",   0, 1, self.BTN_FUNC,  self.BTN_FUNC_HOVER,  self.BTN_FUNC_PRESS,  self.FG_FUNC,  self.backspace),
            ("( )", 0, 2, self.BTN_FUNC,  self.BTN_FUNC_HOVER,  self.BTN_FUNC_PRESS,  self.FG_FUNC,  self.smart_parenthesis),
            ("÷",   0, 3, self.BTN_OP,    self.BTN_OP_HOVER,    self.BTN_OP_PRESS,    self.FG_OP,    lambda: self.show("/")),

            ("7",   1, 0, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("7")),
            ("8",   1, 1, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("8")),
            ("9",   1, 2, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("9")),
            ("×",   1, 3, self.BTN_OP,    self.BTN_OP_HOVER,    self.BTN_OP_PRESS,    self.FG_OP,    lambda: self.show("*")),

            ("4",   2, 0, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("4")),
            ("5",   2, 1, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("5")),
            ("6",   2, 2, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("6")),
            ("−",   2, 3, self.BTN_OP,    self.BTN_OP_HOVER,    self.BTN_OP_PRESS,    self.FG_OP,    lambda: self.show("-")),

            ("1",   3, 0, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("1")),
            ("2",   3, 1, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("2")),
            ("3",   3, 2, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("3")),
            ("+",   3, 3, self.BTN_OP,    self.BTN_OP_HOVER,    self.BTN_OP_PRESS,    self.FG_OP,    lambda: self.show("+")),

            ("%",   4, 0, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("%")),
            ("0",   4, 1, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show("0")),
            (".",   4, 2, self.BTN_NUM,   self.BTN_NUM_HOVER,   self.BTN_NUM_PRESS,   self.FG_NUM,   lambda: self.show(".")),
            ("=",   4, 3, self.BTN_OP,    self.BTN_OP_HOVER,    self.BTN_OP_PRESS,    self.FG_OP,    self.solve),
        ]

        for i in range(5):
            grid_frame.rowconfigure(i, weight=1, uniform="row")
        for j in range(4):
            grid_frame.columnconfigure(j, weight=1, uniform="col")

        for text, row, col, bg, hover, press, fg, cmd in buttons:
            btn = RoundButton(
                grid_frame,
                text=text,
                bg=bg,
                hover_bg=hover,
                press_bg=press,
                fg=fg,
                command=cmd,
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)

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