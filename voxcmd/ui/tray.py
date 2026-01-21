import pystray
from PIL import Image, ImageDraw
from threading import Thread
import os

def create_image():
    # Create a simple icon image
    width = 64
    height = 64
    image = Image.new('RGB', (width, height), (0, 0, 0))
    dc = ImageDraw.Draw(image)
    dc.rectangle((width // 2 - 10, height // 2 - 20, width // 2 + 10, height // 2 + 20), fill=(0, 255, 255))
    dc.ellipse((width // 2 - 15, height // 2 + 10, width // 2 + 15, height // 2 + 30), fill=(255, 255, 255))
    return image

class TrayIcon:
    def __init__(self, on_exit_callback):
        self.icon = pystray.Icon("VoxCMD")
        self.icon.icon = create_image()
        self.icon.title = "VoxCMD - Voice Assistant"
        self.icon.menu = pystray.Menu(
            pystray.MenuItem("Exit", self.on_exit)
        )
        self.on_exit_callback = on_exit_callback

    def on_exit(self, icon, item):
        self.icon.stop()
        if self.on_exit_callback:
            self.on_exit_callback()

    def run(self):
        self.icon.run()

def start_tray(on_exit):
    tray = TrayIcon(on_exit)
    tray.run()
