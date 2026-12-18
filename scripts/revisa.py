# -*- coding: utf-8 -*-
"""Revisao obrigatoria da BedSide (antes de mostrar qualquer versao):
1. folha de quadros a cada 0,5 s com as zonas pintadas (amarelo: limite do anuncio em y 270 e 1248; vermelho: interface do Reels);
2. tira de 6 quadros de um clique (a transicao do print, quadro a quadro);
3. volume integrado e pico;
4. lembrete: rodar o transcreve.py --compara com o Python do Whisper.
Uso: revisa.py <final.mp4>   -> verify/folha_*.jpg, verify/clique.jpg"""
import glob, json, os, re, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont
SRCDIR = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(SRCDIR)
v = sys.argv[1]; L = json.load(open(f'{E}/verify/linha.json'))
tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=2,scale=270:480', f'{tmp}/f_%03d.png'], check=True)
fs = sorted(glob.glob(f'{tmp}/f_*.png')); sc = 270 / 1080
try: ft = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 18)
except Exception: ft = ImageFont.load_default()
for k in range(0, len(fs), 48):
    grp = fs[k:k + 48]; cols = 12; rows = (len(grp) + cols - 1) // cols
    sh = Image.new('RGB', (cols * 270, rows * 502), '#111'); d = ImageDraw.Draw(sh)
    for i, f in enumerate(grp):
        im = Image.open(f).convert('RGB'); dd = ImageDraw.Draw(im, 'RGBA')
        if L.get('ANUNCIO'):
            for y in (270, 1248): dd.line([(0, y * sc), (270, y * sc)], fill=(255, 200, 0, 220), width=1)
        dd.rectangle([930 * sc, 950 * sc, 270, 1536 * sc], outline=(255, 0, 0, 200), width=1); dd.line([(0, 1536 * sc), (270, 1536 * sc)], fill=(255, 0, 0, 220), width=1)
        x, y = (i % cols) * 270, (i // cols) * 502; sh.paste(im, (x, y + 22)); d.text((x + 4, y + 2), '%.1f s' % ((int(f[-7:-4]) - 1) / 2), fill='#ffd23f', font=ft)
    sh.save(f'{E}/verify/folha_{k // 48}.jpg', quality=85); print('folha:', f'{E}/verify/folha_{k // 48}.jpg')
if L['cliques']:
    t0 = L['cliques'][min(3, len(L['cliques']) - 1)]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, t0 - 0.04)), '-i', v, '-frames:v', '6', '-vf', 'scale=270:-2', f'{tmp}/c_%02d.png'], check=True)
    cs = sorted(glob.glob(f'{tmp}/c_*.png')); ims = [Image.open(c) for c in cs]
    tira = Image.new('RGB', (sum(i.width + 6 for i in ims), ims[0].height), '#111'); x = 0
    for i in ims: tira.paste(i, (x, 0)); x += i.width + 6
    tira.save(f'{E}/verify/clique.jpg', quality=88); print('clique:', f'{E}/verify/clique.jpg')
p = subprocess.run(['ffmpeg', '-nostats', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', p.stderr); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', p.stderr)
print('volume: %s LUFS, pico %s dBFS (meta -14 / -1)' % (I[-1] if I else '?', pk[-1] if pk else '?'))
dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip()
print('duracao: %s s (esperado %.2f)' % (dur, L['DUR']))
print('Agora: <python do whisper> src/transcreve.py --compara', v)
shutil.rmtree(tmp, ignore_errors=True)
