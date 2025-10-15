# voice_train.py - CLI enroll & train tool
import os, sys, time
import sounddevice as sd
import wavio
import librosa
import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
import joblib
from config import VOICE_DB_DIR, SAMPLE_RATE

os.makedirs(VOICE_DB_DIR, exist_ok=True)

DURATION = 4

def record_sample(username, idx, duration=DURATION, sr=SAMPLE_RATE):
    fn = os.path.join(VOICE_DB_DIR, f"{username}_{idx}.wav")
    print('Recording to', fn)
    time.sleep(1)
    rec = sd.rec(int(duration*sr), samplerate=sr, channels=1, dtype='int16')
    sd.wait()
    wavio.write(fn, rec, sr, sampwidth=2)
    print('Saved', fn)

def extract_features(fp, sr=SAMPLE_RATE, n_mfcc=20):
    y, sr = librosa.load(fp, sr=sr)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
    return np.mean(mfcc.T, axis=0)

def train_model(out_clf='voice_clf.joblib', out_scaler='voice_scaler.joblib'):
    X=[]; y=[]
    for f in os.listdir(VOICE_DB_DIR):
        if f.endswith('.wav'):
            fp=os.path.join(VOICE_DB_DIR,f)
            try:
                feat = extract_features(fp)
                X.append(feat); y.append(f.split('_')[0])
            except Exception as e:
                print('Skip',fp,'error',e)
    if not X:
        print('No samples found.')
        return
    X = np.vstack(X)
    scaler = StandardScaler(); Xs = scaler.fit_transform(X)
    clf = SVC(probability=True); clf.fit(Xs,y)
    joblib.dump(clf, out_clf); joblib.dump(scaler, out_scaler)
    print('Training saved',out_clf, out_scaler)

def enroll_cli(username, n=6):
    for i in range(1,n+1):
        record_sample(username, i)

if __name__=='__main__':
    if len(sys.argv)<2:
        print('Usage: enroll <name> | train')
        sys.exit(0)
    cmd=sys.argv[1].lower()
    if cmd=='enroll' and len(sys.argv)==3:
        enroll_cli(sys.argv[2])
    elif cmd=='train':
        train_model()
    else:
        print('Invalid args')
