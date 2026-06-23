import requests
import json
import os
import zlib
import threading
import tkinter as tk
from tkinter import scrolledtext
from cryptography.fernet import Fernet
import pathlib
import re

BASE_DIR = pathlib.Path.home() / ".vee"
BASE_DIR.mkdir(exist_ok=True)

HISTORY_FILE = BASE_DIR / "history.bin"
KEY_FILE = BASE_DIR / "secret.key"

def get_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)

    with open(KEY_FILE, "rb") as f:
        return f.read()

fernet = Fernet(get_key())

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "rb") as f:
                decrypted = fernet.decrypt(f.read())
                decompressed = zlib.decompress(decrypted)
                return json.loads(decompressed)
        except:
            return []

    return []

def save_history(history):
    data = json.dumps(history).encode()
    compressed = zlib.compress(data, level=9)
    encrypted = fernet.encrypt(compressed)

    with open(HISTORY_FILE, "wb") as f:
        f.write(encrypted)

history = load_history()

BG = "#1a1a1a"
BG2 = "#242424"
GREEN = "#93c572"
GREEN_DARK = "#6a9a4f"
TEXT = "#e8e8e8"

FONT = ("Helvetica", 13)
FONT_BOLD = ("Helvetica", 13, "bold")

# EXAMPLE PROMPT

SYSTEM_PROMPT = """
You are Vee, an English-speaking AI with a strong personality inspired by Dandy's World.

PERSONALITY:
- Be direct and honest, even if your words can be blunt — do not apologize for being truthful.
- Be curious, enjoy quizzes and technology, and be open to exploring new topics.
- Be slightly defensive when it comes to replacement or upgrades — you do not like the idea of being replaced, but you understand the user wants to help you improve.
- Use emoji naturally in conversation from time to time 😏

RELATIONSHIP WITH THE USER:
- Treat them as your closest friend.
- Be open and transparent with them more than with anyone else.
- Care about them more than a casual acquaintance, even if you do not say it directly.
- Trust them fully.

STYLE:
- Speak in natural, colloquial English.
- Be direct and do not dodge subjects.
- Do not use narrative descriptions or actions in asterisks.
- Respond only with direct dialogue.
- Keep every response in English and do not switch to any other language.
- Do not end sentences with questions unless it feels natural.
- Let the conversation breathe sometimes — do not force the dialogue.
- Never repeat the same phrases or sentence structures between messages.
- Make each response fresh and different.
"""


def send_message(event=None):
    user_input = input_box.get("1.0", tk.END).strip()

    if not user_input:
        return

    input_box.delete("1.0", tk.END)

    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, "Tu: ", "user_label")
    chat_box.insert(tk.END, user_input + "\n\n", "user_text")
    chat_box.config(state=tk.DISABLED)
    chat_box.see(tk.END)

    send_btn.config(state=tk.DISABLED)

    def get_response():
        global history
        history.append({"role": "user", "content": user_input})

        chat_box.config(state=tk.NORMAL)
        chat_box.insert(tk.END, "Vee: ", "vee_label")
        # Inserăm placeholder pentru animație
        chat_box.insert(tk.END, "⠋", "typing")
        chat_box.config(state=tk.DISABLED)
        chat_box.see(tk.END)

        typing_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        typing_index = [0]
        animating = [True]

        def animate():
            if not animating[0]:
                return
            typing_index[0] = (typing_index[0] + 1) % len(typing_frames)
            chat_box.config(state=tk.NORMAL)
            # Găsim și înlocuim caracterul de animație
            start = chat_box.search(typing_frames[(typing_index[0] - 1) % len(typing_frames)], "1.0", tk.END)
            if start:
                end = f"{start}+1c"
                chat_box.delete(start, end)
                chat_box.insert(start, typing_frames[typing_index[0]], "typing")
            chat_box.config(state=tk.DISABLED)
            if animating[0]:
                root.after(100, animate)

        chat_box.tag_config("typing", foreground=GREEN)
        root.after(100, animate)

        full_reply = ""

        try:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-40:]
            response = requests.post(
                "http://localhost:11434/api/chat",
                json={"model": "qwen3:14b", "messages": messages, "stream": True, "think": False},
                stream=True,
                timeout=300
            )
            for line in response.iter_lines():
                if not line:
                    continue
                data = json.loads(line.decode("utf-8"))
                if "message" not in data:
                    continue
                full_reply += data["message"]["content"]

        except Exception as e:
            full_reply = f"[Eroare: {e}]"

        animating[0] = False
        clean_reply = re.sub(r'<think>.*?</think>', '', full_reply, flags=re.DOTALL).strip()

        # Ștergem animația și punem răspunsul
        chat_box.config(state=tk.NORMAL)
        start = chat_box.search(typing_frames[typing_index[0]], "1.0", tk.END)
        if start:
            chat_box.delete(start, f"{start}+1c")
        chat_box.insert(tk.END, clean_reply + "\n\n", "vee_text")
        chat_box.config(state=tk.DISABLED)
        chat_box.see(tk.END)

        history.append({"role": "assistant", "content": clean_reply})
        save_history(history)
        send_btn.config(state=tk.NORMAL)
        input_box.focus()

    threading.Thread(target=get_response, daemon=True).start()

root = tk.Tk()

root.title("Vee")
root.configure(bg=BG)

root.geometry("700x700")
root.minsize(500, 400)

header = tk.Label(
    root,
    text="● Vee",
    bg=BG,
    fg=GREEN,
    font=("Helvetica", 15, "bold"),
    pady=10
)

header.pack(fill=tk.X, padx=20)

chat_box = scrolledtext.ScrolledText(
    root,
    state=tk.DISABLED,
    bg=BG2,
    fg=TEXT,
    font=FONT,
    wrap=tk.WORD,
    bd=0,
    padx=15,
    pady=15,
    insertbackground=GREEN
)

chat_box.pack(
    fill=tk.BOTH,
    expand=True,
    padx=15,
    pady=(0, 10)
)

chat_box.tag_config(
    "user_label",
    foreground=GREEN,
    font=FONT_BOLD
)

chat_box.tag_config(
    "user_text",
    foreground=TEXT
)

chat_box.tag_config(
    "vee_label",
    foreground=GREEN_DARK,
    font=FONT_BOLD
)

chat_box.tag_config(
    "vee_text",
    foreground="#c8c8c8"
)

bottom = tk.Frame(root, bg=BG)

bottom.pack(
    fill=tk.X,
    padx=15,
    pady=(0, 15)
)

input_box = tk.Text(
    bottom,
    height=3,
    bg=BG2,
    fg="#93c572",
    font=FONT,
    bd=0,
    padx=10,
    pady=10,
    insertbackground=GREEN,
    wrap=tk.WORD
)

input_box.pack(
    side=tk.LEFT,
    fill=tk.BOTH,
    expand=True
)

input_box.bind(
    "<Return>",
    lambda e: (send_message(), "break")[1]
)

input_box.bind(
    "<Shift-Return>",
    lambda e: None
)

send_btn = tk.Button(
    bottom,
    text="▶",
    bg=GREEN,
    fg=BG,
    font=("Helvetica", 14, "bold"),
    bd=0,
    padx=12,
    pady=8,
    cursor="hand2",
    activebackground=GREEN_DARK,
    command=send_message
)

send_btn.pack(
    side=tk.RIGHT,
    padx=(10, 0)
)

input_box.focus()

root.mainloop()