"""Records everything the games say with Kokoro, an open voice model (Apache 2.0), so the TV plays finished recordings instead of its own voice.

  python studio/voice.py record <part> <parts>   makes the recordings that are missing (run several parts at once)
  python studio/voice.py pack                    joins them into voice/<pack>.bin with the list voice/list.json

The sentences come from lines() in app/lessons.js and app/making.js. The model lives in ~/.cache/kokoro, and the recordings are kept there in clips/, one file for each sentence.
A pack is many small Ogg Opus files one after another; list.json gives pack, start, size and length in milliseconds for each."""
import sys, os, json, subprocess, hashlib, io
import numpy as np, soundfile as sf
HOME = os.path.expanduser('~/.cache/kokoro/'); CLIPS = HOME + 'clips/'; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICES = {None: 'bf_emma', 0: 'bf_emma', 1: 'bm_fable'}
NAMES = dict(zip('abcdefghijklmnopqrstuvwxyz', 'ˈeɪ|bˈiː|sˈiː|dˈiː|ˈiː|ˈɛf|dʒˈiː|ˈeɪtʃ|ˈaɪ|dʒˈeɪ|kˈeɪ|ˈɛl|ˈɛm|ˈɛn|ˈəʊ|pˈiː|kjˈuː|ˈɑː|ˈɛs|tˈiː|jˈuː|vˈiː|dˈʌbəljˌuː|ˈɛks|wˈaɪ|zˈɛd'.split('|')))
JS = "global.window={};for(const f of ['words','lessons','making','games'])new Function(require('fs').readFileSync('app/'+f+'.js','utf8'))();const L=window.VelaLessons;console.log(JSON.stringify(L.lines(window.VelaWords,window.VelaGames.LIST).map(l=>[L.norm(l[1]),...l])))"

def lines(): return json.loads(subprocess.run(['node', '-e', JS], cwd=ROOT, capture_output=True, text=True, encoding='utf-8', check=True).stdout)
def file(text, ph, v): return CLIPS + hashlib.sha1(f'{VOICES[v]}|{ph or ""}|{text}'.encode()).hexdigest()[:16] + '.flac'

def tidy(a, r, soft):
    e = np.convolve(np.abs(a), np.ones(240) / 240, 'same'); on = np.where(e > max(.004, e.max() * .02))[0]
    if len(on): a = a[max(0, on[0] - int(.02 * r)):on[-1] + int(.07 * r)]
    loud = np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) if (np.abs(a) > .01).any() else 1
    a = a * min((.07 if soft else .11) / loud, .93 / (np.abs(a).max() or 1)); n = int(.006 * r); a[:n] *= np.linspace(0, 1, n); n = int(.03 * r); a[-n:] *= np.linspace(1, 0, n); return a

def record(part, parts):
    import onnxruntime as rt
    from kokoro_onnx import Kokoro
    o = rt.SessionOptions(); o.intra_op_num_threads = 2; k = Kokoro.from_session(rt.InferenceSession(HOME + 'kokoro-v1.0.onnx', o, providers=['CPUExecutionProvider']), HOME + 'voices-v1.0.bin'); os.makedirs(CLIPS, exist_ok=True)
    todo = [l for i, l in enumerate(lines()) if i % parts == part]; made = 0
    for key, pack, text, ph, v in todo:
        f = file(text, ph, v)
        if os.path.exists(f): continue
        say, isph, speed = text, False, .94 if v == 1 else .9
        if ph: say, isph, speed = ph, True, .8
        elif text.startswith('letter '): say, isph = NAMES[text[7]] + '.', True
        elif text[1:8] == ' is for' or text.startswith('X is at'): say, isph = NAMES[text[0].lower()] + ' ' + k.tokenizer.phonemize(text[2:], 'en-gb'), True
        a, r = k.create(say, voice=VOICES[v], speed=speed, lang='en-gb', is_phonemes=isph); sf.write(f + '.tmp', tidy(np.array(a), r, bool(ph)), r, format='FLAC'); os.replace(f + '.tmp', f); made += 1
    print(part, 'made', made)

def pack():
    out = os.path.join(ROOT, 'voice'); os.makedirs(out, exist_ok=True); data, index = {}, {}
    for key, p, text, ph, v in lines():
        a, r = sf.read(file(text, ph, v)); b = io.BytesIO(); sf.write(b, a, r, format='OGG', subtype='OPUS', compression_level=.915); b = b.getvalue(); d = data.setdefault(p, bytearray()); index.setdefault(p, {})[key] = [len(d), len(b), round(len(a) / r * 1000)]; d.extend(b)
    sys.path.insert(0, os.path.join(ROOT, 'studio')); import music
    def add(p, key, a, q): b = io.BytesIO(); sf.write(b, a, music.R, format='OGG', subtype='OPUS', compression_level=q); b = b.getvalue(); d = data.setdefault(p, bytearray()); index.setdefault(p, {})[key] = [len(d), len(b), round(len(a) / music.R * 1000)]; d.extend(b)
    for k, a in music.clips().items(): add('fx', k, a, .86)
    for k, a in music.tunes().items(): add(k, k, a, .82)
    for p, d in data.items(): open(os.path.join(out, p + '.bin'), 'wb').write(d); print(p, len(index[p]), round(len(d) / 1e6, 2), 'MB', round(sum(x[2] for x in index[p].values()) / 6e4, 1), 'min')
    old = os.path.join(out, 'list.json'); index.update({p: x for p, x in (json.load(open(old, encoding='utf-8')) if os.path.exists(old) else {}).items() if p == 'bible'})  # made by studio/film/pack.py
    json.dump(index, open(os.path.join(out, 'list.json'), 'w'), separators=(',', ':'))

if __name__ == '__main__': pack() if sys.argv[1] == 'pack' else record(int(sys.argv[2]), int(sys.argv[3]))
