# Megha Veículos · rotina diária de stories (automática)

Roda todo dia às 07h (Brasília) por uma tarefa agendada. Cada execução cria e programa os
**5 stories do dia seguinte** (08h, 09h, 10h, 11h, 12h), publicação automática, **sem aprovação**,
inclusive sábado, domingo e feriado.

## Passo a passo

1. `DIA` = amanhã em America/Sao_Paulo (`TZ=America/Sao_Paulo date -d tomorrow +%F`).
2. `python3 clientes/megha/publicar.py $DIA --checar`. Se já tiver stories programados, pare (não duplica).
3. `python3 clientes/megha/publicar.py --historico 21` para ver o que já saiu e **não repetir** frases, ganchos nem a mesma ordem de layouts.
4. Leia o dia (ver "Personalização") e escreva `clientes/megha/dias/$DIA.json` no formato descrito em `gerar.py`.
5. `python3 clientes/megha/gerar.py clientes/megha/dias/$DIA.json`.
   Abra `carrosseis/megha-diario/$DIA/folha.jpg` e confira cada story. `checagem.json` deve vir sem problemas.
   Se algo encostar, vazar ou ficar feio, encurte o texto e gere de novo.
6. `python3 clientes/megha/publicar.py $DIA`. Confira na saída que os 5 ficaram `agendado`.
7. Commit de `clientes/megha/dias/$DIA.json` e `carrosseis/megha-diario/$DIA/` (sem os PNGs grandes, só jpg/, folha.jpg, textos.json, stories.html) e push.

## Visual (aprovado pela cliente, não mudar)

- Fundo escuro com brilho vermelho, logo branca no topo, marca d'água MEGHA, Montserrat.
- Vermelho só no destaque (`<b>…</b>`). Botão vermelho com ícone do WhatsApp.
- **Nunca** usar foto de carro, enquete, quiz, caixinha ou qualquer interação. Foco em venda.
- Os 5 layouts: `manchete` (sempre o 1º, bom dia), `lista`, `whatsapp`, `empilhado`, `destaque`.
  Use os 5 todo dia, mudando a ordem dos 4 últimos de um dia para o outro.

## Texto

- Venda indireta: desejo de ter carro, facilidade, atendimento, confiança. Linguagem simples, popular, "você".
- Frases curtas. Sem travessão (—), sem "não é só X, é Y", sem clichês de IA, sem exagero.
- Títulos com 3 a 5 linhas curtas; `<br>` onde a quebra fica natural.
- Todo dia um **bom dia** no 1º story, com gancho do dia.
- **Não inventar** preço, taxa, parcela, entrada, bancos, endereço, horário, estoque ou modelo específico.
  Fatos confirmados ficam em `regras.md`; só use o que estiver lá.

## Personalização (ler o dia)

- Dia da semana: segunda (começo, planos), sexta (fim de semana, passeio), sábado/domingo (família, tempo livre, "segunda a gente resolve").
- Começo e fim de mês: salário, planejamento, parcela que cabe no bolso.
- Feriados nacionais e datas comemorativas (Ano Novo, Carnaval, Páscoa, Dia das Mães, Dia dos Pais, Dia do Motorista 25/07, Dia das Crianças, Black Friday, Natal etc.).
- Estações e clima do ano (férias, volta às aulas, viagem de fim de ano).
- O story `destaque` pede uma palavra ou número grande ligado ao dia (ex.: "SEX", "20<span>27</span>", "1º", "FÉRIAS").
