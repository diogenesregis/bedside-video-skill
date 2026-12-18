# -*- coding: utf-8 -*-
"""Mede onde a fala comeca e termina pela ENERGIA (o Whisper adianta 0,2 a 0,8 s) e sugere TRECHOS e CORTES pro projeto.py.
- Trecho de fala: energia acima de -56 dB, juntando buracos < 0,25 s e ignorando estalos < 0,06 s.
- Palavras de cada trecho: alinhamento monotono pelo tempo, estimando o adiantamento do Whisper. Confira o texto de cada trecho!
- Cortes: so nas pausas >= 0,6 s, com 0,33 s de ar depois da ultima palavra e 0,12 s antes da proxima.
Rodar depois do transcreve.py. Uso: trechos_fala.py [limiar_db]"""
import json, os, sys, subprocess
import numpy as np
SRCDIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SRCDIR)
import projeto as PJ
E = os.path.dirname(SRCDIR); BASE = os.path.dirname(E)
SR = 48000; HOP = 240
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else -56.0
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{BASE}/{PJ.VIDEO}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32)
e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + HOP] ** 2)) + 1e-12) for i in range(0, len(x) - HOP, HOP)])
t = np.arange(len(e)) * HOP / SR
fala = e > LIM; reg = []; i = 0
while i < len(fala):
    if fala[i]:
        j = i
        while j < len(fala) and fala[j]: j += 1
        reg.append([t[i], t[min(j, len(t) - 1)]]); i = j
    else: i += 1
m = []
for a, b in reg:
    if m and a - m[-1][1] < 0.25: m[-1][1] = b
    else: m.append([a, b])
m = [r for r in m if r[1] - r[0] > 0.06]

WH = json.load(open(f'{E}/verify/whisper.json'))
P = [(w['word'].strip(), w['start'], w['end']) for s in WH['segments'] for w in s['words']]
# Palavras -> trechos: alinhamento monotono (cada trecho recebe >= 1 palavra, na ordem), minimizando a distancia do meio de cada
# palavra (com um adiantamento global do Whisper, testado de -0,2 a +1,0 s) ate o trecho. Aguenta o Whisper adiantado.
def alinha(delta):
    n, k = len(P), len(m); INF = 1e18
    cost = [[0.0] * k for _ in range(n)]
    for j, (_, a, b) in enumerate(P):
        c = (a + b) / 2 + delta
        for r, (ra, rb) in enumerate(m): cost[j][r] = 0.0 if ra <= c <= rb else min(abs(c - ra), abs(c - rb))
    dp = [[INF] * k for _ in range(n)]; de = [[0] * k for _ in range(n)]
    dp[0][0] = cost[0][0]
    for j in range(1, n):
        for r in range(k):
            fica = dp[j - 1][r]; sobe = dp[j - 1][r - 1] if r > 0 else INF
            if fica <= sobe: dp[j][r] = fica + cost[j][r]; de[j][r] = r
            else: dp[j][r] = sobe + cost[j][r]; de[j][r] = r - 1
    r = k - 1; reg_de = [0] * n
    for j in range(n - 1, -1, -1): reg_de[j] = r; r = de[j][r]
    return dp[n - 1][k - 1], reg_de
melhor = min((alinha(d / 100.0) + (d / 100.0,) for d in range(-20, 101, 5)), key=lambda q: q[0])
reg_de = melhor[1]
grupos = []
for r in range(len(m)):
    js = [j for j in range(len(P)) if reg_de[j] == r]
    grupos.append((js[0], js[-1]))
print('Adiantamento do Whisper estimado: %.2f s' % melhor[2])
print('Trechos de fala (energia) x palavras do Whisper:')
TRECHOS = []
for (a, b), (i, j) in zip(m, grupos):
    TRECHOS.append((round(float(a), 2), round(float(b), 2), i, j))
    print('  %6.2f-%6.2f  [%d-%d] %s' % (a, b, i, j, ' '.join(w for w, _, _ in P[i:j + 1])))
CORTES = []; ini = max(0.0, m[0][0] - 0.15)
for k in range(len(m) - 1):
    if m[k + 1][0] - m[k][1] >= 0.6:
        CORTES.append((round(float(ini), 2), round(float(m[k][1] + 0.33), 2))); ini = m[k + 1][0] - 0.12
CORTES.append((round(float(ini), 2), round(float(m[-1][1] + 0.21), 2)))
print('\nTRECHOS =', TRECHOS)
print('CORTES =', CORTES)
print('\nCorte so cai em silencio: confira com o ouvido e, na revisao, com o transcreve.py --compara.')
