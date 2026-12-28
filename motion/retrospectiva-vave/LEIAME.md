# Retrospectiva 2026 — IVAV · Igreja Volte a Ver (modelo de motion)

Horizontal 16:9, 4K (3840×2160) e 1080p, 30 fps, 1:40 de duração, com efeitos sonoros.
Fundo preto, branco como cor principal, vermelho só em detalhes. Fonte Montserrat (`fontes/`).

## Tempo de cada parte (para preparar os vídeos)
O vídeo começa a tocar no instante em que o quadro abre. "Na tela" = da abertura até fechar.

| Parte | Mídia | Minutagem | Na tela |
|---|---|---|---|
| Abertura (roleta 2022→2026 + tela branca) | — | 0:00–0:09 | — |
| Visitantes | M01 | 0:09–0:14 | ~4,5 s |
| Batismos | M02 | 0:14–0:19 | ~4,5 s |
| Apresentação de bebês | M03 | 0:19–0:24 | ~4,5 s |
| Firsts | M04, M05 | 0:24–0:30 | ~6 s cada |
| Flechas | M06, M07 | 0:30–0:37 | ~6 s cada |
| Cultos sobrenaturais | M08, M09 | 0:37–0:43 | ~6 s cada |
| Emaús | M10, M11 | 0:43–0:50 | ~6 s cada |
| Semear (8 fotos) | F01–F08 | 0:50–0:59 | ~9 s |
| Retrospectiva (vídeo longo + anos fixos) | M12 | 0:59–1:23 | ~20 s |
| Agradecimentos | — | 1:23–1:31 | — |
| 2027 + mensagem final + assinatura | — | 1:31–1:40 | — |

## Como trocar o conteúdo
Tudo fica no bloco `CONFIG` no começo do script de `index.html`: textos, números do odômetro (`num`), anos,
duração do vídeo longo (`retroDuracao`), vídeos (`midias.M01…M12`, arquivo em `midias/`) e fotos (`fotos.F01…F08`).

## Renderizar
`node render.cjs --saida retrospectiva_4k.mp4` (4K com efeitos sonoros; `--escala 1` = 1080p; `--fps 60`; `--audio nao` sem som).
Os efeitos sonoros são gerados por `sons.py` a partir dos eventos que cada cena registra (`som(...)` no index.html).
Pré-visualizar no navegador: `index.html?play` ou `index.html?t=12.5`.
