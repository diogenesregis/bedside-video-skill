# bedside-video: skill do Claude para os vídeos da BedSide

Padrão de edição dos vídeos da BedSide · Medicina Beira Leito (escola médica de cardiointensivismo e monitorização hemodinâmica), tirado do anúncio da Masterclass "Cardiointensivismo 2026", aprovado de primeira pelo cliente em 15/12/2026.

O médico fala direto pro celular e os prints dos artigos entram com clique e transição de CapCut quando ele fala de evidências. A skill cobre:
- cortes só nas pausas longas, sem comer o fim das palavras;
- cada print ligado à fala que ele ilustra, com zoom de corte e som de clique;
- letreiros na paleta azul da BedSide e legenda queimada em Montserrat;
- edição humanizada, sem trilha: só a voz, o clique e um swoosh baixo;
- anúncio com a área segura da Meta e seta pro botão no "clique aqui";
- cartela BedSide no fim, com linha de ECG e bipe de monitor;
- revisão obrigatória e entrega na pasta POSTAR.

## Instalar (instruções para o Claude)

O repositório é público: não precisa de login no GitHub.

**1. Baixe a skill direto na pasta de skills.** O `SKILL.md` tem que ficar direto dentro de `~/.claude/skills/bedside-video/`.

Mac:
```bash
git clone https://github.com/diogenesregis/bedside-video-skill ~/.claude/skills/bedside-video
```

Windows (PowerShell):
```powershell
git clone https://github.com/diogenesregis/bedside-video-skill "$env:USERPROFILE\.claude\skills\bedside-video"
```

Se a pasta já existir, entre nela e rode `git pull`.

**2. Prepare o computador.**
- ffmpeg e ffprobe no PATH, com o filtro `zscale`: o motor usa ele pra converter o HDR do iPhone (no Windows, o build "full" do gyan.dev tem).
- Um Python 3 com numpy e Pillow: monta, áudio, trechos e revisão.
- Pra transcrever: mlx-whisper (Mac com chip Apple) ou faster-whisper (Windows e Linux).
- No Windows, tudo de uma vez: `python -m pip install numpy pillow faster-whisper keyring`.

**3. Chave do Magnific (opcional).** Os três sons da edição já vêm em `assets/sfx`, então dá pra editar sem chave. Só o `banco.py` usa, pra buscar som novo no banco grátis, e ele lê a chave do cofre do sistema. Se faltar, peça ao usuário pra rodar ele mesmo, uma vez, `python -m keyring set magnific-api-key bedside` (no Windows ela fica no Gerenciador de Credenciais; no Mac também serve `security add-generic-password -s magnific-api-key -a "$USER" -w`) e colar a chave quando pedir. Nunca peça a chave no chat nem grave em arquivo.

**4. Termine com TUDO PRONTO.** Se a skill foi instalada agora, avise que ela aparece na próxima conversa do Claude Code. Se foi só atualizada, vale na hora, no mesmo chat.

## Atualizar

Rode `git pull` dentro de `~/.claude/skills/bedside-video` e refaça o passo 2 (o `pip install` não estraga o que já está instalado). No fim, TUDO PRONTO.

## O que tem aqui

- `SKILL.md`: o fluxo, do card ao POSTAR, e as regras aprendidas com o porquê de cada uma.
- `scripts/`: `projeto_novo.py` cria o projeto, `modelo_projeto.py` traz o anúncio aprovado como exemplo, e `transcreve.py`, `trechos_fala.py`, `monta.py`, `audio.py`, `revisa.py` e `banco.py` fazem o resto.
- `references/`: identidade (paleta, fontes, posições, cartela), revisão passo a passo e histórico do cliente (recap, pílulas e anúncio).
- `assets/`: Montserrat ExtraBold e Medium (SIL Open Font License 1.1) e os sons do banco grátis do Magnific (clique, swoosh e bipe de monitor).
