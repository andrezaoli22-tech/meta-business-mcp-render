// TikTok: login do TikTok (Login Kit v2), leitura do perfil e dos vídeos (Display API)
// e envio de vídeo (Content Posting API): para os rascunhos do app ou publicação direta.
// Cada cliente da Flamme tem a sua conta (tabela tiktok, chave cliente_id).
//
// Variáveis no Worker: TIKTOK_CLIENT_KEY (texto) e TIKTOK_CLIENT_SECRET (segredo).
// Enquanto o app não for aprovado pelo TikTok, a publicação direta só sai como privada ("só eu");
// depois da aprovação, coloque TIKTOK_AUDITADO=1 para publicar como público.

const AUTH = 'https://www.tiktok.com/v2/auth/authorize/';
// TIKTOK_API_BASE só existe em testes locais (servidor simulado)
const apiBase = (env) => env.TIKTOK_API_BASE || 'https://open.tiktokapis.com/v2';
export const ESCOPOS = 'user.info.basic,user.info.profile,user.info.stats,video.list,video.upload,video.publish';
const CAMPOS_USUARIO = 'open_id,union_id,avatar_url,display_name,username,bio_description,profile_deep_link,is_verified,follower_count,following_count,likes_count,video_count';
const CAMPOS_VIDEO = 'id,title,video_description,cover_image_url,share_url,create_time,duration,view_count,like_count,comment_count,share_count';
const MB = 1024 * 1024;

export const configurado = (env) => Boolean(env.TIKTOK_CLIENT_KEY && env.TIKTOK_CLIENT_SECRET);

async function chamar(url, opcoes = {}) {
  const r = await fetch(url, opcoes);
  const dados = await r.json().catch(() => ({}));
  const codigo = dados?.error?.code;
  if (!r.ok || (codigo && codigo !== 'ok') || (dados.error && typeof dados.error === 'string')) {
    const msg = dados?.error?.message || dados.error_description || (typeof dados.error === 'string' ? dados.error : '') || `HTTP ${r.status}`;
    const e = new Error(msg);
    e.codigo = codigo || dados.error;
    throw e;
  }
  return dados;
}

export function urlAutorizacao(env, redirectUri, estado) {
  const u = new URL(AUTH);
  u.searchParams.set('client_key', env.TIKTOK_CLIENT_KEY);
  // TIKTOK_SCOPES (opcional) troca a lista, se o app não tiver todos os escopos liberados
  u.searchParams.set('scope', (env.TIKTOK_SCOPES || ESCOPOS).replace(/\s+/g, ''));
  u.searchParams.set('response_type', 'code');
  u.searchParams.set('redirect_uri', redirectUri);
  u.searchParams.set('state', estado);
  // Sempre mostra a tela de autorização (com a conta logada e a opção de trocar), em vez de autorizar sozinho
  u.searchParams.set('disable_auto_auth', '1');
  return u.toString();
}

async function pedirToken(env, campos) {
  const corpo = new URLSearchParams({ client_key: env.TIKTOK_CLIENT_KEY, client_secret: env.TIKTOK_CLIENT_SECRET, ...campos });
  return chamar(`${apiBase(env)}/oauth/token/`, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: corpo });
}

export async function trocarCodigo(env, codigo, redirectUri) {
  const t = await pedirToken(env, { code: codigo, grant_type: 'authorization_code', redirect_uri: redirectUri });
  return {
    openId: t.open_id,
    token: t.access_token,
    expiraEm: Date.now() + (t.expires_in || 86400) * 1000,
    refresh: t.refresh_token,
    refreshExpiraEm: Date.now() + (t.refresh_expires_in || 31536000) * 1000,
    escopos: t.scope || '',
  };
}

// Devolve um token válido, renovando com o refresh token quando faltar menos de 10 min.
export async function tokenValido(env, conta) {
  if (conta.token && conta.token_expira_em - Date.now() > 10 * 60000) return conta.token;
  if (!conta.refresh_token) throw new Error('O acesso ao TikTok expirou. Conecte de novo na aba Cliente.');
  const t = await pedirToken(env, { grant_type: 'refresh_token', refresh_token: conta.refresh_token });
  await env.DB.prepare('UPDATE tiktok SET token = ?, token_expira_em = ?, refresh_token = ?, refresh_expira_em = ? WHERE cliente_id = ?')
    .bind(t.access_token, Date.now() + (t.expires_in || 86400) * 1000, t.refresh_token || conta.refresh_token, Date.now() + (t.refresh_expires_in || 31536000) * 1000, conta.cliente_id)
    .run();
  return t.access_token;
}

async function lerConta(env, clienteId) {
  const conta = await env.DB.prepare('SELECT * FROM tiktok WHERE cliente_id = ?').bind(clienteId).first();
  if (!conta?.refresh_token && !conta?.token) throw new Error('O TikTok deste cliente ainda não está conectado.');
  return conta;
}

export async function salvarConta(env, clienteId, t) {
  await env.DB.prepare(
    `INSERT INTO tiktok (cliente_id, open_id, token, token_expira_em, refresh_token, refresh_expira_em, escopos)
     VALUES (?, ?, ?, ?, ?, ?, ?)
     ON CONFLICT(cliente_id) DO UPDATE SET open_id = excluded.open_id, token = excluded.token, token_expira_em = excluded.token_expira_em,
       refresh_token = excluded.refresh_token, refresh_expira_em = excluded.refresh_expira_em, escopos = excluded.escopos, erro = NULL`
  )
    .bind(clienteId, t.openId, t.token, t.expiraEm, t.refresh, t.refreshExpiraEm, t.escopos)
    .run();
  return sincronizar(env, clienteId);
}

// Atualiza a cópia do perfil e dos vídeos recentes guardada no banco.
export async function sincronizar(env, clienteId) {
  const conta = await lerConta(env, clienteId);
  try {
    const tk = await tokenValido(env, conta);
    const auth = { authorization: `Bearer ${tk}` };
    const u = await chamar(`${apiBase(env)}/user/info/?fields=${CAMPOS_USUARIO}`, { headers: auth });
    const perfil = u.data?.user || {};
    let videos = [];
    try {
      const v = await chamar(`${apiBase(env)}/video/list/?fields=${CAMPOS_VIDEO}`, { method: 'POST', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify({ max_count: 20 }) });
      videos = v.data?.videos || [];
    } catch {}
    await env.DB.prepare('UPDATE tiktok SET username = ?, perfil = ?, videos = ?, sincronizado_em = ?, erro = NULL WHERE cliente_id = ?')
      .bind(perfil.username || perfil.display_name || null, JSON.stringify(perfil), JSON.stringify(videos), Date.now(), clienteId)
      .run();
    return { perfil, videos };
  } catch (e) {
    await env.DB.prepare('UPDATE tiktok SET erro = ?, sincronizado_em = ? WHERE cliente_id = ?').bind(e.message, Date.now(), clienteId).run();
    throw e;
  }
}

const ehVideo = (a) => /^video\/(mp4|quicktime|webm)$/.test(a.mime);

export function validarParaPublicar(demanda, anexos) {
  const v = anexos.filter((a) => !a.capa).filter(ehVideo);
  if (!v.length) return 'O TikTok precisa de um vídeo (MP4 ou MOV) anexado.';
  if (v[0].tamanho > 4 * 1024 * MB) return 'O vídeo passou de 4 GB, o limite do TikTok.';
  if ((demanda.legenda || '').length > 2200) return 'A legenda passou de 2.200 caracteres (limite do TikTok).';
  return null;
}

// Envia o vídeo da demanda. modo "rascunho": vai para a caixa de entrada do app do TikTok (a pessoa publica lá);
// modo "direto": publica (privado até o app ser aprovado). Retorna o publish_id.
export async function publicar(env, demanda, anexos) {
  const erro = validarParaPublicar(demanda, anexos);
  if (erro) throw new Error(erro);
  const video = anexos.filter((a) => !a.capa).filter(ehVideo).sort((a, b) => a.ordem - b.ordem)[0];
  const conta = await lerConta(env, demanda.cliente_id);
  const tk = await tokenValido(env, conta);
  const headers = { authorization: `Bearer ${tk}`, 'content-type': 'application/json; charset=UTF-8' };

  const tamanho = video.tamanho;
  const chunk = tamanho <= 32 * MB ? tamanho : 20 * MB;
  const partes = tamanho <= 32 * MB ? 1 : Math.floor(tamanho / chunk);
  const fonte = { source: 'FILE_UPLOAD', video_size: tamanho, chunk_size: chunk, total_chunk_count: partes };

  let init;
  if ((demanda.tiktok_modo || 'rascunho') === 'direto') {
    const info = await chamar(`${apiBase(env)}/post/publish/creator_info/query/`, { method: 'POST', headers, body: '{}' });
    const opcoes = info.data?.privacy_level_options || [];
    const privacidade = env.TIKTOK_AUDITADO === '1' && opcoes.includes('PUBLIC_TO_EVERYONE') ? 'PUBLIC_TO_EVERYONE' : 'SELF_ONLY';
    init = await chamar(`${apiBase(env)}/post/publish/video/init/`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        post_info: { title: (demanda.legenda || '').slice(0, 2200), privacy_level: privacidade, disable_comment: false, disable_duet: false, disable_stitch: false, video_cover_timestamp_ms: Number.isFinite(demanda.tiktok_capa_ms) ? demanda.tiktok_capa_ms : 1000 },
        source_info: fonte,
      }),
    });
  } else {
    init = await chamar(`${apiBase(env)}/post/publish/inbox/video/init/`, { method: 'POST', headers, body: JSON.stringify({ source_info: fonte }) });
  }
  const { upload_url, publish_id } = init.data || {};
  if (!upload_url) throw new Error('O TikTok não devolveu o endereço de envio do vídeo.');

  for (let i = 0; i < partes; i++) {
    const inicio = i * chunk;
    const fim = i === partes - 1 ? tamanho - 1 : inicio + chunk - 1;
    const obj = await env.MIDIA.get(video.chave, { range: { offset: inicio, length: fim - inicio + 1 } });
    if (!obj) throw new Error('Não encontrei o arquivo do vídeo.');
    const corpo = await obj.arrayBuffer();
    const r = await fetch(upload_url, {
      method: 'PUT',
      headers: { 'content-type': video.mime, 'content-length': String(corpo.byteLength), 'content-range': `bytes ${inicio}-${fim}/${tamanho}` },
      body: corpo,
    });
    if (!r.ok) throw new Error(`O TikTok recusou o envio do vídeo (parte ${i + 1} de ${partes}, HTTP ${r.status}).`);
  }
  return publish_id;
}

// Status: PROCESSING_UPLOAD, PROCESSING_DOWNLOAD, SEND_TO_USER_INBOX, PUBLISH_COMPLETE, FAILED
export async function statusPublicacao(env, clienteId, publishId) {
  const conta = await lerConta(env, clienteId);
  const tk = await tokenValido(env, conta);
  const r = await chamar(`${apiBase(env)}/post/publish/status/fetch/`, {
    method: 'POST',
    headers: { authorization: `Bearer ${tk}`, 'content-type': 'application/json; charset=UTF-8' },
    body: JSON.stringify({ publish_id: publishId }),
  });
  return { status: r.data?.status || 'PROCESSING_UPLOAD', motivo: r.data?.fail_reason || '' };
}
