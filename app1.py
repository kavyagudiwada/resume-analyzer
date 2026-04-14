import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import PyPDF2
import docx
import re

# -------- ROLE-BASED SKILLS --------
roles = {
    "Data Scientist": ["python", "machine learning", "data science", "pandas", "numpy", "sql"],
    "Web Developer": ["html", "css", "javascript", "react", "node"],
    "Software Engineer": ["java", "c++", "python", "algorithms", "data structures"]
}

# -------- EXTRACT PDF --------
def extract_pdf(path):
    text = ""
    try:
        with open(path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                if page.extract_text():
                    text += page.extract_text()
    except:
        messagebox.showerror("Error", "Cannot read PDF")
    return text.lower()

# -------- EXTRACT DOCX --------
def extract_docx(path):
    text = ""
    try:
        doc = docx.Document(path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except:
        messagebox.showerror("Error", "Cannot read DOCX")
    return text.lower()

# -------- ANALYZE --------
def analyze():
    file_path = filedialog.askopenfilename(filetypes=[("Files", "*.pdf *.docx")])
    if not file_path:
        return

    role = role_var.get()
    if role == "":
        messagebox.showwarning("Select Role", "Please select a job role")
        return

    # Extract text
    if file_path.endswith(".pdf"):
        text = extract_pdf(file_path)
    else:
        text = extract_docx(file_path)

    if not text.strip():
        messagebox.showerror("Error", "Empty resume")
        return

    score = 0
    suggestions = []

    # ---- ROLE SKILLS ----
    required_skills = roles[role]
    matched = [s for s in required_skills if s in text]

    skill_score = int((len(matched) / len(required_skills)) * 30)
    score += skill_score

    if len(matched) < len(required_skills):
        missing = list(set(required_skills) - set(matched))
        suggestions.append(f"Missing skills for {role}: {', '.join(missing)}")

    # ---- SECTIONS ----
    if "project" in text:
        score += 15
    else:
        suggestions.append("Add Projects section")

    if "experience" in text or "internship" in text:
        score += 15
    else:
        suggestions.append("Add Experience section")

    if "education" in text:
        score += 10
    else:
        suggestions.append("Add Education section")

    # ---- LENGTH ----
    words = len(text.split())
    if 300 <= words <= 800:
        score += 10
    else:
        suggestions.append("Optimize resume length")

    # ---- ACTION WORDS ----
    actions = ["developed", "built", "designed", "implemented"]
    if sum(1 for a in actions if a in text) >= 2:
        score += 10
    else:
        suggestions.append("Use action words")

    # ---- CONTACT ----
    if re.search(r"\S+@\S+", text):
        score += 5
    else:
        suggestions.append("Add email")

    if re.search(r"\d{10}", text):
        score += 5
    else:
        suggestions.append("Add phone number")

    score = min(score, 100)

    # ---- AI STYLE FEEDBACK ----
    if score >= 80:
        feedback = "Excellent resume. Very competitive for job applications."
    elif score >= 60:
        feedback = "Good resume but needs improvements to stand out."
    else:
        feedback = "Resume needs significant improvement to meet industry standards."

    # ---- DISPLAY ----
    result_box.delete(1.0, tk.END)
    result_box.insert(tk.END, f"Role: {role}\n")
    result_box.insert(tk.END, f"Score: {score}/100\n\n")

    result_box.insert(tk.END, f"Matched Skills: {', '.join(matched)}\n\n")
    result_box.insert(tk.END, f"AI Feedback: {feedback}\n\n")

    result_box.insert(tk.END, "Suggestions:\n")
    for s in suggestions:
        result_box.insert(tk.END, f"- {s}\n")

    progress['value'] = score

# -------- UI --------
root = tk.Tk()
root.title("Advanced Resume Analyzer 🚀")
root.geometry("700x600")

tk.Label(root, text="Resume Analyzer", font=("Arial", 18, "bold")).pack(pady=10)

# Role selection
role_var = tk.StringVar()
ttk.Label(root, text="Select Job Role:").pack()
role_menu = ttk.Combobox(root, textvariable=role_var, values=list(roles.keys()))
role_menu.pack(pady=5)

# Button
tk.Button(root, text="Upload Resume", command=analyze, bg="blue", fg="white").pack(pady=10)

# Progress Bar
progress = ttk.Progressbar(root, length=400, maximum=100)
progress.pack(pady=10)

# Result box
result_box = tk.Text(root, wrap="word")
result_box.pack(padx=10, pady=10, fill="both", expand=True)

root.mainloop()