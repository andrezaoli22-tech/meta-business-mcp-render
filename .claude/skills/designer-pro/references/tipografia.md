# Tipografia — identificar, equivaler, compor

## 1. Identificar a família (olhe nos zooms)

Classifique primeiro, depois afunile pelos traços:

| Classe | Sinais | Exemplos |
|---|---|---|
| Grotesca/neo-grotesca | sans neutra, terminais retos/horizontais, "R" de perna reta | Helvetica, Inter, Neue Haas, Aktiv |
| Geométrica | círculos perfeitos no "o", "a" de um andar (às vezes), "t" estreito | Futura, Montserrat, Poppins, Gilroy |
| Humanista | traço com modulação leve, aberturas largas, "e" inclinado | Gill Sans, Fira Sans, Source Sans |
| Grotesca "quirky" contemporânea | detalhes idiossincráticos, "g" e "y" peculiares | Space Grotesk, Neue Montreal, PP Mori |
| Serifa didone | contraste extremo fino/grosso, serifas finas retas | Didot, Bodoni, Playfair Display |
| Serifa transicional/old-style | contraste moderado, serifas com apoio | Garamond, Times, Libre Caslon |
| Serifa display contemporânea | condensada, afiada, editorial de moda | Instrument Serif, PP Editorial, Canela |
| Slab | serifas retangulares grossas | Rockwell, Roboto Slab, Zilla Slab |
| Condensada/impacto | estreita, alta, pesada | Bebas Neue, Anton, Oswald, Druk |
| Mono | mesma largura por caractere | Space Mono, JetBrains Mono, IBM Plex Mono |
| Script/manuscrita | conectada ou pincel | Pinyon Script, Caveat, Allura |
| Display decorativa | Y2K, cromada, stencil, bolha | (geralmente vira imagem/efeito) |

Letras-chave que mais diferenciam: **a** (1 ou 2 andares), **g** (1 ou 2 andares), **R** (perna),
**G** (com ou sem esporão), **t** (topo cortado reto ou inclinado), **y** (cauda reta/curva), **Q**
(cauda), **M** (vértices), **e** (eixo), **1** e **7**, **&**, **%**, **ç**, **ã**. Compare também
**altura-x** (alta = moderna/legível; baixa = clássica) e **largura** (condensada/normal/expandida).

Ferramentas: se a imagem permite, busque "font identifier" (WhatTheFont, Font Squirrel Matcherator)
via WebFetch ou descreva os traços numa WebSearch ("sans serif font with single storey a and slanted
t terminal"). Confirme abrindo a página da fonte e comparando as letras-chave.

## 2. Equivalentes gratuitas (Google Fonts / Fontshare)

Use quando a fonte da referência é paga — o Canva tem quase todo o Google Fonts.

| Fonte paga/comum na referência | Equivalente gratuita (Google Fonts salvo indicação) |
|---|---|
| Helvetica / Neue Haas / Aktiv Grotesk | Inter, Inter Tight (títulos), Albert Sans |
| SF Pro | Inter |
| Futura | Jost, Outfit (mais neutra), League Spartan (pesada) |
| Gilroy / Gotham / Proxima Nova | Plus Jakarta Sans, Outfit, Montserrat, Figtree |
| Circular / Product Sans | DM Sans, Manrope |
| Neue Montreal / PP Neue Montreal / Aeonik | Inter Tight, Hanken Grotesk, Geist |
| GT America / Graphik | Archivo, Public Sans |
| Druk / Druk Wide | Anton, Bebas Neue (condensada); Archivo Black / Archivo Expanded (larga) |
| Monument Extended | Unbounded, Syne (800), Archivo (wdth 125) |
| Clash Display / Cabinet Grotesk | Fontshare (gratuitas) — senão Syne, Bricolage Grotesque |
| Satoshi / General Sans | Fontshare — senão Plus Jakarta Sans |
| Didot / Bodoni | Playfair Display, Bodoni Moda |
| Canela / PP Editorial / Ogg | Instrument Serif, Fraunces, Cormorant Garamond |
| Recoleta / Cooper | Fraunces (SOFT alto), Young Serif |
| Garamond / Caslon | EB Garamond, Libre Caslon Text, Cormorant |
| Tiempos / Times | Newsreader, Source Serif 4, Libre Baskerville |
| Avenir | Nunito Sans, Mulish |
| Brandon Grotesque | Josefin Sans (com cuidado), Quicksand pesada |
| Eurostile / Microgramma | Michroma, Orbitron (ficção) |
| Mono de tech | JetBrains Mono, Space Mono, IBM Plex Mono |

Sempre diga ao usuário qual fonte original você supõe e qual equivalente usou.

## 3. Medir e reproduzir

- **Tamanho:** cap height medido ÷ 0,70 (maioria das sans) ou ÷ 0,66 (serifas) ≈ font-size. Confirme
  renderizando e comparando a altura da letra no `comparar.py`.
- **Entrelinha:** distância entre linhas de base ÷ font-size. Títulos display costumam ter 0,85–1,0;
  texto 1,3–1,5.
- **Tracking:** títulos grandes geralmente negativos (-0,01 a -0,04em); rótulos em caixa-alta positivos
  (+0,08 a +0,2em).
- **Peso:** compare a espessura da haste com a altura-x (haste/altura-x ≈ 0,12 regular, 0,18 bold, 0,25 black).
- **Comprimento de linha** de texto corrido: 35–60 caracteres em peças sociais.

## 4. Composição tipográfica profissional

- Máx. 2 famílias (3 se a referência usar — mono de apoio é comum).
- Contraste de escala forte: título ≥ 2,5× o texto. Hierarquia fraca é o erro nº 1.
- Quebras de linha **manuais** nos títulos (`<br>`) para formar blocos bonitos; nada de viúva
  (palavra sozinha na última linha) nem preposição pendurada no fim da linha.
- Aspas tipográficas “ ” e ‘ ’, travessão —, reticências …, multiplicação ×, e nunca aspas retas em título.
- Números: use algarismos tabulares em tabelas/preços (`font-variant-numeric: tabular-nums`).
- Palavra-chave em destaque: troque **uma** variável (cor OU itálico OU peso OU marca-texto), não todas.
- Caixa-alta só em textos curtos; sempre com tracking positivo.
