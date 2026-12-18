# -*- coding: utf-8 -*-
"""Monta um projeto novo da BedSide: <pasta>/edit/{src,fontes,sfx,verify,render} e <pasta>/POSTAR.
Copia o motor pra edit/src, o modelo de decisoes pra edit/src/projeto.py (se ainda nao existe), as fontes e os sons do banco gratis.
Uso: projeto_novo.py "<pasta do projeto>"   (a pasta onde ele colocou o video e os prints)"""
import os, shutil, sys
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.abspath(sys.argv[1]); E = f'{P}/edit'
for d in ('src', 'fontes', 'sfx', 'verify', 'render'): os.makedirs(f'{E}/{d}', exist_ok=True)
os.makedirs(f'{P}/POSTAR', exist_ok=True)
for f in ('monta.py', 'audio.py', 'transcreve.py', 'trechos_fala.py', 'revisa.py', 'banco.py'): shutil.copy(f'{SK}/scripts/{f}', f'{E}/src/{f}')
if not os.path.exists(f'{E}/src/projeto.py'): shutil.copy(f'{SK}/scripts/modelo_projeto.py', f'{E}/src/projeto.py')
for f in os.listdir(f'{SK}/assets/fontes'): shutil.copy(f'{SK}/assets/fontes/{f}', f'{E}/fontes/{f}')
for f in os.listdir(f'{SK}/assets/sfx'): shutil.copy(f'{SK}/assets/sfx/{f}', f'{E}/sfx/{f}')
print('ok:', E)
print('Proximo: ajuste VIDEO em edit/src/projeto.py e rode o transcreve.py (Python do Whisper).')
