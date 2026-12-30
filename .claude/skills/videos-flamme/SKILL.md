---
name: videos-flamme
description: Cria Reels animados de 1 minuto (1080x1920) no padrão Flamme, com roteiro de gancho e mistério, narração masculina em português, legenda sincronizada, efeitos, cidade 3D ou ilustração 2D, cores e @ da Flamme. Use sempre que o usuário pedir vídeo, Reels, animação, roteiro de vídeo narrado ou "vídeo no formato das referências", sobre vender, engajar, viralizar, alcance, posicionamento, conteúdo ou negócios.
---

# Vídeos Flamme

Vídeo narrado e animado, com começo, meio e fim, misterioso e explicativo, feito do zero para cada história.

## Padrão fixo (pedido da Flamme)
- **60 s** (aceitável de 55 a 66), 1080x1920, 30 fps.
- **Gancho** nos primeiros 3 a 6 s: cria dúvida, curiosidade ou necessidade de continuar.
- **Narração de homem**, explicando a história. Legenda sincronizada sempre.
- **Sem personagens fixos**: criar os que a história pedir.
- **Cores:** branco `#ffffff`, gelo `#f1eef0`, terracota `#922f11` / `#b4441f`; preto `#241c20` só em pontos. Fonte Montserrat.
- **Sem logo.** Só o **@ da Flamme, bem pequeno**, no topo (campo `arroba` do `roteiro.json`; nunca inventar o @). O encerramento mantém a pergunta e o "Comente …", também sem logo.
- **Público:** quem quer vender, engajar, viralizar, ter alcance, abrir ou alavancar um negócio, falar a língua do público, se posicionar, criar conteúdo.

## Produção diária (pedido da Flamme: 5 Reels por dia)
1. `git fetch origin claude/laughing-newton-de0tlg && git checkout claude/laughing-newton-de0tlg` e `bash scripts/preparar.sh`.
2. Ver o que já existe: `GET https://plataforma-flamme.andrezaoli.workers.dev/api/demandas?cliente=<id da Flamme>` (o acesso é autenticado pelo proxy; qualquer valor em `Authorization: Bearer`). **Não repetir tema, gancho nem palavra de comentário.** Conferir se algum Reels deu erro (`erro_publicacao`) e avisar.
3. Cinco vídeos, cinco temas diferentes (vender, engajar, viralizar, alcance, abrir/alavancar negócio, posicionamento, linguagem do público, conteúdo), alternando o `mundo`: `madrugada`, `colunas`, `padaria`, `porta` (em `motor/mundos.js`; criar mundos novos para não cansar).
4. **Gancho esquisito**, que deixa dúvida: cena impossível ou contradição dita com naturalidade ("Tem alguém no seu perfil às duas da manhã", "Alguém trancou a porta da sua loja", "A padaria ficou famosa e vendeu menos pão"). A resposta só vem no meio.
5. Descrever tudo no `videos/<slug>/roteiro.json` (`mundo`, `arroba` `@flamme_mkt`, `legenda` do post, `cenas[].visual`, última cena com `fim`). Gerar com os atalhos de `videos/comum.py` (exemplo: `videos/gerar_dia3.py`). 230 a 260 palavras.
6. `audio.py` (conferir 55 a 66 s), `render.cjs --quadros`, **olhar os quadros** (nenhum cartão cobrindo outro), `render.cjs`.
7. Agendar cada um 15 minutos depois de cada carrossel do dia (ler os `agendado_para` dos carrosséis; padrão 08:15, 11:15, 13:15, 18:15, 21:15): `python3 scripts/publicar.py videos/<slug> AAAA-MM-DDTHH:MM-03:00`. **Reels normal** (autorizado pela Flamme em 28/12/2026): o Instagram recusou Reels de teste porque a conta não atinge o requisito de seguidores. Só voltar ao teste se a equipe pedir.
   - **Não usar** `/publicar-agora` para vídeo: a chamada é cortada antes de o Instagram processar e a demanda fica presa em "publicando". Para publicar já, agendar para daqui a 1 minuto (a rotina publica 2 a cada 5 minutos).
8. Commitar os `roteiro.json` e avisar no chat o que foi agendado, com as palavras de comentário que a equipe precisa responder.

## Fluxo
1. **Pauta.** Se o usuário não trouxe o tema, proponha 3 temas, cada um com a frase de gancho. Se trouxe, siga.
2. **Roteiro** conforme `references/roteiro.md`. Mostre ao usuário e espere o OK (refazer roteiro é barato; refazer vídeo, não). Pule a espera só se ele pedir o vídeo direto.
3. **Formato** conforme `references/formatos.md`. Varie em relação ao vídeo anterior.
4. **Montar.** Crie `videos/<slug>/` na raiz do projeto com `roteiro.json` e `cenas.js`, partindo de `exemplos/vitrine/`.
5. **Produzir:**
   ```bash
   S=.claude/skills/videos-flamme
   bash $S/scripts/preparar.sh                      # uma vez por sessão
   python3 $S/scripts/audio.py videos/<slug>        # narração, efeitos e tempos
   node $S/scripts/render.cjs videos/<slug> --quadros 1,8,15,22,30,40,50,58
   node $S/scripts/render.cjs videos/<slug>         # MP4 em videos/<slug>/saida/
   ```
6. **Conferir antes de entregar** (olhe os quadros): gancho legível no 1º segundo; nenhum cartão cobrindo outro ou a legenda; @ visível e pequeno; acentos certos; duração dentro do alvo.
7. **Entregar** o MP4, a legenda do post e a palavra-chave. Avise que alguém precisa responder quem comentar (ou configurar a automação).

## `roteiro.json`
`titulo`, `arroba`, `velocidade` (padrão 1.50), `volume_efeitos` (padrão 0.3; a voz deve ficar sempre bem na frente), `volume_trilha` (só vale se houver `musica.mp3`) e `cenas[]`:
- `id`, `fala` (vira narração **e** legenda)
- `dito` (opcional): grafia só para a voz pronunciar certo, ex. "Flâmi"
- `efeitos` (sempre usar): `{"som", "palavra"}` toca quando a palavra é dita; `{"som", "t"}` em segundos da cena. Opcionais `mais` (deslocamento), `n`, `vezes`, `cada`, `volume`. Sons: `whoosh` (automático em cada troca de cena), `pop`, `clique`, `tecla`, `ding`, `erro`, `impacto`, `subida`, `moeda`, `brilho`. Um efeito a cada 2 ou 3 s, no instante em que algo aparece na tela.
- `pausa_antes`, `pausa_depois` (opcionais)

## `cenas.js`
Só quando o vídeo precisa de animação própria (sem `mundo` no roteiro). Exporta `default async ({ palco, cena, quando, tempos, util })` que devolve `(t, idDaCena) => ({ html, semLegenda?, marcaClara? })`.
- `cena('id').ini/.fim` e `quando('id','palavra')` amarram a animação à fala.
- Tudo deve depender só de `t` (sem `Math.random`, timers ou animação CSS).
- Kits: `/motor/mundo3d.js` (`mundo, rua, loja, predio, arvore, pessoa, placa, caixa, THREE`) e `/motor/ilustra2d.js` (`svg, fundo, boneco, fachada, celular`). Classes prontas em `motor/estilo.css` (`titulo, selo, card, linha, bolha, comente, fim`). Se a história pedir algo que não existe, desenhe na própria cena.

## Voz
**Padrão escolhido pela Flamme: Jeff** (Piper, dados CC0), `velocidade` 1.50, sem pausas arrastadas. Não trocar de voz nem de ritmo sem pedido. É sintética. Para mais naturalidade, coloque gravações em `videos/<slug>/voz/<id_da_cena>.wav` (pessoa real, ou TTS do Higgsfield/Descript). Antes de usar serviço pago, informe o custo e peça OK. A voz não pode ser conferida de ouvido por Claude: peça ao usuário para ouvir nomes e estrangeirismos.

## Energia
A Flamme quer narração **rápida e dinâmica** e **sem música de fundo** (só voz e efeitos; música apenas se pedirem, via `videos/<slug>/musica.mp3` licenciada). A energia vem da voz (ritmo que varia por frase, `tom` 1.0, exclamações no `dito`), do movimento constante, dos pulos, do "soco" de câmera e do confete.

## Limites
- Não copiar personagens, arte, textos, trilha ou marca dos vídeos de referência: só o formato.
- Não inventar estatísticas, depoimentos ou resultados. Exemplos de loja são fictícios.
- Efeitos são sintetizados pelo script. Música em alta do Instagram, se quiserem, se adiciona na hora de postar.
