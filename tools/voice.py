"""Records the voice of the company video from tools/story.txt. python voice.py <folder with k.onnx and v.bin (Kokoro voice model)> [part of] [parts], or: voice.py list, after recording in parts
Only sentences whose text changed are recorded again. For another voice, change accent.py and delete tools/film.json. Lengths are kept in tools/film.json: [name, silence before, text, seconds]"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from accent import speaker
here = os.path.dirname(os.path.abspath(__file__)); out = here + '/audio/'; model = sys.argv[1]; part, parts = (int(x) for x in (sys.argv[2:4] or [0, 1])); only = model == 'list'
lines = [[y.strip() for y in x.split('|')] for x in open(here + '/story.txt', encoding='utf-8') if x.strip() and x[0] != '#']
old = {x[0]: x for x in json.load(open(here + '/film.json'))} if os.path.exists(here + '/film.json') else {}
todo = [x for x in lines if not (len(old.get(x[0], [])) == 4 and old[x[0]][2] == x[2] and os.path.exists(out + x[0] + '.mp3'))][part::parts] if not only else []
if todo: k = Kokoro(model + '/k.onnx', model + '/v.bin'); speak = speaker(k, model)
for name, _, text in todo:
    say = text.replace('AI', 'A I').replace('HomeCanvas', 'Home Canvas').replace('3D', 'three D').replace('’', "'")
    a, sr = speak(say, 1.04); on = np.nonzero(np.abs(a) > np.abs(a).max() * .012)[0]; a = a[max(0, on[0] - 700):on[-1] + 2400]; a = a / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)) * .11; a = np.tanh(a * 1.1); wav = f'/tmp/film-{name}.wav'; sf.write(wav, a, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', 'highpass=f=70,aecho=0.9:0.5:38|61:0.05|0.03', '-ar', '44100', '-ac', '1', '-b:a', '96k', out + name + '.mp3'], check=True); print(name, round(len(a) / sr, 2), flush=True)
if part == 0 and parts == 1:
    def size(n): return round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out + n + '.mp3'])), 2)
    json.dump([[n, float(g), t, size(n)] for n, g, t in lines], open(here + '/film.json', 'w'), indent=0, ensure_ascii=False)
    print(sum(float(g) for _, g, _ in lines) + sum(size(n) for n, *_ in lines))
