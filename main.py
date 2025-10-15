# main.py - runtime assistant
import os, time, tempfile
from hotword import HotwordDetector
from biometric import VoiceBiometricVerifier
from parser import parse
from executor import execute_actions, speak
from config import SAMPLE_RATE, VERIF_DURATION, CMD_DURATION, VOSK_MODEL_PATH
import sounddevice as sd
import wavio

def record_wav(duration, out_path):
    data = sd.rec(int(duration * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()
    wavio.write(out_path, data, SAMPLE_RATE, sampwidth=2)
    return out_path

def transcribe_with_vosk(wav_path, model_path=VOSK_MODEL_PATH):
    try:
        import vosk,json
        model = vosk.Model(model_path)
        rec = vosk.KaldiRecognizer(model, SAMPLE_RATE)
        with open(wav_path,'rb') as f:
            rec.AcceptWaveform(f.read())
        res = json.loads(rec.FinalResult())
        return res.get('text','')
    except Exception as e:
        print('[main] Vosk transcribe error:', e)
        return ''

def main():
    hot = HotwordDetector()
    hot.start()
    bio = VoiceBiometricVerifier()
    speak('Assistant started. Say the hotword or press Enter to use manual mode.')
    try:
        while True:
            detected = False
            try:
                detected = hot.listen_for_hotword(timeout=0.1)
            except Exception:
                detected = False
            if not detected:
                # manual mode
                input('Press Enter to give a command (manual mode) or wait for hotword...')
            # verification
            tmp_ver = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            record_wav(VERIF_DURATION, tmp_ver.name)
            ok,user,score = bio.verify(tmp_ver.name)
            if not ok:
                speak('Verification failed. Access denied.')
                continue
            speak(f'Verified as {user}. Listening for command.')
            tmp_cmd = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            record_wav(CMD_DURATION, tmp_cmd.name)
            text = transcribe_with_vosk(tmp_cmd.name)
            if not text:
                text = input('Type the command: ')
            speak(f'I heard: {text}. Confirm? (yes/no)')
            ans = input().lower()
            if 'yes' not in ans:
                speak('Cancelled.')
                continue
            actions = parse(text)
            execute_actions(actions)
    except KeyboardInterrupt:
        speak('Assistant stopped.')
        hot.stop()
        print('Exiting...')
if __name__=='__main__':
    main()
