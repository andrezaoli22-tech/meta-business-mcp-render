# Pesquisa e imagens

## Quando pesquisar (não chute)

| Situação | O que buscar | Onde |
|---|---|---|
| Fonte incerta | traços + "font" ; página da candidata | Google Fonts, Fontshare, fonts.adobe.com, MyFonts |
| Designer/estúdio citado | portfólio completo, outras peças da mesma série | Behance, site próprio, Instagram (WebFetch do perfil pode falhar — peça prints) |
| Marca do cliente | logo (SVG/PNG), cores oficiais, manual de marca | site oficial, "brand guidelines <marca>", redes |
| Estilo nomeado | exemplos e características | Behance, Dribbble, Awwwards, Fonts In Use, Savee |
| Tendência atual | "design trends 2026 <segmento>" | WebSearch modo extended |
| Dado, preço, data, fato | fonte primária | site oficial / imprensa — citar em `creditos.md` |
| Tamanho de formato novo | especificação oficial da plataforma | central de ajuda da plataforma |

Registre o que pesquisou e concluiu em `direcao.md` (1 linha por item).

## Imagens

Ordem de preferência:
1. **Fotos do próprio usuário/cliente** (sempre as melhores para a marca — peça se fizer sentido).
2. **Unsplash** (`images.unsplash.com/photo-...?w=2000&q=85`), **Pexels**, **Pixabay** — uso comercial livre.
3. Texturas: Unsplash ("paper texture", "grain"), Pexels.
4. Ícones: Lucide, Phosphor, Tabler (MIT). Ilustrações: unDraw, Open Peeps (verificar licença).
5. Logos de terceiros só quando o cliente tem direito de usar (parceiro, patrocinador) — baixar do site oficial.

Busca: termos em inglês com assunto + contexto + luz/cor + enquadramento
(`woman portrait window light beige`, `minimal product shot shadow beige background`, `aerial city night blue`).
Para achar a URL da imagem: WebSearch "site:unsplash.com <termos>" → abrir a página com WebFetch →
pegar o link `images.unsplash.com/photo-…`. Baixe com `curl -L "<url>?w=2000&q=85" -o img/<nome>.jpg`.

Critérios: combina com a paleta e a luz da referência; tem área limpa onde vai o texto; ≥ 1,2× o tamanho
exibido; sem marca d'água; sem logos de terceiros; pessoas com expressão natural; diversidade quando
houver pessoas. Abra cada imagem com Read antes de usar.

Ajuste a foto ao estilo (ver `cor-e-luz.md`): recorte com PIL para o enquadramento exato, corrija
temperatura/contraste, e salve a versão final em `img/` (o PPTX leva a imagem já tratada).

Registre em `creditos.md`: arquivo · URL · autor · licença.

Nunca: Google Imagens/Pinterest sem licença clara, fotos de perfis de terceiros, imagens geradas que
imitem pessoas reais ou marcas.
