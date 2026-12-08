
import tkinter as tk

root = tk.Tk()
root.title("Tkinter Test")
root.geometry("400x300")

label = tk.Label(
    root,
    text="Hello! Tkinter is Working!",
    font=("Arial", 18)
)
label.pack(pady=100)

root.mainloop()
