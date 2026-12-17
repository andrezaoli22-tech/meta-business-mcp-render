// Estratégia Nova Flamme: o fluxo da Nova Flamme, seguindo literalmente o mapa mental.
// Não inventar etapas nem reordenar: o mapa manda. A skill `estrategia-nova-flamme` tem a mesma fonte.

export const SECOES = [
  { id: 'estrategia', nome: 'Estratégia' },
  { id: 'conteudos', nome: 'Conteúdos' },
  { id: 'trafego', nome: 'Tráfego' },
  { id: 'bonus', nome: 'Bônus (ferramentas)' },
];

// id, secao, titulo, resumo (o que é, do mapa), perguntas (guia), pronto (critério de conclusão)
export const NOS = [
  {
    id: '1.1', secao: 'estrategia', titulo: 'SWOT',
    resumo: 'Definir o diferencial e contornar adversidades. Pontos fortes e fracos: olhamos para o interno do negócio. Oportunidades e ameaças: olhamos para o externo (não está nas nossas mãos, mas podemos fazer algo para tentar contornar). Fatores externos: economia, tempo etc.',
    perguntas: ['Pontos fortes (interno): o que o cliente faz melhor que os concorrentes?', 'Pontos fracos (interno): onde ele falha ou é mais fraco?', 'Oportunidades (externo): o que no mercado pode ser aproveitado?', 'Ameaças (externo): o que pode atrapalhar e como contornar cada uma?', 'Fatores externos: economia, tempo, sazonalidade etc.', 'Diferencial escolhido: qual é o diferencial que vamos usar?'],
    pronto: '3 ou mais itens por quadrante, 1 diferencial escolhido e uma forma de contornar cada ameaça.',
  },
  {
    id: '1.2', secao: 'estrategia', titulo: 'Posicionamento',
    resumo: 'A única coisa a ser citada, por trás de todo conteúdo estratégico, é a cadeira do cliente no mercado, onde só ele pode sentar.',
    perguntas: ['Quem é o cliente ideal?', 'Que dor ou desejo só este negócio resolve de forma única?', 'Como ele quer ser lembrado?', 'Frase final: a cadeira onde só este cliente pode sentar'],
    pronto: 'Existe 1 frase de posicionamento aprovada.',
  },
  {
    id: '1.3', secao: 'estrategia', titulo: "4 P's",
    resumo: 'Organização da estratégia: Preço, Praça (canais digitais), Produto e Promoção (forma de divulgação).',
    perguntas: ['Preço: qual o preço (ou faixa) de cada produto/serviço?', 'Praça: quais canais digitais o cliente usa ou deveria usar?', 'Produto: o que exatamente é vendido (produto/serviço principal)?', 'Promoção: como ele divulga hoje e como vai divulgar?'],
    pronto: 'Os 4 campos preenchidos com dados reais (nada pendente).',
  },
  {
    id: '1.4', secao: 'estrategia', titulo: '5W2H',
    resumo: 'Plano de ação: o que vai ser feito, por que, como, quem vai fazer e onde vai ser feito. Cada linha ganha responsável e prazo.',
    perguntas: ['O que vai ser feito?', 'Por que vai ser feito?', 'Como vai ser feito?', 'Quem vai fazer (Claude, equipe ou cliente)?', 'Onde vai ser feito?'],
    pronto: 'Tabela completa e responsáveis confirmados.',
  },
  {
    id: '1.5', secao: 'estrategia', titulo: 'Estratégia (caminho até a solução)',
    resumo: 'Os caminhos que o cliente vai dar até chegar na solução: a jornada da pessoa, de não conhecer a marca até comprar ou contratar.',
    perguntas: ['Por quais etapas a pessoa passa até chegar na solução?', 'Qual conteúdo atende cada etapa?', 'Qual anúncio atende cada etapa?'],
    pronto: 'Jornada escrita em etapas, ligada aos conteúdos e ao tráfego.',
  },
  {
    id: '2.1', secao: 'conteudos', titulo: 'Fastfood',
    resumo: 'O tipo de conteúdo que todo mundo gosta. É rápido de fazer, mas faz mal se fizer todos os dias. Existem 2 tipos: COM diálogo (salvar o link da referência e adaptar de forma criativa para o cliente, com o roteiro que você pensou adaptado) e SEM diálogo (salvar o link da referência e só pensar no título adaptado para o nicho do cliente).',
    perguntas: ['Quais links de referência vamos adaptar?', 'Quais serão com diálogo e quais sem diálogo?', 'Quantos por mês (sem exagerar)?'],
    pronto: 'Lista de referências com título ou roteiro adaptado e a frequência definida.',
  },
  {
    id: '2.2', secao: 'conteudos', titulo: 'Freestyle',
    resumo: 'Ter títulos de temas prontos que tenham a ver com o cliente e que ele vai mandar bem no improviso.',
    perguntas: ['Sobre o que o cliente fala com facilidade?', 'Que perguntas os clientes sempre fazem?'],
    pronto: 'Lista de títulos de temas prontos para improviso.',
  },
  {
    id: '2.3', secao: 'conteudos', titulo: 'Meme',
    resumo: 'Separar o link de referência do meme, pedir ao ChatGPT para tirar a parte escrita e devolver a foto perfeitamente. Em seguida, adaptar para o que você pensou para o cliente.',
    perguntas: ['Quais links de memes de referência?', 'Qual a adaptação para o nicho do cliente?'],
    pronto: 'Memes escolhidos com o texto adaptado.',
  },
  {
    id: '2.4', secao: 'conteudos', titulo: 'Séries',
    resumo: 'O formato em séries deve ser pensado para passar por etapas, seja um processo ou uma metodologia. O ideal é gerar 4/5 vídeos de uma só série e, sempre que puder, repetir o formato por mês. Existe um roteiro estruturado de como fazer cada episódio da série.',
    perguntas: ['Qual processo ou metodologia do cliente vira uma série?', 'Quais são as 4/5 etapas (episódios)?', 'Qual o roteiro estruturado de episódio da Nova Flamme?'],
    pronto: 'Série definida com 4/5 episódios, cada um com roteiro.',
  },
  {
    id: '2.5', secao: 'conteudos', titulo: 'Informativos',
    resumo: 'O ideal é reunir todas as informações do negócio em um só lugar, destacando todos os diferenciais. Fazer somente uns 3/4 por mês, mas 1 deles precisa estar fixado no perfil, para que ao entrar o cliente já tenha todas as informações.',
    perguntas: ['Quais informações e diferenciais precisam aparecer?', 'Qual dos 3/4 será o fixado no perfil?'],
    pronto: 'Pauta de 3/4 informativos por mês, com 1 definido como fixado.',
  },
  {
    id: '2.6', secao: 'conteudos', titulo: 'Criativo',
    resumo: 'Um vídeo criativo pode vir de referência ou da sua própria cabeça. Precisa de mais edição e cenas mais trabalhadas, com efeitos sonoros e visuais. Normalmente usado para reforçar o branding da marca com storytelling.',
    perguntas: ['Qual história de marca vamos contar?', 'Qual a referência (ou ideia original)?', 'Quem grava e quem edita?'],
    pronto: 'Briefing de criativo com história, cenas e responsáveis.',
  },
  {
    id: '3.1', secao: 'trafego', titulo: 'Campanha de reconhecimento',
    resumo: 'Meta do gerenciador. Entender quais redes sociais são essenciais para o nicho e impulsionar o perfil (reconhecimento).',
    perguntas: ['Quais redes são essenciais para o nicho?', 'Qual o orçamento e o período da campanha?'],
    pronto: 'Redes definidas e campanha de reconhecimento planejada.',
  },
  {
    id: '3.2', secao: 'trafego', titulo: 'Distribuição',
    resumo: 'Nesta etapa também trabalhamos algumas estratégias de distribuição. Existe um documento que explica cada estratégia (a equipe da Nova Flamme tem esse material).',
    perguntas: ['Quais estratégias de distribuição do documento se aplicam a este cliente?'],
    pronto: 'Estratégias de distribuição escolhidas e ligadas aos conteúdos.',
  },
  {
    id: '3.3', secao: 'trafego', titulo: 'Escala (tráfego pago)',
    resumo: 'Estratégia de tráfego pago. Meta Business, teste rápido: turbine os conteúdos para testar e descobrir rapidamente quais performaram melhor. Gerenciador, escala com objetivo de vendas: assim que tiver as respostas dos conteúdos, suba no gerenciador com o objetivo de vendas. Trabalhe público e local de anúncio.',
    perguntas: ['Quais conteúdos serão turbinados no teste rápido?', 'Qual o público e o local do anúncio?', 'Quando subir a campanha de vendas?'],
    pronto: 'Plano de teste rápido e de escala com público e local definidos.',
  },
  {
    id: '4.1', secao: 'bonus', titulo: 'Ferramentas',
    resumo: 'Organização da estratégia: Miro. Organização das ideias de conteúdo: Whimsical. Organização das demandas dos clientes: (ferramenta a definir). Organização para os clientes: Pode Postar. Funil em quiz: Inlead.',
    perguntas: ['Quais ferramentas este cliente vai usar?', 'Qual ferramenta organiza as demandas dos clientes?'],
    pronto: 'Checklist de ferramentas definido.',
  },
];

export const STATUS_NO = ['pendente', 'andamento', 'aguardando', 'concluido', 'pulada'];
export const RESPONSAVEIS = ['claude', 'equipe', 'cliente'];

export const vazio = () => ({ nos: {}, pendencias: [] });

// Limpa o que vem do navegador antes de gravar.
export function sanear(entrada) {
  const ids = new Set(NOS.map((n) => n.id));
  const nos = {};
  for (const [id, v] of Object.entries(entrada?.nos || {})) {
    if (!ids.has(id) || !v) continue;
    nos[id] = {
      status: STATUS_NO.includes(v.status) ? v.status : 'pendente',
      conteudo: String(v.conteudo || '').slice(0, 30000),
      respostas: (Array.isArray(v.respostas) ? v.respostas : []).slice(0, 12).map((r) => String(r || '').slice(0, 6000)),
      atualizado_em: String(v.atualizado_em || '').slice(0, 40),
    };
  }
  const pendencias = (Array.isArray(entrada?.pendencias) ? entrada.pendencias : []).slice(0, 200).map((p) => ({
    id: String(p.id || crypto.randomUUID()).slice(0, 60),
    no: ids.has(p.no) ? p.no : '',
    texto: String(p.texto || '').slice(0, 500),
    resp: RESPONSAVEIS.includes(p.resp) ? p.resp : 'equipe',
    prazo: /^\d{4}-\d{2}-\d{2}$/.test(p.prazo || '') ? p.prazo : '',
    feito: Boolean(p.feito),
  })).filter((p) => p.texto);
  return { nos, pendencias };
}

export const noAtual = (dados) => NOS.find((n) => !['concluido', 'pulada'].includes(dados.nos?.[n.id]?.status)) || null;

// Texto com o que já foi decidido, para a IA do Estúdio respeitar a estratégia Nova Flamme.
export function resumoDecisoes(dados) {
  const partes = [];
  for (const n of NOS) {
    const v = dados.nos?.[n.id];
    if (v?.status === 'concluido' && (v.conteudo.trim() || v.respostas?.some((r) => r.trim()))) partes.push(`### ${n.id} ${n.titulo}\n${respostasTexto(n, v)}${v.conteudo.trim().slice(0, 4000)}`);
  }
  return partes.join('\n\n');
}

export function mapaTexto() {
  return NOS.map((n) => `${n.id} ${n.titulo} (${SECOES.find((s) => s.id === n.secao).nome})\n  O que é: ${n.resumo}\n  Pronto quando: ${n.pronto}`).join('\n');
}

// Respostas por pergunta (uma caixinha para cada) em texto, para a IA.
export function respostasTexto(n, v) {
  const linhas = n.perguntas.map((q, i) => (v?.respostas?.[i]?.trim() ? `- ${q}\n  Resposta: ${v.respostas[i].trim().slice(0, 1500)}` : '')).filter(Boolean);
  return linhas.length ? `${linhas.join('\n')}\n` : '';
}
