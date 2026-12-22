---
name: bedside-video
description: Edição dos vídeos da BedSide · Medicina Beira Leito (escola médica de cardiointensivismo e monitorização hemodinâmica) no padrão aprovado pelo cliente. Cobre o vídeo falado do médico (selfie no celular) com prints de artigos que entram com clique e transição de CapCut quando ele fala de evidências, zoom de corte, letreiros na paleta azul da BedSide, legenda queimada, edição humanizada sem trilha, anúncio com a área segura da Meta, seta pro botão no "clique aqui" e a cartela BedSide no fim. Use SEMPRE que o pedido envolver vídeo, Reels, anúncio, corte, legenda, prints de artigos, masterclass, aula ou cartela da BedSide (ou "Bedside", "Medicina Beira Leito", a escola de medicina do workshop da UFMG), mesmo sem citar a skill, inclusive pra transformar o card do Trello da BedSide em vídeo.
---

# Vídeos da BedSide

A BedSide aprovou de primeira o anúncio da Masterclass "Cardiointensivismo 2026" (15/12/2026) e já tinha aprovado o recap do workshop e as 4 pílulas. Esta skill guarda o padrão desse anúncio. No anúncio o médico fala direto pro celular e os artigos aparecem quando ele fala de evidências. A edição é humanizada: sem trilha, cortes só nas pausas longas, zoom de corte e clique de CapCut nos prints, nada de enfeite a mais.

As decisões de cada vídeo ficam todas em `edit/src/projeto.py`. O resto de `src/` é motor e não muda de um vídeo pro outro.

## Fluxo

Neste Mac, dois Pythons:
- `PY=~/.claude/skills/video-use/.venv/bin/python` (numpy + Pillow): monta, áudio, trechos e revisão;
- `WH=~/Developer/whisper-venv/bin/python` (mlx_whisper): transcrição.

No Windows, um Python com numpy, Pillow e faster-whisper serve pra tudo (e keyring, se for usar o `banco.py`).

**0. Entender o pedido e propor o plano.**
- Leia o card ou a mensagem: o que é o vídeo (anúncio ou Reels), o evento, a data, o link.
- Veja todos os prints.
- Transcreva (passo 2).
- Ligue cada print a uma fala. Ele costuma NÃO citar artigo pelo nome; fala "novas evidências", "novas tecnologias", "últimas evidências de 2026", "casos reais", "decisão à beira-leito". Os prints ilustram essas falas.
- Print com data visível vai na fala da data: um de 2023 não entra em "evidências de 2026".
- Mande o mapa (fala → prints), as dúvidas e o plano em poucas linhas. Espere o OK.
- Pergunte só o que muda a edição: anúncio ou Reels, quantos prints, pra onde aponta o "clique aqui".

**1. Projeto novo.** `$PY <skill>/scripts/projeto_novo.py "<pasta com o vídeo e os prints>"`. Cria `edit/` (motor em `src`, fontes, sons, `verify`, `render`) e `POSTAR/`. Ajuste `VIDEO` e `ANUNCIO` em `edit/src/projeto.py`.

**2. Material e fala.**
- Rode `ffprobe` no vídeo. O iPhone grava HDR (arib-std-b67) deitado com `rotation=-90`; o motor faz o tone map e a rotação sai certa.
- Meça o volume com `ebur128`: a selfie dele veio a -41 LUFS, e o motor nivela.
- `cd edit && $WH src/transcreve.py` gera `verify/whisper.json` e `verify/palavras.txt`, com as palavras numeradas. Os números vão no `projeto.py`.
- `$PY src/trechos_fala.py` mede a fala pela energia e sugere `TRECHOS` e `CORTES`. Confira o grupo de palavras de cada trecho.

**3. Decisões (`src/projeto.py`).** O modelo vem preenchido com o anúncio aprovado. Troque:
- `TRECHOS` e `CORTES`;
- `ZOOM`;
- `PRINTS`: grupos, cada print com a palavra do clique;
- `LEGENDA`: blocos de palavras;
- `LETREIROS`: título no alto, com rótulo e linhas que entram na palavra;
- `SETA`: a palavra "Clique", ou None;
- `CARTELA`: linhas do evento.

**4. Render.**
```
$PY src/monta.py render/v1_video.mp4
$PY src/audio.py render/v1_audio.wav render/v1_video.mp4 render/v1.mp4
```
Se o OneDrive der "Operation timed out" ao gravar, renderize numa pasta local (`~/Developer/_render/...`) e copie depois. Um vídeo de 45 s leva ~1 min.

**5. Revisão obrigatória** (`references/revisao.md`).
```
$PY src/revisa.py render/v1.mp4
$WH src/transcreve.py --compara render/v1.mp4
```
Olhe as folhas e a tira do clique. Toda diferença na transcrição se resolve transcrevendo o mesmo trecho do original sozinho. Se o original também sai assim, é a fala dele. Se não sai, o corte comeu som: dê mais ar.

**6. Entrega.**
- Em `POSTAR/`: `BEDSIDE - <TEMA> - ANUNCIO.mp4` (ou `REELS.mp4`) e um `OBS - <...>.txt` com a duração, o volume e as decisões.
- Mande pra aprovação uma cópia leve (2 passadas, ~3,5 Mbps, menos de 30 MB). Ela fica em `edit/render`, não no POSTAR.
- Se a demanda veio do Trello, só suba no card depois do OK dele.

## Regras aprendidas (e o porquê)

- **O Whisper adianta a fala** (0,2 a 0,8 s nesse material): as bordas de cada trecho saem da energia (subida seca de -70 pra -40 dB). Com o tempo cru do Whisper, a legenda entra antes da boca.
- **Corte só nas pausas longas** (≥ 0,6 s), em silêncio medido, com ~0,3 s de ar depois da última palavra. Com 0,15 s, o "-to" de "beira-leito" sumia: o Whisper passou a ouvir "beira-lei", e no original ouvia certo.
- **Print entra num clique, na palavra**, 0,04 s antes. A transição é zoom de 1,24 pra 1,0 em 0,2 s, com borrão no começo e tremidinha de 11 px. O print anterior sai 0,07 s depois e o fundo fica borrado e escurecido enquanto o grupo está no ar.
- **Cada print fica pelo menos ~0,5 s na tela.** Título do NEJM lê em 1 s; diagrama complexo pede ~1 s. O motor avisa abaixo de 0,45 s. Troque a palavra do clique em vez de acelerar.
- **Legenda** em caixa alta, Montserrat ExtraBold 52, branca com contorno azul-noite, até 780 px e no máximo 2 linhas. Bloco longo encolhe a fonte, mas prefira dividir em dois. A legenda some enquanto um letreiro de título diz as mesmas palavras.
- **Anúncio:** todo texto entre y 270 e 1248, porque o botão da Meta cobre os 35% de baixo. No "clique aqui", uma seta aponta pro botão e a legenda sobe pra y 1040 até o fim da fala. Reels comum: nada abaixo de y 1536 e nada em x > 930 entre y 950 e 1536.
- **Sem trilha quando ele pede edição humanizada.** Sobram a voz, o clique e um swoosh curto e baixo que começa DEPOIS da palavra, nunca em cima dela.
- **Cartela BedSide no fim (~2 s):** fundo azul-noite, linha de ECG, BEDSIDE e MEDICINA BEIRA LEITO, mais as linhas do evento, com bipe de monitor. Não temos o arquivo do logo. A cartela é tipográfica e ele adorou ("amei esse logo no final em motion").

Identidade, medidas e histórico: `references/identidade.md` e `references/historico.md`.

## Arquivos

- `scripts/`: `projeto_novo.py`, `modelo_projeto.py` (o anúncio aprovado como exemplo), `transcreve.py`, `trechos_fala.py`, `monta.py`, `audio.py`, `revisa.py`, `banco.py` (banco grátis do Magnific; chave no Keychain do Mac ou no Gerenciador de Credenciais do Windows).
- `assets/`: Montserrat ExtraBold e Medium (OFL). Sons do banco grátis do Magnific: 3087 clique, 3211 swoosh e o bipe de monitor das pílulas.
- `references/identidade.md`: paleta, fontes, posições, cartela, letreiros.
- `references/revisao.md`: a revisão passo a passo.
- `references/historico.md`: recap, pílulas e anúncio, com o que foi aprovado e reprovado.
