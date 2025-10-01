import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from datetime import datetime
from face_utils import encode_faces, start_recognition
from email_utils import send_email
from logger import save_log
from settings import load_settings, save_settings

# Global variables
folder_path = None
detected_people = set()
send_email_flag = False
email_receiver = None
email_sender = None
email_password = None
recognition_active_flag = [False]
detection_log = []
recognition_thread = None


# GUI Functions
def attempt_login():
    global send_email_flag, email_receiver, email_sender, email_password
    email = email_entry.get().strip()
    password = password_entry.get().strip()
    if email and password and '@' in email and '.' in email:
        email_sender = email
        email_receiver = email
        email_password = password
        send_email_flag = send_email_var.get()
        save_settings(email, send_email_flag)
        tab_control.tab(1, state='normal')
        tab_control.select(1)
        error_label.config(text="")
    else:
        error_label.config(text="Invalid email or password.", fg="red")

def skip_login():
    tab_control.tab(1, state='normal')
    tab_control.select(1)

def select_folder():
    global folder_path
    folder_path = filedialog.askdirectory()
    if folder_path:
        count = len([f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        status_label.config(text=f"Folder: {folder_path}\nImages: {count}")
        start_face_button.config(state='normal')

def update_progress(current, total):
    progress['value'] = int((current / total) * 100) if total > 0 else 100
    progress_label.config(text=f"Processing: {current}/{total}")
    window.update_idletasks()

def face_recognition_thread_func():
    global recognition_thread
    try:
        progress_label.config(text="Encoding reference images...")
        known_encodings, known_names = encode_faces(folder_path, update_progress)
        if not known_encodings:
            messagebox.showerror("Error", "No faces detected in reference images!")
            return
        progress_label.config(text="Starting recognition...")
        update_progress(100, 100)
        start_recognition(known_encodings, known_names, detected_people, detection_log, recognition_active_flag)
    except Exception as e:
        messagebox.showerror("Error", f"Face recognition failed: {e}")
    finally:
        recognition_active_flag[0] = False
        recognition_thread = None

def start_face_recognition():
    global recognition_thread
    if not folder_path:
        messagebox.showerror("Error", "Please select a folder first!")
        return
    tab_control.tab(2, state='normal')
    tab_control.select(2)
    progress['value'] = 0
    recognition_active_flag[0] = True
    recognition_thread = threading.Thread(target=face_recognition_thread_func, daemon=True)
    recognition_thread.start()

# Safe closing
def on_closing():
    recognition_active_flag[0] = False  # stop recognition
    if recognition_thread:
        # Wait for recognition thread to finish safely
        window.after(100, check_thread_and_close)
    else:
        finalize_closing()

def check_thread_and_close():
    if recognition_thread and recognition_thread.is_alive():
        window.after(100, check_thread_and_close)
    else:
        finalize_closing()

def finalize_closing():
    # Ensure logs folder exists relative to script
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/logs")
    json_path = save_log(detected_people, detection_log, log_dir)

    # Send email if enabled
    if send_email_flag and email_receiver and email_sender and email_password and detected_people:
        body = f"Face Recognition Report\nDate: {datetime.now()}\nTotal People Detected: {len(detected_people)}\n\n"
        body += "\n".join(f"• {p}" for p in detected_people)
        if detection_log:
            body += "\n\nDetection Log:\n"
            body += "\n".join(f"• {l['name']} - {l['timestamp']}" for l in detection_log)
        send_email("Face Recognition Report", body, email_receiver, email_sender, email_password, attachment_path=json_path)

    window.destroy()

# GUI
def create_gui():
    global window, tab_control, email_entry, password_entry, send_email_var, error_label
    global status_label, start_face_button, progress, progress_label

    window = tk.Tk()
    window.title("Face Recognition System")
    window.geometry("500x400")
    window.protocol("WM_DELETE_WINDOW", on_closing)

    tab_control = ttk.Notebook(window)
    tab1, tab2, tab3 = ttk.Frame(tab_control), ttk.Frame(tab_control), ttk.Frame(tab_control)
    tab_control.add(tab1, text="Login")
    tab_control.add(tab2, text="Folder Selection", state='disabled')
    tab_control.add(tab3, text="Progress", state='disabled')
    tab_control.pack(expand=1, fill="both")


    # Login Tab
    frame = tk.Frame(tab1)
    frame.pack(padx=20, pady=20)
    tk.Label(frame, text="Face Recognition System", font=("Arial",14,"bold")).grid(row=0,columnspan=2,pady=10)
    tk.Label(frame, text="Enter Gmail credentials for email alerts", fg="gray").grid(row=1,columnspan=2,pady=5)
    tk.Label(frame, text="Email:").grid(row=2,column=0,sticky='e',padx=5,pady=5)
    email_entry = tk.Entry(frame,width=25)
    email_entry.grid(row=2,column=1,padx=5,pady=5)
    tk.Label(frame, text="Password:").grid(row=3,column=0,sticky='e',padx=5,pady=5)
    password_entry = tk.Entry(frame,width=25,show="*")
    password_entry.grid(row=3,column=1,padx=5,pady=5)
    tk.Label(frame, text="(Use Gmail App Password)", fg="blue").grid(row=4,columnspan=2,pady=5)
    send_email_var = tk.BooleanVar()
    tk.Checkbutton(frame,text="Send detection report by email", variable=send_email_var).grid(row=5,columnspan=2,pady=10)
    tk.Button(frame, text="Login", command=attempt_login, bg="lightblue").grid(row=6,columnspan=2,pady=5)
    tk.Button(frame, text="Skip Login", command=skip_login).grid(row=7,columnspan=2,pady=5)
    error_label = tk.Label(frame,text="",fg="red")
    error_label.grid(row=8,columnspan=2,pady=5)

    # Load saved settings
    settings = load_settings()
    email_entry.insert(0, settings.get("email",""))
    send_email_var.set(settings.get("send_email", False))

    # Folder Selection Tab
    folder_frame = tk.Frame(tab2)
    folder_frame.pack(padx=20,pady=20)

    status_label = tk.Label(folder_frame, text="No folder selected")
    status_label.pack(pady=5)

    tk.Button(folder_frame, text="Select Folder", command=select_folder).pack(pady=5)

    start_face_button = tk.Button(folder_frame, text="Start Recognition", command=start_face_recognition, state='disabled', bg="lightgreen")
    start_face_button.pack(pady=10)

    # Progress Tab
    progress_frame = tk.Frame(tab3)
    progress_frame.pack(padx=20,pady=20)

    progress_label = tk.Label(progress_frame, text="Progress: 0/0")
    progress_label.pack(pady=5)

    progress = ttk.Progressbar(progress_frame, orient="horizontal", length=400, mode="determinate")
    progress.pack(pady=10)

    return window

# main
if __name__ == "__main__":
    window = create_gui()
    window.mainloop()
