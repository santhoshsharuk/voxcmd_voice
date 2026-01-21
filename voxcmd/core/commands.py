import os
import subprocess
import webbrowser
from voxcmd.utils.logger import logger

class CommandExecutor:
    def __init__(self):
        self.app_map = {
            "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "vs code": "code",
            "code": "code",
            "whatsapp": "whatsapp.exe",
            "explorer": "explorer",
            "file manager": "explorer",
            "this pc": "explorer",
            "my computer": "explorer"
        }
        self.folder_map = {
            "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
            "documents": os.path.join(os.path.expanduser("~"), "Documents"),
            "desktop": os.path.join(os.path.expanduser("~"), "Desktop")
        }
        self.process_map = {
            "chrome": "chrome.exe",
            "notepad": "Notepad.exe",
            "calculator": "CalculatorApp.exe",
            "vs code": "Code.exe",
            "whatsapp": "WhatsApp.exe",
            "explorer": "explorer.exe",
            "file manager": "explorer.exe"
        }

    def execute(self, command):
        command = command.lower()
        
        if "open" in command:
            self._handle_open(command)
        elif "close" in command:
            self._handle_close(command)
        elif "mute" in command or "volume" in command:
            self._handle_volume(command)
        elif any(kw in command for kw in ["type", "write", "right", "white", "ride"]):
            self._handle_type(command)
        elif "search" in command:
            self._handle_search(command)
        else:
            logger.log(f"Command not recognized: {command}", level="WARNING")

    def _handle_type(self, command):
        import pyautogui
        import time
        import keyboard
        import threading
        
        # Extract text to type
        text_to_type = ""
        keywords = ["type", "write", "right", "white", "ride"]
        for kw in keywords:
            if kw in command:
                text_to_type = command.split(kw, 1)[1].strip()
                break
            
        if text_to_type:
            logger.log(f"Typing: {text_to_type[:50]}...", level="INFO")
            logger.log("Press ESC to force stop typing.", level="WARNING")
            
            # Use voice engine for countdown (to avoid circular import, we'll log it or use a callback)
            # For simplicity here, let's just use the logger and a longer sleep
            logger.log("Get ready! Focus your window...", level="WARNING")
            time.sleep(3) # Increased to 3 seconds
            
            # Flag to track if ESC was pressed
            stop_flag = threading.Event()
            
            def esc_listener():
                keyboard.wait('esc')
                stop_flag.set()
                logger.log("ESC pressed - Stopping typing...", level="WARNING")
            
            # Start ESC listener in background thread
            esc_thread = threading.Thread(target=esc_listener, daemon=True)
            esc_thread.start()
            
            # Type character by character with stop check
            try:
                for i, char in enumerate(text_to_type):
                    if stop_flag.is_set():
                        logger.log(f"Typing stopped by user. Typed {i} of {len(text_to_type)} characters.", level="WARNING")
                        break
                    pyautogui.write(char, interval=0.001)
                else:
                    logger.log("Typing completed.", level="SUCCESS")
            except Exception as e:
                logger.log(f"Error during typing: {e}", level="ERROR")
        else:
            logger.log("Nothing to type.", level="WARNING")

    def _handle_search(self, command):
        query = ""
        if "search" in command:
            query = command.split("search", 1)[1].strip()
        
        if query:
            logger.log(f"Searching for: {query}", level="INFO")
            url = f"https://www.google.com/search?q={query}"
            webbrowser.open(url)
        else:
            logger.log("No search query provided.", level="WARNING")

    def _handle_open(self, command):
        # Check folders first
        for folder_name, path in self.folder_map.items():
            if folder_name in command:
                logger.log(f"Opening folder: {folder_name}", level="INFO")
                os.startfile(path)
                return

        # Check apps
        for app_name, path in self.app_map.items():
            if app_name in command:
                logger.log(f"Launching app: {app_name}", level="INFO")
                try:
                    if path == "explorer":
                        os.system("start explorer")
                    else:
                        subprocess.Popen(path)
                except Exception as e:
                    logger.log(f"Failed to launch {app_name}: {e}", level="ERROR")
                return
        
        # Default to web search if not found? No, let's keep it local for now.
        logger.log(f"App or folder not found for command: {command}", level="WARNING")

    def _handle_close(self, command):
        for name, proc in self.process_map.items():
            if name in command:
                logger.log(f"Closing app: {name}", level="INFO")
                # Try killing with taskkill
                os.system(f"taskkill /f /im {proc}")
                return
        logger.log(f"Could not find app to close in mapping: {command}", level="WARNING")

    def _handle_volume(self, command):
        # Placeholder for volume control using pyautogui or system commands
        logger.log("Volume control not fully implemented yet (Phase 2)", level="INFO")

executor = CommandExecutor()
