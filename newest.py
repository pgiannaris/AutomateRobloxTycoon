import time
import pytesseract
from pynput.mouse import Listener
from PIL import Image
import mss
import subprocess

# ---- CONFIG ----
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# List of crate keywords (add misreads as needed)
TARGET_TEXTS = [
    "toxic crate",
    "toxic",
    "corrupted crate",
    "corrupted",
    "cyber crate",
    "cyber",
    "ciber",
    "infinity",
    "infinity crate",
    "void crate",
    "void",
]

CHECK_INTERVAL = 0.1   # OCR interval in seconds

# Paths to AHK executable and your press_e script
AHK_EXE = r"C:\Program Files\AutoHotkey\v2\AutoHotkey.exe"
AHK_E_PATH = r"C:\Users\panit\Documents\AutoHotkey\press_e.ahk"
# ----------------

# --- SELECT SCREEN REGION ---
points = []

def on_click(x, y, button, pressed):
    if pressed and len(points) < 2:
        points.append((x, y))
        print(f"Point {len(points)}: X={x}, Y={y}")
        if len(points) == 2:
            return False

print("Click TOP-LEFT, then BOTTOM-RIGHT")
with Listener(on_click=on_click) as listener:
    listener.join()

(x1, y1), (x2, y2) = points
left, top = min(x1, x2), min(y1, y2)
width, height = abs(x2 - x1), abs(y2 - y1)

print("Watching area for crates and printing OCR output...")

# --- MAIN LOOP ---
with mss.mss() as sct:
    region = {"left": left, "top": top, "width": width, "height": height}

    while True:
        img = sct.grab(region)
        text = pytesseract.image_to_string(
            Image.frombytes("RGB", img.size, img.rgb)
        ).lower()

        # Print raw OCR output
        if text.strip():  # only print if OCR sees something
            print(f"OCR sees: '{text.strip()}'")

        # Check which crate keywords are detected
        detected_words = [t for t in TARGET_TEXTS if t in text]

        if detected_words:
            print(f"Detected crate keywords: {', '.join(detected_words)}")
            print("Pressing E in Roblox...")
            subprocess.run([AHK_EXE, AHK_E_PATH])
            time.sleep(0.2)  # prevent immediate re-trigger

        time.sleep(CHECK_INTERVAL)
