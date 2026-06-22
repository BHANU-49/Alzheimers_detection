import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import pickle
from PIL import Image, ImageTk

# Load Model
try:
    with open("model.pkl", "rb") as f:
        model = pickle.load(f)
except FileNotFoundError:
    model = None  

class AlzheimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Alzheimer Detection System Pro")
        self.root.geometry("1000x800")
        self.root.configure(bg="#F5F7F9")
        self.mri_path = ""

        # --- SCROLLBAR IMPLEMENTATION ---
        self.canvas = tk.Canvas(self.root, bg="#F5F7F9", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#F5F7F9")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

        self.setup_styles()
        self.create_widgets()

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def setup_styles(self):
        self.colors = {
            "primary": "#1A73E8", "secondary": "#5F6368",
            "success": "#34A853", "danger": "#EA4335",
            "warning": "#FBBC04", "mri_bg": "#F3E5F5"
        }

    def create_widgets(self):
        # Title Bar
        self.title = tk.Label(
            self.scrollable_frame, text="Alzheimer Disease Detection System",
            font=("Segoe UI", 24, "bold"), bg="#1A73E8", fg="white", pady=20
        )
        self.title.pack(fill="x")

        container = tk.Frame(self.scrollable_frame, bg="#F5F7F9", padx=20, pady=20)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)

        # --- INPUTS ---
        input_group = tk.LabelFrame(
            container, text=" Patient Information ", font=("Segoe UI", 12, "bold"),
            bg="white", padx=15, pady=15, relief="flat", highlightthickness=1, highlightbackground="#D1D9E0"
        )
        input_group.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        labels = ["Age (Years)", "Memory Score (0-10)", "Thinking Ability (0-10)", "Decision Making (0-10)"]
        self.entries = {}
        entry_list = [] # List to track order for Enter key navigation
        
        for i, text in enumerate(labels):
            tk.Label(input_group, text=text, bg="white", font=("Segoe UI", 10)).grid(row=i, column=0, sticky="w", pady=8)
            entry = tk.Entry(input_group, font=("Segoe UI", 11), bg="#F8F9FA", relief="solid", bd=1)
            entry.grid(row=i, column=1, sticky="ew", padx=10)
            
            # Store in dict and list
            self.entries[text.split()[0]] = entry
            entry_list.append(entry)
        
        # Bind the Enter key for each entry
        for i, entry in enumerate(entry_list):
            if i < len(entry_list) - 1:
                # If not the last entry, go to next
                entry.bind("<Return>", lambda e, n=entry_list[i+1]: n.focus_set())
            else:
                # If last entry, trigger the prediction
                entry.bind("<Return>", lambda e: self.predict_patient())

        input_group.columnconfigure(1, weight=1)

        # --- MRI DISPLAY ---
        mri_group = tk.LabelFrame(
            container, text=" MRI Scan Preview ", font=("Segoe UI", 12, "bold"),
            bg=self.colors["mri_bg"], padx=15, pady=15, relief="flat"
        )
        mri_group.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.image_label = tk.Label(mri_group, text="No Image Uploaded", bg=self.colors["mri_bg"], fg="#7B1FA2")
        self.image_label.pack(expand=True, fill="both")

        # --- REPORT SECTION ---
        report_group = tk.LabelFrame(
            container, text=" Analysis Report ", font=("Segoe UI", 12, "bold"), bg="white", padx=10, pady=10
        )
        report_group.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)
        report_group.columnconfigure(0, weight=1)
        self.report_text = tk.Text(report_group, font=("Consolas", 11), bg="#FDFDFD", relief="flat", height=8, padx=10, pady=10)
        self.report_text.grid(row=0, column=0, sticky="nsew")

        # --- BUTTONS ---
        btn_frame = tk.Frame(self.scrollable_frame, bg="#F5F7F9", pady=20)
        btn_frame.pack(fill="x", padx=20)
        for i in range(5): btn_frame.columnconfigure(i, weight=1)

        self.create_btn(btn_frame, "Upload MRI", self.colors["primary"], self.upload_mri, 0)
        self.create_btn(btn_frame, "Run Diagnosis", self.colors["success"], self.predict_patient, 1)
        self.create_btn(btn_frame, "Batch CSV", self.colors["warning"], self.upload_dataset, 2)
        self.create_btn(btn_frame, "Clear All", self.colors["secondary"], self.clear_fields, 3)
        self.create_btn(btn_frame, "Exit System", self.colors["danger"], self.root.quit, 4)

    def create_btn(self, parent, text, color, cmd, col):
        btn = tk.Button(parent, text=text, bg=color, fg="white", font=("Segoe UI", 10, "bold"),
                        relief="flat", padx=20, pady=10, cursor="hand2", command=cmd)
        btn.grid(row=0, column=col, padx=5, sticky="ew")

    def upload_mri(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
        if file_path:
            self.mri_path = file_path
            img = Image.open(file_path).resize((250, 250))
            img_tk = ImageTk.PhotoImage(img)
            self.image_label.config(image=img_tk, text="")
            self.image_label.image = img_tk

    def predict_patient(self):
        try:
            vals = [float(self.entries[k].get()) for k in ["Age", "Memory", "Thinking", "Decision"]]
            # Simple logic for placeholder
            res = "Positive" if vals[1] < 5 else "Negative"
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(tk.END, f"Prediction Result: {res}")
        except ValueError:
            messagebox.showerror("Input Error", "Please fill all fields with numbers.")

    def upload_dataset(self):
        messagebox.showinfo("Dataset", "Functionality triggered.")

    def clear_fields(self):
        for entry in self.entries.values(): entry.delete(0, tk.END)
        self.report_text.delete(1.0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = AlzheimerApp(root)
    root.mainloop()