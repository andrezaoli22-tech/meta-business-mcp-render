import * as util from './util.js';
const [tempos, rot] = await Promise.all(['/video/saida/tempos.json','/video/roteiro.json'].map(u => fetch(u).then(r => r.json())));
await Promise.all(['400','700','800'].map(w => document.fonts.load(`${w} 40px Montserrat`)));
const palco = document.getElementById('palco'), ui = document.getElementById('ui');
const cena = id => { const c = tempos.cenas.find(c => c.id === id); if (!c) throw new Error('cena inexistente: ' + id); return c; };
/** instante em que a narração diz a n-ésima ocorrência de um trecho dentro da cena */
const quando = (id, trecho, n=0) => {
  const limpa = s => s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
  const w = tempos.palavras.filter(p => p.cena === id && limpa(p.p) === limpa(trecho))[n];
  if (!w) throw new Error(`palavra "${trecho}" não está na cena ${id}`);
  return w.ini;
};
const mod = await import('/video/cenas.js');
const desenhar = await mod.default({ palco, cena, quando, tempos, rot, util });

// blocos de legenda: até 3 palavras, quebrando em pontuação e troca de cena
const blocos = [];
for (const w of tempos.palavras) {
  const b = blocos[blocos.length-1], u = b?.[b.length-1];
  if (!b || u.cena !== w.cena || b.length >= 3 || /[.?!…,:;]$/.test(u.p) || (b.map(x=>x.p).join(' ')+w.p).length > 20) blocos.push([w]); else b.push(w);
}
window.renderFrame = t => {
  const atual = tempos.cenas.findLast(c => t >= c.ini) || tempos.cenas[0];
  const r = desenhar(t, atual.id) || {};
  const i = blocos.findLastIndex(b => t >= b[0].ini);
  const b = blocos[i];
  const leg = b && !r.semLegenda && t < b[b.length-1].fim + .35
    ? `<div class="legenda">${b.map(w => `<span class="${t>=w.ini && t<w.fim ? 'agora':''}">${w.p}</span>`).join(' ')}</div>` : '';
  const marca = r.semMarca ? '' : `<img class="marca" src="/assets/flamme-wordmark-${r.marcaClara?'branco':'terracota'}.png">`;
  ui.innerHTML = marca + (r.html || '') + leg;
};
window.renderFrame(0);
await Promise.all([...document.images].map(i => i.decode().catch(()=>{})));
await Promise.all(['logo-terracota','wordmark-terracota','wordmark-branco'].map(n => { const i = new Image(); i.src = `/assets/flamme-${n}.png`; return i.decode(); }));
window.pronto = true;
