# Estilos e técnicas

## Parte 1 — Catálogo de estilos (identifique e nomeie)

| Estilo | Traços que o definem | Armadilha |
|---|---|---|
| **Minimalismo de luxo** | muito respiro, serifa fina ou sans leve, neutros quentes, foto com sombra suave, caixa-alta espaçada | encher de elementos; preto puro |
| **Editorial de revista** | serifa display grande + sans pequena, itálico em palavra-chave, grid rígido, legendas e créditos miúdos, foto sangrada | hierarquia sem contraste |
| **Suíço / International** | grid visível, sans neo-grotesca, alinhamento à esquerda, assimetria, cor plana, números grandes | centralizar tudo |
| **Neo-brutalismo** | contorno preto 3–4 px, sombra dura deslocada (8px 8px 0 #000), cores saturadas chapadas, cantos retos ou pequenos | sombra com desfoque |
| **Brutalismo tipográfico** | fonte gigante cortada pela borda, sobreposição, mono, preto/branco + 1 cor ácida | ficar ilegível sem intenção |
| **Bold promo / varejo** | condensada pesada, preço gigante, selos, cor forte, recorte de produto com sombra | poluição sem hierarquia |
| **Y2K / cromado** | gradientes iridescentes, cromo, estrelas brilhantes, fontes arredondadas/bolha, glow | glow exagerado em tudo |
| **Glassmorphism** | cartões translúcidos com `backdrop-filter: blur`, bordas 1 px claras, fundo com manchas de cor | baixo contraste no texto |
| **Colagem / scrapbook** | recortes de papel, fita adesiva, rasgo, rotações ±3°, grão, sobreposição, manuscrito | tudo alinhado demais |
| **Orgânico / natural** | tons terrosos, formas blob, serifa suave (Fraunces), texturas de papel, ilustração | saturação alta |
| **Tech / SaaS** | escuro azulado, gradientes neon sutis, grid de pontos, mono, cartões com raio 16–24 | excesso de efeitos |
| **Corporativo limpo** | sans neutra, azul/neutros, ícones de traço único, muito alinhamento | genericidade (falta 1 traço autoral) |
| **Retrô 70/80** | serifas gordas (Cooper), paleta mostarda/laranja/marrom, faixas arco-íris, grão | cores digitais "limpas" |
| **Risografia / meio-tom** | 2–3 cores chapadas sobrepostas em multiply, desalinhamento leve, retícula | cores sem multiply |
| **Bento / dashboard** | grade de cartões de tamanhos variados, raio igual, ícones, números | raios inconsistentes |
| **Fotografia hero** | foto dominante, texto mínimo, logo pequeno | texto sobre o rosto/ponto focal |

Se a referência mistura estilos, descreva como "base X + traço de Y".

## Parte 2 — Receitas CSS (estrutura exportável)

> Efeito = `div.fx` próprio, sem texto dentro, ou dentro de `.media`. Assim vira imagem no PPTX e
> o texto por cima continua editável.

**Grão / ruído**
```html
<div class="fx grao"></div>  <!-- já no template; opacity .04–.12 -->
```

**Papel / textura**: baixe textura licenciada em `img/` e use como `.media` de fundo com `mix-blend-mode: multiply`.

**Duotone**
```html
<div class="media" style="inset:0">
  <img src="img/foto.jpg" style="filter:grayscale(1) contrast(1.1)">
  <div style="position:absolute;inset:0;background:#1B1464;mix-blend-mode:lighten"></div>
  <div style="position:absolute;inset:0;background:#FF6B9A;mix-blend-mode:multiply"></div>
</div>
```

**Meio-tom (halftone)**
```css
.halftone{background-image:radial-gradient(circle, #000 32%, transparent 33%);background-size:10px 10px;mix-blend-mode:multiply;opacity:.35}
```

**Sombra dura (neo-brutalismo)** — elemento com contorno + bloco deslocado real (exporta melhor que box-shadow):
```html
<div class="abs" style="left:88px;top:408px;width:600px;height:200px;background:#000"></div>
<div class="abs" style="left:80px;top:400px;width:600px;height:200px;background:#FFE14D;border:4px solid #000"></div>
```

**Sombra suave realista (produto)**: `filter: drop-shadow(0 30px 40px rgba(0,0,0,.25))` no `<img>` PNG recortado (dentro de `.media`).

**Glow / neon** (vira imagem no PPTX se aplicado ao texto; prefira glow num `div.fx` atrás do texto):
```css
.glow{background:radial-gradient(closest-side, rgba(255,0,200,.55), transparent);filter:blur(20px)}
```

**Vidro**
```css
.vidro{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.35);backdrop-filter:blur(24px);border-radius:24px}
```
(o desfoque não vai para o PPTX — lá fica o cartão translúcido; avise o usuário.)

**Mesh / aurora**
```html
<div class="fx" style="inset:-10%;filter:blur(70px);background:
  radial-gradient(40% 40% at 20% 30%, #7B5CFF 0, transparent 70%),
  radial-gradient(35% 35% at 80% 20%, #FF5C8A 0, transparent 70%),
  radial-gradient(45% 45% at 60% 85%, #34D2C6 0, transparent 70%)"></div>
```

**Texto vazado (contorno)**: `color:transparent;-webkit-text-stroke:2px #111` (vira imagem).

**Texto com gradiente**: `background:linear-gradient(...);-webkit-background-clip:text;color:transparent` (vira imagem).

**Marca-texto**: `<span class="marca-texto">palavra</span>` (exporta como realce editável).

**Sublinhado desenhado / rabisco**: SVG em `div.fx` posicionado sob a palavra.

**Papel rasgado**: PNG com borda rasgada (gerar com PIL: máscara com ruído na borda) em `.media`.

**Fita adesiva**: `div.fx` 160×44, `background:rgba(240,230,200,.75)`, `transform:rotate(-6deg)` (vira imagem).

**Recorte de pessoa/produto (sem fundo)**: se o usuário enviar foto, remova fundo com `rembg` se disponível
(`pip install rembg`) ou peça PNG sem fundo; contorno branco "sticker": `filter: drop-shadow(0 0 0 #fff)` repetido 4× (±4px).

**Cantos e molduras**: raio medido; moldura passe-partout = `.media` com `inset: 48px`.

**Ícones**: SVG inline de uma família só (Lucide, Phosphor, Tabler), traço igual ao da referência.
Busque o SVG em unpkg (`https://unpkg.com/lucide-static/icons/<nome>.svg`) e salve em `img/`.

**Elementos que sangram de uma peça para outra (carrossel)**: posicione o mesmo elemento com `left`
negativo na peça seguinte (ex.: peça 1 `left:900px`, peça 2 `left:-180px`).

## Parte 3 — Acabamento profissional (o que faz parecer "de estúdio")

- Micro-tipografia: data, número da edição, crédito da foto, coordenadas, "©" — pequeno (18–22 px), tracking alto.
- Alinhamento óptico: letras redondas e pontuação ligeiramente para fora da margem em títulos grandes
  (`margin-left:-0.04em` no título).
- Consistência obsessiva: mesma espessura de linha, mesmo raio, mesma distância do rodapé em todas as peças.
- Uma surpresa controlada por peça (palavra em itálico, elemento cortado, cor ácida em um ponto).
- Nada encostando na borda sem intenção; nada "quase alinhado".
