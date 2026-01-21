import sys
from threading import Thread
import time
from voxcmd.utils.logger import logger
from voxcmd.core.engine import voice_engine
from voxcmd.core.commands import executor
from voxcmd.core.safety import safety
from voxcmd.core.ai_engine import ai_engine
from voxcmd.ui.gui import FloatingMic
from voxcmd.ui.tray import start_tray

# Global UI instance for control
ui = None

def process_command(actual_command):
    logger.log(f"Processing: {actual_command}", level="INFO")
    if ui: ui.set_state("processing")

    # Keywords
    writing_keywords = ["write", "type", "right", "white", "ride"]
    conversational_keywords = ["tell me", "ask", "what", "how", "who"]

    # AI Writing Check (takes priority over conversational so
    # commands like "write what is AI" will type instead of just answer)
    if any(kw in actual_command for kw in writing_keywords):
        words = actual_command.split()
        creative_keywords = ["poem", "story", "email", "about", "describe", "joke", "funny", "something", "ai", "content"]
        
        if len(words) >= 3 and any(kw in actual_command for kw in creative_keywords):
            voice_engine.speak("Generating text...")
            response = ai_engine.generate_typing_content(actual_command)
            voice_engine.speak("I am ready to type. Please click on your notepad now. Starting in three, two, one.")
            executor.execute(f"type {response}")
        else:
            # Simple typing
            voice_engine.speak("Click where you want to type.")
            executor.execute(actual_command)

    # AI Conversational Check
    elif any(kw in actual_command for kw in conversational_keywords):
         voice_engine.speak("Thinking...")
         response = ai_engine.generate_typing_content(actual_command)
         # Keep spoken response reasonably short
         speak_text = response[:300] + "..." if len(response) > 300 else response
         voice_engine.speak(speak_text)

    # Standard System Commands
    elif "search" in actual_command:
        executor.execute(actual_command)
    elif safety.is_safe(actual_command):
        executor.execute(actual_command)
    else:
         response = ai_engine.generate_typing_content(actual_command)
         speak_text = response[:300] + "..." if len(response) > 300 else response
         voice_engine.speak(speak_text)
         
    if ui: ui.set_state("idle")

def voice_loop():
    global ui
    logger.log("Voice Engine Loop Started.", level="INFO")
    wake_words = ["vox", "hey vox", "box", "hey box", "he works", "havocs", "savebox", "heavy box", "hay box", "hey folks", "folks", "books", "hey books", "walks", "he walks", "havoc"]
    
    while True:
        try:
            command = voice_engine.listen()
            if not command: continue

            wake_word_detected = any(ww in command for ww in wake_words)
            
            if wake_word_detected:
                actual_command = ""
                sorted_wake = sorted(wake_words, key=len, reverse=True)
                for ww in sorted_wake:
                    if ww in command:
                        parts = command.split(ww, 1)
                        if len(parts) > 1 and parts[1].strip():
                            actual_command = parts[1].strip()
                        break
                
                if not actual_command:
                    voice_engine.speak("How can I help?")
                    actual_command = voice_engine.listen()
                
                if actual_command:
                    process_command(actual_command)
            else:
                if any(command.startswith(kw) for kw in ["open ", "close ", "type ", "write ", "right ", "white ", "ride ", "search "]):
                    logger.log(f"Direct command detected: {command}", level="INFO")
                    process_command(command)
            
            if "exit" in command or "stop vox" in command:
                voice_engine.speak("Goodbye!")
                if ui: ui.stop()
                os._exit(0)

        except Exception as e:
            logger.log(f"Voice loop error: {e}", level="ERROR")

def main():
    global ui
    logger.log("VoxCMD Background Mode Started.", level="INFO")
    
    # Initialize UI
    ui = FloatingMic()
    
    # Connect Voice Engine to UI state
    voice_engine.set_callback(lambda s: ui.set_state(s))
    
    # Start Voice loop in a separate thread
    vt = Thread(target=voice_loop, daemon=True)
    vt.start()
    
    # Start Tray in a separate thread
    tt = Thread(target=start_tray, args=(lambda: os._exit(0),), daemon=True)
    tt.start()
    
    voice_engine.speak("Vox command is active in the background.")
    
    # Start UI main loop (must be on main thread for Tkinter)
    ui.run()

if __name__ == "__main__":
    import os
    main()
