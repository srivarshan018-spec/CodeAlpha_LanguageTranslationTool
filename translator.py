
import customtkinter as ctk
from tkinter import messagebox
from googletrans import Translator
import asyncio
import threading
import queue

# Appearance settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Supported languages
languages = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
    "Malayalam": "ml",
    "Telugu": "te",
    "Kannada": "kn",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Japanese": "ja",
    "Chinese": "zh-cn",
    "Arabic": "ar",
    "Korean": "ko",
    "Russian": "ru",
    "Italian": "it",
    "Portuguese": "pt",
    "Urdu": "ur",
    "Bengali": "bn",
    "Gujarati": "gu",
    "Marathi": "mr",
    "Punjabi": "pa",
    "Thai": "th",
    "Turkish": "tr",
    "Indonesian": "id",
    "Vietnamese": "vi"
}

# Main window
root = ctk.CTk()
root.title("Lingua AI - Language Translator")
root.geometry("1100x700")
root.minsize(850, 600)

results = queue.Queue()


# Split long text
def split_text(text, max_chars=4000):

    chunks = []

    while len(text) > max_chars:

        split_at = text.rfind(" ", 0, max_chars + 1)

        if split_at <= 0:
            split_at = max_chars

        chunks.append(text[:split_at])
        text = text[split_at:].lstrip()

    if text:
        chunks.append(text)

    return chunks


# Translation engine
async def get_translation(text, source, target):

    translated_parts = []

    async with Translator(
        service_urls=["translate.googleapis.com"],
        raise_exception=True
    ) as translator:

        chunks = split_text(text)

        for i, chunk in enumerate(chunks):

            result = await translator.translate(
                chunk,
                src=source,
                dest=target
            )

            translated = result.text.strip()

            if not translated:
                raise Exception("Empty translation received.")

            translated_parts.append(translated)

            if i < len(chunks) - 1:
                await asyncio.sleep(1)

    return " ".join(translated_parts)


# Background translation
def translation_worker(text, source, target):

    try:
        result = asyncio.run(
            asyncio.wait_for(
                get_translation(text, source, target),
                timeout=120
            )
        )

        results.put(("success", result))

    except Exception as error:
        results.put((
            "error",
            str(error) or type(error).__name__
        ))


# Display translation result
def check_result():

    try:
        status, result = results.get_nowait()

    except queue.Empty:
        root.after(100, check_result)
        return

    progress_bar.stop()
    progress_bar.set(0)

    translate_button.configure(
        state="normal",
        text="Translate Now"
    )

    clear_button.configure(state="normal")
    swap_button.configure(state="normal")

    if status == "success":

        output_text.configure(state="normal")
        output_text.delete("1.0", "end")
        output_text.insert("1.0", result)
        output_text.configure(state="disabled")

        status_label.configure(
            text="Translation completed successfully",
            text_color="#22c55e"
        )

        output_count.configure(
            text=f"{len(result)} characters"
        )

    else:

        status_label.configure(
            text="Translation failed",
            text_color="#ef4444"
        )

        messagebox.showerror(
            "Translation Error",
            result
        )


# Translate button function
def translate_text():

    text = input_text.get("1.0", "end-1c").strip()

    source = languages[source_lang.get()]
    target = languages[target_lang.get()]

    if not text:
        messagebox.showwarning(
            "Warning",
            "Please enter some text!"
        )
        return

    if source == target:
        messagebox.showwarning(
            "Warning",
            "Select two different languages!"
        )
        return

    translate_button.configure(
        state="disabled",
        text="Translating..."
    )

    clear_button.configure(state="disabled")
    swap_button.configure(state="disabled")

    output_text.configure(state="normal")
    output_text.delete("1.0", "end")
    output_text.configure(state="disabled")

    output_count.configure(text="0 characters")

    status_label.configure(
        text="Translating your text...",
        text_color="#60a5fa"
    )

    progress_bar.start()

    threading.Thread(
        target=translation_worker,
        args=(text, source, target),
        daemon=True
    ).start()

    root.after(100, check_result)


# Character counter
def update_count(event=None):

    text = input_text.get("1.0", "end-1c")

    character_count.configure(
        text=f"{len(text)} characters"
    )


# Clear text
def clear_text():

    input_text.delete("1.0", "end")

    output_text.configure(state="normal")
    output_text.delete("1.0", "end")
    output_text.configure(state="disabled")

    character_count.configure(text="0 characters")
    output_count.configure(text="0 characters")

    status_label.configure(
        text="Ready to translate",
        text_color="#22c55e"
    )


# Copy translation
def copy_text():

    text = output_text.get("1.0", "end-1c").strip()

    if not text:
        messagebox.showwarning(
            "Warning",
            "No translated text to copy!"
        )
        return

    root.clipboard_clear()
    root.clipboard_append(text)

    status_label.configure(
        text="Translation copied to clipboard!",
        text_color="#22c55e"
    )


# Swap languages
def swap_languages():

    source = source_lang.get()
    target = target_lang.get()

    source_lang.set(target)
    target_lang.set(source)

    original = input_text.get("1.0", "end-1c")
    translated = output_text.get("1.0", "end-1c")

    if translated.strip():

        input_text.delete("1.0", "end")
        input_text.insert("1.0", translated)

        output_text.configure(state="normal")
        output_text.delete("1.0", "end")
        output_text.insert("1.0", original)
        output_text.configure(state="disabled")

        output_count.configure(
            text=f"{len(original)} characters"
        )

    update_count()


# Change appearance mode
def change_theme(mode):

    ctk.set_appearance_mode(mode)


# Main container
main_frame = ctk.CTkFrame(
    root,
    fg_color="transparent"
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=20
)


# Header
header = ctk.CTkFrame(
    main_frame,
    corner_radius=18
)

header.pack(fill="x", pady=(0, 20))

ctk.CTkLabel(
    header,
    text="Lingua AI",
    font=("Segoe UI", 32, "bold"),
    text_color=("#1d4ed8", "#60a5fa")
).pack(anchor="w", padx=25, pady=(15, 0))

ctk.CTkLabel(
    header,
    text="Your intelligent language companion",
    font=("Segoe UI", 13),
    text_color="gray"
).pack(anchor="w", padx=25, pady=(0, 15))


# Theme selection
theme_menu = ctk.CTkOptionMenu(
    header,
    values=["Dark", "Light", "System"],
    command=change_theme,
    width=110
)

theme_menu.set("Dark")
theme_menu.place(relx=0.97, rely=0.5, anchor="e")


# Language selection panel
language_frame = ctk.CTkFrame(
    main_frame,
    corner_radius=15
)

language_frame.pack(fill="x", pady=(0, 20))

language_frame.grid_columnconfigure(0, weight=1)
language_frame.grid_columnconfigure(2, weight=1)

source_lang = ctk.StringVar(value="English")
target_lang = ctk.StringVar(value="Tamil")


# Source language
ctk.CTkLabel(
    language_frame,
    text="SOURCE LANGUAGE",
    font=("Segoe UI", 11, "bold")
).grid(row=0, column=0, pady=(12, 5))

source_menu = ctk.CTkComboBox(
    language_frame,
    values=list(languages.keys()),
    variable=source_lang,
    state="readonly",
    height=40,
    font=("Segoe UI", 14)
)

source_menu.grid(
    row=1,
    column=0,
    padx=20,
    pady=(0, 15),
    sticky="ew"
)


# Swap button
swap_button = ctk.CTkButton(
    language_frame,
    text="⇄",
    font=("Segoe UI", 24, "bold"),
    width=55,
    height=40,
    corner_radius=12,
    command=swap_languages
)

swap_button.grid(
    row=1,
    column=1,
    padx=10,
    pady=(0, 15)
)


# Target language
ctk.CTkLabel(
    language_frame,
    text="TARGET LANGUAGE",
    font=("Segoe UI", 11, "bold")
).grid(row=0, column=2, pady=(12, 5))

target_menu = ctk.CTkComboBox(
    language_frame,
    values=list(languages.keys()),
    variable=target_lang,
    state="readonly",
    height=40,
    font=("Segoe UI", 14)
)

target_menu.grid(
    row=1,
    column=2,
    padx=20,
    pady=(0, 15),
    sticky="ew"
)


# Text panels container
text_frame = ctk.CTkFrame(
    main_frame,
    fg_color="transparent"
)

text_frame.pack(fill="both", expand=True)

text_frame.grid_columnconfigure(0, weight=1)
text_frame.grid_columnconfigure(1, weight=1)
text_frame.grid_rowconfigure(0, weight=1)


# Input panel
input_frame = ctk.CTkFrame(
    text_frame,
    corner_radius=18
)

input_frame.grid(
    row=0,
    column=0,
    padx=(0, 8),
    sticky="nsew"
)

ctk.CTkLabel(
    input_frame,
    text="Enter Text",
    font=("Segoe UI", 18, "bold")
).pack(anchor="w", padx=20, pady=12)


# Input textbox
input_text = ctk.CTkTextbox(
    input_frame,
    font=("Nirmala UI", 16),
    corner_radius=12,
    wrap="word",
    border_width=1
)

input_text.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(0, 10)
)

input_text.bind("<KeyRelease>", update_count)
input_text.bind(
    "<<Paste>>",
    lambda event: root.after(50, update_count),
    add="+"
)


# Input bottom bar
input_bottom = ctk.CTkFrame(
    input_frame,
    fg_color="transparent"
)

input_bottom.pack(fill="x", padx=15, pady=(0, 12))

character_count = ctk.CTkLabel(
    input_bottom,
    text="0 characters",
    text_color="gray"
)

character_count.pack(side="left")

clear_button = ctk.CTkButton(
    input_bottom,
    text="Clear",
    width=80,
    fg_color="#dc2626",
    hover_color="#b91c1c",
    command=clear_text
)

clear_button.pack(side="right")


# Output panel
output_frame = ctk.CTkFrame(
    text_frame,
    corner_radius=18
)

output_frame.grid(
    row=0,
    column=1,
    padx=(8, 0),
    sticky="nsew"
)

ctk.CTkLabel(
    output_frame,
    text="Translated Text",
    font=("Segoe UI", 18, "bold")
).pack(anchor="w", padx=20, pady=12)


# Output textbox
output_text = ctk.CTkTextbox(
    output_frame,
    font=("Nirmala UI", 16),
    corner_radius=12,
    wrap="word",
    border_width=1,
    state="disabled"
)

output_text.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(0, 10)
)


# Output bottom bar
output_bottom = ctk.CTkFrame(
    output_frame,
    fg_color="transparent"
)

output_bottom.pack(fill="x", padx=15, pady=(0, 12))

output_count = ctk.CTkLabel(
    output_bottom,
    text="0 characters",
    text_color="gray"
)

output_count.pack(side="left")

ctk.CTkButton(
    output_bottom,
    text="Copy Text",
    width=100,
    command=copy_text
).pack(side="right")


# Translate button
translate_button = ctk.CTkButton(
    main_frame,
    text="Translate Now",
    font=("Segoe UI", 17, "bold"),
    height=50,
    corner_radius=14,
    fg_color="#2563eb",
    hover_color="#1d4ed8",
    command=translate_text
)

translate_button.pack(fill="x", pady=(20, 10))


# Progress bar
progress_bar = ctk.CTkProgressBar(
    main_frame,
    mode="indeterminate",
    height=5,
    progress_color="#3b82f6"
)

progress_bar.pack(fill="x", pady=5)
progress_bar.set(0)


# Status bar
status_frame = ctk.CTkFrame(
    main_frame,
    fg_color="transparent"
)

status_frame.pack(fill="x", pady=5)

status_label = ctk.CTkLabel(
    status_frame,
    text="Ready to translate",
    text_color="#22c55e",
    font=("Segoe UI", 12)
)

status_label.pack(side="left")

ctk.CTkLabel(
    status_frame,
    text=f"{len(languages)} Languages Supported",
    text_color="gray"
).pack(side="right")


# Footer
ctk.CTkLabel(
    main_frame,
    text="Lingua AI | CodeAlpha Internship Project",
    font=("Segoe UI", 11),
    text_color="gray"
).pack(pady=(8, 0))


# Keyboard shortcut
def keyboard_translate(event):

    if translate_button.cget("state") == "normal":
        translate_text()

    return "break"


root.bind("<Control-Return>", keyboard_translate)


# Start application
root.mainloop()
