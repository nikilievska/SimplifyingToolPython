import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

import tkinter as tk
from tkinter import ttk, messagebox
import threading

try:
    from simplifier_model import simplify_text
except Exception as e:
    simplify_text = None
    import_error = str(e)
else:
    import_error = None


class SimpleGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SimplifyText — Simple")
        self.geometry("900x600")
        self._build_ui()

        if import_error:
            messagebox.showwarning(
                "Model import issue",
                f"Could not import simplifier model:\n{import_error}\n"
                "Simplify will be disabled until the model is available."
            )

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(4, weight=1)

        lbl = ttk.Label(self, text="Input text:", font=("Arial", 12))
        lbl.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 0))

        self.input_text = tk.Text(self, wrap="word", height=12, font=("Arial", 11), relief="solid", bd=1)
        self.input_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        btn_frame.columnconfigure(0, weight=1)

        self.status_var = tk.StringVar(value="Ready")
        self.simplify_btn = ttk.Button(btn_frame, text="Simplify", command=self._on_simplify)
        self.simplify_btn.grid(row=0, column=0, sticky="w")

        clear_in_btn = ttk.Button(btn_frame, text="Clear Input", command=lambda: self.input_text.delete("1.0", tk.END))
        clear_in_btn.grid(row=0, column=1, padx=8)

        self.status_label = ttk.Label(btn_frame, textvariable=self.status_var, anchor="e")
        self.status_label.grid(row=0, column=2, sticky="e")

        lbl_out = ttk.Label(self, text="Simplified output:", font=("Arial", 12))
        lbl_out.grid(row=3, column=0, sticky="w", padx=10, pady=(10, 0))

        self.output_text = tk.Text(self, wrap="word", height=12, font=("Arial", 11), relief="solid", bd=1, background="#f7f7f7")
        self.output_text.grid(row=4, column=0, sticky="nsew", padx=10, pady=5)

        clear_out_btn = ttk.Button(self, text="Clear Output", command=lambda: self.output_text.delete("1.0", tk.END))
        clear_out_btn.place(relx=0.02, rely=0.93)

        if simplify_text is None:
            self.simplify_btn.state(["disabled"])

    def _on_simplify(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showinfo("No text", "Please enter text to simplify.")
            return

        self.simplify_btn.state(["disabled"])
        self.status_var.set("Simplifying...")
        self.output_text.delete("1.0", tk.END)
        threading.Thread(target=self._run_simplify, args=(text,), daemon=True).start()

    def _run_simplify(self, text):
        try:
            simplified = simplify_text(text) if simplify_text is not None else ""
            if not isinstance(simplified, str):
                simplified = str(simplified)
            self.output_text.insert("1.0", simplified.strip())
            self.status_var.set("Done")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while simplifying:\n{e}")
            self.status_var.set("Error")
        finally:
            self.simplify_btn.state(["!disabled"])


if __name__ == "__main__":
    app = SimpleGUI()
    app.mainloop()
