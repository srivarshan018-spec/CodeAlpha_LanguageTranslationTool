
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog

from googletrans import Translator, LANGUAGES
from gtts import gTTS
from gtts.lang import tts_langs
from PIL import Image
from docx import Document

import speech_recognition as sr
import pytesseract
import pymupdf
import pygame

import asyncio
import threading
import queue
import sqlite3
import tempfile
import os
import time

from pathlib import Path
from datetime import datetime


# =====================================
# APPLICATION SETTINGS
# =====================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "translation_history.db"

tesseract_path = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path


# =====================================
# SUPPORTED LANGUAGES
# =====================================

languages = {
    name.title(): code
    for code, name in LANGUAGES.items()
}

languages = dict(sorted(languages.items()))

source_languages = {
    "Auto Detect": "auto",
    **languages
}

language_names = {
    code: name
    for name, code in languages.items()
}

voice_codes = {
    "en": "en-IN",
    "ta": "ta-IN",
    "hi": "hi-IN",
    "ml": "ml-IN",
    "te": "te-IN",
    "kn": "kn-IN",
    "fr": "fr-FR",
    "de": "de-DE",
    "es": "es-ES",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "zh-cn": "zh-CN",
    "zh-tw": "zh-TW",
    "ar": "ar-SA",
    "ru": "ru-RU",
    "bn": "bn-IN",
    "mr": "mr-IN",
    "gu": "gu-IN",
    "ur": "ur-PK",
    "pt": "pt-PT"
}


# =====================================
# DATABASE
# =====================================

def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT,
                target TEXT,
                original TEXT,
                translated TEXT,
                created_at TEXT
            )
        """)


def save_history(source, target, original, translated):

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO history
            (source, target, original,
             translated, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            source,
            target,
            original,
            translated,
            datetime.now().strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        ))


initialize_database()


# =====================================
# MAIN WINDOW
# =====================================

root = ctk.CTk()

root.title("Lingua AI 3.0")
root.geometry("1280x800")
root.minsize(1000, 650)

root.grid_columnconfigure(1, weight=1)
root.grid_rowconfigure(0, weight=1)

results = queue.Queue()

busy = False
last_source = None
last_target = None


# =====================================
# STATUS AND BACKGROUND TASKS
# =====================================

def set_status(text, color="#60a5fa"):

    status_label.configure(
        text=text,
        text_color=color
    )


def start_task(task, callback, status):

    global busy

    if busy:
        messagebox.showwarning(
            "Please wait",
            "Another task is running."
        )
        return

    busy = True

    translate_button.configure(state="disabled")

    progress_bar.start()

    set_status(status)

    def worker():

        try:
            result = task()
            results.put((callback, result, None))

        except Exception as error:

            results.put((
                callback,
                None,
                str(error) or type(error).__name__
            ))

    threading.Thread(
        target=worker,
        daemon=True
    ).start()


def poll_results():

    global busy

    try:

        callback, result, error = results.get_nowait()

    except queue.Empty:

        root.after(100, poll_results)
        return

    busy = False

    progress_bar.stop()
    progress_bar.set(0)

    translate_button.configure(state="normal")

    if error:

        set_status("Operation failed", "#ef4444")

        messagebox.showerror(
            "Lingua AI Error",
            error
        )

    else:

        try:
            callback(result)

        except Exception as error:

            set_status("Operation failed", "#ef4444")

            messagebox.showerror(
                "Error",
                str(error)
            )

    root.after(100, poll_results)


# =====================================
# LONG TEXT SPLITTING
# =====================================

def split_text(text, max_chars=4000):

    chunks = []

    while len(text) > max_chars:

        split_at = max(
            text.rfind(" ", 0, max_chars + 1),
            text.rfind("\n", 0, max_chars + 1)
        )

        if split_at <= 0:
            split_at = max_chars

        chunks.append(text[:split_at])

        text = text[split_at:].lstrip()

    if text:
        chunks.append(text)

    return chunks


# =====================================
# WORKING TRANSLATION ENGINE
# =====================================


async def get_translation(text, source, target):

    translated_parts = []
    detected_source = source
    chunks = split_text(text)

    async with Translator(
        service_urls=["translate.googleapis.com"],
        raise_exception=True
    ) as translator:

        for i, chunk in enumerate(chunks):

            for attempt in range(3):

                try:
                    result = await translator.translate(
                        chunk,
                        src=source,
                        dest=target
                    )

                    translated = result.text.strip()

                    if not translated:
                        raise Exception(
                            "Empty translation received."
                        )

                    translated_parts.append(translated)

                    if i == 0:
                        detected_source = result.src

                    break

                except Exception as error:

                    if "429" not in str(error):
                        raise

                    if attempt == 2:
                        raise Exception(
                            "Translation server is busy. "
                            "Please try again later."
                        ) from error

                    await asyncio.sleep(
                        10 * (2 ** attempt)
                    )

            if i < len(chunks) - 1:
                await asyncio.sleep(2)

    return (
        " ".join(translated_parts),
        detected_source
    )



# =====================================
# TEXT TRANSLATION
# =====================================

def translate_text():

    text = input_text.get(
        "1.0", "end-1c"
    ).strip()

    source = source_languages[source_lang.get()]
    target = languages[target_lang.get()]

    if not text:

        messagebox.showwarning(
            "Warning",
            "Please enter some text."
        )
        return

    if source == target:

        messagebox.showwarning(
            "Warning",
            "Select different languages."
        )
        return

    def task():

        return asyncio.run(
            asyncio.wait_for(
                get_translation(text, source, target),
                timeout=180
            )
        )

    def completed(result):

        global last_source, last_target

        translated, detected = result

        last_source = detected
        last_target = target

        set_output(translated)

        detected_name = language_names.get(
            detected,
            detected
        )

        save_history(
            detected,
            target,
            text,
            translated
        )

        detected_label.configure(
            text=f"Source: {detected_name}"
        )

        set_status(
            "Translation completed!",
            "#22c55e"
        )

    start_task(
        task,
        completed,
        "Translating your text..."
    )


# =====================================
# TEXT BOX FUNCTIONS
# =====================================

def set_input(text):

    input_text.delete("1.0", "end")
    input_text.insert("1.0", text)

    update_count()


def set_output(text):

    output_text.configure(state="normal")
    output_text.delete("1.0", "end")
    output_text.insert("1.0", text)
    output_text.configure(state="disabled")

    output_count.configure(
        text=f"{len(text)} characters"
    )


def update_count(event=None):

    text = input_text.get("1.0", "end-1c")

    character_count.configure(
        text=f"{len(text)} characters"
    )


def clear_text():

    global last_source, last_target

    if busy:
        return

    set_input("")
    set_output("")

    last_source = None
    last_target = None

    detected_label.configure(text="")

    set_status("Ready", "#22c55e")


def copy_text():

    text = output_text.get(
        "1.0", "end-1c"
    ).strip()

    if not text:

        messagebox.showwarning(
            "Warning",
            "Nothing to copy."
        )
        return

    root.clipboard_clear()
    root.clipboard_append(text)

    set_status(
        "Translation copied!",
        "#22c55e"
    )


# =====================================
# SEARCHABLE LANGUAGE SELECTOR
# =====================================

def select_language(variable, options):

    if busy:
        return

    window = ctk.CTkToplevel(root)

    window.title("Select Language")
    window.geometry("380x500")
    window.transient(root)
    window.grab_set()

    search = ctk.CTkEntry(
        window,
        placeholder_text="Search language...",
        height=42
    )

    search.pack(
        fill="x",
        padx=15,
        pady=15
    )

    language_list = ctk.CTkScrollableFrame(
        window
    )

    language_list.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=(0, 15)
    )

    def choose(name):

        variable.set(name)
        window.destroy()

    def refresh(event=None):

        query = search.get().lower()

        for widget in language_list.winfo_children():
            widget.destroy()

        for name in options:

            if query in name.lower():

                ctk.CTkButton(
                    language_list,
                    text=name,
                    anchor="w",
                    fg_color="transparent",
                    command=lambda n=name: choose(n)
                ).pack(
                    fill="x",
                    pady=2
                )

    search.bind("<KeyRelease>", refresh)

    refresh()
    search.focus_set()


# =====================================
# SWAP LANGUAGES
# =====================================

def swap_languages():

    if busy:
        return

    source = source_lang.get()
    target = target_lang.get()

    if source == "Auto Detect":

        source = language_names.get(last_source)

        if source not in languages:

            messagebox.showwarning(
                "Warning",
                "Translate text before swapping "
                "an automatically detected language."
            )
            return

    original = input_text.get(
        "1.0", "end-1c"
    )

    translated = output_text.get(
        "1.0", "end-1c"
    )

    source_lang.set(target)
    target_lang.set(source)

    if translated:

        set_input(translated)
        set_output("")

    set_status(
        "Languages swapped. Ready to translate."
    )


# =====================================
# VOICE INPUT
# =====================================

def voice_input():

    source = source_languages[source_lang.get()]

    if source == "auto":

        messagebox.showinfo(
            "Voice Input",
            "Select your speaking language first."
        )
        return

    locale = voice_codes.get(source, source)

    def task():

        recognizer = sr.Recognizer()

        with sr.Microphone() as microphone:

            recognizer.adjust_for_ambient_noise(
                microphone,
                duration=0.5
            )

            audio = recognizer.listen(
                microphone,
                timeout=8,
                phrase_time_limit=30
            )

        return recognizer.recognize_google(
            audio,
            language=locale
        )

    def completed(text):

        set_input(text)

        set_status(
            "Voice captured successfully!",
            "#22c55e"
        )

    start_task(
        task,
        completed,
        "Listening... Speak into your microphone."
    )


# =====================================
# TEXT TO SPEECH
# =====================================

def speak_text(output=True):

    if output:

        text = output_text.get(
            "1.0", "end-1c"
        ).strip()

        code = last_target or languages[
            target_lang.get()
        ]

    else:

        text = input_text.get(
            "1.0", "end-1c"
        ).strip()

        code = source_languages[
            source_lang.get()
        ]

        if code == "auto":
            code = last_source

    if not text:

        messagebox.showwarning(
            "Warning",
            "No text to read."
        )
        return

    if not code or code == "auto":

        messagebox.showwarning(
            "Warning",
            "Select the language first."
        )
        return

    if code == "zh-cn":
        code = "zh-CN"

    elif code == "zh-tw":
        code = "zh-TW"

    def task():

        supported = tts_langs()

        if code not in supported:

            raise Exception(
                "Speech playback is not supported "
                "for this language."
            )

        descriptor, path = tempfile.mkstemp(
            suffix=".mp3"
        )

        os.close(descriptor)

        try:

            gTTS(
                text=text,
                lang=code
            ).save(path)

            pygame.mixer.init()

            pygame.mixer.music.load(path)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

        finally:

            if pygame.mixer.get_init():

                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
                pygame.mixer.quit()

            if os.path.exists(path):
                os.remove(path)

        return True

    start_task(
        task,
        lambda result: set_status(
            "Audio playback completed!",
            "#22c55e"
        ),
        "Generating and playing audio..."
    )


# =====================================
# IMAGE TO TEXT - OCR
# =====================================

ocr_languages = {
    "English": "eng",
    "Tamil": "tam",
    "Hindi": "hin",
    "Malayalam": "mal",
    "Telugu": "tel",
    "Kannada": "kan",
    "French": "fra",
    "German": "deu",
    "Spanish": "spa",
    "Japanese": "jpn",
    "Chinese (Simplified)": "chi_sim",
    "Chinese (Traditional)": "chi_tra",
    "Arabic": "ara",
    "Korean": "kor",
    "Russian": "rus"
}


def import_image():

    if busy:
        return

    path = filedialog.askopenfilename(
        title="Select an image",
        filetypes=[
            ("Images", "*.png *.jpg *.jpeg *.bmp *.tiff"),
            ("All files", "*.*")
        ]
    )

    if not path:
        return

    source = source_lang.get()

    if source not in ocr_languages:

        messagebox.showwarning(
            "OCR Language",
            "Select a supported image text language "
            "before importing the image."
        )
        return

    ocr_code = ocr_languages[source]

    def task():

        installed = pytesseract.get_languages(
            config=""
        )

        if ocr_code not in installed:

            raise Exception(
                f"OCR language '{ocr_code}' is not "
                "installed in Tesseract."
            )

        with Image.open(path) as image:

            text = pytesseract.image_to_string(
                image,
                lang=ocr_code
            )

        if not text.strip():

            raise Exception(
                "No readable text found in the image."
            )

        return text.strip()

    def completed(text):

        set_input(text)
        set_output("")

        set_status(
            "Image text extracted. Click Translate.",
            "#22c55e"
        )

    start_task(
        task,
        completed,
        "Extracting text from image..."
    )


# =====================================
# DOCUMENT TRANSLATION
# =====================================

def import_document():

    if busy:
        return

    path = filedialog.askopenfilename(
        title="Select document",
        filetypes=[
            ("Supported documents", "*.txt *.pdf *.docx"),
            ("Text files", "*.txt"),
            ("PDF files", "*.pdf"),
            ("Word documents", "*.docx")
        ]
    )

    if not path:
        return

    def task():

        extension = Path(path).suffix.lower()

        if extension == ".txt":

            text = Path(path).read_text(
                encoding="utf-8-sig"
            )

        elif extension == ".pdf":

            with pymupdf.open(path) as document:

                text = "\n\n".join(
                    page.get_text()
                    for page in document
                )

        elif extension == ".docx":

            document = Document(path)

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:

            raise Exception(
                "Unsupported document type."
            )

        if not text.strip():

            raise Exception(
                "No text found. Scanned PDFs "
                "require OCR."
            )

        return text

    def completed(text):

        set_input(text)
        set_output("")

        set_status(
            "Document imported. Click Translate.",
            "#22c55e"
        )

    start_task(
        task,
        completed,
        "Reading document..."
    )


# =====================================
# EXPORT TRANSLATION
# =====================================

def export_translation():

    text = output_text.get(
        "1.0", "end-1c"
    ).strip()

    if not text:

        messagebox.showwarning(
            "Warning",
            "Translate some text before exporting."
        )
        return

    path = filedialog.asksaveasfilename(
        title="Export translation",
        defaultextension=".txt",
        initialfile="Lingua_AI_Translation",
        filetypes=[
            ("Text file", "*.txt"),
            ("Word document", "*.docx")
        ]
    )

    if not path:
        return

    try:

        if Path(path).suffix.lower() == ".docx":

            document = Document()

            document.add_heading(
                "Lingua AI Translation",
                level=1
            )

            for paragraph in text.splitlines():
                document.add_paragraph(paragraph)

            document.save(path)

        else:

            Path(path).write_text(
                text,
                encoding="utf-8"
            )

        set_status(
            "Translation exported successfully!",
            "#22c55e"
        )

        messagebox.showinfo(
            "Export complete",
            f"File saved to:\n{path}"
        )

    except Exception as error:

        messagebox.showerror(
            "Export Error",
            str(error)
        )


# =====================================
# TRANSLATION HISTORY
# =====================================

def show_history():

    if busy:
        return

    window = ctk.CTkToplevel(root)

    window.title("Translation History")
    window.geometry("800x600")
    window.transient(root)

    ctk.CTkLabel(
        window,
        text="Translation History",
        font=("Segoe UI", 26, "bold")
    ).pack(pady=15)

    search = ctk.CTkEntry(
        window,
        placeholder_text="Search previous translations...",
        height=40
    )

    search.pack(
        fill="x",
        padx=20,
        pady=10
    )

    history_frame = ctk.CTkScrollableFrame(
        window
    )

    history_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    def restore(record):

        global last_source, last_target

        if busy:
            return

        _, source, target, original, translated, _ = record

        source_lang.set(
            language_names.get(source, "Auto Detect")
        )

        target_lang.set(
            language_names.get(target, "English")
        )

        last_source = source
        last_target = target

        set_input(original)
        set_output(translated)

        set_status(
            "Translation restored from history.",
            "#22c55e"
        )

        window.destroy()

    def refresh(event=None):

        for widget in history_frame.winfo_children():
            widget.destroy()

        query = "%" + search.get() + "%"

        with sqlite3.connect(DB_PATH) as connection:

            records = connection.execute("""
                SELECT * FROM history
                WHERE original LIKE ?
                   OR translated LIKE ?
                ORDER BY id DESC
            """, (query, query)).fetchall()

        if not records:

            ctk.CTkLabel(
                history_frame,
                text="No translation history found."
            ).pack(pady=30)

        for record in records:

            _, source, target, original, translated, date = record

            card = ctk.CTkFrame(
                history_frame,
                corner_radius=12
            )

            card.pack(
                fill="x",
                pady=6,
                padx=5
            )

            source_name = language_names.get(
                source, source
            )

            target_name = language_names.get(
                target, target
            )

            ctk.CTkLabel(
                card,
                text=f"{source_name} → {target_name}",
                font=("Segoe UI", 15, "bold"),
                text_color="#60a5fa"
            ).pack(
                anchor="w",
                padx=15,
                pady=(10, 0)
            )

            ctk.CTkLabel(
                card,
                text=original[:150],
                font=("Nirmala UI", 13),
                wraplength=600,
                justify="left"
            ).pack(
                anchor="w",
                padx=15
            )

            ctk.CTkLabel(
                card,
                text=translated[:150],
                font=("Nirmala UI", 13),
                wraplength=600,
                justify="left"
            ).pack(
                anchor="w",
                padx=15
            )

            ctk.CTkLabel(
                card,
                text=date,
                text_color="gray"
            ).pack(
                anchor="w",
                padx=15
            )

            ctk.CTkButton(
                card,
                text="Restore Translation",
                command=lambda r=record: restore(r)
            ).pack(
                anchor="e",
                padx=15,
                pady=10
            )

    def clear_history():

        confirm = messagebox.askyesno(
            "Clear History",
            "Delete all saved translations?"
        )

        if confirm:

            with sqlite3.connect(DB_PATH) as connection:
                connection.execute("DELETE FROM history")

            refresh()

    search.bind("<KeyRelease>", refresh)

    ctk.CTkButton(
        window,
        text="Clear All History",
        fg_color="#dc2626",
        hover_color="#b91c1c",
        command=clear_history
    ).pack(pady=15)

    refresh()


# =====================================
# SIDEBAR
# =====================================

sidebar = ctk.CTkFrame(
    root,
    width=215,
    corner_radius=0
)

sidebar.grid(
    row=0,
    column=0,
    sticky="nsew"
)

sidebar.grid_propagate(False)

ctk.CTkLabel(
    sidebar,
    text="Lingua AI",
    font=("Segoe UI", 29, "bold"),
    text_color="#60a5fa"
).pack(pady=(30, 0))

ctk.CTkLabel(
    sidebar,
    text="VERSION 3.0",
    text_color="gray",
    font=("Segoe UI", 11)
).pack(pady=(0, 30))


def sidebar_button(text, command):

    ctk.CTkButton(
        sidebar,
        text=text,
        command=command,
        height=43,
        anchor="w",
        corner_radius=10,
        font=("Segoe UI", 13),
        fg_color="transparent",
        hover_color=("#dbeafe", "#1e3a5f"),
        text_color=("#172554", "#ffffff")
    ).pack(
        fill="x",
        padx=12,
        pady=5
    )


sidebar_button(
    "Text Translator",
    lambda: input_text.focus_set()
)

sidebar_button("Voice Input", voice_input)

sidebar_button(
    "Image Translation",
    import_image
)

sidebar_button(
    "Document Translation",
    import_document
)

sidebar_button(
    "Translation History",
    show_history
)

sidebar_button(
    "Export Translation",
    export_translation
)

ctk.CTkLabel(
    sidebar,
    text="APPEARANCE",
    text_color="gray"
).pack(pady=(30, 5))

theme_menu = ctk.CTkOptionMenu(
    sidebar,
    values=["Dark", "Light", "System"],
    command=ctk.set_appearance_mode
)

theme_menu.set("Dark")
theme_menu.pack(padx=20, fill="x")

ctk.CTkLabel(
    sidebar,
    text="CodeAlpha\nAI Internship Project",
    text_color="gray",
    font=("Segoe UI", 11)
).pack(side="bottom", pady=25)


# =====================================
# MAIN WORKSPACE
# =====================================

main = ctk.CTkFrame(
    root,
    fg_color="transparent"
)

main.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=25,
    pady=20
)

ctk.CTkLabel(
    main,
    text="Translation Workspace",
    font=("Segoe UI", 30, "bold")
).pack(anchor="w")

ctk.CTkLabel(
    main,
    text="Translate text, voice, images and documents",
    text_color="gray",
    font=("Segoe UI", 13)
).pack(
    anchor="w",
    pady=(0, 20)
)


# =====================================
# LANGUAGE SELECTION
# =====================================

language_frame = ctk.CTkFrame(
    main,
    corner_radius=15
)

language_frame.pack(
    fill="x",
    pady=(0, 15)
)

language_frame.grid_columnconfigure(0, weight=1)
language_frame.grid_columnconfigure(2, weight=1)

source_lang = tk.StringVar(value="Auto Detect")
target_lang = tk.StringVar(value="Tamil")

ctk.CTkLabel(
    language_frame,
    text="SOURCE LANGUAGE"
).grid(
    row=0,
    column=0,
    pady=(10, 0)
)

ctk.CTkLabel(
    language_frame,
    text="TARGET LANGUAGE"
).grid(
    row=0,
    column=2,
    pady=(10, 0)
)

ctk.CTkButton(
    language_frame,
    textvariable=source_lang,
    height=42,
    command=lambda: select_language(
        source_lang,
        source_languages
    )
).grid(
    row=1,
    column=0,
    sticky="ew",
    padx=15,
    pady=12
)

ctk.CTkButton(
    language_frame,
    text="⇄",
    width=55,
    height=42,
    font=("Segoe UI", 23),
    command=swap_languages
).grid(
    row=1,
    column=1
)

ctk.CTkButton(
    language_frame,
    textvariable=target_lang,
    height=42,
    command=lambda: select_language(
        target_lang,
        languages
    )
).grid(
    row=1,
    column=2,
    sticky="ew",
    padx=15,
    pady=12
)


# =====================================
# TEXT PANELS
# =====================================

panels = ctk.CTkFrame(
    main,
    fg_color="transparent"
)

panels.pack(
    fill="both",
    expand=True
)

panels.grid_columnconfigure(
    (0, 1),
    weight=1,
    uniform="panels"
)

panels.grid_rowconfigure(0, weight=1)

input_panel = ctk.CTkFrame(
    panels,
    corner_radius=16
)

input_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 7)
)

output_panel = ctk.CTkFrame(
    panels,
    corner_radius=16
)

output_panel.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=(7, 0)
)

ctk.CTkLabel(
    input_panel,
    text="Original Text",
    font=("Segoe UI", 19, "bold")
).pack(
    anchor="w",
    padx=15,
    pady=12
)

ctk.CTkLabel(
    output_panel,
    text="Translation",
    font=("Segoe UI", 19, "bold")
).pack(
    anchor="w",
    padx=15,
    pady=12
)

input_text = ctk.CTkTextbox(
    input_panel,
    font=("Nirmala UI", 16),
    corner_radius=12,
    wrap="word",
    border_width=1
)

input_text.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=5
)

output_text = ctk.CTkTextbox(
    output_panel,
    font=("Nirmala UI", 16),
    corner_radius=12,
    wrap="word",
    border_width=1,
    state="disabled"
)

output_text.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=5
)

input_tools = ctk.CTkFrame(
    input_panel,
    fg_color="transparent"
)

input_tools.pack(
    fill="x",
    padx=12,
    pady=10
)

output_tools = ctk.CTkFrame(
    output_panel,
    fg_color="transparent"
)

output_tools.pack(
    fill="x",
    padx=12,
    pady=10
)


def tool_button(parent, text, command):

    ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=65,
        height=32
    ).pack(
        side="left",
        padx=3
    )


tool_button(
    input_tools,
    "Speak",
    voice_input
)

tool_button(
    input_tools,
    "Listen",
    lambda: speak_text(False)
)

tool_button(
    input_tools,
    "Clear",
    clear_text
)

tool_button(
    output_tools,
    "Listen",
    lambda: speak_text(True)
)

tool_button(
    output_tools,
    "Copy",
    copy_text
)

tool_button(
    output_tools,
    "Export",
    export_translation
)

character_count = ctk.CTkLabel(
    input_panel,
    text="0 characters",
    text_color="gray"
)

character_count.pack(
    anchor="w",
    padx=15,
    pady=(0, 8)
)

output_count = ctk.CTkLabel(
    output_panel,
    text="0 characters",
    text_color="gray"
)

output_count.pack(
    anchor="w",
    padx=15,
    pady=(0, 8)
)

input_text.bind(
    "<KeyRelease>",
    update_count
)

input_text.bind(
    "<<Paste>>",
    lambda event: root.after(50, update_count),
    add="+"
)


# =====================================
# TRANSLATE BUTTON
# =====================================

translate_button = ctk.CTkButton(
    main,
    text="Translate Now",
    font=("Segoe UI", 18, "bold"),
    height=52,
    corner_radius=13,
    fg_color="#2563eb",
    hover_color="#1d4ed8",
    command=translate_text
)

translate_button.pack(
    fill="x",
    pady=(18, 10)
)

progress_bar = ctk.CTkProgressBar(
    main,
    mode="indeterminate",
    height=5
)

progress_bar.pack(fill="x")
progress_bar.set(0)


# =====================================
# STATUS BAR
# =====================================

status_frame = ctk.CTkFrame(
    main,
    fg_color="transparent"
)

status_frame.pack(
    fill="x",
    pady=8
)

status_label = ctk.CTkLabel(
    status_frame,
    text="Ready to translate",
    text_color="#22c55e"
)

status_label.pack(side="left")

detected_label = ctk.CTkLabel(
    status_frame,
    text="",
    text_color="#60a5fa"
)

detected_label.pack(
    side="left",
    padx=15
)

ctk.CTkLabel(
    status_frame,
    text=f"{len(languages)} Languages",
    text_color="gray"
).pack(side="right")


# =====================================
# KEYBOARD SHORTCUTS
# =====================================

def keyboard_translate(event):

    if not busy:
        translate_text()

    return "break"


root.bind(
    "<Control-Return>",
    keyboard_translate
)


# =====================================
# START APPLICATION
# =====================================

root.after(100, poll_results)
root.mainloop()
