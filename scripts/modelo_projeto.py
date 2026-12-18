# -*- coding: utf-8 -*-
"""TODAS as decisoes deste video ficam aqui; o resto de src/ e motor.
Exemplo preenchido: o anuncio da Masterclass "Cardiointensivismo 2026", aprovado em 15/12/2026
(selfie dele + 16 prints de artigos, sem trilha). Troque tudo pelo video novo.
Os numeros de palavra sao os indices de verify/palavras.txt (gerado pelo transcreve.py)."""

VIDEO = 'IMG_5906.MOV'        # o video dele, na pasta do projeto (a de cima de edit/)
ANUNCIO = True                # True: todo texto entre y 270 e 1248 (o botao do anuncio da Meta cobre o resto). False: Reels comum (ate y 1536)
COR = 'eq=contrast=1.05:saturation=1.08:gamma=0.98'   # grade leve depois do tone map do HDR do iPhone

# Fala medida na energia (trechos_fala.py sugere): (inicio, fim, 1a palavra, ultima palavra).
# O Whisper adiantou 0,2 a 0,8 s nesse material; as bordas certas vem da energia (subida seca de -70 pra -40 dB).
TRECHOS = [(1.70, 6.54, 0, 11), (7.20, 9.76, 12, 18), (10.11, 11.23, 19, 20), (11.60, 14.93, 21, 30), (15.88, 19.29, 31, 41),
           (20.00, 22.88, 42, 51), (23.27, 25.73, 52, 57), (26.40, 29.76, 58, 67), (30.12, 31.55, 68, 71), (31.93, 35.79, 72, 86),
           (36.51, 37.85, 87, 91), (38.31, 40.66, 92, 98), (41.13, 42.20, 99, 100), (42.60, 45.09, 101, 108)]

# Cortes na fonte: so nas pausas longas (>= 0,6 s), deixando ~0,3 s de ar depois da ultima palavra
# (com menos, o "-to" de "beira-leito" sumia) e ~0,12 s antes da proxima.
CORTES = [(1.55, 6.69), (7.08, 15.08), (15.76, 19.44), (19.88, 25.88), (26.28, 36.12), (36.40, 45.30)]

# Zoom de corte (CapCut): ('corte', n) = no comeco do n-esimo corte; numero = na palavra (soco de enfase).
ZOOM = [(('corte', 0), 1.0), (11, 1.13), (('corte', 1), 1.06), (('corte', 2), 1.0), (37, 1.09),
        (('corte', 3), 1.07), (('corte', 4), 1.0), (('corte', 5), 1.07), (101, 1.15)]
ROSTO = (530, 800)            # centro do zoom: o rosto dele no quadro 1080x1920

# Prints: cada grupo cobre uma fala; cada print entra num CLIQUE na palavra indicada; fim = ultima palavra do grupo.
# Deixe pelo menos ~0,5 s por print (titulo do NEJM le em 1 s; diagrama complexo pede ~1 s).
PRINTS = [
    dict(itens=[('IMG_5908.PNG', 13), ('IMG_5919.PNG', 16), ('IMG_5918.PNG', 18), ('IMG_5913.PNG', 19), ('IMG_5922.PNG', 20),
                ('IMG_5910.PNG', 21), ('IMG_5914.PNG', 22), ('IMG_5911.PNG', 24), ('IMG_5912.PNG', 28)], fim=30),
    dict(itens=[('IMG_5917.PNG', 62), ('IMG_5916.PNG', 67), ('IMG_5920.PNG', 68), ('IMG_5915.PNG', 70),
                ('IMG_5907.PNG', 75), ('IMG_5909.PNG', 78), ('IMG_5921.PNG', 81)], fim=86),
]

# Legenda: blocos de palavras (i, j), na ordem. Some sozinha enquanto um letreiro de titulo esta no ar
# (o letreiro ja diz aquelas palavras). Bloco longo encolhe a fonte ate caber em 2 linhas; prefira dividir.
LEGENDA = [(0, 3), (4, 11), (12, 16), (17, 18), (19, 20), (21, 22), (23, 30), (31, 35), (36, 37), (38, 41), (42, 45), (46, 50),
           (58, 63), (64, 67), (68, 71), (72, 78), (79, 86), (87, 91), (101, 106), (107, 108)]

# Letreiros de titulo (no alto): rotulo em pilula + linhas grandes que entram cada uma na sua palavra.
# cor do rotulo: azul | vermelho | azul_escuro.  cor das linhas: branco | azul_claro.  ate: ('corte_fim', n) ou (palavra, folga_s).
# Cada linha: (texto, palavra, tamanho_px, cor, y_da_base).
LETREIROS = [
    dict(rotulo='MASTERCLASS', cor='azul', esp=6, de=51, ate=('corte_fim', 3),
         linhas=[('CARDIOINTENSIVISMO', 53, 82, 'branco', 470), ('2026', 57, 150, 'azul_claro', 610)]),
    dict(rotulo='▶  AO VIVO NO YOUTUBE', cor='vermelho', esp=3, de=93, ate=(100, 0.3),
         linhas=[('16/12', 96, 150, 'branco', 520), ('ÀS 19H30', 99, 92, 'azul_claro', 650)]),
]

# "Clique aqui": seta pro botao do anuncio, dessa palavra ate o fim da fala; a legenda sobe pra y 1040. None = sem seta.
SETA = 101

# Cartela BedSide (a aprovada desde as pilulas) no fim, com as linhas do evento. linhas=[] deixa so a marca.
CARTELA = dict(segundos=2.0, linhas=['MASTERCLASS', 'CARDIOINTENSIVISMO 2026', '16/12  ·  19H30  ·  AO VIVO NO YOUTUBE'])
