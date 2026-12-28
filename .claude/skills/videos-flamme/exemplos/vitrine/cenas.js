import { mundo, rua, loja, predio, arvore, pessoa } from '/motor/mundo3d.js';

export default async function ({ palco, cena, quando, util }) {
  const { cores, chaves, prog, entra, clamp, lerp } = util;
  const m = mundo(palco), s = m.scene;
  rua(s, 5.5);
  const A = loja({ nome:'AURORA', cor:'#8d838a' }); A.position.x = -4.6; s.add(A);
  const B = loja({ nome:'BRISA', cor:cores.terra }); B.position.x = 4.6; s.add(B);
  for (let i=-9;i<=9;i++) s.add(predio(i*3.7, -9 - (i&1)*2, 4 + ((i*7+70)%5), i%3 ? cores.branco : '#ddd3d0'));
  for (const x of [-9.4,-.1,.1,9.4]) s.add(arvore(x, 1));

  const tons = ['#c68a68','#8a5a44','#e3b293'], roupas = [cores.terra, cores.terra2, cores.pessego, cores.preto, cores.branco];
  const fila = [...Array(7)].map((_,i) => { const p = pessoa({ roupa:roupas[i%5], pele:tons[i%3], longo:i%2===0 }); s.add(p); return p; });
  const passantes = [...Array(4)].map((_,i) => { const p = pessoa({ roupa:['#b9b0b5','#cfc7ca'][i%2], pele:tons[(i+1)%3] }); s.add(p); return p; });
  const dona = pessoa({ roupa:'#8d838a', longo:true }); dona.position.set(-3.1,0,2.6); s.add(dona);

  const [G,Mi,Vi,P1,P2,P3,R,C] = ['gancho','misterio','virada','pista1','pista2','pista3','revela','cta'].map(cena);
  const tFrente = quando('gancho','frente');
  // câmera: [instante, [posição..., alvo...]]
  const pertoA = [-4.6,7,22, -4.6,3.6,0], pertoB = [4.6,8,27, 4.6,3.6,0], ambas = [0,18,41, 0,3.2,0];
  const cam = [
    [0, [-1.8,3.2,13, -3.6,2,2]], [3.2, pertoA], [tFrente-.5, pertoA], [tFrente+.6, pertoB],
    [Mi.ini, pertoB], [Mi.ini+1.2, ambas], [Vi.fim-.8, ambas], [P1.ini+.3, [0,16,45, 0,7.6,0]],
    [R.ini, [0,16,45, 0,7.6,0]], [R.ini+1.5, [6,6,21, 4.6,3.4,1]], [R.fim, [3,13,36, 3,3.6,0]], [C.fim, [0,20,48, 0,3,0]]
  ];

  const selo = (t,t0,txt,top=330) => `<div class="abs" style="top:${top}px;left:0;right:0;text-align:center"><span class="selo" style="${entra(t,t0)}">${txt}</span></div>`;
  const titulo = (t,t0,html,top=240) => `<div class="titulo" style="top:${top}px;${entra(t,t0)}">${html}</div>`;
  const duelo = (t, id, n, nome, a, b, ta, tb, ra, rb) => selo(t, cena(id).ini+.1, `pista ${n} de 3`, 290) +
    `<div class="titulo" style="top:390px;${entra(t,cena(id).ini+.25)}"><em>${nome}</em></div>
     <div class="card" style="top:560px;${entra(t,ta)}"><h4>Aurora</h4><div class="bolha deles">${a}</div></div>
     ${t>=tb ? `<div class="card" style="top:990px;${entra(t,tb)}"><h4 style="color:var(--terra)">Brisa</h4><div class="bolha nossa">${b}</div></div>`:''}` + selo(t,ra[1],ra[0],870) + selo(t,rb[1],rb[0],1350);

  return (t, id) => {
    const c = chaves(t, cam);
    // "soco" de câmera a cada troca de cena
    const soco = Math.max(0, ...[Mi,Vi,P1,P2,P3,R].map(s => t >= s.ini ? Math.exp(-(t-s.ini)*7) : 0));
    const z = 1 - .08*soco;
    m.olhar([0,1,2].map(i => c[3+i] + (c[i]-c[3+i])*z), c.slice(3));
    const batida = t * (124/60) * Math.PI;
    // fila cresce na Brisa
    fila.forEach((p,i) => {
      const k = prog(t, tFrente - .6 + i*.28, 1.6);
      const alvoX = 4.6 + (i%2 ? .75 : -.55) + i*.25, alvoZ = 2.4 + i*.85;
      p.position.set(lerp(13 + i, alvoX, k), 0, alvoZ);
      p.rotation.y = k < 1 ? -Math.PI/2 : Math.PI;
      p.andar(t*9 + i, k < 1 ? 1 : .04);
      if (t > R.ini + 2) { // entram na loja
        const e = prog(t, R.ini + 2 + i*.5, 1.4);
        p.position.set(lerp(alvoX, 4.6, e), 0, lerp(alvoZ, 1.6, e)); p.andar(t*9+i, e>0&&e<1?1:0); p.visible = e < 1;
      } else p.visible = true;
      p.position.y = k >= 1 ? Math.abs(Math.sin(batida + i*.7)) * .28 : 0; // fila pulando no ritmo
    });
    // gente passa direto pela Aurora
    passantes.forEach((p,i) => { const x = ((t*1.6 + i*7.3) % 26) - 15; p.position.set(i%2 ? x : -x-6, 0, 4.4 + (i%3)*.7); p.rotation.y = i%2 ? Math.PI/2 : -Math.PI/2; p.andar(t*8+i*2); });
    dona.rotation.y = Math.sin(t*.9)*.5;
    m.render();

    let html = '';
    if (id === 'gancho') html = t < tFrente - .3
      ? titulo(t,0,'Posta <em>todo dia</em>.<br>Loja vazia.') +
        `<div class="abs" style="top:450px;left:0;right:0;display:flex;justify-content:center;gap:14px;flex-wrap:wrap;padding:0 120px">${['SEG','TER','QUA','QUI','SEX','SÁB','DOM'].map((d,i)=>`<span class="selo" style="background:var(--cinza);${entra(t,.5+i*.18)}">${d} ✓</span>`).join('')}</div>`
      : titulo(t,tFrente-.3,'Posta 3x por semana.<br><em>Tem fila.</em>');
    if (id === 'misterio') html = ['mesmo produto','mesmo preço','mesma rua','mesmo horário'].map((x,i)=>selo(t,i<3?Mi.ini+.1+i*.8:quando('misterio','horário'),x,290+i*90)).join('') +
      (t >= quando('misterio','então') ? titulo(t,quando('misterio','então'),'O que uma <em>sabe</em><br>que a outra não?',690) : '');
    if (id === 'virada') html = titulo(t,Vi.ini+.1,'Não é sorte.<br>Nem dancinha.') +
      `<div class="abs" style="top:520px;left:0;right:0;display:flex;justify-content:center;gap:36px">${[1,2,3].map((n,i)=>`<div style="width:190px;height:230px;border-radius:30px;background:var(--terra);color:#fff;font-size:120px;font-weight:800;display:flex;align-items:center;justify-content:center;${entra(t,quando('virada','três')+i*.2)}${i===2&&t>=quando('virada','terceira')?';outline:14px solid var(--preto)':''}">?</div>`).join('')}</div>`;
    if (id === 'pista1') html = duelo(t,id,1,'o começo','“Confira as novidades!”','“Cansada de calça que aperta no fim do dia?”', quando(id,'confira')-.3, quando(id,'cansada')-.3, ['passou direto',quando(id,'nem')], ['parou na hora',quando(id,'sente')]);
    if (id === 'pista2') html = duelo(t,id,2,'a língua','“Modelagem premium, caimento superior.”','“Senta, agacha e não marca.”', quando(id,'catálogo')-.6, quando(id,'provador')-.4, ['ninguém fala assim',quando(id,'palavra')], ['as palavras dela',quando(id,'palavras')]);
    if (id === 'pista3') html = duelo(t,id,3,'o próximo passo','“Nova coleção disponível.”','“Comenta seu tamanho que eu te mostro o que serve.”', quando(id,'termina')-.3, quando(id,'comenta')-.3, ['curtiu e esqueceu',quando(id,'curte')], ['virou conversa → venda',quando(id,'conversa')]);
    if (id === 'revela') { const a = quando(id,'postar');
      html = t < a
        ? titulo(t,quando(id,'uma'),'Uma fala <em>de si</em>.') + (t>=quando(id,'outra') ? titulo(t,quando(id,'outra'),'A outra fala <em>de quem compra</em>.',370):'')
        : titulo(t,a,'Postar muito faz<br>você aparecer.') + (t>=quando(id,'conectar') ? titulo(t,quando(id,'conectar'),'<em>Conectar</em> faz<br>a pessoa entrar.',480):''); }
    if (id === 'cta') {
      const v = quando(id,'vitrine'), digitado = 'VITRINE'.slice(0, Math.floor(clamp((t-v)/.7)*7));
      html = `<div class="fim" style="opacity:${prog(t,C.ini,.4)}"><img src="/assets/flamme-logo-terracota.png" style="${entra(t,C.ini+.2)}">
        <div style="font-size:60px;font-weight:800;line-height:1.2;${entra(t,C.ini+.5)}">Seu perfil está<br>falando de quem?</div>
        <div class="comente" style="${entra(t,v-.6)}">Comente <b style="min-width:300px;text-align:left">${digitado || '…'}</b></div><div style="height:260px"></div></div>`;
      return { html, semMarca:true };
    }
    // confete na venda e na revelação
    for (const [t0, y] of [[quando('pista3','venda'), 1000], [quando('revela','compra'), 700]]) {
      const d = t - t0; if (d < 0 || d > 1.6) continue;
      for (let i=0;i<70;i++) { const a = i*2.39996, v = 380 + (i*97)%520;
        const x = 540 + Math.cos(a)*v*d, py = y + Math.sin(a)*v*d - 250*d + 700*d*d;
        html += `<div class="abs" style="left:${x}px;top:${py}px;width:18px;height:30px;border-radius:4px;background:${[cores.terra,cores.terra2,cores.pessego,cores.preto][i%4]};transform:rotate(${i*37+d*600}deg);opacity:${clamp((1.6-d)*2)}"></div>`; }
    }
    return { html };
  };
}
