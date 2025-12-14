import tkinter as tk
from tkinter import scrolledtext
import threading
import speech_recognition as sr
from main import processCommand, speak  # <-- Existing backend
import datetime

# ------------------ GUI SETUP ------------------
root = tk.Tk()
root.title("Jarvis Assistant")
root.geometry("700x550")
root.configure(bg="#1e1e1e")  # Dark background

# ------------------ OUTPUT TEXT ------------------
output_text = scrolledtext.ScrolledText(
    root, wrap=tk.WORD, width=80, height=25, bg="#2b2b2b", fg="#ffffff",
    font=("Consolas", 11), insertbackground='white'
)
output_text.pack(pady=15, padx=10)

# ------------------ STATUS LABEL ------------------
status_text = tk.StringVar()
status_label = tk.Label(root, textvariable=status_text, bg="#1e1e1e", fg="#00ff00",
                        font=("Helvetica", 12, "italic"))
status_label.pack()

recognizer = sr.Recognizer()

# ------------------ LISTENING FUNCTION ------------------
def listen_command():
    try:
        with sr.Microphone() as source:
            status_text.set("🎤 Listening...")
            root.update()
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        command = recognizer.recognize_google(audio)
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        status_text.set(f"You said: {command}")
        output_text.insert(tk.END, f"[{timestamp}] You: {command}\n", "user")
        output_text.tag_config('user', foreground="#00ffff")

        # Process Jarvis command
        processCommand(command)

        # Highlight music commands
        if command.lower().startswith("play"):
            output_text.insert(tk.END, f"🎵 Playing music: {command}\n", "music")
            output_text.tag_config('music', foreground="#ffcc00", font=("Consolas", 11, "bold"))
        else:
            output_text.insert(tk.END, f"Jarvis executed command: {command}\n", "jarvis")
            output_text.tag_config('jarvis', foreground="#ffffff")

        output_text.see(tk.END)

    except Exception as e:
        status_text.set("⚠️ Could not understand.")
        output_text.insert(tk.END, f"Error: {e}\n", "error")
        output_text.tag_config('error', foreground="#ff4444", font=("Consolas", 10, "italic"))
        output_text.see(tk.END)

# ------------------ THREADING ------------------
def start_listening():
    threading.Thread(target=listen_command).start()

# ------------------ BUTTONS ------------------
listen_button = tk.Button(root, text="🎙 Speak", command=start_listening,
                          bg="#00cc00", fg="#1e1e1e", font=("Helvetica", 12, "bold"), padx=15, pady=10)
listen_button.pack(pady=10)

# Hover effect
def on_enter(e):
    listen_button.config(bg="#00ff00")
def on_leave(e):
    listen_button.config(bg="#00cc00")
listen_button.bind("<Enter>", on_enter)
listen_button.bind("<Leave>", on_leave)

# Clear output button
def clear_output():
    output_text.delete(1.0, tk.END)
clear_button = tk.Button(root, text="🧹 Clear", command=clear_output,
                         bg="#cc0000", fg="white", font=("Helvetica", 12, "bold"), padx=15, pady=10)
clear_button.pack(pady=5)

# ------------------ RUN GUI ------------------
root.mainloop()
