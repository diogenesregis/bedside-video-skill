# -*- coding: utf-8 -*-
"""Motor de imagem da BedSide: selfie dele + prints que entram com CLIQUE e transicao de CapCut, letreiros na paleta BedSide,
legenda queimada e cartela BedSide no fim. Le TODAS as decisoes de src/projeto.py (nada de video especifico aqui).
- HDR do iPhone (HLG) vira SDR com tone map hable; rotacao do celular sai certa sozinha (ffmpeg).
- Cortes so onde o projeto mandou (pausas medidas), indice de quadro com floor (nunca round: quadro repetido).
- Anuncio: tudo entre y 270 e 1248. Reels: tudo acima de y 1536 e fora de x > 930 entre y 950 e 1536.
Uso: monta.py <saida_video_sem_audio.mp4>   (grava tambem verify/linha.json, que o audio.py e o revisa.py leem)"""
import json, os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRCDIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRCDIR)
import projeto as PJ
E = os.path.dirname(SRCDIR)                 # edit/
BASE = os.path.dirname(E)                   # pasta do projeto (video e prints)
W, H, FPS = 1080, 1920, 30
FB = f'{E}/fontes/MONTSERRAT-EXTRABOLD.TTF'
FM = f'{E}/fontes/MONTSERRAT-MEDIUM.TTF'
CORES = dict(azul_escuro=(11, 58, 110), azul=(26, 115, 186), azul_claro=(109, 183, 229), branco=(247, 251, 255), vermelho=(214, 32, 39))
AZUL_E, AZUL_C, BRANCO = CORES['azul_escuro'], CORES['azul_claro'], CORES['branco']
LEG_Y = 1170 if PJ.ANUNCIO else 1420        # centro do bloco de legenda (2 linhas no maximo)
LEG_Y_CTA = 1040                            # com a seta do "clique aqui"

# ---------------------------------------------------------------- palavras: Whisper reescalado pelos trechos de fala medidos na energia
WH = json.load(open(f'{E}/verify/whisper.json'))
PAL = [dict(w=w['word'].strip(), a=w['start'], b=w['end']) for s in WH['segments'] for w in s['words']]
cobertas = set()
for ea, eb, i, j in PJ.TRECHOS:
    wa, wb = PAL[i]['a'], PAL[j]['b']
    for k in range(i, j + 1):
        PAL[k]['a'] = ea + (PAL[k]['a'] - wa) * (eb - ea) / (wb - wa)
        PAL[k]['b'] = ea + (PAL[k]['b'] - wa) * (eb - ea) / (wb - wa)
        cobertas.add(k)
faltam = [k for k in range(len(PAL)) if k not in cobertas]
if faltam: print('AVISO: palavras fora dos TRECHOS (tempo do Whisper cru):', faltam[:20])

# ---------------------------------------------------------------- cortes
SEG = PJ.CORTES
OUTI = []; acc = 0.0
for a, b in SEG: OUTI.append(acc); acc += b - a
FALA_FIM = acc
CART = PJ.CARTELA.get('segundos', 2.0)
DUR = FALA_FIM + CART
def out(ts):
    for (a, b), o in zip(SEG, OUTI):
        if a - 1e-6 <= ts <= b + 1e-6: return o + ts - a
    raise ValueError('palavra fora dos cortes: %.3f s (confira CORTES e TRECHOS)' % ts)
def src(to):
    for (a, b), o in zip(SEG, OUTI):
        if to < o + (b - a) + 1e-9: return a + to - o
    return SEG[-1][1]
def T(i, fim=False): return out(PAL[i]['b'] if fim else PAL[i]['a'])
def quando(q):
    if isinstance(q, tuple) and q[0] == 'corte': return OUTI[q[1]]
    if isinstance(q, tuple) and q[0] == 'corte_fim': return OUTI[q[1]] + SEG[q[1]][1] - SEG[q[1]][0]
    if isinstance(q, tuple): return T(q[0], True) + q[1]
    return T(q)

# ---------------------------------------------------------------- zoom de corte (CapCut)
ZOOM = sorted((quando(q), z) for q, z in PJ.ZOOM)
CX, CY = PJ.ROSTO
def zoom_em(t):
    z = 1.0
    for t0, v in ZOOM:
        if t >= t0 - 1e-6: z = v
    return z

# ---------------------------------------------------------------- prints: cada um entra num clique (palavra)
GRUPOS = [dict(itens=[(f, T(i) - 0.04) for f, i in g['itens']], fim=T(g['fim'], True) + 0.12) for g in PJ.PRINTS]
for g in GRUPOS:
    ts = [tc for _, tc in g['itens']] + [g['fim']]
    curtos = [(g['itens'][k][0], round(ts[k + 1] - ts[k], 2)) for k in range(len(ts) - 1) if ts[k + 1] - ts[k] < 0.45]
    if curtos: print('AVISO: print com menos de 0,45 s na tela (troque a palavra do clique):', curtos)
CAIXA = (940, 735); CENTRO = (540, 662)   # area do card: y ~295..1030 (cabe no anuncio e no Reels)
def card(path, rot):
    im = Image.open(path).convert('RGB')
    s = min(CAIXA[0] / im.width, CAIXA[1] / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    pad, r = 14, 22
    w, h = im.width + 2 * pad, im.height + 2 * pad
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    c.paste(Image.new('RGBA', (w, h), (255, 255, 255, 255)), (0, 0), m)
    mi = Image.new('L', im.size, 0); ImageDraw.Draw(mi).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r - 8, fill=255); c.paste(im, (pad, pad), mi)
    S = 46; sh = Image.new('RGBA', (w + 2 * S, h + 2 * S), (0, 0, 0, 0)); ms = Image.new('L', sh.size, 0)
    ImageDraw.Draw(ms).rounded_rectangle([S, S + 14, S + w, S + h + 14], r, fill=150); ms = ms.filter(ImageFilter.GaussianBlur(18))
    sh.putalpha(ms); sh.alpha_composite(c, (S, S))
    return sh.rotate(rot, resample=Image.BICUBIC, expand=True)
R = np.random.default_rng(5)
CARDS = {}
for g in GRUPOS:
    for f, _ in g['itens']: CARDS[f] = card(f'{BASE}/{f}', float(R.uniform(-1.6, 1.6)))

# ---------------------------------------------------------------- texto
_F = {}
def fonte(p, s):
    k = (p, s)
    if k not in _F: _F[k] = ImageFont.truetype(p, s)
    return _F[k]
def larg(txt, f): return f.getlength(txt)
def quebra(txt, f, maxw):
    ps = txt.split(); ls = []; l = ''
    for p in ps:
        t = (l + ' ' + p).strip()
        if larg(t, f) > maxw and l: ls.append(l); l = p
        else: l = t
    ls.append(l)
    for i in range(len(ls) - 1):   # linha nao termina em artigo/preposicao
        ult = ls[i].split()[-1].lower()
        if ult in ('o', 'a', 'os', 'as', 'de', 'do', 'da', 'na', 'no', 'e', 'que', 'à', 'ao', 'em') and len(ls[i].split()) > 1:
            ls[i + 1] = ult.upper() + ' ' + ls[i + 1]; ls[i] = ' '.join(ls[i].split()[:-1])
    return ls
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def eback(x):
    x = min(1, max(0, x)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# ---------------------------------------------------------------- letreiros de titulo, seta e legenda
LET = []
for L in PJ.LETREIROS:
    LET.append(dict(rotulo=L['rotulo'], cor=CORES[L.get('cor', 'azul')], esp=L.get('esp', 4), a=T(L['de']) - 0.05, b=quando(L['ate']),
                    linhas=[(txt, T(i) - 0.05, tam, CORES[cor], y) for txt, i, tam, cor, y in L['linhas']]))
    for txt, i, tam, cor, y in L['linhas']:
        if larg(txt, fonte(FB, tam)) > W - 2 * 65: print('AVISO: letreiro mais largo que a margem de 65 px:', txt)
SETA = dict(a=T(PJ.SETA) - 0.05, b=FALA_FIM) if PJ.SETA is not None else None
LEG = []
for k, (i, j) in enumerate(PJ.LEGENDA):
    txt = ''.join(('' if (n == i or PAL[n]['w'].startswith('-')) else ' ') + PAL[n]['w'] for n in range(i, j + 1)).upper()
    a = T(i) - 0.06
    prox = PJ.LEGENDA[k + 1][0] if k + 1 < len(PJ.LEGENDA) else None
    b = min(T(prox) - 0.06, T(j, True) + 0.45) if prox is not None and prox == j + 1 else T(j, True) + 0.35
    LEG.append(dict(txt=txt, a=a, b=b, y=LEG_Y_CTA if (PJ.SETA is not None and i >= PJ.SETA) else LEG_Y))
def legenda(d, t):
    if any(L['a'] <= t < L['b'] for L in LET): return     # o letreiro ja diz essas palavras
    for L in LEG:
        if L['a'] <= t < L['b']:
            tam = 52
            while True:
                f = fonte(FB, tam); ls = quebra(L['txt'], f, 780)
                if len(ls) <= 2 or tam <= 40: break
                tam -= 2
            s = 0.9 + 0.1 * min(1.0, (t - L['a']) / 0.08)
            f2 = fonte(FB, max(20, round(tam * s)))
            y0 = L['y'] - (len(ls) - 1) * 31
            for q, l in enumerate(ls):
                y = y0 + q * 62
                d.text((W // 2, y + 3), l, font=f2, fill=(0, 0, 0, 120), anchor='ms', stroke_width=7, stroke_fill=(0, 0, 0, 120))
                d.text((W // 2, y), l, font=f2, fill=(255, 255, 255, 255), anchor='ms', stroke_width=6, stroke_fill=(12, 22, 38, 255))
            return
def pilula(d, txt, cx, cy, f, fundo, cor, a=1.0, esp=4):
    w = sum(larg(c, f) + esp for c in txt) - esp; h = f.size * 1.55
    d.rounded_rectangle([cx - w / 2 - h * 0.55, cy - h / 2, cx + w / 2 + h * 0.55, cy + h / 2], h / 2, fill=fundo + (int(240 * a),))
    x = cx - w / 2
    for c in txt: d.text((x, cy + f.size * 0.36), c, font=f, fill=cor + (int(255 * a),), anchor='ls'); x += larg(c, f) + esp
def grande(d, txt, cy, s, cor, a=1.0, sc=1.0):
    f = fonte(FB, max(10, round(s * sc)))
    d.text((W // 2, cy + 4), txt, font=f, fill=(0, 0, 0, int(110 * a)), anchor='ms', stroke_width=8, stroke_fill=(0, 0, 0, int(110 * a)))
    d.text((W // 2, cy), txt, font=f, fill=cor + (int(255 * a),), anchor='ms', stroke_width=5, stroke_fill=(8, 30, 60, int(255 * a)))
def topo_escuro(im, a):   # degrade escuro leve no alto pra ler o letreiro
    g = np.zeros((H, 1), np.float32); g[:760, 0] = np.linspace(0.55, 0, 760) * a
    arr = np.asarray(im, np.float32); arr[:, :, :3] *= (1 - g[:, :, None]); return Image.fromarray(arr.clip(0, 255).astype(np.uint8), im.mode)
def letreiros(im, t):
    d = ImageDraw.Draw(im)
    for L in LET:
        if not (L['a'] <= t < L['b']): continue
        sai = 1 - eout((t - (L['b'] - 0.17)) / 0.17) if t > L['b'] - 0.17 else 1
        im.paste(topo_escuro(im, sai)); d = ImageDraw.Draw(im)
        pilula(d, L['rotulo'], W // 2, 352, fonte(FB, 40), L['cor'], BRANCO, sai * min(1, (t - L['a']) / 0.1), L['esp'])
        for txt, t0, tam, cor, y in L['linhas']:
            if t >= t0: grande(d, txt, y, tam, cor, sai * min(1, (t - t0) / 0.1), 0.78 + 0.22 * eback((t - t0) / 0.31))
    if SETA and SETA['a'] <= t < SETA['b']:
        a = min(1, (t - SETA['a']) / 0.12); bob = 14 * math.sin((t - SETA['a']) * 9)
        y_base = 1132 if PJ.ANUNCIO else 1300
        for k in range(2):
            y = y_base + k * 44 + bob
            pts = [(W // 2 - 46, y), (W // 2, y + 40), (W // 2 + 46, y)]
            d.line(pts, fill=(0, 0, 0, int(110 * a)), width=20, joint='curve'); d.line(pts, fill=(255, 255, 255, int(255 * a * (1 - 0.35 * k))), width=13, joint='curve')

# ---------------------------------------------------------------- cartela BedSide (aprovada desde as pilulas)
def espacado(d, txt, yb, f, cor, a, esp):
    w = sum(larg(c, f) + esp for c in txt) - esp; x = W / 2 - w / 2
    for c in txt: d.text((x, yb), c, font=f, fill=cor + (int(255 * a),), anchor='ls'); x += larg(c, f) + esp
def cartela(p):
    y = np.linspace(0, 1, H)[:, None, None]; a = np.array(AZUL_E, float); b = np.array((6, 32, 64), float)
    im = Image.fromarray((a + (b - a) * y).repeat(W, 1).astype(np.uint8), 'RGB').convert('RGBA'); d = ImageDraw.Draw(im)
    yb = 470; pts = []
    for x in range(W):
        u = x / W; v = 0.0
        for c, amp, lar in ((0.42, -96, 0.012), (0.46, 150, 0.010), (0.50, -52, 0.014), (0.30, 26, 0.03), (0.66, 20, 0.04)): v += amp * math.exp(-((u - c) / lar) ** 2)
        pts.append((x, yb + v))
    n = int(len(pts) * min(1.0, p * 1.9))
    if n > 2: d.line(pts[:n], fill=AZUL_C + (230,), width=5)
    e = min(1.0, max(0.0, (p - 0.15) / 0.35))
    if e > 0:
        espacado(d, 'BEDSIDE', 660, fonte(FB, 132), BRANCO, e, 4)
        espacado(d, 'MEDICINA BEIRA LEITO', 760, fonte(FM, 38), AZUL_C, e * 0.92, 9)
    e2 = min(1.0, max(0.0, (p - 0.35) / 0.35))
    linhas = PJ.CARTELA.get('linhas', [])
    estilos = [(FB, 44, BRANCO, 8, 930), (FB, 50, AZUL_C, 3, 1000), (FM, 34, BRANCO, 3, 1100)]
    if e2 > 0:
        for txt, (fp, tam, cor, esp, yb2) in zip(linhas, estilos): espacado(d, txt, yb2, fonte(fp, tam), cor, e2, esp)
    return im.convert('RGB')

# ---------------------------------------------------------------- quadro
def borra_escurece(im, a):
    if a <= 0: return im
    p = im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3 * a)).resize((W, H), Image.BILINEAR)
    arr = np.asarray(im, np.float32) * (1 - a) + np.asarray(p, np.float32) * (1 - 0.42) * a
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
def estado_prints(t):
    """(fundo 0..1, [(card, escala, alfa, borrao)], tremor) no tempo t"""
    for g in GRUPOS:
        t0 = g['itens'][0][1]; tf = g['fim']
        if t0 - 0.12 <= t < tf + 0.16:
            fundo = min(1, (t - (t0 - 0.12)) / 0.12) * (1 - min(1, max(0, (t - tf) / 0.16)))
            vis = []; trem = 0.0
            for k, (f, tc) in enumerate(g['itens']):
                prox = g['itens'][k + 1][1] if k + 1 < len(g['itens']) else tf
                if t < tc or t >= prox + 0.07: continue
                u = (t - tc) / 0.2
                esc = 1 + 0.24 * (1 - eout(u)); alfa = min(1, (t - tc) / 0.05); bor = max(0, 1 - u * 2.2)
                if k + 1 == len(g['itens']) and t > tf:
                    v = min(1, (t - tf) / 0.16); esc *= 1 - 0.12 * v; alfa *= 1 - v
                vis.append((f, esc, alfa, bor)); trem = max(trem, math.exp(-(t - tc) / 0.045) * 11)
            return fundo, vis, trem
    return 0, [], 0.0
def quadro_video(fr, t):
    z = zoom_em(t)
    fundo, vis, trem = estado_prints(t)
    dx = trem * math.sin(t * 173.0); dy = trem * math.cos(t * 151.0)
    if z > 1.001:
        cx = min(max(CX + dx, W / (2 * z)), W - W / (2 * z)); cy = min(max(CY + dy, H / (2 * z)), H - H / (2 * z))
        w2, h2 = W / (2 * z), H / (2 * z)
        im = fr.crop((round(cx - w2), round(cy - h2), round(cx + w2), round(cy + h2))).resize((W, H), Image.BICUBIC)
    elif trem > 0.2:
        z2 = 1.02; w2, h2 = W / (2 * z2), H / (2 * z2); cx = W / 2 + dx; cy = H / 2 + dy
        im = fr.crop((round(cx - w2), round(cy - h2), round(cx + w2), round(cy + h2))).resize((W, H), Image.BICUBIC)
    else:
        im = fr
    im = borra_escurece(im, fundo).convert('RGBA')
    for f, esc, alfa, bor in vis:
        c = CARDS[f]
        cs = c.resize((max(1, round(c.width * esc)), max(1, round(c.height * esc))), Image.BICUBIC)
        if bor > 0: cs = Image.blend(cs, cs.filter(ImageFilter.GaussianBlur(6 * bor)), min(1, bor))   # borrao de zoom (CapCut)
        if alfa < 1:
            a = np.asarray(cs).copy(); a[:, :, 3] = (a[:, :, 3] * alfa).astype(np.uint8); cs = Image.fromarray(a)
        im.alpha_composite(cs, (round(CENTRO[0] - cs.width / 2 + dx * 0.4), round(CENTRO[1] - cs.height / 2 + dy * 0.4)))
    letreiros(im, t)
    legenda(ImageDraw.Draw(im), t)
    return im.convert('RGB')

if __name__ == '__main__':
    saida = sys.argv[1]
    os.makedirs(f'{E}/verify', exist_ok=True)
    json.dump(dict(SEG=SEG, OUTI=OUTI, FALA_FIM=FALA_FIM, DUR=DUR, VIDEO=PJ.VIDEO, ANUNCIO=PJ.ANUNCIO,
                   cliques=[tc for g in GRUPOS for _, tc in g['itens']], saidas=[g['fim'] for g in GRUPOS],
                   letreiros=[dict(a=L['a'], b=L['b']) for L in LET], seta=SETA, legenda=LEG, palavras=PAL),
              open(f'{E}/verify/linha.json', 'w'), ensure_ascii=False, indent=1)
    tm = ('zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')
    hdr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', f'{BASE}/{PJ.VIDEO}'],
                         capture_output=True, text=True).stdout.strip().split(',')[0] in ('arib-std-b67', 'smpte2084')   # o ffprobe pode devolver 'arib-std-b67,'
    vf = (tm if hdr else '') + f'{PJ.COR},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},format=rgb24'
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{BASE}/{PJ.VIDEO}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-colorspace', 'bt709', '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
    TAM = W * H * 3; idx = -1; fr = None; ultimo = None
    N = int(math.floor(DUR * FPS + 1e-6))
    for k in range(N):
        t = k / FPS
        if t < FALA_FIM:
            alvo = int(math.floor(src(t) * FPS + 1e-6))
            while idx < alvo:
                buf = dec.stdout.read(TAM)
                if len(buf) < TAM: break
                fr = Image.frombuffer('RGB', (W, H), buf, 'raw', 'RGB', 0, 1); idx += 1
            im = quadro_video(fr, t); ultimo = im
        else:
            p = (t - FALA_FIM) / CART; c = cartela(p); mist = min(1, (t - FALA_FIM) / 0.25)
            im = Image.blend(ultimo, c, mist) if mist < 1 else c
        enc.stdin.write(im.tobytes())
        if k % 150 == 0: print('quadro', k, '/', N, flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print('ok', saida, 'dur %.2f s, fala %.2f s' % (DUR, FALA_FIM))
