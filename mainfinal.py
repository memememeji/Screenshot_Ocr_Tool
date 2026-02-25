import tkinter as tk
import mss
import pytesseract
import pyperclip
import keyboard
import numpy as np
import cv2
import ctypes
from ctypes import wintypes
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class ScreenShotOCR:
    const = 0
    def __init__(self):
        self.start_x = None
        self.start_y = None
        self.rect = None

        ctypes.windll.shcore.SetProcessDpiAwareness(1)

        self.root = tk.Tk()
        # 适配高DPI缩放（关键！解决Windows缩放导致的窗口不全屏）
        self.root.tk.call('tk', 'scaling', 1.0)
        # 获取屏幕真实尺寸（物理尺寸）
        #self.screen_width = 3840
        #self.screen_height = 2160
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()
        

        # 2. 强制设置窗口为屏幕尺寸，替代fullscreen（更稳定）
        self.root.geometry(f"{self.screen_width}x{self.screen_height}+0+0")

        self.root.resizable(False, False)  # 禁用宽高调整
        self.root.overrideredirect(True)   # 隐藏标题栏（可选，彻底全屏）

        self.root.attributes("-topmost", True)  # 窗口置顶
        self.root.attributes("-alpha", 0.3)
        self.root.configure(bg="black")


        self.canvas = tk.Canvas(
            self.root, 
            cursor="cross", 
            bg="black",
            highlightthickness=0,  # 去掉画布边框
            width=self.screen_width,            # 固定画布宽度为你的显示器宽度
            height=self.screen_height           # 固定画布高度为你的显示器高度
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.root.update_idletasks()

        if ScreenShotOCR.const == 0:
            self.capture_and_ocr(0, 0, self.screen_width, self.screen_height)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.show_window()

    def show_window(self):
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.root.deiconify()  # 显示窗口
        self.root.lift()  # 置顶
        self.canvas.delete("all")  # 清空画布上的旧矩形

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y,
            self.start_x, self.start_y,
            outline="red", width=2
        )

    def on_drag(self, event):
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)
        self.root.destroy()
        if x1 < x2 and y1 < y2:
            self.capture_and_ocr(x1, y1, x2, y2)

    def capture_and_ocr(self, x1, y1, x2, y2):
        if ScreenShotOCR.const == 0:  #类变量
            ScreenShotOCR.const+=1

        else:
            with mss.mss() as sct:
                monitor = {"left": x1, "top": y1, "width": x2 - x1, "height": y2 - y1}
                screenshot = sct.grab(monitor)
                img_np = np.array(screenshot)[:, :, :3]  # BGRA -> BGR, 去掉 alpha

            # mss 返回 BGRA，转 RGB 后直接交给 Tesseract，不做任何预处理
            img_rgb = cv2.cvtColor(img_np, cv2.COLOR_BGRA2RGB)
            pil_img = Image.fromarray(img_rgb)

            text = pytesseract.image_to_string(
                pil_img,
                lang="chi_sim+eng",
                config=r'--oem 3 --psm 6'
            ).strip()

            pyperclip.copy(text)
            print("识别完成，已复制到剪贴板：")
            print(text)

    


def start_ocr():
    ScreenShotOCR().root.mainloop()   # 这个类在运行过程中到底是怎么执行代码的？？？？


if __name__ == "__main__":
    print("按 Ctrl+Alt+M 开始截图 OCR, ESC取消")
    keyboard.add_hotkey("ctrl+alt+m", start_ocr)
    keyboard.wait()