import math
import tkinter as tk
from tkinter import ttk


def build_interest_tab(parent):
    tk.Label(parent, text="Simple & Compound Interest Calculator", font=("Arial", 14, "bold")).pack(pady=10)

    tk.Label(parent, text="Interest Type:", font=("Arial", 11, "bold")).pack(pady=2)
    mode_var = tk.StringVar(value="Simple Interest")
    mode_combo = ttk.Combobox(
        parent,
        textvariable=mode_var,
        values=["Simple Interest", "Compound Interest"],
        state="readonly",
        width=22,
    )
    mode_combo.pack(pady=2)

    tk.Label(parent, text="Principal Amount (INR):", font=("Arial", 11, "bold")).pack(pady=2)
    p_entry = tk.Entry(parent, font=("Arial", 13), justify="center", width=22)
    p_entry.insert(0, "10000")
    p_entry.pack(pady=2)

    tk.Label(parent, text="Annual Interest Rate (%):", font=("Arial", 11, "bold")).pack(pady=2)
    r_entry = tk.Entry(parent, font=("Arial", 13), justify="center", width=22)
    r_entry.insert(0, "8")
    r_entry.pack(pady=2)

    tk.Label(parent, text="Time Period (Years):", font=("Arial", 11, "bold")).pack(pady=2)
    t_entry = tk.Entry(parent, font=("Arial", 13), justify="center", width=22)
    t_entry.insert(0, "3")
    t_entry.pack(pady=2)

    res_lbl = tk.Label(parent, text="", font=("Arial", 12, "bold"), fg="#1a365d")
    res_lbl.pack(pady=12)

    def calc_interest():
        try:
            p = float(p_entry.get().strip())
            r = float(r_entry.get().strip())
            t = float(t_entry.get().strip())
            if p < 0 or r < 0 or t <= 0:
                raise ValueError

            if mode_var.get() == "Simple Interest":
                interest = (p * r * t) / 100.0
                total_amt = p + interest
                label_txt = "Simple Interest"
            else:
                total_amt = p * ((1.0 + r / 100.0) ** t)
                interest = total_amt - p
                label_txt = "Compound Interest"

            res_lbl.config(
                text=f"Principal: ₹{p:,.2f}\n"
                     f"{label_txt}: ₹{interest:,.2f}\n"
                     f"Total Amount: ₹{total_amt:,.2f}"
            )
        except Exception:
            res_lbl.config(text="Please enter valid numbers (Time > 0)")

    def clear_interest():
        p_entry.delete(0, tk.END)
        r_entry.delete(0, tk.END)
        t_entry.delete(0, tk.END)
        res_lbl.config(text="")

    btn_row = tk.Frame(parent)
    btn_row.pack(pady=6)

    tk.Button(
        btn_row,
        text="Calculate Interest",
        font=("Arial", 11, "bold"),
        bg="#2f855a",
        fg="white",
        command=calc_interest,
    ).pack(side="left", padx=6)

    tk.Button(
        btn_row,
        text="Open X-Y Graph",
        font=("Arial", 11, "bold"),
        bg="#2b6cb0",
        fg="white",
        command=open_xy_graph_window,
    ).pack(side="left", padx=6)

    calc_interest()
    return {"calculate": calc_interest, "clear": clear_interest}


def open_xy_graph_window(master=None):
    win = tk.Toplevel(master) if master is not None else tk.Tk()
    win.title("X-Y Graph (Canvas)")
    win.geometry("460x520")

    top_bar = tk.Frame(win)
    top_bar.pack(pady=8)

    tk.Label(top_bar, text="y =", font=("Arial", 12, "bold")).pack(side="left", padx=4)
    expr_entry = tk.Entry(top_bar, font=("Arial", 12), width=20)
    expr_entry.insert(0, "x**2")
    expr_entry.pack(side="left", padx=4)

    width, height = 420, 400
    cx, cy = width // 2, height // 2

    canvas = tk.Canvas(win, width=width, height=height, bg="white")
    canvas.pack(pady=6)

    err_lbl = tk.Label(win, text="", font=("Arial", 10, "bold"), fg="#c53030")
    err_lbl.pack()

    def draw_axes():
        canvas.delete("all")
        canvas.create_line(20, cy, width - 20, cy, fill="#333333", width=2, arrow=tk.LAST)
        canvas.create_line(cx, height - 20, cx, 20, fill="#333333", width=2, arrow=tk.LAST)
        canvas.create_text(width - 12, cy + 14, text="X", font=("Arial", 11, "bold"))
        canvas.create_text(cx + 14, 14, text="Y", font=("Arial", 11, "bold"))
        canvas.create_text(cx - 12, cy + 12, text="0", font=("Arial", 10))

    def plot_graph():
        draw_axes()
        err_lbl.config(text="")
        raw_expr = expr_entry.get().strip().replace("^", "**")
        if not raw_expr:
            err_lbl.config(text="Please enter an expression like x**2 or sin(x)")
            return

        safe_env = {
            "x": 0.0,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "sqrt": math.sqrt,
            "abs": abs,
            "pi": math.pi,
        }

        points = []
        scale_x = 30.0
        scale_y = 20.0

        try:
            for step in range(-60, 61):
                x_val = step / 10.0
                safe_env["x"] = x_val
                y_val = eval(raw_expr, {"__builtins__": None}, safe_env)
                if isinstance(y_val, (int, float)) and math.isfinite(y_val):
                    px = cx + x_val * scale_x
                    py = cy - y_val * scale_y
                    if -2000 <= px <= 2000 and -2000 <= py <= 2000:
                        points.extend([px, py])

            if len(points) >= 4:
                canvas.create_line(points, fill="#2b6cb0", width=2, smooth=True)
            else:
                err_lbl.config(text="No valid points to draw in range")
        except Exception:
            err_lbl.config(text="Invalid expression. Try x**2, 2*x + 1, or sin(x)")

    tk.Button(
        top_bar,
        text="Plot",
        font=("Arial", 11, "bold"),
        bg="#2f855a",
        fg="white",
        command=plot_graph,
    ).pack(side="left", padx=4)

    plot_graph()

    if master is None:
        win.mainloop()


def run_standalone():
    root = tk.Tk()
    root.title("Extra Module - Interest & Graph")
    root.geometry("540x560")
    frame = ttk.Frame(root)
    frame.pack(fill="both", expand=True, padx=10, pady=10)
    actions = build_interest_tab(frame)
    root.bind("<Return>", lambda _e: actions["calculate"]())
    root.bind("<Escape>", lambda _e: actions["clear"]())
    root.mainloop()


if __name__ == "__main__":
    run_standalone()