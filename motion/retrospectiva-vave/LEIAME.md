# Retrospectiva 2026 — Igreja Vave (modelo de motion)

Horizontal 16:9, renderizado em 4K (3840×2160) e 1080p. Fundo preto, branco como cor principal, vermelho só em detalhes. Fonte Montserrat (arquivos em `fontes/`).

## Como trocar o conteúdo
Tudo fica no bloco `CONFIG` no começo do script de `index.html`:
- `numeros.*.num`: os dígitos finais do odômetro (ex.: `'01250'`).
- os textos de cada cena (`sobr` = linha vermelha pequena, `tit` = título, `par`/`pos` = texto de apoio).
- `midias.M01…M21`: põe o arquivo em `midias/` e preenche `src` (ex.: `src:'midias/firsts1.mp4'`). Vídeo vertical 9:16, sem áudio; começa a tocar no instante em que o quadro abre.

## Mapa dos quadros de vídeo
| Código | Onde aparece |
|---|---|
| M01 | Visitantes |
| M02 | Batismos |
| M03 | Apresentação de bebês |
| M04, M05 | Ministério Firsts |
| M06, M07 | Ministério Flechas |
| M08, M09 | Cultos sobrenaturais |
| M10, M11 | Emaús |
| M12–M21 | Retrospectiva rápida: 2 por ano, 2022 → 2026 |

## Roteiro (77 s)
0–9 s roleta de anos 2022→2026 · 2026 expande e a tela fica branca ("Tudo o que nós vivemos em 2026")
9–24 s números com odômetro (visitantes, batismos, apresentações)
24–50 s Firsts, Flechas, Cultos sobrenaturais, Emaús
50–61 s "E isso foi o que vivemos para chegar até aqui" + retrospectiva rápida por ano
61–68 s agradecimentos (Deus, pastores, você)
68–77 s 2026 → 2027 + mensagem final + assinatura/logo

## Renderizar
`node render.cjs --saida retrospectiva_4k.mp4` (escala 2 = 4K; `--escala 1` = 1080p; `--fps 60` para mais fluidez no telão).
Pré-visualizar no navegador: abrir `index.html?play` ou `index.html?t=12.5`.
