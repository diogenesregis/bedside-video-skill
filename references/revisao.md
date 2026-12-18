# Revisão obrigatória (antes de mostrar qualquer versão)

O Diógenes manda revisar tudo. Um erro que ele pega ouvindo ou olhando volta como "você não revisou".

1. **`revisa.py`.**
   - Folhas a cada 0,5 s com as zonas pintadas. Amarelo: y 270 e 1248, os limites do anúncio. Vermelho: a interface do Reels.
   - Procure:
     - texto fora das zonas;
     - legenda com 3 linhas;
     - legenda batendo na seta;
     - letreiro cortado na borda;
     - print cortado ou pequeno demais pra ler;
     - plano dele parado com a boca mexendo sem fala.
2. **Tira do clique (`verify/clique.jpg`).** São 6 quadros da transição de um print. O card entra grande, borrado e transparente e assenta em 1,0. O print anterior some em 2 quadros.
3. **Transcrição comparada (`transcreve.py --compara`).** Tem que bater com o original palavra por palavra.
   - Se uma palavra mudou, transcreva o MESMO trecho do original sozinho (`ffmpeg -ss ... -t ...`).
   - Se o original também sai errado, é a fala dele. Exemplo: "16 de 12" sai "16 do 12" no turbo até no original.
   - Se não sai, o corte ou um efeito comeu som. Exemplo: "beira-leito" virou "beira-lei" com pouco ar depois da palavra.
4. **Volume:** -14 LUFS e pico ≤ -1 dBFS. **Duração:** a esperada pelo `linha.json`.
5. **Leia o vídeo como história.** O print combina com o que ele diz naquele momento? Um print com data só entra na fala daquela data.

Só depois disso mande a prévia leve.
