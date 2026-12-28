// Vídeo 100% descrito no roteiro.json: "mundo" (cenário) + "visual" (itens que entram junto com a fala).
import { cores, prog, entra, clamp } from './util.js';
import MUNDOS from './mundos.js';

export default async function (ctx) {
  const { cena, quando, rot, tempos } = ctx;
  const mundo = await MUNDOS[rot.mundo](ctx);
  const hora = (id, it) => (it.palavra ? quando(id, it.palavra, it.n || 0) : cena(id).ini + (it.t || 0)) + (it.mais || 0);
  const itens = {};
  for (const c of rot.cenas) itens[c.id] = (c.visual || []).map(it => ({ ...it, t0: hora(c.id, it) }));

  const desenhar = {
    selo: (t, i) => `<div class="abs" style="top:${i.top}px;left:0;right:0;text-align:center"><span class="selo" style="${entra(t,i.t0)}">${i.texto}</span></div>`,
    titulo: (t, i) => `<div class="titulo" style="top:${i.top}px;${i.tam ? `font-size:${i.tam}px;` : ''}${entra(t,i.t0)}">${i.texto}</div>`,
    card: (t, i) => `<div class="card" style="top:${i.top}px;${entra(t,i.t0)}"><h4 style="${i.nosso ? 'color:var(--terra)' : ''}">${i.nome}</h4><div class="bolha ${i.nosso ? 'nossa' : 'deles'}">${i.texto}</div></div>`,
    numero: (t, i) => `<div class="abs" style="top:${i.top}px;left:0;right:0;text-align:center;font-size:${i.tam || 230}px;font-weight:800;color:var(--terra);${entra(t,i.t0)}">${i.texto}</div>`,
    lista: (t, i) => `<div class="card" style="top:${i.top}px;${entra(t,i.t0)}">${i.titulo ? `<h4>${i.titulo}</h4>` : ''}${i.linhas.map((l, k) => {
      const tk = i.palavras ? quando(i.cena, i.palavras[k]) : i.t0 + .2 + k * .35;
      return `<div class="linha${i.destaque === k ? ' on' : ''}" style="${entra(t,tk)}">${l}</div>`; }).join('')}</div>`,
  };
  const confete = (t, t0, y) => { const d = t - t0; if (d < 0 || d > 1.6) return ''; let h = '';
    for (let k = 0; k < 70; k++) { const a = k * 2.39996, v = 380 + (k * 97) % 520;
      h += `<div class="abs" style="left:${540 + Math.cos(a)*v*d}px;top:${y + Math.sin(a)*v*d - 250*d + 700*d*d}px;width:18px;height:30px;border-radius:4px;background:${[cores.terra,cores.terra2,cores.pessego,cores.preto][k%4]};transform:rotate(${k*37+d*600}deg);opacity:${clamp((1.6-d)*2)}"></div>`; }
    return h; };

  return (t, id) => {
    const c = cena(id), i = tempos.cenas.findIndex(x => x.id === id);
    const soco = i > 0 ? Math.exp(-(t - c.ini) * 7) : 0;
    mundo(t, id, i, soco);
    const dados = rot.cenas.find(x => x.id === id);
    if (dados.fim) {
      const v = quando(id, dados.fim.palavra), k = dados.fim.palavra.toUpperCase();
      const digitado = k.slice(0, Math.floor(clamp((t - v) / .7) * k.length));
      return { html: `<div class="fim" style="opacity:${prog(t,c.ini,.35)}"><div style="font-size:74px;font-weight:800;line-height:1.2;padding:0 70px;${entra(t,c.ini+.15)}">${dados.fim.pergunta}</div>
        <div class="comente" style="${entra(t,v-.6)}">Comente <b style="min-width:380px;text-align:left">${digitado || '…'}</b></div><div style="height:240px"></div></div>` };
    }
    let html = itens[id].filter(it => it.tipo !== 'confete' && t >= it.t0 && !(it.ate && t >= quando(id, it.ate)))
      .map(it => desenhar[it.tipo](t, { ...it, cena: id })).join('');
    for (const it of itens[id]) if (it.tipo === 'confete') html += confete(t, it.t0, it.top || 800);
    return { html };
  };
}
