// LinkedIn: login (OpenID Connect) e publicação no PERFIL PESSOAL (produto "Share on LinkedIn", escopo w_member_social).
// Página de empresa exige a Community Management API (aprovação do LinkedIn): não está aqui.
// O LinkedIn não dá números de perfil pessoal pela API. O token dura 60 dias e não tem renovação automática.
//
// Variáveis no Worker: LINKEDIN_CLIENT_ID (texto) e LINKEDIN_CLIENT_SECRET (segredo).
// Opcional: LINKEDIN_VERSION (AAAAMM da API REST; padrão: 2 meses atrás).

const AUTH = 'https://www.linkedin.com/oauth/v2/authorization';
const TOKEN = 'https://www.linkedin.com/oauth/v2/accessToken';
// LINKEDIN_API_BASE só existe em testes locais (servidor simulado)
const base = (env) => env.LINKEDIN_API_BASE || 'https://api.linkedin.com';
// A API REST do LinkedIn é versionada por mês (AAAAMM) e cada versão vale ~1 ano: usa a de 2 meses atrás.
const versao = (env) => {
  if (env.LINKEDIN_VERSION) return env.LINKEDIN_VERSION;
  const d = new Date();
  d.setUTCDate(1);
  d.setUTCMonth(d.getUTCMonth() - 2);
  return `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, '0')}`;
};
export const ESCOPOS = 'openid profile email w_member_social';

export const configurado = (env) => Boolean(env.LINKEDIN_CLIENT_ID && env.LINKEDIN_CLIENT_SECRET);

async function chamar(url, opcoes = {}) {
  const r = await fetch(url, opcoes);
  const txt = await r.text();
  let dados = {};
  try {
    dados = txt ? JSON.parse(txt) : {};
  } catch {}
  if (!r.ok) {
    const msg = dados.message || dados.error_description || dados.error || `HTTP ${r.status}`;
    const e = new Error(msg);
    e.status = r.status;
    throw e;
  }
  return { dados, headers: r.headers };
}

export function urlAutorizacao(env, redirectUri, estado) {
  const u = new URL(env.LINKEDIN_AUTH_URL || AUTH);
  u.searchParams.set('response_type', 'code');
  u.searchParams.set('client_id', env.LINKEDIN_CLIENT_ID);
  u.searchParams.set('redirect_uri', redirectUri);
  u.searchParams.set('state', estado);
  u.searchParams.set('scope', env.LINKEDIN_SCOPES || ESCOPOS);
  return u.toString();
}

export async function trocarCodigo(env, codigo, redirectUri) {
  const corpo = new URLSearchParams({ grant_type: 'authorization_code', code: codigo, redirect_uri: redirectUri, client_id: env.LINKEDIN_CLIENT_ID, client_secret: env.LINKEDIN_CLIENT_SECRET });
  const { dados } = await chamar(env.LINKEDIN_TOKEN_URL || TOKEN, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: corpo });
  return { token: dados.access_token, expiraEm: Date.now() + (dados.expires_in || 5184000) * 1000, escopos: dados.scope || '' };
}

export async function lerPerfil(env, token) {
  const { dados } = await chamar(`${base(env)}/v2/userinfo`, { headers: { authorization: `Bearer ${token}` } });
  return { sub: dados.sub, nome: dados.name || [dados.given_name, dados.family_name].filter(Boolean).join(' '), foto: dados.picture || null, email: dados.email || null };
}

export async function salvarConta(env, clienteId, t) {
  const p = await lerPerfil(env, t.token);
  if (!p.sub) throw new Error('O LinkedIn não devolveu a identificação do perfil.');
  await env.DB.prepare(
    `INSERT INTO linkedin (cliente_id, pessoa_urn, nome, foto, token, token_expira_em, escopos, aviso_enviado)
     VALUES (?, ?, ?, ?, ?, ?, ?, 0)
     ON CONFLICT(cliente_id) DO UPDATE SET pessoa_urn = excluded.pessoa_urn, nome = excluded.nome, foto = excluded.foto,
       token = excluded.token, token_expira_em = excluded.token_expira_em, escopos = excluded.escopos, aviso_enviado = 0, erro = NULL`
  )
    .bind(clienteId, `urn:li:person:${p.sub}`, p.nome, p.foto, t.token, t.expiraEm, t.escopos)
    .run();
  return p;
}

async function lerConta(env, clienteId) {
  const c = await env.DB.prepare('SELECT * FROM linkedin WHERE cliente_id = ?').bind(clienteId).first();
  if (!c?.token) throw new Error('O LinkedIn deste cliente ainda não está conectado.');
  if (c.token_expira_em && c.token_expira_em < Date.now()) throw new Error('O acesso ao LinkedIn expirou (dura 60 dias). Conecte de novo na aba Cliente.');
  return c;
}

const ehVideo = (a) => /^video\/(mp4|quicktime)$/.test(a.mime);
const ehImagem = (a) => /^image\/(jpeg|png|gif)$/.test(a.mime);

export function validarParaPublicar(demanda, todos) {
  const anexos = todos.filter((a) => !a.capa);
  const v = anexos.filter(ehVideo);
  const i = anexos.filter(ehImagem);
  if (v.length && i.length) return 'No LinkedIn o post leva vídeo OU imagens, não os dois.';
  if (v.length > 1) return 'O LinkedIn aceita 1 vídeo por post.';
  if (i.length > 20) return 'O LinkedIn aceita até 20 imagens por post.';
  if (v.length && v[0].tamanho > 200 * 1024 * 1024) return 'O vídeo passou de 200 MB (limite do LinkedIn).';
  if (!v.length && !i.length && !(demanda.legenda || '').trim()) return 'Escreva a legenda ou anexe uma mídia para o LinkedIn.';
  if ((demanda.legenda || '').length > 3000) return 'A legenda passou de 3.000 caracteres (limite do LinkedIn).';
  return null;
}

function cab(env, token, extra = {}) {
  return { authorization: `Bearer ${token}`, 'LinkedIn-Version': versao(env), 'X-Restli-Protocol-Version': '2.0.0', ...extra };
}

async function enviarImagem(env, conta, anexo) {
  const { dados } = await chamar(`${base(env)}/rest/images?action=initializeUpload`, {
    method: 'POST',
    headers: cab(env, conta.token, { 'content-type': 'application/json' }),
    body: JSON.stringify({ initializeUploadRequest: { owner: conta.pessoa_urn } }),
  });
  const { uploadUrl, image } = dados.value || {};
  if (!uploadUrl) throw new Error('O LinkedIn não devolveu o endereço de envio da imagem.');
  const obj = await env.MIDIA.get(anexo.chave);
  if (!obj) throw new Error('Não encontrei o arquivo da imagem.');
  const r = await fetch(uploadUrl, { method: 'PUT', headers: { authorization: `Bearer ${conta.token}`, 'content-type': anexo.mime }, body: await obj.arrayBuffer() });
  if (!r.ok) throw new Error(`O LinkedIn recusou a imagem (HTTP ${r.status}).`);
  return image;
}

// Envia o vídeo em partes e finaliza. Retorna o URN do vídeo.
async function enviarVideo(env, conta, anexo, capa) {
  const { dados } = await chamar(`${base(env)}/rest/videos?action=initializeUpload`, {
    method: 'POST',
    headers: cab(env, conta.token, { 'content-type': 'application/json' }),
    body: JSON.stringify({ initializeUploadRequest: { owner: conta.pessoa_urn, fileSizeBytes: anexo.tamanho, uploadCaptions: false, uploadThumbnail: Boolean(capa) } }),
  });
  const v = dados.value || {};
  if (!v.video || !v.uploadInstructions?.length) throw new Error('O LinkedIn não devolveu as instruções de envio do vídeo.');
  const etags = [];
  for (const ins of v.uploadInstructions) {
    const obj = await env.MIDIA.get(anexo.chave, { range: { offset: ins.firstByte, length: ins.lastByte - ins.firstByte + 1 } });
    if (!obj) throw new Error('Não encontrei o arquivo do vídeo.');
    const r = await fetch(ins.uploadUrl, { method: 'PUT', headers: { 'content-type': 'application/octet-stream' }, body: await obj.arrayBuffer() });
    if (!r.ok) throw new Error(`O LinkedIn recusou uma parte do vídeo (HTTP ${r.status}).`);
    etags.push(r.headers.get('etag'));
  }
  // capa (thumbnail) enviada antes de finalizar; se falhar, o vídeo sai com a capa automática
  if (capa && v.thumbnailUploadUrl) {
    try {
      const img = await env.MIDIA.get(capa.chave);
      if (img) await fetch(v.thumbnailUploadUrl, { method: 'PUT', headers: { 'content-type': capa.mime }, body: await img.arrayBuffer() });
    } catch {}
  }
  await chamar(`${base(env)}/rest/videos?action=finalizeUpload`, {
    method: 'POST',
    headers: cab(env, conta.token, { 'content-type': 'application/json' }),
    body: JSON.stringify({ finalizeUploadRequest: { video: v.video, uploadToken: v.uploadToken || '', uploadedPartIds: etags } }),
  });
  return v.video;
}

export async function statusVideo(env, clienteId, videoUrn) {
  const conta = await lerConta(env, clienteId);
  const { dados } = await chamar(`${base(env)}/rest/videos/${encodeURIComponent(videoUrn)}`, { headers: cab(env, conta.token) });
  return dados.status || 'PROCESSING'; // AVAILABLE, PROCESSING, WAITING_UPLOAD, PROCESSING_FAILED
}

// Prepara as mídias. Retorna { tipo, ids } para criarPost (vídeo pode precisar esperar o processamento).
export async function prepararMidias(env, demanda, todos) {
  const conta = await lerConta(env, demanda.cliente_id);
  const capa = todos.find((a) => a.capa && ehImagem(a));
  const ordenados = todos.filter((a) => !a.capa).sort((a, b) => a.ordem - b.ordem);
  const video = ordenados.find(ehVideo);
  if (video) return { tipo: 'video', ids: [await enviarVideo(env, conta, video, capa)] };
  const imagens = ordenados.filter(ehImagem);
  const ids = [];
  for (const a of imagens) ids.push(await enviarImagem(env, conta, a));
  return { tipo: ids.length > 1 ? 'multi' : ids.length ? 'imagem' : 'texto', ids };
}

// Cria o post. Retorna o URN do post.
export async function criarPost(env, demanda, midias) {
  const conta = await lerConta(env, demanda.cliente_id);
  const post = {
    author: conta.pessoa_urn,
    commentary: escaparComentario(demanda.legenda || ''),
    visibility: 'PUBLIC',
    distribution: { feedDistribution: 'MAIN_FEED', targetEntities: [], thirdPartyDistributionChannels: [] },
    lifecycleState: 'PUBLISHED',
    isReshareDisabledByAuthor: false,
  };
  if (midias.tipo === 'multi') post.content = { multiImage: { images: midias.ids.map((id) => ({ id })) } };
  else if (midias.tipo === 'imagem' || midias.tipo === 'video') post.content = { media: { id: midias.ids[0], title: (demanda.titulo || '').slice(0, 200) } };
  const { headers } = await chamar(`${base(env)}/rest/posts`, { method: 'POST', headers: cab(env, conta.token, { 'content-type': 'application/json' }), body: JSON.stringify(post) });
  return headers.get('x-restli-id') || headers.get('x-linkedin-id') || '';
}

// O campo commentary usa a sintaxe "little text": estes caracteres precisam de barra invertida.
// Hashtags viram hashtags clicáveis: {hashtag|\#|palavra}.
function escaparComentario(txt) {
  const esc = txt.replace(/[\\|{}@[\]()<>#*_~]/g, (c) => '\\' + c);
  return esc.replace(/\\#([\p{L}\p{N}]+(?:\\_[\p{L}\p{N}]+)*)/gu, (_, t) => `{hashtag|\\#|${t.replace(/\\_/g, '_')}}`);
}

export const linkDoPost = (urn) => (urn ? `https://www.linkedin.com/feed/update/${urn}/` : null);
