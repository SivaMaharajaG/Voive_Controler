# hotword.py - Vosk hotword detector with safe fallback
import os
import queue
import threading
import json
import sounddevice as sd
from config import VOSK_MODEL_PATH, HOTWORD

class HotwordDetector:
    def __init__(self, model_path=VOSK_MODEL_PATH, samplerate=16000):
        self.model_path = model_path
        self.samplerate = samplerate
        self._available = False
        self._q = queue.Queue()
        self._stop = threading.Event()
        try:
            from vosk import Model, KaldiRecognizer
            if os.path.exists(self.model_path):
                self._model = Model(self.model_path)
                self._rec = KaldiRecognizer(self._model, self.samplerate)
                self._available = True
            else:
                print(f"[hotword] Vosk model not found at {self.model_path}; hotword disabled.")
        except Exception as e:
            print("[hotword] Vosk not available:", e)
            self._available = False

    def start(self):
        if not self._available:
            return
        def callback(indata, frames, time_info, status):
            if self._stop.is_set():
                raise sd.CallbackStop
            try:
                if self._rec.AcceptWaveform(indata):
                    res = json.loads(self._rec.Result())
                    txt = res.get("text","").lower()
                    if HOTWORD in txt:
                        self._q.put(True)
            except Exception:
                pass

        self._stream = sd.RawInputStream(samplerate=self.samplerate, blocksize=8000,
                                         dtype='int16', channels=1, callback=callback)
        self._stream.start()

    def listen_for_hotword(self, timeout=None):
        """Blocks until hotword detected or timeout (seconds). Returns True if detected, False otherwise."""
        if not self._available:
            return False
        try:
            return self._q.get(timeout=timeout) is True
        except Exception:
            return False

    def stop(self):
        self._stop.set()
        try:
            if hasattr(self, '_stream'):
                self._stream.stop()
                self._stream.close()
        except Exception:
            pass
