// Servidor MCP (Streamable HTTP, sem estado) para conectar o ChatGPT à plataforma.
// As ferramentas saem do mesmo manual da API (openapi.js) e chamam as mesmas rotas, com as mesmas permissões.
import { especificacao } from './openapi.js';

const VERSOES = ['2025-06-18', '2025-03-26', '2024-11-05'];

function montarFerramentas(origem) {
  const spec = especificacao(origem);
  const lista = [];
  for (const [caminho, metodos] of Object.entries(spec.paths)) {
    for (const [metodo, op] of Object.entries(metodos)) {
      const props = {};
      const obrig = [];
      const params = (op.parameters || []).map((p) => {
        props[p.name] = { ...p.schema, description: p.description };
        if (p.required) obrig.push(p.name);
        return { nome: p.name, em: p.in };
      });
      const corpo = op.requestBody?.content?.['application/json']?.schema;
      if (corpo) {
        Object.assign(props, corpo.properties || {});
        for (const r of corpo.required || []) if (!obrig.includes(r)) obrig.push(r);
      }
      // ChatGPT: arquivo enviado na conversa chega como {download_url, file_id}
      const doChat = op.operationId === 'anexarArquivo';
      if (doChat) props.arquivo = { type: 'object', description: 'Arquivo que o usuário enviou na conversa (vídeo, imagem ou PDF)', properties: { download_url: { type: 'string' }, file_id: { type: 'string' } }, required: ['download_url', 'file_id'], additionalProperties: true };
      lista.push({
        meta: doChat ? { 'openai/fileParams': ['arquivo'] } : undefined,
        nome: op.operationId,
        descricao: op.summary,
        entrada: { type: 'object', properties: props, ...(obrig.length ? { required: obrig } : {}) },
        metodo: metodo.toUpperCase(),
        caminho,
        params,
        temCorpo: Boolean(corpo),
      });
    }
  }
  return lista;
}

const resp = (id, result) => ({ jsonrpc: '2.0', id, result });
const erro = (id, code, message) => ({ jsonrpc: '2.0', id, error: { code, message } });

// `chamar(metodo, caminhoComQuery, corpo)` roda a rota da API como o usuário da chave.
async function tratar(msg, ferramentas, chamar) {
  const { id, method, params = {} } = msg;
  if (method === 'initialize') {
    const v = VERSOES.includes(params.protocolVersion) ? params.protocolVersion : VERSOES[0];
    return resp(id, {
      protocolVersion: v,
      capabilities: { tools: { listChanged: false } },
      serverInfo: { name: 'plataforma-flamme', version: '1.0.0' },
      instructions: 'Plataforma de social media da agência Flamme. Comece por resumoAgencia ou listarClientes. Antes de agendar ou publicar, confirme com o usuário.',
    });
  }
  if (method === 'ping') return resp(id, {});
  if (method === 'tools/list') {
    return resp(id, { tools: ferramentas.map((f) => ({ name: f.nome, description: f.descricao, inputSchema: f.entrada, ...(f.meta ? { _meta: f.meta } : {}) })) });
  }
  if (method === 'tools/call') {
    const f = ferramentas.find((x) => x.nome === params.name);
    if (!f) return erro(id, -32602, `Ferramenta desconhecida: ${params.name}`);
    const args = { ...(params.arguments || {}) };
    let caminho = f.caminho;
    const query = new URLSearchParams();
    for (const p of f.params) {
      const v = args[p.nome];
      delete args[p.nome];
      if (p.em === 'path') caminho = caminho.replace(`{${p.nome}}`, encodeURIComponent(v));
      else if (v !== undefined) query.set(p.nome, String(v));
    }
    if (f.nome === 'anexarArquivo' && args.arquivo) {
      if (!args.url) args.url = args.arquivo.download_url;
      if (!args.nome) args.nome = args.arquivo.file_name || args.arquivo.name;
      delete args.arquivo;
    }
    if (caminho.includes('{')) return resp(id, { isError: true, content: [{ type: 'text', text: 'Faltou informar o id.' }] });
    const q = query.toString();
    try {
      const r = await chamar(f.metodo, caminho + (q ? `?${q}` : ''), f.temCorpo ? args : undefined);
      const texto = await r.text();
      return resp(id, { isError: !r.ok, content: [{ type: 'text', text: texto.slice(0, 60000) }] });
    } catch (e) {
      return resp(id, { isError: true, content: [{ type: 'text', text: e.message || 'Erro ao executar.' }] });
    }
  }
  return erro(id, -32601, `Método não suportado: ${method}`);
}

export async function servidorMcp(request, origem, chamar) {
  const cab = { 'content-type': 'application/json', 'cache-control': 'no-store' };
  if (request.method !== 'POST') return new Response(JSON.stringify({ erro: 'Use POST.' }), { status: 405, headers: { ...cab, allow: 'POST' } });
  let corpo;
  try {
    corpo = await request.json();
  } catch {
    return new Response(JSON.stringify(erro(null, -32700, 'JSON inválido.')), { status: 400, headers: cab });
  }
  const ferramentas = montarFerramentas(origem);
  const lote = Array.isArray(corpo);
  const saidas = [];
  for (const msg of lote ? corpo : [corpo]) {
    if (msg.id === undefined || msg.id === null) continue; // notificações não têm resposta
    saidas.push(await tratar(msg, ferramentas, chamar));
  }
  if (!saidas.length) return new Response(null, { status: 202 });
  return new Response(JSON.stringify(lote ? saidas : saidas[0]), { status: 200, headers: cab });
}
