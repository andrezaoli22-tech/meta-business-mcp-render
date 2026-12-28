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
- Notícia real e atual (de preferência dos últimos 7 dias). Confirme os fatos na matéria. Não invente número.
- Fontes boas: ABC da Comunicação, Meio & Mensagem, Propmark, Mundo do Marketing, Exame, Forbes, B9, sites das marcas.
  Se um site bloquear o acesso (403), não tente contornar: use outra fonte da mesma notícia.
- **Capa só com foto VERTICAL** (altura maior que a largura, pelo menos 1000px de altura). Foto horizontal na capa fica
  cortada e feia: o gerar.py recusa. Para achar: `python3 clientes/flamme/fotos.py URL_DA_MATERIA URL_DO_SITE_DA_MARCA ...`
  (sala de imprensa, site da campanha, outras matérias da mesma notícia). Sem foto vertical boa, escolha outro tema.
  Fotos horizontais podem ir nos slides internos (foto-topo, duas, foto-meio, foto-baixo).
- **Confira a data da notícia** na matéria (e em outra fonte). Só entra o que é dos últimos 7 dias.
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
