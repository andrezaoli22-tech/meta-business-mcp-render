# Cor e luz

## Ler a paleta

- Use os HEX do `analisar_referencia.py`, mas **interprete**: o k-means mistura cores de fotos com cores
  gráficas. Separe:
  - **cores do sistema** (chapadas: fundo, blocos, texto, destaque) → vão para os tokens;
  - **cores da foto** → definem o tratamento de imagem, não os tokens.
- Confirme cores chapadas com `im.getpixel()` no centro de uma área grande.
- Anote o papel e a proporção real: o "60-30-10" da referência pode ser 85-10-5 (minimalista) ou
  40-40-20 (pop). Reproduza a proporção medida, não a teórica.
- Neutros têm temperatura: preto quente (#16130F), preto azulado (#0B0E14), branco papel (#F4F0E8),
  branco frio (#F5F7FA). Isso muda o clima inteiro.

## Contraste e legibilidade

- Texto ≥ 4,5:1; título grande ≥ 3:1. O script lista os pares.
- Se a referência tem pouco contraste de propósito (estética lavada), mantenha no título e garanta
  ≥ 4,5:1 no texto pequeno.
- Texto sobre foto: gradiente na região do texto (40–80% de preto) ou foto escolhida com área limpa.

## Harmonias (para estender uma paleta sem fugir do estilo)

- Varie **luminosidade** da mesma matiz para criar apoio (ex.: destaque #FF4D1C → apoio #FFD9CC).
- Cor nova só se a referência usa sistema multicolor; senão derive de matizes existentes.
- Cor de marca do cliente substitui o destaque da referência mantendo **a mesma luminosidade e
  saturação relativas** (se a ref usa um laranja saturado em fundo creme, a marca azul vira azul saturado
  no mesmo creme).

## Gradientes

- Leia direção (ângulo), paradas (posições %) e se é linear, radial ou "mesh" (manchas).
- Mesh/aurora: várias `radial-gradient` sobrepostas + `filter: blur(60px)` num `div.fx`.
- Evite banding: adicione grão 3–5% por cima.
- Gradiente sobre foto para texto: `linear-gradient(180deg, rgba(0,0,0,0) 35%, rgba(0,0,0,.8) 100%)`.

## Tratamento de imagem (reproduzir o "look" da foto)

| Look | Como fazer (CSS no `<img>` ou camada dentro de `.media`) |
|---|---|
| P&B contrastado | `filter: grayscale(1) contrast(1.25) brightness(.95)` |
| Lavado/editorial | `filter: saturate(.75) contrast(.92) brightness(1.05)` + véu creme `mix-blend-mode: soft-light` |
| Duotone | img em grayscale + camada da cor escura com `mix-blend-mode: lighten` e da clara com `multiply` (ver estilos-e-tecnicas.md) |
| Quente/golden hour | `filter: sepia(.25) saturate(1.2) hue-rotate(-8deg)` |
| Frio/tech | `filter: saturate(.8) hue-rotate(8deg) brightness(.95)` + overlay azul 15% `multiply` |
| Flash/paparazzi | `contrast(1.3) brightness(1.1)` + vinheta radial escura |
| Filme/granulado | grão 6–10% + `contrast(1.08)` + leve vinheta |
| Desfoque de fundo | segunda cópia da foto com `blur(30px)` atrás |

Para tratamentos mais pesados (recorte de pessoa, remover fundo, duotone exato), processe com Python/PIL
e salve o arquivo pronto em `img/` — exporta melhor para o PPTX.
