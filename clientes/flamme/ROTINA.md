# Flamme (@flamme_mkt) · 5 carrosséis por dia (automático)

Todo dia, inclusive sábado, domingo e feriado, sem aprovação. Horários (Brasília): **08h, 11h, 13h, 18h, 21h**.
Plataforma da Flamme, cliente 12. Referência de formato: @brandsdecoded__ (manchete longa em duas cores, etiqueta de editoria).

## Passo a passo

1. `DIA=$(TZ=America/Sao_Paulo date +%F)` (a rotina roda de madrugada e programa o próprio dia).
2. `python3 clientes/flamme/publicar.py $DIA --checar`. Se os 5 horários já estiverem programados, pare.
3. `python3 clientes/flamme/publicar.py --historico 30` para não repetir tema, marca nem ângulo.
4. Pesquise e escolha **5 temas diferentes** (ver "Linha editorial"). Leia a matéria inteira de cada um.
5. Para cada horário crie `carrosseis/flamme-diario/$DIA/HHh/` com `img/` (fotos da matéria/da marca) e `roteiro.json`
   no formato do cabeçalho de `clientes/flamme/gerar.py`. Rode `python3 clientes/flamme/gerar.py .../roteiro.json`.
6. Abra os PNGs (ou monte uma folha) e confira: nada cortado, foto boa, texto legível, sem repetir a mesma foto em vários quadros.
7. `python3 clientes/flamme/publicar.py $DIA` e confira na saída: 5 posts `agendado`, 6 imagens cada.
8. Commit de `carrosseis/flamme-diario/$DIA/` (os PNGs ficam fora pelo .gitignore) e push no branch.

## Linha editorial (o foco é MARKETING e PUBLICIDADE)

Pense como a Brands Decoded: a história e a estratégia por trás das marcas, campanhas e criadores.
Editorias principais (pelo menos 4 dos 5 posts do dia):
- **Publicidade**: campanhas, filmes, agências, ideias criativas, prêmios (Effie, Cannes, Caboré...).
- **Decodificando marcas**: como uma marca cresceu, virou fenômeno, mudou de posicionamento, faturou X.
- **Decodificando criadores**: criadores que viraram negócio, executivos que viraram criadores, creator economy.
- **Negócios**: patrocínios (BBB, futebol, festas), verbas, aquisições, finanças do marketing, resultados de marcas.
- **Cultura pop**: marcas e memes, nostalgia, fenômenos que todo mundo comenta.
- **IA e ferramentas**: novidades de IA e redes sociais que mudam o trabalho de quem faz marketing.
- **Mídia e redes**: mudanças no Instagram, TikTok, YouTube, relatórios de tendências (ex.: Pinterest Predicts).
Editorias ocasionais (no máximo 1 por dia, só se for muito forte): **Promoção Absurda**, **Lançamentos**,
**Oportunidades** (programas, bolsas, editais para quem trabalha com marketing), **Ativações**.

Regras:
- 5 editorias diferentes no dia. Nada de ativação/RP como foco.
- **Verificação obrigatória (cautela sempre):**
  - Data: confira a data de publicação de cada matéria. No ABC da Comunicação use
    `curl -s "https://www.abcdacomunicacao.com.br/wp-json/wp/v2/posts?slug=SLUG&_fields=date"`.
    Só entra notícia dos **últimos 7 dias**. Página com data de hoje no topo não prova nada (foi assim que entrou uma notícia
    de agosto por engano).
  - Fatos: confirme nomes, números, preços e datas em **pelo menos 2 fontes** (busca na web). Se não confirmar, tire o dado.
  - Promoção ou inscrição: confira se ainda está valendo hoje.
  - Para ver as notícias mais recentes do ABC: `.../wp-json/wp/v2/posts?per_page=50&after=AAAA-MM-DDT00:00:00&_fields=date,slug`.
- **Onde pesquisar (os maiores de publicidade, marketing, negócios e entretenimento):** Meio & Mensagem, Propmark,
  B9, ABC da Comunicação, Mundo do Marketing, Promoview, Exame, Forbes Brasil, Valor, InfoMoney, StartSe, PEGN, g1,
  Omelete, Terra e GQ, além de salas de imprensa das marcas e o próprio Instagram/sites oficiais das campanhas.
  Use a busca na web para descobrir as pautas e leia a matéria nos sites que abrirem. Se um site bloquear o acesso (403),
  não tente contornar: use outra fonte da mesma notícia.
- **Foto nunca cortada.** Vertical é a melhor para a capa (ocupa a tela toda). Horizontal também pode: o gerar.py mostra
  a foto inteira no alto, na proporção dela, com o texto embaixo. Só use foto com boa resolução (1000px ou mais no lado maior)
  e em que o assunto esteja visível inteiro. Para achar fotos verticais: `python3 clientes/flamme/fotos.py URL ...`.
- **Confira a data da notícia** na matéria (e em outra fonte). Só entra o que é dos últimos 7 dias.
- **Rosto chama atenção: use sempre que puder.** Se a notícia envolve um famoso, criador, executivo ou qualquer pessoa
  conhecida, a capa (ou pelo menos um slide) deve mostrar o rosto dela. Procure na própria matéria, em matérias antigas
  sobre a pessoa (no ABC: `.../wp-json/wp/v2/media?search=NOME`), na sala de imprensa ou no Wikimedia Commons.
  Produto sozinho na capa só quando não existir foto da pessoa.
- Fotos: use as da matéria e as oficiais da marca, com crédito ("Imagens: Divulgação/Marca · Fonte: Veículo").
  Prefira notícias com foto grande (1000px ou mais). Não repita a mesma foto em vários quadros do mesmo slide.

## Texto

- Capa: manchete longa em 2 partes. O fato em branco + a curiosidade em `<em>` (terracota), muitas vezes com pergunta
  ("como...", "por que...?", "o que..."). Igual às capas da referência.
- Máximo 6 slides: capa + 4 internos + slide final (fixo, já aprovado, vem do config.json).
- Internos completos e informativos: título com ênfase + 1 ou 2 parágrafos com os dados concretos (nomes, números, datas,
  agência, quem disse). Último interno = análise ("por que isso funciona", "o que aprender").
- Varie os layouts internos (fundo, foto-topo, duas, foto-meio, foto-baixo, passos, número, texto). Use foto em pelo menos 2.
- Linguagem simples, direta, brasileira. Sem travessão (—), sem clichê de IA, sem exagero.
- Legenda (`legenda` no roteiro): gancho, 2 a 3 frases de contexto, uma pergunta para comentar, "Fonte: ...", 4 a 6 hashtags.
