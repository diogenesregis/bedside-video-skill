# -*- coding: utf-8 -*-
"""Transcricao com tempo de cada palavra (Whisper local, gratis). Rodar com um Python que tenha mlx_whisper (Mac)
ou faster_whisper (Windows/Linux). Neste Mac: ~/Developer/whisper-venv/bin/python
Uso:
  transcreve.py                 -> transcreve o VIDEO do projeto: verify/whisper.json e verify/palavras.txt (palavras numeradas)
  transcreve.py --compara F.mp4 -> transcreve o video final e compara palavra a palavra com o original (revisao obrigatoria)"""
import json, os, re, sys, subprocess, unicodedata, difflib
import numpy as np
SRCDIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRCDIR)
E = os.path.dirname(SRCDIR); BASE = os.path.dirname(E)

def whisper(path, palavras=True):
    # O som vai pro Whisper como array (ffmpeg -> float32, 16 kHz, mono), nao como arquivo: o faster-whisper 1.2.1
    # nao abre arquivo com o PyAV 19 ("TypeError: open() got an unexpected keyword argument 'metadata_errors'").
    som = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                       capture_output=True, check=True).stdout, np.float32).copy()
    try:
        import mlx_whisper as mw
        r = mw.transcribe(som, language='pt', path_or_hf_repo='mlx-community/whisper-large-v3-mlx', word_timestamps=palavras, condition_on_previous_text=False)
    except ImportError:
        from faster_whisper import WhisperModel
        m = WhisperModel('large-v3', compute_type='int8')
        segs, _ = m.transcribe(som, language='pt', word_timestamps=palavras, condition_on_previous_text=False)
        r = dict(text='', segments=[])
        for s in segs:
            r['segments'].append(dict(start=s.start, end=s.end, text=s.text, words=[dict(word=w.word, start=w.start, end=w.end) for w in (s.words or [])]))
            r['text'] += s.text
    return r
def norm(s):
    return [re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if unicodedata.category(c) != 'Mn')) for w in s.split()]

if __name__ == '__main__':
    os.makedirs(f'{E}/verify', exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == '--compara':
        ori = json.load(open(f'{E}/verify/whisper.json'))
        fin = whisper(sys.argv[2], palavras=False)['text'].strip()
        a = [w for w in norm(' '.join(s['text'] for s in ori['segments'])) if w]; b = [w for w in norm(fin) if w]
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        print(fin); print('\nsemelhanca com o original: %.4f' % sm.ratio())
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != 'equal': print('  DIFERENCA', tag, a[i1:i2], '->', b[j1:j2])
        print('Toda diferenca: transcreva o MESMO trecho do original sozinho. Se o original tambem sai assim, e a fala dele; se nao, o corte comeu som.')
        sys.exit(0)
    import projeto as PJ
    r = whisper(f'{BASE}/{PJ.VIDEO}')
    json.dump(r, open(f'{E}/verify/whisper.json', 'w'), ensure_ascii=False)
    pal = [(w['word'].strip(), w['start'], w['end']) for s in r['segments'] for w in s['words']]
    with open(f'{E}/verify/palavras.txt', 'w') as f:
        for i, (w, a, b) in enumerate(pal): f.write('%d\t%s\t%.2f\t%.2f\n' % (i, w, a, b))
    for s in r['segments']: print('[%5.2f-%5.2f] %s' % (s['start'], s['end'], s['text'].strip()))
    print('\n%d palavras -> verify/palavras.txt (use esses indices no projeto.py)' % len(pal))
