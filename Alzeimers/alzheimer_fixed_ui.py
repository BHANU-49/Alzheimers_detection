
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pickle
from PIL import Image, ImageTk
import time

# ================= LOAD MODEL =================
with open("alzheimer_model.pkl", "rb") as f:
    model = pickle.load(f)

mri_path = ""

# ================= MAIN WINDOW =================
root = tk.Tk()
root.title("Alzheimer AI Diagnostic System")
root.geometry("1100x700")
root.configure(bg="#F4F6FA")
root.resizable(False, False)

# ================= HEADER =================
header = tk.Frame(root, bg="#0B3C5D", height=70)
header.pack(fill="x")

tk.Label(header,
         text="🧠 Early Stage Alzheimer Detection System",
         bg="#0B3C5D",
         fg="white",
         font=("Segoe UI", 20, "bold")).pack(pady=15)

# ================= MAIN FRAME =================
main_frame = tk.Frame(root, bg="#F4F6FA")
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

# ================= LEFT PANEL =================
left_panel = tk.LabelFrame(main_frame,
                           text="Patient Details",
                           font=("Segoe UI", 14, "bold"),
                           bg="white",
                           padx=20,
                           pady=20)
left_panel.pack(side="left", fill="both", expand=True, padx=10)

labels = ["Age", "Memory Score (1-3)", "Thinking Score (1-3)", "Decision Score (1-3)"]
entries = []

for i, text in enumerate(labels):
    tk.Label(left_panel,
             text=text,
             font=("Segoe UI", 12),
             bg="white").grid(row=i, column=0, pady=10, sticky="w")

    entry = tk.Entry(left_panel,
                     font=("Segoe UI", 12),
                     width=25)
    entry.grid(row=i, column=1, pady=10, padx=10)

    entries.append(entry)

age_entry, memory_entry, thinking_entry, decision_entry = entries

# ================= RIGHT PANEL =================
right_panel = tk.LabelFrame(main_frame,
                            text="MRI Scan & Result",
                            font=("Segoe UI", 14, "bold"),
                            bg="white",
                            padx=20,
                            pady=20)
right_panel.pack(side="right", fill="both", expand=True, padx=10)

# MRI IMAGE DISPLAY
image_label = tk.Label(right_panel, bg="#E3F2FD", width=200, height=100)
image_label.pack(pady=10)

def upload_mri():
    global mri_path
    file_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    if file_path:
        mri_path = file_path
        img = Image.open(file_path)
        img = img.resize((280, 200))
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img

# RESULT LABEL
result_label = tk.Label(right_panel,
                        text="Prediction Result Will Appear Here",
                        font=("Segoe UI", 13, "bold"),
                        bg="white")
result_label.pack(pady=10)

# PROGRESS BAR
risk_bar = ttk.Progressbar(right_panel, length=300, mode="determinate")
risk_bar.pack(pady=5)

# REPORT TEXT
report_text = tk.Text(right_panel,
                      height=8,
                      font=("Consolas", 10))
report_text.pack(pady=10)

# ================= PREDICTION FUNCTION =================
def predict_patient():
    try:
        age = float(age_entry.get())
        memory = float(memory_entry.get())
        thinking = float(thinking_entry.get())
        decision = float(decision_entry.get())

        risk_bar["value"] = 0
        root.update()

        for i in range(0, 101, 10):
            risk_bar["value"] = i
            root.update()
            time.sleep(0.03)

        if mri_path:
            img = Image.open(mri_path).convert("L")
            img = img.resize((50,50))
            pixels = list(img.getdata())
            mri_value = sum(pixels) / len(pixels)
            mri_status = "Normal Brain Pattern" if mri_value > 120 else "Possible Alzheimer Pattern"
        else:
            mri_status = "No MRI Uploaded"

        data = [[age, memory, thinking, decision]]
        prediction = model.predict(data)[0]

        if prediction == 1:
            result_label.config(text="⚠ HIGH RISK DETECTED", fg="white", bg="#C62828")
            risk_bar["value"] = 90
            advice = "Consult Neurologist Immediately"
        else:
            result_label.config(text="✅ LOW RISK - NORMAL", fg="white", bg="#2E7D32")
            risk_bar["value"] = 30
            advice = "Maintain Healthy Lifestyle"

        report = f"""
Age              : {age}
Memory Score     : {memory}
Thinking Score   : {thinking}
Decision Score   : {decision}
MRI Status       : {mri_status}

Recommendation   : {advice}
"""
        report_text.delete(1.0, tk.END)
        report_text.insert(tk.END, report)

    except:
        messagebox.showerror("Input Error", "Please enter valid patient data.")

# ================= BUTTON FRAME =================
button_frame = tk.Frame(root, bg="#F4F6FA")
button_frame.pack(pady=15)

tk.Button(button_frame,
          text="Upload MRI",
          bg="#6A1B9A",
          fg="white",
          font=("Segoe UI", 12, "bold"),
          width=15,
          command=upload_mri).grid(row=0, column=0, padx=15)

tk.Button(button_frame,
          text="Submit / Predict",
          bg="#1565C0",
          fg="white",
          font=("Segoe UI", 12, "bold"),
          width=18,
          command=predict_patient).grid(row=0, column=1, padx=15)

tk.Button(button_frame,
          text="Exit",
          bg="#B71C1C",
          fg="white",
          font=("Segoe UI", 12, "bold"),
          width=12,
          command=root.quit).grid(row=0, column=2, padx=15)

root.mainloop()
