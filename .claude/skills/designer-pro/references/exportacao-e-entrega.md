# Exportação e entrega

## O que o `exportar.sh` produz

| Arquivo | Para quê |
|---|---|
| `peca-NN.png` / `.jpg` | artes finais (postar, enviar) — `--scale 2` para impressão/retina |
| `preview.png` | visão geral de todas as peças |
| `<nome>.pptx` | **editável**: Canva, Google Slides, PowerPoint, Keynote. Um arquivo por tamanho de peça (`<nome>-1080x1350.pptx`, `<nome>-1080x1920.pptx`) |
| `<nome>.pdf` | artes em alta num PDF só (Figma, Canva, gráfica, aprovação) |
| `fontes/` | TTF das fontes do Google usadas (subir no Canva se ele trocar a fonte) |
| `export/` | camadas intermediárias (não versionar) |
| `conferencia/` | PPTX renderizado pelo LibreOffice × PNG original com nota (não versionar) |

## Como cada coisa vira camada no PPTX

| No HTML | No PPTX |
|---|---|
| Texto em elemento real | caixa de texto editável (fonte, tamanho, cor, peso, itálico, sublinhado, caixa-alta, espaçamento) |
| `<span class="marca-texto">` | realce (highlight) editável |
| Elemento com `background-color` sólido / contorno | retângulo editável (raio e opacidade preservados) |
| `border-bottom` etc. | linha editável |
| `::before/::after` com cor sólida e `position:absolute` | retângulo/linha editável |
| `.media` (foto + overlay) | imagem já com o overlay — trocável no Canva ("substituir") |
| `div.fx`, gradientes, SVG, textura | imagem PNG transparente na posição exata |
| Texto girado, com gradiente ou contorno; `[data-raster]` | imagem (não editável) — avisado no export |
| `box-shadow`, `backdrop-filter`, `mix-blend-mode` fora de `.media` | perdidos ou aproximados — evite fora de `.media`/`.fx` |

## Conferência

O passo 5 renderiza o PPTX no LibreOffice com as fontes certas e compara com o PNG (`--modo copia`).
Meta ≥ 85 por peça. Problemas típicos e correção:

- **Texto quebrando em mais linhas** → a caixa ficou justa: dê `max-width` maior/folga no HTML ou
  quebras manuais com `<br>`.
- **Título deslocado na vertical** → entrelinha muito apertada (< 0,85): ajuste para ≥ 0,85 ou aceite
  ±10 px.
- **Elemento sumiu** → estava em pseudo-elemento com gradiente ou texto em `content:` (o export avisa);
  transforme em elemento real.
- O Canva pode diferir levemente do LibreOffice (kerning, entrelinha). Diga isso ao usuário.

## Links e envio

1. `git add designs/<projeto>` (o `.gitignore` de `designs/` já exclui `export/`, `conferencia/` e zooms
   da análise), commit e push no branch de trabalho.
2. Links diretos (repositório privado: abre com login no GitHub):
   `https://github.com/<dono>/<repo>/raw/<branch>/designs/<projeto>/<arquivo>`
   Descubra dono/repo com `git remote get-url origin` e o branch com `git branch --show-current`.
   Codifique espaços e acentos no caminho (use nomes de arquivo sem acento e sem espaço).
3. SendUserFile: `preview.png` (display render) + `.pptx` e `.pdf` (display attach).
4. Instruções curtas de importação:
   - **Canva:** Página inicial → Criar design → Importar arquivo → `.pptx`. Cada slide vira página
     editável. Foto: clique → Substituir. Fonte trocada: Kit de marca → Fontes → enviar TTF de `fontes/`.
   - **Google Slides:** Arquivo → Importar slides → Upload.
   - **PowerPoint / Keynote:** abrir o arquivo.
   - **Figma:** arrastar o PDF (vira camadas de imagem) ou os PNG.

Nunca publique/agende ou envie para plataformas de terceiros sem o usuário pedir. Para agendar no
Instagram, use o conector Meta Business (ver skill editor-carrossel, etapa 8), com confirmação.
