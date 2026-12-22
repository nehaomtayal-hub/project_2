import statistics
import tkinter as tk
from tkinter import ttk


class StatisticsCalculator:
    def __init__(self):
        self.history = []

    @staticmethod
    def parse_numbers(raw_text: str) -> list[float]:
        """Convert comma, space, or newline separated numbers into a list of floats."""
        if not raw_text or not raw_text.strip():
            raise ValueError("Please enter at least one number.")

        tokens = raw_text.replace(",", " ").replace("\n", " ").split()
        numbers = []
        for token in tokens:
            try:
                numbers.append(float(token))
            except ValueError as exc:
                raise ValueError(f"'{token}' is not a valid number.") from exc

        return numbers

    def calculate_all(self, data: list[float], sample: bool = True) -> dict:
        """Compute Mean, Median, Mode, Variance, Std Dev, Min, Max, Range, and IQR."""
        if not data:
            raise ValueError("Data cannot be empty.")

        min_val = round(min(data), 6)
        max_val = round(max(data), 6)
        range_val = round(max_val - min_val, 6)

        mean_val = round(statistics.mean(data), 6)
        median_val = round(statistics.median(data), 6)

        try:
            mode_val = round(statistics.mode(data), 6)
        except statistics.StatisticsError:
            mode_val = "No unique mode"

        if len(data) < 2:
            variance_val = "At least 2 numbers required"
            std_dev_val = "At least 2 numbers required"
        else:
            if sample:
                variance_val = round(statistics.variance(data), 6)
                std_dev_val = round(statistics.stdev(data), 6)
            else:
                variance_val = round(statistics.pvariance(data), 6)
                std_dev_val = round(statistics.pstdev(data), 6)

        if len(data) < 4:
            iqr_val = "At least 4 numbers required"
        else:
            q1, _, q3 = statistics.quantiles(data, n=4, method="inclusive")
            iqr_val = round(q3 - q1, 6)

        summary = {
            "count": len(data),
            "min": min_val,
            "max": max_val,
            "range": range_val,
            "mean": mean_val,
            "median": median_val,
            "mode": mode_val,
            "variance": variance_val,
            "std_dev": std_dev_val,
            "iqr": iqr_val,
            "mode_type": "Sample" if sample else "Population",
        }

        self.history.append(
            f"[{summary['mode_type']}] n={summary['count']} | Min={min_val}, Max={max_val}, Range={range_val}, Mean={mean_val}, Median={median_val}, Mode={mode_val}, Var={variance_val}, SD={std_dev_val}, IQR={iqr_val}"
        )
        return summary

    def evaluate_from_text(self, raw_text: str, sample: bool = True) -> dict:
        nums = self.parse_numbers(raw_text)
        return self.calculate_all(nums, sample=sample)

    def get_history(self) -> list[str]:
        return list(self.history)

    def clear_history(self):
        self.history.clear()


stats_calc = StatisticsCalculator()


def get_statistics(raw_text: str, sample: bool = True) -> dict:
    return stats_calc.evaluate_from_text(raw_text, sample=sample)


def run_standalone():
    """Standalone Tkinter window for testing the Statistics Calculator."""
    root = tk.Tk()
    root.title("Statistics Calculator - calc_modules.py")
    root.geometry("480x480")

    frame = ttk.Frame(root, padding=14)
    frame.pack(fill="both", expand=True)

    ttk.Label(
        frame,
        text="Enter numbers (separated by comma or space):",
        font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w")

    input_var = tk.StringVar(value="10, 20, 20, 30, 40, 50")
    ttk.Entry(frame, textvariable=input_var, font=("Segoe UI", 11)).pack(
        fill="x", pady=(4, 8)
    )

    sample_var = tk.BooleanVar(value=True)
    ttk.Checkbutton(
        frame,
        text="Sample Variance & Std Dev (n-1) — unchecked for Population (n)",
        variable=sample_var,
    ).pack(anchor="w", pady=(0, 8))

    output_box = tk.Text(frame, height=13, font=("Consolas", 10), state="disabled")
    output_box.pack(fill="both", expand=True, pady=(0, 8))

    def show_text(text: str):
        output_box.config(state="normal")
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, text)
        output_box.config(state="disabled")

    def on_calculate():
        try:
            res = stats_calc.evaluate_from_text(
                input_var.get(), sample=sample_var.get()
            )
            formatted = (
                f"Mode Type          : {res['mode_type']}\n"
                f"Count (n)          : {res['count']}\n"
                f"Minimum            : {res['min']}\n"
                f"Maximum            : {res['max']}\n"
                f"Range              : {res['range']}\n"
                f"Mean               : {res['mean']}\n"
                f"Median             : {res['median']}\n"
                f"Mode               : {res['mode']}\n"
                f"Variance           : {res['variance']}\n"
                f"Standard Deviation : {res['std_dev']}\n"
                f"IQR (Q3 - Q1)      : {res['iqr']}\n"
            )
            show_text(formatted)
        except Exception as err:
            show_text(f"Error: {err}")

    btn_row = ttk.Frame(frame)
    btn_row.pack(fill="x")

    ttk.Button(btn_row, text="Calculate Stats", command=on_calculate).pack(
        side="left"
    )
    ttk.Button(
        btn_row,
        text="Clear",
        command=lambda: (input_var.set(""), show_text("")),
    ).pack(side="left", padx=6)

    on_calculate()
    root.mainloop()


if __name__ == "__main__":
    run_standalone()