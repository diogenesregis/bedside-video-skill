# Identidade visual da BedSide (medidas)

## Marca
- Paleta, lida do cronograma deles:
  - azul-noite #0B3A6E (11, 58, 110);
  - azul #1A73BA (26, 115, 186);
  - azul-claro #6DB7E5 (109, 183, 229);
  - branco #F7FBFF.
- Vermelho só pro rótulo do YouTube: #D62027.
- Assinatura deles, os 3 atos: PESSOAS · CIÊNCIA · IMPACTO REAL.
- **Não existe arquivo do logo.** A marca é tipográfica: BEDSIDE em Montserrat ExtraBold 132, com espaçamento, e MEDICINA BEIRA LEITO em Montserrat Medium 38, espaçamento largo, azul-claro. Não invente símbolo.
- Fontes: Montserrat ExtraBold (títulos, legenda) e Medium (linhas finas da cartela). Ficam em `edit/fontes`.

## Quadro 1080x1920, 30 qps
- **Legenda:**
  - caixa alta, Montserrat ExtraBold 52 (encolhe até 40 pra caber em 2 linhas);
  - branca, contorno 6 px azul-noite (12, 22, 38) e sombra leve 3 px;
  - até 780 px de largura;
  - centro do bloco em y 1170 no anúncio e y 1420 no Reels comum;
  - entra com um pop de 0,08 s (90% → 100%).
- **Print (card):**
  - cabe numa caixa de 940x735, centro em (540, 662), ou seja y ~295 a 1030;
  - borda branca de 14 px, cantos de 22 px, sombra macia;
  - inclinação sorteada de ±1,6°.
- **Fundo durante os prints:** o vídeo dele borrado (redução 1/4 + gaussiano) e 42% mais escuro, entrando em 0,12 s.
- **Letreiro de título:**
  - degradê escuro leve no topo (55% → 0 até y 760);
  - rótulo em pílula, Montserrat ExtraBold 40 com espaçamento: azul #1A73BA, ou vermelho no YouTube; centro em y 352;
  - linhas grandes, Montserrat ExtraBold 82 a 150, branco ou azul-claro, contorno 5 px azul-noite, cada uma entrando com pop na sua palavra;
  - posições aprovadas: CARDIOINTENSIVISMO 82 px em y 470 e 2026 150 px em y 610; 16/12 150 px em y 520 e ÀS 19H30 92 px em y 650.
- **Seta do "clique aqui" (anúncio):**
  - duas setas brancas em V, a de baixo 35% mais clara;
  - balança 14 px;
  - y 1132 a 1230, apontando pro botão da Meta.
- **Cartela final:**
  - degradê azul-noite → (6, 32, 64);
  - linha de ECG desenhando em y 470;
  - BEDSIDE com base em y 660, MEDICINA BEIRA LEITO em 760;
  - linhas do evento em 930 (branco 44), 1000 (azul-claro 50) e 1100 (Medium 34);
  - entra por fusão de 0,25 s;
  - dura ~2 s com bipe de monitor.

## Imagem
- HDR do iPhone (HLG) → SDR com `tonemap=hable`, mais `eq=contrast=1.05:saturation=1.08:gamma=0.98`.
- Zoom de corte (CapCut): nível por corte (1,0 / 1,06 / 1,07) e soco na palavra de ênfase (1,09 a 1,15), centrado no rosto.

## Som
- Só a voz: passa-alta 80 Hz, redutor de ruído leve (`afftdn nr=10`), compressor 2,5:1, +1,5 dB em 3,2 kHz, nivelada em -16 LUFS.
- Clique 3087 (-15 dB) em cada print e na seta. Swoosh 3211 curto (-33 / -34) só depois das palavras. Bipe na cartela (-20).
- Final -14 LUFS, pico -1,2 dBFS.
