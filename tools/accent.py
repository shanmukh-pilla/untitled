"""The voice of the company: Indian English. Used by voice.py (video) and tour.py (guided presentation)"""
import re
import numpy as np
VOICE = {'hf_alpha': .6, 'bf_emma': .4}  # an Indian voice with a little of a British one. Men: hm_omega .55 + bm_george .45
def indian(p):
    """British sounds to Indian English: tapped r, d and t made with a curled tongue, one sound for v and w, plain long vowels"""
    p = p.replace('ɐ aɪn', 'ˌAI n').replace('ɐ aɪ', 'ˌAI')  # the two letters stay clear
    for a, b in [('ɹ', 'ɾ'), ('θ', 'tʰ'), ('ð', 'd'), ('əʊ', 'oː'), ('oʊ', 'oː'), ('eɪ', 'eː'), ('v', 'ʋ')]: p = p.replace(a, b)
    p = re.sub(r'(?<!k)w', 'ʋ', p)  # but quote and question keep their w
    return re.sub(r'(?<!t)t(?![ʃʰ])', 'ʈ', p).replace('AI', 'eɪ ˈaɪ')
def speaker(k, model):
    all_voices = np.load(model + '/v.bin'); voice = sum(all_voices[n] * x for n, x in VOICE.items()).astype(np.float32)
    return lambda text, speed: k.create(indian(k.tokenizer.phonemize(text, 'en-gb')), voice=voice, speed=speed, is_phonemes=True)
