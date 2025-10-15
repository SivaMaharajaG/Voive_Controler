# enroll_gui.py - GUI for enrollment, playback, training, and management
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sounddevice as sd
import wavio
import librosa
import numpy as np
from sklearn import svm
from sklearn.preprocessing import StandardScaler
from joblib import dump
from config import VOICE_DB_DIR, VOICE_CLF_PATH, VOICE_SCALER_PATH, SAMPLE_RATE, SAMPLE_RATE as SR

os.makedirs(VOICE_DB_DIR, exist_ok=True)
SAMPLE_DURATION = 4

def record_sample(username):
    count = len([f for f in os.listdir(VOICE_DB_DIR) if f.startswith(username + '_')])
    filename = os.path.join(VOICE_DB_DIR, f"{username}_{count+1}.wav")
    messagebox.showinfo('Recording', f'Recording sample for {username}. Speak now!')
    data = sd.rec(int(SAMPLE_DURATION * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()
    wavio.write(filename, data, SAMPLE_RATE, sampwidth=2)
    messagebox.showinfo('Saved', f'Saved sample: {filename}')

def extract_features(file_path):
    y, sr = librosa.load(file_path, sr=SAMPLE_RATE)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    return np.mean(mfcc.T, axis=0)

def train_model():
    try:
        X,y=[],[]
        for file in os.listdir(VOICE_DB_DIR):
            if file.endswith('.wav'):
                path=os.path.join(VOICE_DB_DIR,file)
                user = file.split('_')[0]
                feat = extract_features(path)
                X.append(feat); y.append(user)
        if not X:
            messagebox.showerror('Error','No samples found. Record samples first.')
            return
        scaler = StandardScaler(); Xs = scaler.fit_transform(X)
        clf = svm.SVC(probability=True); clf.fit(Xs,y)
        dump(clf, VOICE_CLF_PATH); dump(scaler, VOICE_SCALER_PATH)
        messagebox.showinfo('Done','Training complete.')
    except Exception as e:
        import traceback; traceback.print_exc(); messagebox.showerror('Error',str(e))

def get_users():
    users=set()
    for f in os.listdir(VOICE_DB_DIR):
        if f.endswith('.wav') and '_' in f:
            users.add(f.split('_')[0])
    return sorted(list(users))

def refresh_user_list():
    user_listbox.delete(0,tk.END)
    for u in get_users():
        user_listbox.insert(tk.END,u)
    refresh_samples()

def refresh_samples(event=None):
    sample_listbox.delete(0,tk.END)
    sel = user_listbox.curselection()
    if not sel:
        return
    user = user_listbox.get(sel[0])
    samples = sorted([f for f in os.listdir(VOICE_DB_DIR) if f.startswith(user + '_') and f.endswith('.wav')])
    for s in samples:
        sample_listbox.insert(tk.END,s)

def play_sample(event=None):
    sel = sample_listbox.curselection()
    if not sel:
        messagebox.showwarning('Warning','Select a sample first.')
        return
    fn = sample_listbox.get(sel[0]); path = os.path.join(VOICE_DB_DIR,fn)
    try:
        w = wavio.read(path)
        sd.play(w.data, w.rate); sd.wait()
    except Exception as e:
        messagebox.showerror('Play Error',str(e))

def delete_user():
    sel = user_listbox.curselection()
    if not sel:
        messagebox.showwarning('Warning','Select a user first.')
        return
    user = user_listbox.get(sel[0])
    if not messagebox.askyesno('Confirm',f'Delete all samples for {user}?'):
        return
    for f in os.listdir(VOICE_DB_DIR):
        if f.startswith(user + '_'):
            os.remove(os.path.join(VOICE_DB_DIR,f))
    refresh_user_list()

def rerecord_user():
    sel = user_listbox.curselection()
    if not sel:
        messagebox.showwarning('Warning','Select a user first.')
        return
    user = user_listbox.get(sel[0]); record_sample(user); refresh_user_list()

def build_gui():
    global user_listbox, sample_listbox
    root = tk.Tk(); root.title('Voice Enrollment'); root.geometry('520x380')
    nb = ttk.Notebook(root); nb.pack(fill='both',expand=True,padx=6,pady=6)
    t1 = ttk.Frame(nb); nb.add(t1,text='Enroll')
    tk.Label(t1, text='Voice Enrollment', font=('Arial',14,'bold')).pack(pady=8)
    tk.Button(t1, text='Enroll New User', command=lambda: enroll_prompt()).pack(pady=6)
    tk.Button(t1, text='Train Voice Model', command=train_model).pack(pady=6)
    def enroll_prompt():
        name = simpledialog.askstring('Enroll','Enter username:')
        if name: record_sample(name); refresh_user_list()
    t2 = ttk.Frame(nb); nb.add(t2, text='Manage')
    tk.Label(t2, text='Users', font=('Arial',12,'bold')).pack()
    user_listbox = tk.Listbox(t2,width=20,height=12); user_listbox.pack(side='left',padx=6); user_listbox.bind('<<ListboxSelect>>', refresh_samples)
    sample_listbox = tk.Listbox(t2,width=35,height=12); sample_listbox.pack(side='left',padx=6); sample_listbox.bind('<Double-Button-1>', play_sample)
    btnf = tk.Frame(t2); btnf.pack(pady=8)
    tk.Button(btnf, text='Play Sample', command=play_sample).grid(row=0,column=0,padx=6)
    tk.Button(btnf, text='Re-record', command=rerecord_user).grid(row=0,column=1,padx=6)
    tk.Button(btnf, text='Delete User', command=delete_user).grid(row=0,column=2,padx=6)
    tk.Button(btnf, text='Refresh', command=refresh_user_list).grid(row=0,column=3,padx=6)
    refresh_user_list()
    root.mainloop()
if __name__=='__main__':
    build_gui()
