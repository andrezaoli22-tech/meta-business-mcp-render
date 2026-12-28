// Cenários. Cada um devolve (t, idDaCena, indice, soco) => desenha no palco.
import { cores, lerp, prog, clamp } from './util.js';
import { svg, boneco } from './ilustra2d.js';
const tons = ['#c68a68', '#8a5a44', '#e3b293'];
const zoom = (soco, conteudo) => `<g transform="translate(540 1200) scale(${1 + .05*soco}) translate(-540 -1200)">${conteudo}</g>`;
const base = (fundo, chao) => `<rect width="1080" height="1920" fill="${fundo}"/><rect y="1440" width="1080" height="480" fill="${chao}"/>`;
const celularMao = (x, y, brilho) => `<g transform="translate(${x} ${y}) rotate(-8)"><circle r="120" fill="${cores.pessego}" opacity="${brilho*.35}"/><rect x="-34" y="-62" width="68" height="124" rx="14" fill="${cores.preto}"/><rect x="-27" y="-52" width="54" height="102" rx="8" fill="#fff4ea"/></g>`;

export default {
  // quarto de madrugada: alguém na cama com o celular; amanhece no final
  async madrugada({ palco, tempos, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const dia = prog(t, rev.ini, 1.5), ceu = dia > .5 ? '#f4c9a9' : '#3a2f38';
      const estrelas = [...Array(14)].map((_, k) => `<circle cx="${110 + (k*67)%300}" cy="${980 + (k*41)%230}" r="${2 + (k%3)}" fill="#fff" opacity="${(1-dia)*(.5+.5*Math.sin(t*3+k))}"/>`).join('');
      const hh = String(2 + Math.floor(dia*5)).padStart(2,'0'), mm = String(13 + Math.floor(t/4)).padStart(2,'0');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco,
        `<rect x="80" y="950" width="360" height="290" rx="24" fill="${ceu}" stroke="#fff" stroke-width="16"/>${estrelas}<circle cx="350" cy="${1020 + dia*40}" r="42" fill="${dia>.5 ? cores.terra2 : '#f4f1f2'}"/>
         <rect x="740" y="990" width="250" height="100" rx="24" fill="${cores.preto}"/><text x="865" y="1062" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="62" fill="${cores.pessego}">${hh}:${mm}</text>
         <rect x="150" y="1210" width="90" height="230" rx="30" fill="#8d838a"/><rect x="190" y="1330" width="720" height="110" rx="34" fill="#fff"/>
         ${boneco({ x:470, y:1420, s:.82, roupa:cores.terra, longo:true, humor: dia>.5 ? 'feliz' : id==='gancho' ? 'duvida' : 'triste', t })}
         <path d="M300 1310 Q600 1260 910 1330 L910 1440 L300 1440 Z" fill="${cores.terra2}"/>
         ${celularMao(575, 1255 + Math.sin(t*2)*6, 1 - dia*.7)}`));
    };
  },
  // duas colunas: atendimento que perde x atendimento que leva ao próximo passo
  async colunas({ palco, tempos }) {
    return (t, id, i, soco) => {
      const pontos = tempos.cenas.map((_, k) => `<rect x="${540 - tempos.cenas.length*24 + k*48}" y="1340" width="${k===i?44:14}" height="14" rx="7" fill="${k<=i?cores.terra:'#d6cdd1'}"/>`).join('');
      const pessoa = (x, roupa, humor, s) => boneco({ x, y:1310, s, roupa, humor, pele:tons[1], t });
      palco.innerHTML = svg(base(cores.gelo, '#ebe4e1') + zoom(soco,
        `<rect x="60" y="960" width="460" height="360" rx="40" fill="#e2dcdf"/><rect x="560" y="960" width="460" height="360" rx="40" fill="#f3ddd3"/>
         ${pessoa(290 + Math.sin(t*1.3)*6, '#8d838a', 'triste', .66)}${pessoa(790, cores.terra, 'feliz', .66)}
         ${[0,1,2].map(k => { const p = (t*.55 + k/3) % 1; return `<circle cx="${870 + k*45}" cy="${1240 - p*220}" r="${24*(1-p)+8}" fill="${cores.terra2}" opacity="${1-p}"/>`; }).join('')}`) + pontos);
    };
  },
  // padaria: fila, pães e curtidas voando
  async padaria({ palco, cena }) {
    const virada = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const cheia = t < virada.ini ? 1 : t < rev.ini ? .15 : prog(t, rev.ini, 2);
      const gente = [...Array(5)].map((_, k) => k/5 < cheia ? boneco({ x: 150 + k*195, y: 1440 - (t >= rev.ini ? Math.abs(Math.sin(t*6+k))*24 : 0), s:.62, roupa:[cores.terra,'#8d838a',cores.terra2,cores.preto,'#d9a58a'][k], pele:tons[k%3], longo:k%2===0, t, humor:'feliz' }) : '').join('');
      const curtidas = id === 'gancho' || id === 'misterio' ? [...Array(10)].map((_, k) => { const p = (t*.45 + k*.137) % 1;
        return `<path transform="translate(${90 + (k*233)%900} ${1250 - p*620}) scale(${1+(k%3)*.4})" d="M0 12 C-30 -8 -18 -34 0 -18 C18 -34 30 -8 0 12Z" fill="${cores.terra2}" opacity="${1-p}"/>`; }).join('') : '';
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco,
        `<rect x="90" y="880" width="900" height="560" rx="30" fill="#fff"/><rect x="70" y="860" width="940" height="70" rx="20" fill="${cores.terra}"/>
         <text x="540" y="1010" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="70" fill="${cores.preto}">PADARIA LUME</text>
         ${[...Array(12)].map((_,k)=>`<path d="M${90+k*75} 1045 h75 v45 a37 37 0 0 1 -75 0z" fill="${k%2?'#fff':cores.terra}" stroke="#eee"/>`).join('')}
         <rect x="150" y="1170" width="780" height="120" rx="18" fill="#f3e6dc"/>
         ${[...Array(9)].map((_,k)=>`<ellipse cx="${210+k*82}" cy="1232" rx="34" ry="24" fill="#c98a4b"/><path d="M${196+k*82} 1222 l8 18 m8 -20 l8 18" stroke="#8a5a2f" stroke-width="5"/>`).join('')}
         ${gente}`) + curtidas);
    };
  },
  // 3D: uma loja com a porta trancada; a porta abre na revelação
  async porta(ctx) {
    const { mundo, rua, loja, predio, arvore, pessoa, caixa } = await import('./mundo3d.js');
    const { palco, cena, tempos } = ctx;
    const m = mundo(palco), s = m.scene;
    rua(s, 6.5);
    const L = loja({ nome:'SUA LOJA', cor:cores.terra }); s.add(L);
    const porta = caixa(1.32, 2.32, .14, '#5b3a30', 0, 0, 1.78); s.add(porta);
    const cadeado = new (await import('./mundo3d.js')).THREE.Group();
    cadeado.add(caixa(.42,.36,.16,'#e8b25c',0,0,0), caixa(.07,.26,.07,'#8d838a',-.13,.36,0), caixa(.07,.26,.07,'#8d838a',.13,.36,0), caixa(.33,.07,.07,'#8d838a',0,.6,0));
    cadeado.position.set(0, .95, 1.92); s.add(cadeado);
    for (let k=-7;k<=7;k++) if (Math.abs(k) > 1) s.add(predio(k*3.7, -5 - (k&1)*2, 3.5 + ((k*5+50)%4), k%2 ? cores.branco : '#ddd3d0'));
    s.add(arvore(-4.3,1.2), arvore(4.3,1.2));
    const gente = [...Array(5)].map((_, k) => { const p = pessoa({ roupa:['#8d838a',cores.terra2,cores.pessego,cores.preto,cores.terra][k], pele:tons[k%3], longo:k%2===0 }); s.add(p); return p; });
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const abre = prog(t, rev.ini + .3, 1);
      porta.position.x = -abre*1.2; cadeado.visible = t < rev.ini + .3;
      cadeado.rotation.z = Math.sin(t*14) * .14 * (i < 3 ? 1 : .25);
      gente.forEach((p, k) => {
        const chega = prog(t, .4 + k*.9, 1.8), entraP = prog(t, rev.ini + 1.2 + k*.6, 1.4);
        const x = lerp(k%2 ? 9 : -9, (k-2)*1.05, chega), z = lerp(3.6 + (k%2)*.8, 2.2, entraP);
        p.position.set(lerp(x, 0, entraP), t >= rev.ini ? Math.abs(Math.sin(t*6+k))*.2 : 0, z);
        p.visible = entraP < 1; p.rotation.y = chega < 1 ? (k%2 ? -1 : 1)*Math.PI/2 : Math.PI; p.andar(t*9+k, chega < 1 || (entraP > 0) ? 1 : .05);
      });
      // afasta nas cenas com cartões (loja fica embaixo); aproxima no gancho
      const dist = id === 'gancho' ? lerp(14, 19, prog(t, 0, 5)) : 27, alvoY = id === 'gancho' ? 3.3 : 6.4;
      const d = dist * (1 - .08*soco);
      m.olhar([Math.sin(t*.12)*3.5, alvoY + d*.22, d], [0, alvoY, 0]); m.render();
    };
  },
};
