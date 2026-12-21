// Manual da API para o ChatGPT (GPT personalizado com Ações). Aberto, sem segredos.
// A autenticação é a "Chave do ChatGPT" gerada em Configurações (Bearer).
const id = (nome, desc) => ({ name: nome, in: 'path', required: true, description: desc, schema: { type: 'integer' } });
const corpo = (props, obrig = []) => ({ required: true, content: { 'application/json': { schema: { type: 'object', properties: props, required: obrig } } } });
const ok = { 200: { description: 'OK', content: { 'application/json': { schema: { type: 'object', additionalProperties: true } } } } };
const okLista = { 200: { description: 'OK', content: { 'application/json': { schema: { type: 'array', items: { type: 'object', additionalProperties: true } } } } } };
const txt = (d) => ({ type: 'string', description: d });

export function especificacao(origem) {
  return {
    openapi: '3.1.0',
    info: {
      title: 'Plataforma Flamme',
      version: '1.0.0',
      description: 'Plataforma de social media da agência Flamme: clientes, estratégia do mês, demandas (posts, carrosséis, Reels, stories), aprovação pelo cliente e números do Instagram/TikTok.',
    },
    servers: [{ url: origem }],
    paths: {
      '/api/resumo': { get: { operationId: 'resumoAgencia', summary: 'Visão da agência: clientes, foco do mês, o que está atrasado, vence hoje, em aprovação', responses: ok } },
      '/api/clientes': { get: { operationId: 'listarClientes', summary: 'Lista os clientes (id, slug, nome, @ das redes). Use o id nas outras ações.', responses: okLista } },
      '/api/clientes/{id}': {
        get: { operationId: 'verCliente', summary: 'Cliente completo: cérebro da IA (tom, público, estilos), metas e estratégia do mês atual', parameters: [id('id', 'id do cliente')], responses: ok },
        patch: {
          operationId: 'atualizarCliente',
          summary: 'Atualiza dados do cliente, campos do cérebro ({cerebro:{campo:texto}}) ou metas do mês',
          parameters: [id('id', 'id do cliente')],
          requestBody: corpo({
            segmento: txt('Segmento'),
            instagram: txt('@ do Instagram'),
            tiktok: txt('@ do TikTok'),
            site: txt('Site'),
            cerebro: { type: 'object', description: 'Campos: sobre, publico, tom, pilares, estilo_copy, estilo_legenda, estilo_reels, estilo_carrossel, formato_carrossel, estilo_post, estilo_stories, formato_video, hashtags, evitar, fontes, referencias, concorrentes, exemplos', additionalProperties: { type: 'string' } },
            metas: { type: 'object', description: 'Quantidades do mês', properties: { posts: { type: 'integer' }, reels: { type: 'integer' }, carrosseis: { type: 'integer' }, stories: { type: 'integer' } } },
          }),
          responses: ok,
        },
      },
      '/api/clientes/{id}/estrategias': { get: { operationId: 'listarEstrategias', summary: 'Estratégias dos últimos meses do cliente', parameters: [id('id', 'id do cliente')], responses: okLista } },
      '/api/clientes/{id}/estrategias/{mes}': {
        put: {
          operationId: 'salvarEstrategia',
          summary: 'Cria ou substitui a estratégia do mês (aparece resumida no topo da página do cliente)',
          parameters: [id('id', 'id do cliente'), { name: 'mes', in: 'path', required: true, description: 'AAAA-MM', schema: { type: 'string' } }],
          requestBody: corpo({ foco: txt('Foco do mês em uma frase'), objetivos: { type: 'array', items: { type: 'string' } }, resumo: { type: 'array', items: { type: 'string' }, description: 'Tópicos curtos' }, texto: txt('Estratégia completa') }, ['foco']),
          responses: ok,
        },
      },
      '/api/demandas': {
        get: { operationId: 'listarDemandas', summary: 'Demandas do cliente (status, prazo, tipo, legenda)', parameters: [{ name: 'cliente', in: 'query', required: true, description: 'id do cliente', schema: { type: 'integer' } }], responses: okLista },
        post: {
          operationId: 'criarDemanda',
          summary: 'Cria uma demanda (post, carrossel, reels, story, video)',
          requestBody: corpo(
            {
              cliente_id: { type: 'integer' },
              titulo: txt('Título curto'),
              tipo: { type: 'string', enum: ['post', 'carrossel', 'reels', 'story', 'video', 'outro'] },
              status: { type: 'string', enum: ['briefing', 'producao', 'aprovacao', 'ajustes'] },
              pilar: txt('Pilar de conteúdo'),
              prazo: txt('AAAA-MM-DD'),
              descricao: txt('Briefing, roteiro, texto dos slides'),
              legenda: txt('Legenda pronta para publicar'),
              links: { type: 'array', items: { type: 'string' }, description: 'Links de referência ou do Drive' },
              redes: { type: 'array', items: { type: 'string', enum: ['instagram', 'tiktok', 'linkedin'] }, description: 'Onde publicar (padrão: instagram)' },
              ig_teste: { type: 'boolean', description: 'Instagram: publicar como Reels de teste (vai só para quem não segue, não vai para o feed). Precisa de 1 vídeo.' },
              ig_teste_modo: { type: 'string', enum: ['manual', 'auto', 'repostar'], description: 'manual = lembrete para compartilhar com os seguidores; auto = o Instagram decide; repostar = a plataforma publica o mesmo vídeo como Reels normal em ig_feed_em' },
              ig_feed_em: txt('Data e hora com fuso em que o Reels testado sai no feed (modo repostar) ou em que se confere o resultado'),
              tiktok_modo: { type: 'string', enum: ['rascunho', 'direto'] },
            },
            ['cliente_id', 'titulo']
          ),
          responses: ok,
        },
      },
      '/api/demandas/{id}': {
        get: { operationId: 'verDemanda', summary: 'Demanda completa com arquivos, comentários e histórico', parameters: [id('id', 'id da demanda')], responses: ok },
        patch: {
          operationId: 'editarDemanda',
          summary: 'Edita título, descrição, legenda, prazo, pilar, tipo ou links',
          parameters: [id('id', 'id da demanda')],
          requestBody: corpo({ titulo: txt(''), descricao: txt(''), legenda: txt(''), prazo: txt('AAAA-MM-DD'), pilar: txt(''), tipo: txt(''), links: { type: 'array', items: { type: 'string' } } }),
          responses: ok,
        },
      },
      '/api/demandas/{id}/status': {
        post: {
          operationId: 'mudarStatus',
          summary: 'Move a demanda no quadro. Use status "aprovado" para liberar a demanda. Para agendar, use agendarDemanda.',
          parameters: [id('id', 'id da demanda')],
          requestBody: corpo({ status: { type: 'string', enum: ['briefing', 'producao', 'aprovacao', 'ajustes', 'aprovado'] }, comentario: txt('Opcional') }, ['status']),
          responses: ok,
        },
      },
      '/api/demandas/{id}/comentarios': {
        post: { operationId: 'comentar', summary: 'Comenta numa demanda', parameters: [id('id', 'id da demanda')], requestBody: corpo({ texto: txt('Comentário') }, ['texto']), responses: ok },
      },
      '/api/demandas/{id}/anexar-link': {
        post: {
          operationId: 'anexarArquivo',
          summary: 'Anexa à demanda um vídeo, imagem ou PDF a partir de um link público (inclusive Google Drive), no tamanho e qualidade originais, sem recomprimir. No ChatGPT, use o campo arquivo com o arquivo enviado na conversa.',
          parameters: [id('id', 'id da demanda')],
          requestBody: corpo({ url: txt('Link https direto do arquivo ou link de compartilhamento do Drive (público)'), nome: txt('Nome do arquivo, com extensão (opcional)') }),
          responses: ok,
        },
      },
      '/api/drive/videos': {
        get: {
          operationId: 'listarVideosDrive',
          summary: 'Lista os vídeos de uma pasta do Google Drive (id, nome, tipo, tamanho). Usa a conta do Google conectada na plataforma, então funciona em pastas privadas e compartilhadas.',
          parameters: [
            { name: 'pasta', in: 'query', required: true, description: 'Link ou ID da pasta do Drive', schema: { type: 'string' } },
            { name: 'recursivo', in: 'query', required: false, description: 'true para incluir subpastas (até 3 níveis)', schema: { type: 'boolean' } },
          ],
          responses: ok,
        },
      },
      '/api/drive/transferencias': {
        get: { operationId: 'listarTransferenciasDrive', summary: 'Transferências do Drive recentes e o andamento de cada uma (cada consulta também avança a fila)', responses: okLista },
        post: {
          operationId: 'baixarVideoDrive',
          summary: 'Baixa um vídeo do Drive para o armazenamento da Flamme, no arquivo original (sem recompressão), em partes, aguentando arquivos grandes. Devolve o andamento; se não terminou, consulte statusTransferenciaDrive até status "concluido".',
          requestBody: corpo({ arquivo_id: txt('ID ou link do vídeo no Drive (veja listarVideosDrive)'), cliente_id: { type: 'integer', description: 'Cliente dono do vídeo (opcional)' }, demanda_id: { type: 'integer', description: 'Se informado, o vídeo é anexado a essa demanda ao terminar' } }, ['arquivo_id']),
          responses: ok,
        },
      },
      '/api/drive/transferencias/{id}': { get: { operationId: 'statusTransferenciaDrive', summary: 'Andamento de uma transferência (progresso em %, status baixando/concluido/falhou). Cada consulta avança a transferência.', parameters: [id('id', 'transferencia_id')], responses: ok } },
      '/api/demandas/{id}/anexar-drive': {
        post: {
          operationId: 'anexarVideoDemanda',
          summary: 'Anexa à demanda um vídeo do Drive no tamanho original. Informe transferencia_id (de baixarVideoDrive) ou arquivo_id (baixa e anexa). Se ainda estiver baixando, é anexado sozinho ao terminar; confira com statusTransferenciaDrive.',
          parameters: [id('id', 'id da demanda')],
          requestBody: corpo({ transferencia_id: { type: 'integer' }, arquivo_id: txt('ID ou link do vídeo no Drive') }),
          responses: ok,
        },
      },
      '/api/drive/importar-pasta': {
        post: {
          operationId: 'importarPastaDrive',
          summary: 'Cria uma demanda individual para cada vídeo da pasta do Drive (título = nome do arquivo) e anexa o vídeo correspondente em tamanho original. Vídeos já importados para o cliente são pulados. Combine com ig_teste/ig_teste_modo para criar tudo como Reels de teste.',
          requestBody: corpo(
            {
              cliente_id: { type: 'integer' },
              pasta: txt('Link ou ID da pasta do Drive'),
              recursivo: { type: 'boolean' },
              arquivos: { type: 'array', items: { type: 'string' }, description: 'Opcional: só estes vídeos (ids ou nomes)' },
              tipo: { type: 'string', enum: ['reels', 'video', 'post'], description: 'Padrão reels' },
              status: { type: 'string', enum: ['briefing', 'producao', 'aprovacao', 'ajustes'] },
              redes: { type: 'array', items: { type: 'string', enum: ['instagram', 'tiktok', 'linkedin'] } },
              ig_teste: { type: 'boolean', description: 'Criar como Reels de teste' },
              ig_teste_modo: { type: 'string', enum: ['manual', 'auto', 'repostar'] },
              ig_feed_em: txt('Data e hora com fuso para o feed (modo repostar)'),
              tiktok_modo: { type: 'string', enum: ['rascunho', 'direto'] },
              pilar: txt(''),
              prazo: txt('AAAA-MM-DD'),
              limite: { type: 'integer', description: 'Máximo de vídeos nesta chamada (padrão 30, máx. 100)' },
            },
            ['cliente_id', 'pasta']
          ),
          responses: ok,
        },
      },
      '/api/demandas/{id}/agendar': {
        post: {
          operationId: 'agendarDemanda',
          summary: 'Agenda a demanda aprovada. Com publicar_auto verdadeiro, publica sozinha nas redes marcadas na hora escolhida; confirme o horário com o usuário antes.',
          parameters: [id('id', 'id da demanda')],
          requestBody: corpo({ agendado_para: txt('Data e hora com fuso, ex.: 2026-12-20T18:00:00-03:00 (horário de Brasília)'), publicar_auto: { type: 'boolean', description: 'true publica sozinho; false só lembra a equipe (padrão true)' } }, ['agendado_para']),
          responses: ok,
        },
      },
      '/api/demandas/{id}/cancelar-agendamento': { post: { operationId: 'cancelarAgendamento', summary: 'Cancela o agendamento; a demanda volta para aprovado', parameters: [id('id', 'id da demanda')], responses: ok } },
      '/api/demandas/{id}/publicar-agora': { post: { operationId: 'publicarAgora', summary: 'Publica agora nas redes marcadas na demanda (Instagram, TikTok, LinkedIn). Só depois de confirmar com o usuário.', parameters: [id('id', 'id da demanda')], responses: ok } },
      '/api/aprovacoes': {
        get: { operationId: 'listarAprovacoes', summary: 'Links de aprovação já criados', responses: okLista },
        post: {
          operationId: 'criarLinkAprovacao',
          summary: 'Gera o link para o cliente aprovar as demandas (sem login). Devolve a url.',
          requestBody: corpo({ cliente_id: { type: 'integer' }, demanda_ids: { type: 'array', items: { type: 'integer' } }, titulo: txt('Ex.: Posts da semana'), mensagem: txt('Recado para o cliente'), dias: { type: 'integer', description: 'Validade (padrão 15)' } }, ['cliente_id', 'demanda_ids', 'titulo']),
          responses: ok,
        },
      },
      '/api/paginas': { get: { operationId: 'listarPaginas', summary: 'Páginas de organização (estilo Notion) do cliente', parameters: [{ name: 'cliente', in: 'query', required: true, description: 'id do cliente', schema: { type: 'integer' } }], responses: okLista } },
      '/api/paginas/{id}': { get: { operationId: 'verPagina', summary: 'Conteúdo de uma página de organização', parameters: [id('id', 'id da página')], responses: ok } },
      '/api/instagram/{id}': { get: { operationId: 'perfilInstagram', summary: 'Perfil e últimos posts do Instagram do cliente', parameters: [id('id', 'id do cliente')], responses: ok } },
      '/api/instagram/{id}/painel': { get: { operationId: 'painelInstagram', summary: 'Números de 30 dias: alcance, visualizações, interações, alcance por dia, desempenho por post', parameters: [id('id', 'id do cliente')], responses: ok } },
      '/api/tiktok/{id}': { get: { operationId: 'perfilTiktok', summary: 'Perfil e vídeos recentes do TikTok do cliente', parameters: [id('id', 'id do cliente')], responses: ok } },
    },
    components: { securitySchemes: { chave: { type: 'http', scheme: 'bearer' } }, schemas: {} },
    security: [{ chave: [] }],
  };
}
