"""
VOICE SYSTEM - Speech recognition and synthesis
Wake word detection, continuous listening, TTS output
"""

import pyaudio
import wave
import numpy as np
import whisper
import threading
import queue
import time
from typing import Optional, Callable
import logging
from pathlib import Path
import subprocess
import sys

# Install pyttsx3 for TTS
try:
    import pyttsx3
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyttsx3"])
    import pyttsx3

from config import Config

logger = logging.getLogger(__name__)

class VoiceSystem:
    def __init__(self, on_speech_callback: Optional[Callable] = None):
        self.on_speech_callback = on_speech_callback
        self.whisper_model = None
        self.tts_engine = None
        self.audio = pyaudio.PyAudio()
        self.is_listening = False
        self.listen_thread = None
        self.audio_queue = queue.Queue()
        self.current_language = Config.DEFAULT_LANGUAGE
        
        self.initialize()
    
    def initialize(self):
        """Initialize voice components"""
        self._load_whisper()
        self._init_tts()
    
    def _load_whisper(self):
        """Load Whisper model for speech recognition"""
        logger.info(f"Loading Whisper model: {Config.WHISPER_MODEL}")
        self.whisper_model = whisper.load_model(
            Config.WHISPER_MODEL,
            download_root=Config.MODELS_DIR
        )
        logger.info("Whisper model loaded")
    
    def _init_tts(self):
        """Initialize text-to-speech engine"""
        self.tts_engine = pyttsx3.init()
        
        # Set voice properties
        voices = self.tts_engine.getProperty('voices')
        # Try to find a good English voice
        for voice in voices:
            if 'english' in voice.name.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break
        
        self.tts_engine.setProperty('rate', 180)  # Speed
        self.tts_engine.setProperty('volume', 0.9)  # Volume
        
        logger.info("TTS engine initialized")
    
    def start_listening(self):
        """Start continuous listening for wake word"""
        if self.is_listening:
            logger.warning("Already listening")
            return
        
        self.is_listening = True
        self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listen_thread.start()
        logger.info("Voice listening started")
    
    def stop_listening(self):
        """Stop listening"""
        self.is_listening = False
        if self.listen_thread:
            self.listen_thread.join(timeout=2)
        logger.info("Voice listening stopped")
    
    def _listen_loop(self):
        """Main listening loop"""
        stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=Config.SAMPLE_RATE,
            input=True,
            frames_per_buffer=Config.CHUNK_SIZE
        )
        
        logger.info("Listening for wake word...")
        
        frames = []
        silence_counter = 0
        recording = False
        
        while self.is_listening:
            try:
                data = stream.read(Config.CHUNK_SIZE, exception_on_overflow=False)
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                # Check volume level
                volume = np.abs(audio_data).mean()
                
                if volume > Config.SILENCE_THRESHOLD:
                    if not recording:
                        logger.debug("Speech detected, starting recording")
                        recording = True
                        frames = []
                    
                    frames.append(data)
                    silence_counter = 0
                    
                elif recording:
                    frames.append(data)
                    silence_counter += 1
                    
                    # End of speech detected
                    if silence_counter > int(Config.SILENCE_DURATION * Config.SAMPLE_RATE / Config.CHUNK_SIZE):
                        logger.debug("Silence detected, processing audio")
                        recording = False
                        silence_counter = 0
                        
                        # Process the recorded audio
                        if len(frames) > 10:  # Minimum audio length
                            self._process_audio(frames)
                        
                        frames = []
            
            except Exception as e:
                logger.error(f"Error in listen loop: {e}")
                time.sleep(0.1)
        
        stream.stop_stream()
        stream.close()
    
    def _process_audio(self, frames: list):
        """Process recorded audio frames"""
        # Convert frames to audio file
        temp_file = Config.CACHE_DIR / f"audio_{int(time.time())}.wav"
        
        wf = wave.open(str(temp_file), 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
        wf.setframerate(Config.SAMPLE_RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        # Transcribe with Whisper
        try:
            result = self.whisper_model.transcribe(
                str(temp_file),
                language=self.current_language,
                fp16=False  # Use FP32 for CPU compatibility
            )
            
            text = result['text'].strip().lower()
            logger.info(f"Transcribed: {text}")
            
            # Check for wake word
            wake_word_detected = any(
                wake_word in text
                for wake_word in Config.WAKE_WORDS
            )
            
            if wake_word_detected:
                # Remove wake word from text
                for wake_word in Config.WAKE_WORDS:
                    text = text.replace(wake_word, '').strip()
                
                logger.info(f"Wake word detected! Command: {text}")
                
                # Call callback if provided
                if self.on_speech_callback and text:
                    threading.Thread(
                        target=self.on_speech_callback,
                        args=(text,),
                        daemon=True
                    ).start()
        
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
        
        finally:
            # Clean up temp file
            try:
                temp_file.unlink()
            except:
                pass
    
    def speak(self, text: str, blocking: bool = False):
        """Convert text to speech"""
        try:
            logger.info(f"Speaking: {text[:50]}...")
            
            if blocking:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            else:
                # Non-blocking speech
                def _speak():
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                
                threading.Thread(target=_speak, daemon=True).start()
        
        except Exception as e:
            logger.error(f"Error in TTS: {e}")
    
    def listen_once(self, timeout: int = 10) -> Optional[str]:
        """Listen for a single command (blocking)"""
        logger.info(f"Listening for command (timeout: {timeout}s)...")
        
        stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=Config.SAMPLE_RATE,
            input=True,
            frames_per_buffer=Config.CHUNK_SIZE
        )
        
        frames = []
        silence_counter = 0
        recording = False
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                data = stream.read(Config.CHUNK_SIZE, exception_on_overflow=False)
                audio_data = np.frombuffer(data, dtype=np.int16)
                volume = np.abs(audio_data).mean()
                
                if volume > Config.SILENCE_THRESHOLD:
                    if not recording:
                        recording = True
                        frames = []
                    frames.append(data)
                    silence_counter = 0
                    
                elif recording:
                    frames.append(data)
                    silence_counter += 1
                    
                    if silence_counter > int(Config.SILENCE_DURATION * Config.SAMPLE_RATE / Config.CHUNK_SIZE):
                        break
            
            except Exception as e:
                logger.error(f"Error recording: {e}")
                break
        
        stream.stop_stream()
        stream.close()
        
        if not frames:
            return None
        
        # Save and transcribe
        temp_file = Config.CACHE_DIR / f"command_{int(time.time())}.wav"
        
        wf = wave.open(str(temp_file), 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
        wf.setframerate(Config.SAMPLE_RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        try:
            result = self.whisper_model.transcribe(
                str(temp_file),
                language=self.current_language,
                fp16=False
            )
            text = result['text'].strip()
            logger.info(f"Command: {text}")
            return text
        
        except Exception as e:
            logger.error(f"Error transcribing command: {e}")
            return None
        
        finally:
            try:
                temp_file.unlink()
            except:
                pass
    
    def set_language(self, language: str):
        """Set speech recognition language"""
        if language in Config.SUPPORTED_LANGUAGES:
            self.current_language = language
            logger.info(f"Language set to: {language}")
        else:
            logger.warning(f"Unsupported language: {language}")
    
    def get_available_devices(self):
        """List available audio input devices"""
        devices = []
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels']
                })
        return devices
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_listening()
        if self.tts_engine:
            self.tts_engine.stop()
        self.audio.terminate()
