import tkinter as tk
from threading import Thread
import time

class FloatingMic:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("VoxCMD Indicator")
        
        # Make it stay on top and remove window decorations
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        
        # Transparent background (Windows specific)
        self.root.config(bg='black')
        self.root.attributes("-transparentcolor", "black")
        
        # Position at bottom right
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"60x60+{screen_width-80}+{screen_height-100}")
        
        self.canvas = tk.Canvas(self.root, width=60, height=60, bg='black', highlightthickness=0)
        self.canvas.pack()
        
        # Draw a simple circle as the "mic"
        self.indicator = self.canvas.create_oval(10, 10, 50, 50, fill="gray", outline="white", width=2)
        
        self.state = "idle" # idle, listening, processing
        self._running = True

    def set_state(self, state):
        self.state = state
        if state == "idle":
            self.canvas.itemconfig(self.indicator, fill="gray")
        elif state == "listening":
            self.canvas.itemconfig(self.indicator, fill="red")
        elif state == "processing":
            self.canvas.itemconfig(self.indicator, fill="cyan")

    def run(self):
        self.root.mainloop()

    def stop(self):
        self.root.quit()

# Global UI instance
ui = None

def start_ui():
    global ui
    ui = FloatingMic()
    ui.run()

if __name__ == "__main__":
    start_ui()
