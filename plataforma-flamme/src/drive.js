// Google Drive pela API oficial (OAuth 2.0 com PKCE), em nome da agência.
// - Escopo somente leitura (drive.readonly): a plataforma lista e baixa, nunca altera nada no Drive.
// - O refresh token fica cifrado (AES-GCM) no banco; a chave sai do GOOGLE_CLIENT_SECRET.
// - Vídeos vão do Drive para o R2 em partes (Range + upload multipart), sem recompressão e sem passar pela memória.
import { b64url, deB64url, aleatorio, sha256, texto, falha } from './util.js';
import { agoraIso } from './db.js';

const ESCOPOS = 'openid email https://www.googleapis.com/auth/drive.readonly';
export const PARTE = 16 * 1024 * 1024; // R2 exige partes iguais (mín. 5 MiB), exceto a última
const LIMITE_ARQUIVO = 10 * 1024 * 1024 * 1024; // 10 GB
const MIME_EXT = { mp4: 'video/mp4', mov: 'video/quicktime', m4v: 'video/x-m4v', webm: 'video/webm', avi: 'video/x-msvideo', mkv: 'video/x-matroska' };

export const configurado = (env) => Boolean(env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET);
const base = (env) => env.GOOGLE_API_BASE || 'https://www.googleapis.com';
const urlToken = (env) => env.GOOGLE_TOKEN_URL || 'https://oauth2.googleapis.com/token';

// ---------------- cifra do token ----------------

async function chaveCifra(env) {
  const bruto = await crypto.subtle.digest('SHA-256', texto(`flamme-drive-token:${env.GOOGLE_CLIENT_SECRET}`));
  return crypto.subtle.importKey('raw', bruto, 'AES-GCM', false, ['encrypt', 'decrypt']);
}

export async function cifrar(env, claro) {
  const iv = aleatorio(12);
  const c = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await chaveCifra(env), texto(claro));
  return `${b64url(iv)}.${b64url(c)}`;
}

export async function decifrar(env, cifrado) {
  const [iv, c] = String(cifrado || '').split('.');
  if (!iv || !c) throw new Error('Token do Drive ilegível. Reconecte o Google Drive.');
  try {
    const p = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: deB64url(iv) }, await chaveCifra(env), deB64url(c));
    return new TextDecoder().decode(p);
  } catch {
    throw new Error('Não consegui abrir o token do Drive (a chave GOOGLE_CLIENT_SECRET mudou?). Reconecte o Google Drive.');
  }
}

// ---------------- login (OAuth + PKCE) ----------------

export async function novoLogin(env, usuarioId, redirectUri) {
  const estado = 'gd_' + b64url(aleatorio(24));
  const verificador = b64url(aleatorio(48));
  const desafio = b64url(await crypto.subtle.digest('SHA-256', texto(verificador)));
  await env.DB.prepare('INSERT INTO drive_oauth (estado, verificador, usuario_id, expira_em) VALUES (?, ?, ?, ?)').bind(estado, verificador, usuarioId || null, Date.now() + 15 * 60000).run();
  const p = new URLSearchParams({
    client_id: env.GOOGLE_CLIENT_ID,
    redirect_uri: redirectUri,
    response_type: 'code',
    scope: ESCOPOS,
    state: estado,
    code_challenge: desafio,
    code_challenge_method: 'S256',
    access_type: 'offline',
    prompt: 'consent',
  });
  return `${env.GOOGLE_AUTH_URL || 'https://accounts.google.com/o/oauth2/v2/auth'}?${p}`;
}

async function pedirToken(env, corpo) {
  const r = await fetch(urlToken(env), {
    method: 'POST',
    headers: { 'content-type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({ client_id: env.GOOGLE_CLIENT_ID, client_secret: env.GOOGLE_CLIENT_SECRET, ...corpo }),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error_description || j.error || `Google recusou (${r.status}).`);
  return j;
}

export async function concluirLogin(env, estado, codigo, redirectUri) {
  const e = await env.DB.prepare('SELECT * FROM drive_oauth WHERE estado = ?').bind(estado).first();
  if (!e || e.expira_em < Date.now()) throw new Error('O login do Google expirou. Tente de novo.');
  await env.DB.prepare('DELETE FROM drive_oauth WHERE estado = ?').bind(estado).run();
  const t = await pedirToken(env, { grant_type: 'authorization_code', code: codigo, redirect_uri: redirectUri, code_verifier: e.verificador });
  if (!t.refresh_token) throw new Error('O Google não devolveu o acesso permanente. Remova o acesso da plataforma em myaccount.google.com/permissions e conecte de novo.');
  if (!String(t.scope || '').includes('drive.readonly')) throw new Error('A permissão de leitura do Drive não foi concedida. Marque a opção do Drive na tela do Google.');
  let email = null;
  try {
    email = JSON.parse(new TextDecoder().decode(deB64url(String(t.id_token).split('.')[1]))).email || null;
  } catch {}
  await env.DB.prepare(
    `INSERT INTO drive_conta (id, email, refresh_token, access_token, expira_em, conectado_em, erro) VALUES (1, ?, ?, ?, ?, ?, NULL)
     ON CONFLICT(id) DO UPDATE SET email = excluded.email, refresh_token = excluded.refresh_token, access_token = excluded.access_token, expira_em = excluded.expira_em, conectado_em = excluded.conectado_em, erro = NULL`
  )
    .bind(email, await cifrar(env, t.refresh_token), await cifrar(env, t.access_token), Date.now() + (t.expires_in - 60) * 1000, agoraIso())
    .run();
  return { email };
}

export async function desconectar(env) {
  const c = await env.DB.prepare('SELECT refresh_token FROM drive_conta WHERE id = 1').first();
  if (c?.refresh_token && configurado(env)) {
    try {
      const rt = await decifrar(env, c.refresh_token);
      await fetch(env.GOOGLE_REVOKE_URL || 'https://oauth2.googleapis.com/revoke', { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ token: rt }) });
    } catch {}
  }
  await env.DB.prepare('DELETE FROM drive_conta WHERE id = 1').run();
}

export const conta = (env) => env.DB.prepare('SELECT id, email, conectado_em, erro, (refresh_token IS NOT NULL) AS conectado FROM drive_conta WHERE id = 1').first();

async function tokenDeAcesso(env) {
  if (!configurado(env)) throw new Error('Configure GOOGLE_CLIENT_ID e GOOGLE_CLIENT_SECRET no Cloudflare para usar o Google Drive.');
  const c = await env.DB.prepare('SELECT * FROM drive_conta WHERE id = 1').first();
  if (!c?.refresh_token) throw new Error('O Google Drive não está conectado. Conecte em Configurações → Google Drive.');
  if (c.access_token && c.expira_em > Date.now()) return decifrar(env, c.access_token);
  try {
    const t = await pedirToken(env, { grant_type: 'refresh_token', refresh_token: await decifrar(env, c.refresh_token) });
    await env.DB.prepare('UPDATE drive_conta SET access_token = ?, expira_em = ?, erro = NULL WHERE id = 1').bind(await cifrar(env, t.access_token), Date.now() + (t.expires_in - 60) * 1000).run();
    return t.access_token;
  } catch (e) {
    await env.DB.prepare('UPDATE drive_conta SET erro = ? WHERE id = 1').bind(e.message).run();
    throw new Error(`O acesso ao Google Drive expirou (${e.message}). Reconecte em Configurações → Google Drive.`);
  }
}

// ---------------- API do Drive ----------------

async function drive(env, caminho, params = {}, extra = {}) {
  const token = await tokenDeAcesso(env);
  const u = new URL(`${base(env)}/drive/v3/${caminho}`);
  u.searchParams.set('supportsAllDrives', 'true');
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null) u.searchParams.set(k, String(v));
  const r = await fetch(u, { ...extra, headers: { authorization: `Bearer ${token}`, ...(extra.headers || {}) } });
  return r;
}

async function jsonDrive(env, caminho, params) {
  const r = await drive(env, caminho, params);
  const j = await r.json().catch(() => ({}));
  if (!r.ok) {
    const msg = j.error?.message || `erro ${r.status}`;
    if (r.status === 404) throw new Error('Arquivo ou pasta não encontrado, ou a conta conectada não tem acesso a ele.');
    if (r.status === 403) throw new Error(`O Google Drive negou o acesso: ${msg}`);
    throw new Error(`Google Drive: ${msg}`);
  }
  return j;
}

export function idDoDrive(entrada) {
  const s = String(entrada || '').trim();
  const m = s.match(/\/(?:folders|file\/d|d)\/([\w-]{10,})/) || s.match(/[?&]id=([\w-]{10,})/);
  const id = m ? m[1] : /^[\w-]{10,}$/.test(s) ? s : null;
  if (!id) falha(400, 'Informe o link ou o ID da pasta/arquivo do Google Drive.');
  return id;
}

const CAMPOS = 'id,name,mimeType,size,md5Checksum,modifiedTime';
const ehVideo = (f) => String(f.mimeType || '').startsWith('video/') || (f.mimeType === 'application/octet-stream' && MIME_EXT[(f.name.match(/\.([a-z0-9]{2,4})$/i)?.[1] || '').toLowerCase()]);
const resumo = (f) => ({ id: f.id, nome: f.name, mime: mimeDe(f), tamanho: Number(f.size || 0), tamanho_mb: Math.round((Number(f.size || 0) / 1048576) * 10) / 10, md5: f.md5Checksum || null, modificado_em: f.modifiedTime || null });
const mimeDe = (f) => (f.mimeType === 'application/octet-stream' ? MIME_EXT[(f.name.match(/\.([a-z0-9]{2,4})$/i)?.[1] || '').toLowerCase()] || f.mimeType : f.mimeType);

// Lista os vídeos de uma pasta (e, se pedido, das subpastas até 3 níveis)
export async function listarVideos(env, pasta, { recursivo = false } = {}) {
  const raiz = idDoDrive(pasta);
  const meta = await jsonDrive(env, `files/${raiz}`, { fields: 'id,name,mimeType' });
  if (meta.mimeType !== 'application/vnd.google-apps.folder') falha(400, 'O link não é de uma pasta. Para um arquivo só, use baixarVideoDrive.');
  const videos = [];
  const outros = { pastas: 0, nao_videos: 0 };
  const fila = [{ id: raiz, nivel: 0 }];
  while (fila.length) {
    const { id, nivel } = fila.shift();
    let pagina;
    do {
      const j = await jsonDrive(env, 'files', {
        q: `'${id}' in parents and trashed = false`,
        fields: `nextPageToken,files(${CAMPOS})`,
        pageSize: 200,
        orderBy: 'name',
        includeItemsFromAllDrives: 'true',
        pageToken: pagina,
      });
      for (const f of j.files || []) {
        if (f.mimeType === 'application/vnd.google-apps.folder') {
          outros.pastas++;
          if (recursivo && nivel < 3) fila.push({ id: f.id, nivel: nivel + 1 });
        } else if (ehVideo(f)) videos.push(resumo(f));
        else outros.nao_videos++;
      }
      pagina = j.nextPageToken;
    } while (pagina && videos.length < 1000);
  }
  return { pasta: { id: meta.id, nome: meta.name }, videos, ignorados: outros };
}

export async function infoArquivo(env, arquivoId) {
  const f = await jsonDrive(env, `files/${idDoDrive(arquivoId)}`, { fields: CAMPOS });
  if (f.mimeType === 'application/vnd.google-apps.folder') falha(400, 'Isso é uma pasta. Use listarVideosDrive.');
  if (String(f.mimeType).startsWith('application/vnd.google-apps.')) falha(400, 'Esse arquivo é do Google Docs/Sheets/Slides, não um vídeo.');
  if (!ehVideo(f)) falha(400, `Só vídeos: “${f.name}” é ${f.mimeType}.`);
  return resumo(f);
}

// ---------------- transferência para o R2 ----------------

const nomeSeguro = (n) => String(n || 'video').replace(/[\\/\u0000-\u001f]/g, '_').slice(0, 200);

export async function criarTransferencia(env, { arquivo, clienteId = null, demandaId = null, usuarioId = null }) {
  if (arquivo.tamanho <= 0) falha(400, 'O arquivo está vazio ou o Drive não informou o tamanho.');
  if (arquivo.tamanho > LIMITE_ARQUIVO) falha(413, 'Arquivo maior que 10 GB.');
  const nome = nomeSeguro(arquivo.nome);
  const ext = (nome.match(/\.([a-z0-9]{2,4})$/i)?.[1] || arquivo.mime.split('/')[1] || 'mp4').toLowerCase();
  const chave = `${clienteId ? `clientes/${clienteId}/${demandaId || 'drive'}` : 'drive'}/${crypto.randomUUID()}.${ext}`;
  const r = await env.DB.prepare(
    "INSERT INTO drive_transferencias (arquivo_id, nome, mime, tamanho, md5, cliente_id, demanda_id, usuario_id, chave, status, criado_em, atualizado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendente', ?, ?)"
  )
    .bind(arquivo.id, nome, arquivo.mime, arquivo.tamanho, arquivo.md5, clienteId, demandaId, usuarioId, chave, agoraIso(), agoraIso())
    .run();
  return r.meta.last_row_id;
}

export const estadoTransferencia = (t) => ({
  transferencia_id: t.id,
  arquivo_id: t.arquivo_id,
  nome: t.nome,
  status: t.status,
  tamanho_mb: Math.round((t.tamanho / 1048576) * 10) / 10,
  baixado_mb: Math.round(((t.status === 'concluido' ? t.tamanho : t.baixado) / 1048576) * 10) / 10,
  progresso: t.tamanho ? Math.min(100, Math.round(((t.status === 'concluido' ? t.tamanho : t.baixado) / t.tamanho) * 100)) : 0,
  demanda_id: t.demanda_id,
  anexo_id: t.anexo_id,
  erro: t.erro || null,
  proximo_passo:
    t.status === 'concluido'
      ? t.anexo_id
        ? 'Arquivo já anexado à demanda.'
        : 'Pronto no armazenamento. Use anexarVideoDemanda para anexar a uma demanda.'
      : t.status === 'falhou'
        ? 'Falhou. Chame baixarVideoDrive de novo para tentar outra vez.'
        : 'Em andamento. Consulte statusTransferenciaDrive em alguns segundos; vídeos grandes levam alguns minutos.',
});

export const carregarTransferencia = (env, id) => env.DB.prepare('SELECT * FROM drive_transferencias WHERE id = ?').bind(id).first();

// Anexa o arquivo já guardado à demanda (cria a linha em anexos)
export async function anexarConcluida(env, t, demandaId, usuarioId, registrar) {
  const d = await env.DB.prepare('SELECT id, cliente_id FROM demandas WHERE id = ? AND arquivada = 0').bind(demandaId).first();
  if (!d) falha(404, 'Demanda não encontrada.');
  const existente = await env.DB.prepare('SELECT id FROM anexos WHERE demanda_id = ? AND chave = ?').bind(demandaId, t.chave).first();
  if (existente) return existente.id;
  const ordem = await env.DB.prepare('SELECT COALESCE(MAX(ordem), -1) + 1 AS o FROM anexos WHERE demanda_id = ?').bind(demandaId).first();
  const r = await env.DB.prepare('INSERT INTO anexos (demanda_id, chave, nome, mime, tamanho, ordem) VALUES (?, ?, ?, ?, ?, ?)').bind(demandaId, t.chave, t.nome, t.mime, t.tamanho, ordem.o).run();
  await env.DB.prepare('UPDATE drive_transferencias SET demanda_id = ?, anexo_id = ?, atualizado_em = ? WHERE id = ?').bind(demandaId, r.meta.last_row_id, agoraIso(), t.id).run();
  if (registrar) await registrar(env, demandaId, usuarioId, 'anexou', null, t.nome);
  return r.meta.last_row_id;
}

async function baixarTrecho(env, arquivoId, inicio, fim) {
  const r = await drive(env, `files/${arquivoId}`, { alt: 'media' }, { headers: { range: `bytes=${inicio}-${fim}` } });
  if (r.status !== 206 && !(r.status === 200 && inicio === 0)) {
    try { await r.body?.cancel(); } catch {}
    throw new Error(r.status === 403 ? 'O Google Drive bloqueou o download (limite de cota ou sem permissão). Tente de novo mais tarde.' : `O Drive respondeu ${r.status} ao baixar o vídeo.`);
  }
  const esperado = fim - inicio + 1;
  const tam = Number(r.headers.get('content-length') || 0);
  if (tam !== esperado) {
    try { await r.body?.cancel(); } catch {}
    throw new Error(`O Drive enviou ${tam} bytes em vez de ${esperado}.`);
  }
  return r;
}

async function enviarParte(env, t, n, inicio, fim, upload) {
  const r = await baixarTrecho(env, t.arquivo_id, inicio, fim);
  const { readable, writable } = new FixedLengthStream(fim - inicio + 1);
  const copia = r.body.pipeTo(writable);
  const parte = await upload.uploadPart(n, readable);
  await copia;
  return { partNumber: parte.partNumber, etag: parte.etag };
}

// Avança a transferência por até `orcamentoMs`. Seguro para chamar de vários lugares: só um por vez (trava).
export async function avancar(env, id, { orcamentoMs = 20000, registrar = null } = {}) {
  const agora = Date.now();
  const lock = await env.DB.prepare("UPDATE drive_transferencias SET trava_ate = ?, status = 'baixando' WHERE id = ? AND status IN ('pendente', 'baixando') AND (trava_ate IS NULL OR trava_ate < ?)").bind(agora + 90000, id, agora).run();
  let t = await carregarTransferencia(env, id);
  if (!t) falha(404, 'Transferência não encontrada.');
  if (!lock.meta.changes) return t;
  const inicioLote = Date.now();
  orcamentoMs = Number(env.DRIVE_ORCAMENTO_MS) || orcamentoMs; // só para testes: força o lote a parar cedo
  try {
    let partes = JSON.parse(t.partes || '[]');
    let baixado = t.baixado || 0;
    if (t.tamanho <= PARTE) {
      const r = await baixarTrecho(env, t.arquivo_id, 0, t.tamanho - 1);
      const { readable, writable } = new FixedLengthStream(t.tamanho);
      const copia = r.body.pipeTo(writable);
      await env.MIDIA.put(t.chave, readable, { httpMetadata: { contentType: t.mime } });
      await copia;
      baixado = t.tamanho;
    } else {
      let uploadId = t.upload_id;
      if (!uploadId) {
        uploadId = (await env.MIDIA.createMultipartUpload(t.chave, { httpMetadata: { contentType: t.mime } })).uploadId;
        await env.DB.prepare('UPDATE drive_transferencias SET upload_id = ? WHERE id = ?').bind(uploadId, id).run();
      }
      const upload = env.MIDIA.resumeMultipartUpload(t.chave, uploadId);
      while (baixado < t.tamanho && Date.now() - inicioLote < orcamentoMs) {
        const n = partes.length + 1;
        const fim = Math.min(baixado + PARTE, t.tamanho) - 1;
        partes.push(await enviarParte(env, t, n, baixado, fim, upload));
        baixado = fim + 1;
        await env.DB.prepare('UPDATE drive_transferencias SET partes = ?, baixado = ?, trava_ate = ?, erro = NULL, tentativas = 0, atualizado_em = ? WHERE id = ?').bind(JSON.stringify(partes), baixado, Date.now() + 90000, agoraIso(), id).run();
      }
      if (baixado >= t.tamanho) await upload.complete(partes);
    }
    if (baixado >= t.tamanho) {
      const gravado = await env.MIDIA.head(t.chave);
      if (!gravado || gravado.size !== t.tamanho) {
        if (gravado) await env.MIDIA.delete(t.chave);
        await env.DB.prepare("UPDATE drive_transferencias SET status = 'falhou', erro = ?, upload_id = NULL, partes = '[]', baixado = 0, trava_ate = NULL WHERE id = ?").bind('O arquivo gravado não bate com o tamanho do Drive. Tente de novo.', id).run();
        return carregarTransferencia(env, id);
      }
      await env.DB.prepare("UPDATE drive_transferencias SET status = 'concluido', baixado = ?, trava_ate = NULL, erro = NULL, atualizado_em = ? WHERE id = ?").bind(t.tamanho, agoraIso(), id).run();
      t = await carregarTransferencia(env, id);
      if (t.demanda_id) {
        try {
          await anexarConcluida(env, t, t.demanda_id, t.usuario_id, registrar);
        } catch (e) {
          await env.DB.prepare('UPDATE drive_transferencias SET erro = ? WHERE id = ?').bind(`Baixou, mas não anexou: ${e.message}`.slice(0, 500), id).run();
        }
      }
    } else {
      await env.DB.prepare("UPDATE drive_transferencias SET status = 'baixando', trava_ate = NULL, atualizado_em = ? WHERE id = ?").bind(agoraIso(), id).run();
    }
  } catch (e) {
    const tentativas = (t.tentativas || 0) + 1;
    const desistir = tentativas >= 4;
    await env.DB.prepare('UPDATE drive_transferencias SET status = ?, erro = ?, tentativas = ?, trava_ate = NULL, atualizado_em = ? WHERE id = ?')
      .bind(desistir ? 'falhou' : 'baixando', e.message.slice(0, 500), tentativas, agoraIso(), id)
      .run();
    if (desistir && t.upload_id) {
      try { await env.MIDIA.resumeMultipartUpload(t.chave, t.upload_id).abort(); } catch {}
      await env.DB.prepare("UPDATE drive_transferencias SET upload_id = NULL, partes = '[]', baixado = 0 WHERE id = ?").bind(id).run();
    }
  }
  return carregarTransferencia(env, id);
}

// Próxima transferência que precisa de trabalho (usada pelo agendador e pela corrente de continuação)
export async function proximaPendente(env) {
  return env.DB.prepare("SELECT id FROM drive_transferencias WHERE status IN ('pendente', 'baixando') AND (trava_ate IS NULL OR trava_ate < ?) ORDER BY id LIMIT 1").bind(Date.now()).first();
}

// Assinatura das chamadas internas de continuação (o Worker chama a si mesmo para não depender do limite de tempo de uma requisição só)
export const assinaturaInterna = (env) => sha256(`drive-continuar:${env.GOOGLE_CLIENT_SECRET}`);
