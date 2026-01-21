import os
import google.generativeai as genai
from voxcmd.utils.logger import logger

class AIEngine:
    def __init__(self):
        # Use the key provided by the user or from environment
        self.api_key = os.getenv("GEMINI_API_KEY") or "AIzaSyAcM1pzcnkBdqGF6ME3er2nDKgPv00C580"
        
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.chat = self.model.start_chat(history=[])
                logger.log("Gemini AI Engine Initialized with Chat History.", level="SUCCESS")
            except Exception as e:
                logger.log(f"Failed to initialize Gemini: {e}", level="ERROR")
                self.model = None
        else:
            logger.log("AI API Key not found. AI features will be limited.", level="WARNING")
            self.model = None

    def generate_typing_content(self, prompt):
        if not self.chat:
            return f"AI not configured. You said: {prompt}"
        
        try:
            logger.log(f"Consulting AI: {prompt}", level="INFO")
            response = self.chat.send_message(prompt)
            # Return full text for typing and let callers
            # decide how much to speak aloud.
            text = response.text.strip()
            return text
        except Exception as e:
            logger.log(f"AI generation failed: {e}", level="ERROR")
            return "Sorry, I couldn't generate a response."

ai_engine = AIEngine()
