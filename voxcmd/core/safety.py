import os
from voxcmd.utils.logger import logger

class SafetyLayer:
    def __init__(self):
        self.blocked_keywords = ["shutdown", "restart", "format", "del /s", "rm -rf"]
        self.whitelist = ["open", "close", "mute", "unmute", "increase", "decrease", "type", "write", "tell", "ask", "joke", "poem", "right", "ride", "white", "search"]

    def is_safe(self, command):
        command_lower = command.lower()
        
        # Check for blocked keywords
        for keyword in self.blocked_keywords:
            if keyword in command_lower:
                logger.log(f"Command blocked for safety: {command}", level="WARNING")
                return False
        
        # Check if first word is in whitelist
        first_word = command_lower.split()[0] if command_lower.split() else ""
        if first_word in self.whitelist:
            return True
            
        return False

    def confirm_action(self, action_name):
        # In a real app, this might wait for a voice "Yes"
        # For MVP, we'll just log it or handle it in the main loop
        logger.log(f"Requiring confirmation for: {action_name}", level="INFO")
        return True # Default to true for now, can implement voice confirmation later

safety = SafetyLayer()
