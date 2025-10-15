# parser.py - converts natural language to actions. Optional OpenAI usage.
import json
from config import OPENAI_API_KEY
USE_OPENAI = bool(OPENAI_API_KEY)
if USE_OPENAI:
    import openai
    openai.api_key = OPENAI_API_KEY

def simple_parse(text):
    # Very small rule-based parser returning list of actions
    text = text.lower()
    actions = []
    parts = [p.strip() for p in text.replace(';',',').split(',') if p.strip()]
    for p in parts:
        if p.startswith('open '):
            actions.append({'action':'open','target':p[5:].strip()})
        elif 'search for' in p:
            q = p.split('search for',1)[1].strip()
            actions.append({'action':'open','target':'chrome'})
            actions.append({'action':'search','target':q})
        elif p.startswith('type '):
            actions.append({'action':'type','target':p[5:].strip()})
        elif 'shutdown' in p:
            actions.append({'action':'shutdown','target':''})
        elif 'restart' in p:
            actions.append({'action':'restart','target':''})
        else:
            actions.append({'action':'unknown','target':p})
    return actions

def parse(text):
    if not USE_OPENAI:
        return simple_parse(text)
    # Use OpenAI to parse into JSON actions
    prompt = f"""Parse this user command into a JSON array of actions.\nCommand: {text}\n"""
    try:
        resp = openai.Completion.create(
            engine='text-davinci-003',
            prompt=prompt,
            temperature=0,
            max_tokens=300
        )
        raw = resp['choices'][0]['text']
        start = raw.find('[')
        end = raw.rfind(']')
        if start!=-1 and end!=-1:
            return json.loads(raw[start:end+1])
    except Exception as e:
        print('[parser] OpenAI parse failed:', e)
    return simple_parse(text)
