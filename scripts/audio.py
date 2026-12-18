# -*- coding: utf-8 -*-
"""Motor de som da BedSide: so a voz dele (sem trilha, a edicao e "humanizada"), nos mesmos cortes do monta.py
(fade de 30 ms em cada corte), filtro leve (passa-alta, redutor de ruido, compressor) e os efeitos de CapCut do banco gratis
do Magnific: clique (3087) em cada print, swoosh (3211) curto e baixo DEPOIS das palavras, bipe de monitor na cartela.
Efeitos bem abaixo da voz e nunca em cima de palavra. Final -14 LUFS / pico -1 dBTP.
Uso: audio.py <saida.wav> [video_sem_audio.mp4 final.mp4]   (com os 3 argumentos ja junta som e imagem)"""
import json, os, re, subprocess, sys
import numpy as np
SRCDIR = os.path.dirname(os.path.abspath(__file__))
E = os.path.dirname(SRCDIR); BASE = os.path.dirname(E)
SR = 48000
L = json.load(open(f'{E}/verify/linha.json'))
VIDEO = f"{BASE}/{L['VIDEO']}"
N = int(round(L['DUR'] * SR))
def le(path, ch=1):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def filtro(x, af):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', af, '-f', 'f32le', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, x.shape[1]).copy()
def lufs(x):
    p = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', p.stderr.decode())[-1])
db = lambda g: 10 ** (g / 20)
def poe(bus, x, t, g):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    j = min(len(bus), i + len(x))
    if j > i: bus[i:j] += x[:j - i] * db(g)
def efeito(bus, nome, t, g, ini=0.0, fim=None, pico=0.0):
    x = le(f'{E}/sfx/{nome}.mp3', 2)
    x = x[int(ini * SR):int(fim * SR) if fim else None]; x = x / (np.abs(x).max() + 1e-9) * db(-1)
    f = int(0.003 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f * 8:] *= np.linspace(1, 0, f * 8)[:, None]
    poe(bus, x, t - (pico - ini), g)

if __name__ == '__main__':
    saida = sys.argv[1]
    bruto = le(VIDEO, 1)
    voz = np.zeros((N, 1), np.float32); f = int(0.03 * SR)
    for (a, b), o in zip(L['SEG'], L['OUTI']):
        s = bruto[int(round(a * SR)):int(round(b * SR))].copy()
        s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]
        i = int(round(o * SR)); voz[i:i + len(s)] += s[:N - i]
    voz = filtro(voz, 'highpass=f=80,afftdn=nr=10:nf=-52,acompressor=threshold=-26dB:ratio=2.5:attack=6:release=140:makeup=1,equalizer=f=3200:t=q:w=1.2:g=1.5')
    fala = slice(0, int(L['FALA_FIM'] * SR))
    voz *= db(-16 - lufs(voz[fala]))
    voz = np.repeat(voz, 2, axis=1)
    fx = np.zeros((N, 2), np.float32)
    for t in L['cliques']: efeito(fx, '3087', t + 1 / 30, -15, ini=0.05, fim=0.25, pico=0.063)
    for t in L['saidas']: efeito(fx, '3211', t + 0.12, -33, ini=0.08, fim=0.5, pico=0.08)
    for Lt in L['letreiros']: efeito(fx, '3211', Lt['a'] - 0.12, -34, ini=0.08, fim=0.42, pico=0.08)
    if L.get('seta'): efeito(fx, '3087', L['seta']['a'] + 1 / 30, -17, ini=0.05, fim=0.25, pico=0.063)
    efeito(fx, 'bipe', L['FALA_FIM'] + 0.5, -20, ini=0.0, fim=0.6, pico=0.003)
    mix = voz + fx
    mix *= db(-14 - lufs(mix))
    mix = filtro(mix, 'alimiter=limit=0.88:attack=2:release=60:level=disabled')
    mix *= db(-14 - lufs(mix))
    pk = np.abs(mix).max()
    if pk > db(-1.2): mix *= db(-1.2) / pk
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', saida],
                   input=mix.astype(np.float32).tobytes(), check=True)
    print('mix %.1f LUFS, pico %.1f dBFS | efeitos %.1f LUFS' % (lufs(mix), 20 * np.log10(np.abs(mix).max()), lufs(fx)))
    if len(sys.argv) >= 4:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[2], '-i', saida, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac',
                        '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', sys.argv[3]], check=True)
        print('ok', sys.argv[3])
