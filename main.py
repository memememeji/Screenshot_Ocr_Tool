import tkinter as tk
import mss
import pytesseract
import pyperclip
import keyboard
import numpy as np
import cv2
from PIL import Image

# 修改为你的 tesseract 安装路径
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

class ScreenShotOCR:
    def __init__(self):
        self.start_x = None
        self.start_y = None
        self.rect = None

        self.root = tk.Tk()
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-alpha", 0.3)
        self.root.configure(bg="black")
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.canvas = tk.Canvas(self.root, cursor="cross", bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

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
        self.capture_and_ocr(x1, y1, x2, y2)

    def capture_and_ocr(self, x1, y1, x2, y2):
        with mss.mss() as sct:
            monitor = {
                "left": x1,
                "top": y1,
                "width": x2 - x1,
                "height": y2 - y1
            }
            screenshot = sct.grab(monitor)
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

        # 转 numpy 处理
        img_np = np.array(img)
        gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 3)

        # 二值化
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

        # 放大提高识别率
        thresh = cv2.resize(thresh, None, fx=2, fy=2)

        processed_img = Image.fromarray(thresh)

        # OCR
        custom_config = r'--oem 3 --psm 11'
        text = pytesseract.image_to_string(
            processed_img,
            lang="chi_sim+eng",
            config=custom_config
        )

        pyperclip.copy(text.strip())
        print("识别完成，已复制到剪贴板：")
        print(text)


def start_ocr():
    ScreenShotOCR().root.mainloop()


if __name__ == "__main__":
    print("按 Ctrl+Alt+M 开始截图 OCR")
    keyboard.add_hotkey("ctrl+alt+m", start_ocr)
    keyboard.wait()