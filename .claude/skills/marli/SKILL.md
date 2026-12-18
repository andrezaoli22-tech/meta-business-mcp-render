---
name: marli
description: Legendas no formato Marli — estilo podcast/fala para câmera com frase pequena em Inter Bold minúscula surgindo palavra a palavra, encostada em UMA palavra gigante por frase que alterna Inter Black e Playfair Display Black Itálico, em branco gelo, entrando com fade + desfoque de movimento; telas de cor sólida cheia (vermelho #DC1A1B) com corte seco para destacar a frase central, trilha cortando para silêncio e subida grave na volta; sem efeito sonoro nas legendas. Use sempre que o usuário pedir "formato Marli", "legenda da Marli", "padrão Marli" ou mandar um vídeo da Marli para legendar. Para Megha Veículos use a skill megha-veiculos; para outros vídeos, edicao-reels-cinematico.
compatibility: ffmpeg/ffprobe, Python 3 com numpy (faster-whisper e onnxruntime instalados sob demanda), Node com Playwright/Chromium. Fontes Inter e Playfair Display baixadas do Google Fonts na primeira vez.
---

# Formato Marli

Skill independente, com cópia própria dos scripts. Não depende das skills `edicao-reels-cinematico`
e `megha-veiculos` nem as altera. Leia `references/formato.md` antes de montar os blocos: ele traz as medidas
da referência e as regras de escolha da ênfase e da tela de cor.

Resumo visual: **frase pequena + 1 palavra gigante por frase**, alternando sans Black e serif itálica,
branco gelo, sempre na frente, nunca no rosto. A cor aparece só nas **telas cheias** (1 por vídeo).
**Sem efeito sonoro nas legendas.**

Scripts em `scripts/` (`python3 scripts/X.py --help`). O principal é `marli.py`.

## Fluxo (vídeo já editado: só legenda)
Se o vídeo já vem com cortes, cor, trilha e transições, **não mexa em nada disso nem no volume**.

1. **Transcrever**
   ```bash
   python3 scripts/transcrever.py video.mp4 --saida trabalho/palavras.json --modelo medium \
           --vocabulario "<nomes próprios do vídeo>"
   ```
   Corrija palavras mal transcritas em `palavras.json`.
2. **Rosto** (para o bloco nunca cair no rosto)
   ```bash
   python3 scripts/queixo.py video.mp4 --saida trabalho/rostos.json
   ```
   `queixo.py` (detector YuNet) mede o queixo de verdade. O `rostos.py` (pelo matte) subestima o queixo
   em planos fechados e deixa a frase de cima encostando no rosto. Com `--rostos`, cada bloco fica com o
   **topo** logo abaixo do ponto mais baixo do queixo naquele bloco. Confira nos piores instantes
   (quando o queixo está mais baixo), não só no meio da fala.
3. **Blocos**
   ```bash
   python3 scripts/marli.py blocos trabalho/palavras.json --rostos trabalho/rostos.json \
           --saida trabalho/blocos.json
   ```
   Leia `blocos.txt` e **revise à mão** `blocos.json`. A heurística é só ponto de partida:
   - cada frase tem uma ênfase com peso de sentido (verbo forte, substantivo emocional). Troque a palavra
     movendo itens entre `antes`, `enfase` e `depois`;
   - quebre frases longas para a ênfase ficar perto do fim da fala;
   - alterne `"fonte": "sans"`/`"serif"` (serif itálica para verbos e emoção, sans Black para palavras de força);
   - escolha **a frase central** e marque `"tela": "#DC1A1B"` nela (ou rode de novo com `--telas N --cor-tela vermelho`).
     Use uma tela, no máximo duas.
4. **Prévia → render**
   ```bash
   python3 scripts/marli.py render trabalho/blocos.json --previa 1.0,3.8 --fundo-video video.mp4 --saida trabalho/leg.mov
   python3 scripts/marli.py render trabalho/blocos.json --fps 30 --escala 2 --saida trabalho/leg.mov   # texto 4K
   ```
   As telas de cor saem opacas dentro da própria camada de legenda: ao sobrepor, elas cobrem o vídeo.
5. **Som**: baque seco na entrada de cada tela e subida grave na saída. O áudio original fica intacto.
   **Padrão aprovado pelo cliente: `--clique`** (clique seco nas ênfases e clique forte nas telas). Alternativa: `--sopro`: um ar leve em cada ênfase, em 4 variações,
   ~17 dB abaixo da voz.
   ```bash
   python3 scripts/marli.py audio trabalho/blocos.json --sopro --saida trabalho/sfx.json
   python3 scripts/mixar.py --voz video.mp4 --tratar-voz nenhum --manter-nivel --sfx trabalho/sfx.json --saida trabalho/audio.wav
   ```
   Com a trilha separada (vídeo bruto), `--trilha trilha.wav` gera uma versão que fica em silêncio durante as telas.
   Use-a em `mixar.py --musica`.
   Meça: sopro ≈ voz −17 dB, baque/subida ≈ voz −9 a −10 dB (RMS da diferença mix − original).
6. **Montar**. Para "manter qualidade e MB", codifique em duas passadas com o mesmo bitrate e as mesmas tags de
   cor do original, convertendo a legenda em BT.709:
   ```bash
   FC="[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[l];[0:v]format=yuv444p[b];[b][l]overlay=format=yuv444,format=yuv420p[v]"
   ffmpeg -i video.mov -i leg.mov -filter_complex "$FC" -map "[v]" -c:v libx264 -preset slower -b:v <bitrate do original> \
          -colorspace bt709 -color_primaries bt709 -color_trc bt709 -pass 1 -an -f null /dev/null
   ffmpeg -i video.mov -i leg.mov -i audio.wav -filter_complex "$FC" -map "[v]" -map 2:a ... -pass 2 -c:a aac -b:a 128k final.mp4
   ```
   Se o original termina em quadros pretos, encerre a última legenda antes deles (`"segurar"` no último bloco).
   Para 4K a partir de 1080p:
   ```bash
   python3 scripts/montar.py --video video.mp4 --sem-cor --audio trabalho/audio.wav \
           --legendas trabalho/leg.mov --escala-saida 2 --saida final_4K.mp4
   ```
7. **Conferir** com `scripts/analisar.py final_4K.mp4 --quadros 12`: nenhum bloco no rosto, uma ênfase por
   frase, fontes alternando, tela de cor com corte seco e o texto dentro da área segura.

Para vídeo bruto, `cortar.py` (decupagem) e `cor.py` estão disponíveis, iguais aos da skill de edição completa.

## Entrega
Igual às outras skills: o arquivo 4K completo vai em partes numa página privada com download. Para link leve,
use uma versão em duas passadas de até ~14 MB.
