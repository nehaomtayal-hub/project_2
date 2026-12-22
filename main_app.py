from datetime import date, datetime
import math
import tkinter as tk
from tkinter import messagebox, simpledialog

APP_PASSWORD = "1234"


def write_box(widget: tk.Text, text: str):
    widget.config(state="normal")
    widget.delete("1.0", tk.END)
    widget.insert(tk.END, text)
    widget.config(state="disabled")


class MainCalculatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Scientific Calculator")
        self.root.geometry("375x530")
        self.root.resizable(False, False)
        self.root.configure(bg="#1b1f27")

        bg_main = "#1b1f27"
        bg_tool = "#262b36"
        fg_light = "#f5f7fa"
        sci_bg = "#23303d"
        sci_fg = "#7ee8fa"
        num_bg = "#323846"
        op_bg = "#2b5876"
        clear_bg = "#e53935"
        equal_bg = "#2e7d32"

        # 1. Top bar: EMI, BMI, Age, Unit, GST, Discount
        top_tools = tk.Frame(root, bg=bg_main, padx=8, pady=6)
        top_tools.pack(fill="x")

        quick_tools = [
            ("EMI", self.open_emi),
            ("BMI", self.open_bmi),
            ("Age", self.open_age),
            ("Unit", self.open_unit),
            ("GST", self.open_gst),
            ("Disc", self.open_discount),
        ]
        for idx, (label, cmd) in enumerate(quick_tools):
            top_tools.columnconfigure(idx, weight=1)
            tk.Button(
                top_tools,
                text=label,
                font=("Segoe UI", 8, "bold"),
                bg=bg_tool,
                fg=fg_light,
                activebackground="#3b4252",
                activeforeground=fg_light,
                bd=0,
                relief="flat",
                cursor="hand2",
                command=cmd,
            ).grid(row=0, column=idx, padx=1.5, ipady=4, sticky="ew")

        # 2. Scientific functions at the top
        sci_panel = tk.LabelFrame(
            root,
            text="Scientific",
            font=("Segoe UI", 8, "bold"),
            bg=bg_main,
            fg="#a0aec0",
            bd=1,
            relief="groove",
            padx=6,
            pady=4,
        )
        sci_panel.pack(fill="x", padx=8, pady=(2, 6))

        sci_grid = [
            [
                ("sin", "sin("),
                ("cos", "cos("),
                ("tan", "tan("),
                ("√", "sqrt("),
                ("x²", "**2"),
                ("xʸ", "**"),
            ],
            [
                ("log", "log10("),
                ("ln", "log("),
                ("π", "pi"),
                ("e", "e"),
                ("(", "("),
                (")", ")"),
            ],
        ]

        for r_i, s_row in enumerate(sci_grid):
            for c_i, (lbl, tok) in enumerate(s_row):
                sci_panel.columnconfigure(c_i, weight=1)
                tk.Button(
                    sci_panel,
                    text=lbl,
                    font=("Segoe UI", 9, "bold"),
                    bg=sci_bg,
                    fg=sci_fg,
                    activebackground="#324659",
                    activeforeground="#ffffff",
                    bd=0,
                    relief="flat",
                    cursor="hand2",
                    command=lambda t=tok: self.append_token(t),
                ).grid(row=r_i, column=c_i, padx=1.5, pady=1.5, ipady=3, sticky="ew")

        # 3. Display screen
        self.expr_var = tk.StringVar()
        display = tk.Entry(
            root,
            textvariable=self.expr_var,
            font=("Consolas", 19, "bold"),
            justify="right",
            bg="#12151b",
            fg="#ffffff",
            insertbackground="#ffffff",
            bd=6,
            relief="flat",
        )
        display.pack(fill="x", padx=8, pady=(0, 8), ipady=7)
        display.bind("<Return>", lambda _e: self.calculate())

        # 4. Real calculator keypad ('C' highlighted in red)
        keys = [
            ["C", "⌫", "%", "/"],
            ["7", "8", "9", "*"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="],
        ]

        pad = tk.Frame(root, bg=bg_main, padx=8, pady=6)
        pad.pack(fill="both", expand=True)

        for r_i, row in enumerate(keys):
            pad.rowconfigure(r_i, weight=1)
            for c_i, k in enumerate(row):
                pad.columnconfigure(c_i, weight=1)

                if k == "C":
                    btn_bg = clear_bg
                    active_bg = "#c62828"
                    fn = lambda: self.expr_var.set("")
                elif k == "=":
                    btn_bg = equal_bg
                    active_bg = "#1b5e20"
                    fn = self.calculate
                elif k in {"/", "*", "-", "+", "%", "⌫", "±"}:
                    btn_bg = op_bg
                    active_bg = "#1e3c50"
                    if k == "⌫":
                        fn = lambda: self.expr_var.set(self.expr_var.get()[:-1])
                    elif k == "%":
                        fn = lambda: self.append_token("/100")
                    elif k == "±":
                        fn = self.toggle_sign
                    else:
                        fn = lambda key=k: self.append_token(key)
                else:
                    btn_bg = num_bg
                    active_bg = "#434b5e"
                    fn = lambda key=k: self.append_token(key)

                tk.Button(
                    pad,
                    text=k,
                    font=("Segoe UI", 12, "bold"),
                    bg=btn_bg,
                    fg=fg_light,
                    activebackground=active_bg,
                    activeforeground=fg_light,
                    bd=0,
                    relief="flat",
                    cursor="hand2",
                    command=fn,
                ).grid(row=r_i, column=c_i, sticky="nsew", padx=2, pady=2)

    def append_token(self, token: str):
        self.expr_var.set(self.expr_var.get() + token)

    def toggle_sign(self):
        cur = self.expr_var.get().strip()
        if not cur:
            self.expr_var.set("-")
        elif cur.startswith("-"):
            self.expr_var.set(cur[1:])
        else:
            self.expr_var.set(f"-({cur})")

    def calculate(self):
        expr = self.expr_var.get().strip()
        if not expr:
            return
        allowed = {
            k: getattr(math, k) for k in dir(math) if not k.startswith("__")
        }
        allowed.update({"abs": abs, "round": round, "pow": pow})
        try:
            ans = eval(expr, {"__builtins__": {}}, allowed)
            if isinstance(ans, float):
                ans = round(ans, 8)
            self.expr_var.set(str(ans))
        except Exception as err:
            messagebox.showerror("Error", f"Invalid input:\n{err}")

    def open_emi(self):
        win = tk.Toplevel(self.root)
        win.title("EMI")
        win.geometry("330x250")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        p_v = tk.StringVar(value="100000")
        r_v = tk.StringVar(value="10")
        m_v = tk.StringVar(value="12")
        for lbl, var in [("Loan:", p_v), ("Rate %:", r_v), ("Months:", m_v)]:
            row = tk.Frame(f)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=lbl, width=10, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=var).pack(side="right", expand=True, fill="x")

        out = tk.Text(f, height=4, font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True, pady=6)

        def calc():
            try:
                p = float(p_v.get())
                r = float(r_v.get()) / (12 * 100)
                n = int(float(m_v.get()))
                emi = (
                    p / n
                    if r == 0
                    else (p * r * ((1 + r) ** n)) / (((1 + r) ** n) - 1)
                )
                tot = emi * n
                write_box(
                    out,
                    f"EMI      : {round(emi, 2)}\nInterest : {round(tot - p, 2)}\nTotal    : {round(tot, 2)}",
                )
            except Exception as e:
                write_box(out, f"Error: {e}")

        tk.Button(f, text="Calculate", command=calc).pack(anchor="w")
        calc()

    def open_bmi(self):
        win = tk.Toplevel(self.root)
        win.title("BMI")
        win.geometry("330x220")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        w_v = tk.StringVar(value="60")
        h_v = tk.StringVar(value="165")
        for lbl, var in [("Weight kg:", w_v), ("Height cm:", h_v)]:
            row = tk.Frame(f)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl, width=12, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=var).pack(side="right", expand=True, fill="x")

        out = tk.Text(f, height=3, font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True, pady=6)

        def calc():
            try:
                w = float(w_v.get())
                h = float(h_v.get()) / 100
                bmi = w / (h * h)
                cat = (
                    "Underweight"
                    if bmi < 18.5
                    else "Normal"
                    if bmi < 25
                    else "Overweight"
                    if bmi < 30
                    else "Obese"
                )
                write_box(out, f"BMI      : {round(bmi, 2)}\nCategory : {cat}")
            except Exception as e:
                write_box(out, f"Error: {e}")

        tk.Button(f, text="Calculate", command=calc).pack(anchor="w")
        calc()

    def open_age(self):
        win = tk.Toplevel(self.root)
        win.title("Age")
        win.geometry("330x220")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        tk.Label(f, text="DOB (YYYY-MM-DD):").pack(anchor="w")
        dob_v = tk.StringVar(value="2000-01-01")
        tk.Entry(f, textvariable=dob_v).pack(fill="x", pady=4)

        out = tk.Text(f, height=4, font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True, pady=6)

        def calc():
            try:
                dob = datetime.strptime(dob_v.get().strip(), "%Y-%m-%d").date()
                today = date.today()
                if dob > today:
                    raise ValueError("Future date not allowed.")
                y = today.year - dob.year
                m = today.month - dob.month
                d = today.day - dob.day
                if d < 0:
                    m -= 1
                    pm = today.month - 1 if today.month > 1 else 12
                    py = today.year if today.month > 1 else today.year - 1
                    nm = pm + 1 if pm < 12 else 1
                    ny = py if pm < 12 else py + 1
                    d += (date(ny, nm, 1) - date(py, pm, 1)).days
                if m < 0:
                    y -= 1
                    m += 12
                write_box(out, f"Age  : {y}Y {m}M {d}D\nDays : {(today - dob).days}")
            except Exception as e:
                write_box(out, f"Error: {e}")

        tk.Button(f, text="Calculate", command=calc).pack(anchor="w")
        calc()

    def open_unit(self):
        win = tk.Toplevel(self.root)
        win.title("Unit")
        win.geometry("330x210")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        conv = {
            "km -> m": lambda x: x * 1000,
            "m -> km": lambda x: x / 1000,
            "km -> mi": lambda x: x * 0.621371,
            "kg -> lb": lambda x: x * 2.20462,
            "C -> F": lambda x: (x * 9 / 5) + 32,
            "F -> C": lambda x: (x - 32) * 5 / 9,
        }
        mode_v = tk.StringVar(value="km -> m")
        tk.OptionMenu(f, mode_v, *conv.keys()).pack(fill="x", pady=(0, 6))

        val_v = tk.StringVar(value="1")
        tk.Entry(f, textvariable=val_v).pack(fill="x", pady=(0, 6))

        res_v = tk.StringVar(value="Result: ")
        tk.Label(f, textvariable=res_v, font=("Consolas", 11, "bold")).pack(
            anchor="w", pady=4
        )

        def convert():
            try:
                res_v.set(f"Result: {round(conv[mode_v.get()](float(val_v.get())), 6)}")
            except Exception as e:
                res_v.set(f"Error: {e}")

        tk.Button(f, text="Convert", command=convert).pack(anchor="w")
        convert()

    def open_gst(self):
        win = tk.Toplevel(self.root)
        win.title("GST")
        win.geometry("330x225")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        p_v = tk.StringVar(value="1000")
        g_v = tk.StringVar(value="18")
        for lbl, var in [("Amount:", p_v), ("GST %:", g_v)]:
            row = tk.Frame(f)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl, width=10, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=var).pack(side="right", expand=True, fill="x")

        out = tk.Text(f, height=3, font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True, pady=6)

        def calc():
            try:
                amt = float(p_v.get())
                gst = (amt * float(g_v.get())) / 100
                write_box(out, f"GST   : {round(gst, 2)}\nTotal : {round(amt + gst, 2)}")
            except Exception as e:
                write_box(out, f"Error: {e}")

        tk.Button(f, text="Calculate", command=calc).pack(anchor="w")
        calc()

    def open_discount(self):
        win = tk.Toplevel(self.root)
        win.title("Discount")
        win.geometry("330x225")
        f = tk.Frame(win, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        p_v = tk.StringVar(value="1000")
        d_v = tk.StringVar(value="15")
        for lbl, var in [("Price:", p_v), ("Disc %:", d_v)]:
            row = tk.Frame(f)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=lbl, width=10, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=var).pack(side="right", expand=True, fill="x")

        out = tk.Text(f, height=3, font=("Consolas", 10), state="disabled")
        out.pack(fill="both", expand=True, pady=6)

        def calc():
            try:
                price = float(p_v.get())
                disc = (price * float(d_v.get())) / 100
                write_box(out, f"Saved : {round(disc, 2)}\nFinal : {round(price - disc, 2)}")
            except Exception as e:
                write_box(out, f"Error: {e}")

        tk.Button(f, text="Calculate", command=calc).pack(anchor="w")
        calc()


def verify_password() -> bool:
    auth = tk.Tk()
    auth.withdraw()
    entered = simpledialog.askstring(
        "Password", "Enter password:", show="*", parent=auth
    )
    auth.destroy()
    if entered is None:
        return False
    if entered != APP_PASSWORD:
        messagebox.showerror("Access Denied", "Wrong password!")
        return False
    return True


def main():
    if not verify_password():
        return
    root = tk.Tk()
    MainCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()