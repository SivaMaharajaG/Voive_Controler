# biometric.py - voice biometric verifier (MFCC + SVM)
import os
import numpy as np
import librosa
from joblib import load
from config import VOICE_CLF_PATH, VOICE_SCALER_PATH, SAMPLE_RATE, VERIF_THRESHOLD

class VoiceBiometricVerifier:
    def __init__(self, clf_path=VOICE_CLF_PATH, scaler_path=VOICE_SCALER_PATH):
        self.available = False
        try:
            if os.path.exists(clf_path) and os.path.exists(scaler_path):
                self.clf = load(clf_path)
                self.scaler = load(scaler_path)
                self.available = True
            else:
                print('[biometric] Model files not found; biometric verification disabled.')
        except Exception as e:
            print('[biometric] Failed to load models:', e)
            self.available = False

    def extract_mfcc(self, wav_path, sr=SAMPLE_RATE, n_mfcc=20):
        y, sr = librosa.load(wav_path, sr=sr)
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
        return np.mean(mfcc.T, axis=0)

    def verify(self, wav_path):
        """Returns (ok:bool, user:str or None, score:float)"""
        if not self.available:
            return False, None, 0.0
        try:
            feat = self.extract_mfcc(wav_path)
            Xs = self.scaler.transform([feat])
            probs = self.clf.predict_proba(Xs)[0]
            idx = int(probs.argmax())
            score = float(probs[idx])
            user = str(self.clf.classes_[idx])
            return (score >= VERIF_THRESHOLD), user, score
        except Exception as e:
            print('[biometric] verification error:', e)
            return False, None, 0.0
