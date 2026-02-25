import ctypes

ctypes.windll.shcore.SetProcessDpiAwareness(1)

import tkinter as tk

root = tk.Tk()
width = root.winfo_screenwidth()
height = root.winfo_screenheight()

print(width, height)