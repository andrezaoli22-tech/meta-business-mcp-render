# Leitura forense de referência

Objetivo: transformar uma imagem em **especificação**. Quem lê a ficha deve conseguir recriar a peça
sem ver a referência. Trabalhe de fora para dentro: formato → estrutura → tipografia → cor → imagem →
detalhes → ritmo.

## Protocolo (nesta ordem)

1. **Primeiro olhar (3 segundos).** Anote a sensação: premium? jovem? técnico? artesanal? barulhento?
   Qual é a primeira, a segunda e a terceira coisa que o olho vê? Essa ordem É a hierarquia a replicar.
2. **Formato e escala.** Proporção, tamanho real, formato-alvo e fator de escala (o script dá). Todas as
   medidas da ficha devem estar **no tamanho final** (ex.: 1080 de largura).
3. **Estrutura.** Sobre o `-grid.png`: onde estão as bordas de conteúdo? Quantas colunas implícitas?
   O título começa em qual fração da altura? Há eixo central? Algo sangra (sai da borda)? Simetria?
4. **Medição manual.** Quando precisar de precisão maior, recorte e meça com Python:
   ```python
   from PIL import Image; im = Image.open("ref.jpg"); print(im.size)
   im.crop((x0, y0, x1, y1)).resize((w*3, h*3)).save("medir.png")   # amplie a área e leia no Read
   print(im.getpixel((x, y)))                                         # cor exata de um ponto
   ```
   Meça: altura da caixa-alta (cap height) do título → tamanho da fonte ≈ cap height ÷ 0,7 (sans) ou
   ÷ 0,66 (serifas); distância entre linhas de base → entrelinha; espaço entre letras visível → tracking.
5. **Tipografia** (ver `tipografia.md`): classificar, identificar família, pesos, caixa, tracking,
   entrelinha, alinhamento, comprimento de linha, tratamentos (itálico em palavra-chave, marca-texto,
   sublinhado, contorno, mistura serifa+sans).
6. **Cor** (ver `cor-e-luz.md`): paleta medida, papel de cada cor (fundo/texto/apoio/destaque), proporção
   real, temperatura, saturação, onde o destaque aparece e onde **nunca** aparece.
7. **Imagem:** foto/ilustração/3D/colagem? Recorte (sangrado, moldura, círculo, recorte da pessoa sem
   fundo)? Tratamento (P&B, duotone, granulado, desfoque, flash, contraste alto, tons lavados)? Ângulo e
   luz? Quanto da peça ocupa?
8. **Elementos gráficos:** linhas (espessura px, cor, opacidade, onde começam/terminam), formas, ícones
   (família, traço), selos, setas, numeração, logos, padrões, molduras, cantos (raio px), sombras
   (direção, desfoque, dureza), texturas (grão %, papel, ruído).
9. **Detalhes de acabamento** (zooms!): bordas de recorte limpas ou sujas, antialiasing, meio-tom,
   aberração cromática, sobreposição de camadas, transparências, blend modes, micro-tipografia
   (legendas pequenas, créditos, códigos, datas) — são eles que fazem a cópia parecer "de verdade".
10. **Ritmo e sistema (várias peças):** o que se repete em todas (posição do título, rodapé, cor)? Como
    alternam (claro/escuro, foto/texto)? Qual a regra da capa vs. miolo vs. final?
11. **Tom do texto:** comprimento das frases, caixa-alta, números, emojis, pontuação, idioma.

## Ficha DNA (copiar e preencher — números sempre)

```
FICHA DNA — <ref>
0. Sensação / posicionamento: <3 adjetivos> · público: <…> · ordem de leitura: 1) … 2) … 3) …
1. Formato: <LxA> → final <LxA> (escala ×<f>) · área segura usada: <px>
2. Grid: margens L<px> R<px> T<px> B<px> · colunas <n> · gutter <px> · alinhamento <esq/centro/dir/misto>
   · eixo/âncora: <ex.: tudo pendurado na linha y=860> · sangria: <o quê>
3. Tipografia
   - Display: <família ou equivalente> <peso> · <px> · entrelinha <x> · tracking <em> · caixa <alta/baixa/mista>
   - Texto: <família> <peso> · <px> · entrelinha <x> · cor <hex> · largura de linha <n caracteres>
   - Apoio (rótulos, rodapé): <família> <peso> <px> · tracking <em> · caixa
   - Tratamentos: <itálico na palavra-chave / marca-texto / contorno / mistura serifa+sans …>
4. Cor (medida): fundo <hex> <%> · texto <hex> · apoio <hex> <%> · destaque <hex> <%>
   - regra do destaque: <onde aparece> · temperatura <quente/fria> · saturação <baixa/média/alta>
   - contraste título/fundo <n:1> · texto/fundo <n:1>
5. Imagem: <tipo> · recorte <…> · ocupa <%> · tratamento <…> · luz <…> · ponto focal <…>
6. Elementos: linhas <px, cor, opacidade> · formas <…> · ícones <família, traço px> · cantos <px>
   · sombras <x y blur cor> · numeração/paginação <formato e posição> · logo <posição, tamanho>
7. Textura/efeitos: grão <%> · blend <…> · desfoque <…> · outros <…>
8. Espaçamento: unidade-base <px> · título→texto <px> · entre blocos <px> · respiro dominante <onde>
9. Hierarquia: tamanhos relativos (display = <n>× texto) · peso visual 3×3: <foco / respiro>
10. Ritmo (série): <constantes> · <variações> · capa vs. miolo vs. final
11. Texto/voz: <frases curtas, números, caixa-alta, emojis…>
12. Detalhes que denunciam a autoria (os 5 traços mais característicos):
    1) … 2) … 3) … 4) … 5) …
13. O que NÃO fazer (quebraria o estilo): …
14. Incertezas (o que precisa pesquisar/confirmar): …
```

O item 12 é o mais importante: são os traços que, se faltarem, fazem a peça "parecer outra coisa".
Exemplos de traços: "título sempre com uma palavra em itálico serifado no meio de uma sans pesada",
"linha de 2 px que atravessa a peça a 120 px do rodapé", "foto sempre P&B com grão 6% e o destaque
laranja só em um elemento", "números gigantes cortados pela borda".

## Ficha síntese (várias referências)

```
CONSTANTES (o estilo): …
VARIÁVEIS (liberdade): …
CONFLITOS entre referências e decisão: …
```

## Armadilhas comuns

- JPEG comprimido suja a cor: meça a cor no **centro de áreas chapadas grandes**, não nas bordas.
- Prints de celular podem ter UI do app (barra, botões): ignore e meça só a peça.
- Fundo "branco" quase nunca é #FFFFFF; "preto" quase nunca é #000000. Meça.
- Tamanho de fonte em print reduzido: converta pela escala antes de anotar.
- Foto escura com texto claro: o texto pode ter sombra/overlay sutil — veja no zoom.
