import speech_recognition as sr
import pyttsx3
import time
import threading
import queue
from voxcmd.utils.logger import logger

class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.engine = None
        self.speech_queue = queue.Queue()
        self.speech_thread = None
        self.running = True
        
        # Adjust sensitivity - Higher threshold = less sensitive to background noise
        self.recognizer.energy_threshold = 800  # Increased from 300 to reduce cross-talk
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 1.0  # Increased pause detection
        self.recognizer.phrase_threshold = 0.3  # Minimum phrase duration
        self.recognizer.non_speaking_duration = 0.5  # Silence before considering speech ended
        
        self.state_callback = None
        self._initialize_microphone()
        self._start_speech_thread()
    
    def _start_speech_thread(self):
        """Start a dedicated thread for text-to-speech"""
        def speech_worker():
            try:
                self.engine = pyttsx3.init()
                logger.log("TTS engine initialized", level="SUCCESS")
            except Exception as e:
                logger.log(f"Failed to initialize TTS: {e}", level="ERROR")
                return
            
            while self.running:
                try:
                    text = self.speech_queue.get(timeout=0.5)
                    if text is None:  # Shutdown signal
                        break
                    self.engine.say(text)
                    self.engine.runAndWait()
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.log(f"TTS error: {e}", level="ERROR")
        
        self.speech_thread = threading.Thread(target=speech_worker, daemon=True)
        self.speech_thread.start()

    def _initialize_microphone(self):
        """Initialize or reinitialize the microphone with error handling"""
        try:
            if self.microphone:
                # Clean up old microphone instance if exists
                self.microphone = None
            self.microphone = sr.Microphone()
            logger.log("Microphone initialized successfully", level="SUCCESS")
        except Exception as e:
            logger.log(f"Failed to initialize microphone: {e}", level="ERROR")
            self.microphone = None

    def set_callback(self, callback):
        self.state_callback = callback

    def _update_state(self, state):
        if self.state_callback:
            self.state_callback(state)

    def speak(self, text):
        logger.log(f"Speaking: {text}", level="INFO")
        self._update_state("processing")
        try:
            self.speech_queue.put(text, timeout=1)
            # Small delay to allow speech to start
            time.sleep(0.1)
        except queue.Full:
            logger.log("Speech queue full, skipping", level="WARNING")
        except Exception as e:
            logger.log(f"Error queuing speech: {e}", level="ERROR")
        finally:
            self._update_state("idle")

    def listen(self):
        # Check if microphone is initialized
        if not self.microphone:
            logger.log("Microphone not initialized, attempting to reinitialize...", level="WARNING")
            self._initialize_microphone()
            if not self.microphone:
                logger.log("Failed to initialize microphone", level="ERROR")
                return ""
        
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                with self.microphone as source:
                    # Longer ambient noise adjustment to better filter background voices
                    self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                    self._update_state("listening")
                    logger.log("Listening...", level="INPUT")
                    
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    self._update_state("processing")
                    
                    # Get the audio energy level to filter weak/distant voices
                    energy = self.recognizer.energy_threshold
                    
                    text = self.recognizer.recognize_google(audio)
                    
                    # Filter out very short responses (likely noise/cross-talk)
                    if len(text.strip()) < 2:
                        logger.log(f"Ignored short input: {text}", level="WARNING")
                        self._update_state("idle")
                        return ""
                    
                    logger.log(f"Detected: {text}", level="SUCCESS")
                    self._update_state("idle")
                    return text.lower()
                    
            except sr.WaitTimeoutError:
                self._update_state("idle")
                return ""
            except sr.UnknownValueError:
                self._update_state("idle")
                return ""
            except OSError as e:
                # Handle stream errors (errno -9999, -9988, etc.)
                logger.log(f"Audio stream error (attempt {retry_count + 1}/{max_retries}): {e}", level="ERROR")
                self._update_state("idle")
                retry_count += 1
                
                if retry_count < max_retries:
                    logger.log("Reinitializing microphone...", level="WARNING")
                    time.sleep(1)  # Wait before retry
                    self._initialize_microphone()
                else:
                    logger.log("Max retries reached. Microphone initialization failed.", level="ERROR")
                    return ""
            except Exception as e:
                logger.log(f"Error in speech recognition: {e}", level="ERROR")
                self._update_state("idle")
                return ""
        
        return ""
    
    def shutdown(self):
        """Cleanup method to properly shutdown the engine"""
        self.running = False
        if self.speech_queue:
            self.speech_queue.put(None)  # Signal thread to stop
        if self.speech_thread:
            self.speech_thread.join(timeout=2)

voice_engine = VoiceEngine()
