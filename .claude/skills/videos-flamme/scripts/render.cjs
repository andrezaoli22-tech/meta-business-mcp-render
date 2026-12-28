#!/usr/bin/env node
// Uso: node render.cjs <pasta_do_video> [--quadros 0,5,12.5]  (--quadros gera só imagens de conferência)
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const { spawn, execFileSync } = require('child_process');
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require(path.join(execFileSync('npm', ['root', '-g']).toString().trim(), 'playwright'))); }

const BASE = path.resolve(__dirname, '..');
const VIDEO = path.resolve(process.argv[2]);
const SAIDA = path.join(VIDEO, 'saida');
const FPS = 30;
const tempos = JSON.parse(fs.readFileSync(path.join(SAIDA, 'tempos.json')));
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.woff2': 'font/woff2' };

const server = http.createServer((q, r) => {
  let u = decodeURIComponent(q.url.split('?')[0]);
  const raiz = u.startsWith('/video/') ? VIDEO : BASE;
  const arq = path.join(raiz, u.replace(/^\/video\//, '/'));
  if (!arq.startsWith(raiz) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', TIPOS[path.extname(arq)] || 'application/octet-stream');
  fs.createReadStream(arq).pipe(r);
});

async function abrir(porta) {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', e => { console.error('ERRO NA CENA:', e.message); process.exit(1); });
  page.on('console', m => m.type() === 'error' && console.error(m.text()));
  await page.goto(`http://127.0.0.1:${porta}/motor/index.html`);
  await page.waitForFunction('window.pronto === true', null, { timeout: 60000 });
  return { browser, page };
}
const quadro = async (page, t) => { await page.evaluate(t => window.renderFrame(t), t); return page.screenshot({ type: 'jpeg', quality: 93 }); };

server.listen(0, '127.0.0.1', async () => {
  const porta = server.address().port;
  const i = process.argv.indexOf('--quadros');
  if (i > 0) {
    const { browser, page } = await abrir(porta);
    for (const t of process.argv[i + 1].split(',').map(Number)) fs.writeFileSync(path.join(SAIDA, `q_${t}.jpg`), await quadro(page, t));
    await browser.close(); return server.close();
  }
  const total = Math.ceil(tempos.duracao * FPS);
  const n = Math.max(1, Math.min(4, os.cpus().length));
  const partes = await Promise.all([...Array(n)].map(async (_, k) => {
    const ini = Math.floor(total * k / n), fim = Math.floor(total * (k + 1) / n);
    const arq = path.join(SAIDA, `parte${k}.mp4`);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', arq], { stdio: ['pipe', 'inherit', 'inherit'] });
    const { browser, page } = await abrir(porta);
    for (let f = ini; f < fim; f++) {
      if (!ff.stdin.write(await quadro(page, f / FPS))) await new Promise(ok => ff.stdin.once('drain', ok));
      if ((f - ini) % 150 === 0) console.log(`parte ${k}: ${f - ini}/${fim - ini}`);
    }
    ff.stdin.end(); await new Promise(ok => ff.on('close', ok)); await browser.close();
    return arq;
  }));
  const lista = path.join(SAIDA, 'partes.txt');
  fs.writeFileSync(lista, partes.map(p => `file '${p}'`).join('\n'));
  const final = path.join(SAIDA, path.basename(VIDEO) + '.mp4');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-i', path.join(SAIDA, 'audio.wav'),
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final]);
  partes.forEach(p => fs.unlinkSync(p));
  console.log('VÍDEO:', final); server.close();
});
