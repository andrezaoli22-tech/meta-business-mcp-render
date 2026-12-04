# Formatos e áreas seguras (px no tamanho final)

| Peça | Tamanho | Área segura / observações |
|---|---|---|
| Instagram feed retrato | 1080×1350 (4:5) | margem ≥ 64 nas laterais e 80 em cima/embaixo; a grade do perfil (3:4) corta ~34 px de cada lateral — nada essencial ali |
| Instagram quadrado | 1080×1080 | margem ≥ 64 |
| Story / Reels / TikTok | 1080×1920 (9:16) | livre de texto: topo 250 px, base 340 px (Reels/TikTok: base 420 e lateral direita 140 por causa dos botões) |
| Capa de Reels no feed | 1080×1920, mas o feed mostra o centro 1080×1350 | conteúdo essencial na faixa central |
| Carrossel | 2–10 peças do mesmo tamanho | ver skill editor-carrossel para padrões RP News |
| Facebook / LinkedIn post | 1200×1500 (4:5) ou 1200×1200 | — |
| Link / OG image | 1200×630 | texto no centro, margem 80 |
| LinkedIn banner perfil | 1584×396 | foto do perfil cobre o canto inferior esquerdo |
| YouTube thumbnail | 1280×720 | canto inferior direito tem o tempo do vídeo; texto ≥ 90 px |
| YouTube banner | 2560×1440 | área segura central 1546×423 |
| Apresentação | 1920×1080 (16:9) | margem 96–120 |
| Pinterest | 1000×1500 | — |
| WhatsApp status | 1080×1920 | igual story |
| Banner site hero | 1920×800 / 1440×600 | conteúdo em 1200 central |
| E-mail header | 1200×400 (exibido em 600) | texto ≥ 40 px |
| Flyer A5 / A4 impressão | A5 1748×2480, A4 2480×3508 (300 dpi) | sangria 3 mm (≈ 35 px a 300 dpi) além do tamanho, margem interna 5 mm (≈ 60 px); exporte com `--scale 1` já no tamanho de 300 dpi e diga ao usuário que a gráfica pode pedir CMYK/PDF-X (o PDF daqui é RGB) |
| Cartão de visita | 1063×650 (90×55 mm a 300 dpi) + sangria | — |
| Convite digital | 1080×1920 ou 1080×1350 | — |
| Cardápio A4 | 2480×3508 | — |

Para peças muito grandes (A4 300 dpi), construa o HTML em escala 1 (px reais) ou construa em 1/2 e
exporte com `--scale 2`.
