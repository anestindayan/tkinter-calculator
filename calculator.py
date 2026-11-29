from tkinter import Tk, Frame, Entry, Button, StringVar


class Calculator:
    # iOS Calculator color palette
    BG_MAIN = "#000000"
    FG_DISPLAY = "#FFFFFF"

    BTN_NUM = "#333333"
    BTN_NUM_HOVER = "#505050"
    FG_NUM = "#FFFFFF"

    BTN_FUNC = "#A5A5A5"
    BTN_FUNC_HOVER = "#D4D4D2"
    FG_FUNC = "#000000"

    BTN_OP = "#FF9F0A"
    BTN_OP_HOVER = "#FFB84D"
    FG_OP = "#FFFFFF"

    def __init__(self, master):
        self.master = master
        master.title("Calculator")
        master.geometry("350x500")
        master.config(bg=self.BG_MAIN)
        master.resizable(width=False, height=False)

        self.equation = StringVar(master, value="0")
        self.entry_value = ""

        # Display area
        display_frame = Frame(master, bg=self.BG_MAIN, padx=18, pady=24)
        display_frame.pack(fill="x")

        self.display = Entry(
            display_frame,
            textvariable=self.equation,
            font=("Segoe UI", 36, "normal"),
            bg=self.BG_MAIN,
            fg=self.FG_DISPLAY,
            readonlybackground=self.BG_MAIN,
            bd=0,
            justify="right",
            state="readonly",
        )
        self.display.pack(fill="x", ipady=8)

        # Button grid
        grid_frame = Frame(master, bg=self.BG_MAIN, padx=10, pady=10)
        grid_frame.pack(expand=True, fill="both")

        # (label, row, col, bg, hover_bg, fg, command)
        buttons = [
            ("AC", 0, 0, self.BTN_FUNC, self.BTN_FUNC_HOVER, self.FG_FUNC, self.clear),
            ("(", 0, 1, self.BTN_FUNC, self.BTN_FUNC_HOVER, self.FG_FUNC, lambda: self.show("(")),
            (")", 0, 2, self.BTN_FUNC, self.BTN_FUNC_HOVER, self.FG_FUNC, lambda: self.show(")")),
            ("÷", 0, 3, self.BTN_OP, self.BTN_OP_HOVER, self.FG_OP, lambda: self.show("/")),
            ("7", 1, 0, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("7")),
            ("8", 1, 1, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("8")),
            ("9", 1, 2, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("9")),
            ("×", 1, 3, self.BTN_OP, self.BTN_OP_HOVER, self.FG_OP, lambda: self.show("*")),
            ("4", 2, 0, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("4")),
            ("5", 2, 1, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("5")),
            ("6", 2, 2, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("6")),
            ("−", 2, 3, self.BTN_OP, self.BTN_OP_HOVER, self.FG_OP, lambda: self.show("-")),
            ("1", 3, 0, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("1")),
            ("2", 3, 1, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("2")),
            ("3", 3, 2, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("3")),
            ("+", 3, 3, self.BTN_OP, self.BTN_OP_HOVER, self.FG_OP, lambda: self.show("+")),
            ("%", 4, 0, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("%")),
            ("0", 4, 1, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show("0")),
            (".", 4, 2, self.BTN_NUM, self.BTN_NUM_HOVER, self.FG_NUM, lambda: self.show(".")),
            ("=", 4, 3, self.BTN_OP, self.BTN_OP_HOVER, self.FG_OP, self.solve),
        ]

        for i in range(5):
            grid_frame.rowconfigure(i, weight=1)
        for j in range(4):
            grid_frame.columnconfigure(j, weight=1)

        for text, row, col, bg, hover_bg, fg, cmd in buttons:
            btn = Button(
                grid_frame,
                text=text,
                font=("Segoe UI", 18, "bold"),
                bg=bg,
                fg=fg,
                activebackground=hover_bg,
                activeforeground=fg,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=cmd,
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
            btn.bind("<Enter>", lambda e, b=btn, c=hover_bg: b.config(bg=c))
            btn.bind("<Leave>", lambda e, b=btn, c=bg: b.config(bg=c))

        # Keyboard support
        master.bind("<Return>", lambda e: self.solve())
        master.bind("<BackSpace>", lambda e: self.backspace())
        master.bind("<Escape>", lambda e: self.clear())
        master.bind("<Key>", self.handle_key)

    def _update_display(self):
        if not self.entry_value:
            self.equation.set("0")
        else:
            formatted = self.entry_value.replace("*", "×").replace("/", "÷")
            self.equation.set(formatted)

    def handle_key(self, event):
        if event.char in "0123456789.+-*/()%":
            self.show(event.char)

    def show(self, value):
        self.entry_value += str(value)
        self._update_display()

    def backspace(self):
        self.entry_value = self.entry_value[:-1]
        self._update_display()

    def clear(self):
        self.entry_value = ""
        self._update_display()

    def solve(self):
        if not self.entry_value:
            return
        try:
            result = eval(self.entry_value)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.entry_value = str(result)
            self._update_display()
        except Exception:
            self.entry_value = ""
            self.equation.set("Error")


if __name__ == "__main__":
    root = Tk()
    calculator = Calculator(root)
    root.mainloop()