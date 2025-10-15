# executor.py - executes actions and provides TTS feedback
import subprocess
import os
import time
import pyautogui
import webbrowser
import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 160)

APPS = {
    'notepad':'notepad',
    'calculator':'calc.exe',
    'chrome': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    'explorer':'explorer'
}

def speak(text, block=True):
    print('[Assistant]', text)
    engine.say(text)
    if block:
        engine.runAndWait()
    else:
        try:
            engine.startLoop(False)
        except Exception:
            pass

def open_app(name):
    key = name.lower()
    path = APPS.get(key)
    try:
        if path:
            subprocess.Popen(path, shell=isinstance(path, str))
        else:
            subprocess.Popen(f'start {name}', shell=True)
        return True, f'Opened {name}'
    except Exception as e:
        return False, str(e)

def perform_search(query):
    chrome = APPS.get('chrome')
    url = f'https://www.google.com/search?q={query.replace(" ", "+")}'
    try:
        if chrome and os.path.exists(chrome):
            subprocess.Popen([chrome, url])
        else:
            webbrowser.open(url)
        return True, f'Searched for {query}'
    except Exception as e:
        return False, str(e)

def execute_actions(actions):
    for act in actions:
        action = act.get('action')
        target = act.get('target','')
        extra = act.get('extra','')
        speak(f'Executing {action} {target}', block=False)
        success=False; msg=''
        if action=='open':
            success,msg = open_app(target)
        elif action=='search':
            success,msg = perform_search(target)
        elif action=='type':
            pyautogui.write(target, interval=0.05); success,msg=True,'Typed'
        elif action=='click':
            pyautogui.click(); success,msg=True,'Clicked'
        elif action=='shutdown':
            os.system('shutdown /s /t 5'); success,msg=True,'Shutting down'
        elif action=='restart':
            os.system('shutdown /r /t 5'); success,msg=True,'Restarting'
        else:
            success,msg=False,'Unknown action'
        if success:
            speak(msg, block=False)
        else:
            speak('Error: '+str(msg), block=False)
        time.sleep(0.6)
