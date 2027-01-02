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
  // plateia no escuro: muitos quietos, um deles se levanta na revelação
  async plateia({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const sobe = prog(t, rev.ini, 1);
      let gente = '';
      for (let f = 0; f < 3; f++) for (let k = 0; k < 6; k++) {
        const ele = f === 1 && k === 3, x = 140 + k*160 + (f%2)*40, y = 1150 + f*150 - (ele ? sobe*90 : 0);
        const cor = ele ? cores.terra : ['#8d838a','#a89ea4','#c9bfc4'][(k+f)%3];
        gente += `${ele ? `<circle cx="${x}" cy="${y}" r="${100 + Math.sin(t*4)*8}" fill="${cores.pessego}" opacity=".55"/>` : ''}<circle cx="${x}" cy="${y + Math.sin(t*1.5+k+f)*3}" r="44" fill="${tons[(k+f)%3]}"/><path d="M${x-66} ${y+130} q0 -90 66 -90 q66 0 66 90z" fill="${cor}"/>${ele && sobe > .5 ? `<path d="M${x-14} ${y+8} q14 14 28 0" stroke="${cores.preto}" stroke-width="6" fill="none"/>` : ''}<rect x="${x-70}" y="${y+100}" width="140" height="60" rx="20" fill="${cores.preto}"/>`;
      }
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<path d="M540 800 L140 1440 L940 1440 Z" fill="#fff" opacity=".35"/>${gente}`));
    };
  },
  // dois falando línguas diferentes: balões que não se encaixam até a revelação
  async idiomas({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const ok = t >= rev.ini, p = prog(t, rev.ini, 1);
      const balao = (x, cor, txt, dy) => `<g transform="translate(${x} ${1010 + dy})"><rect x="-190" y="-80" width="380" height="150" rx="60" fill="${cor}"/><path d="M-30 68 l30 52 l30 -52z" fill="${cor}"/><text y="18" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="56" fill="#fff">${txt}</text></g>`;
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco,
        `${balao(290, '#8d838a', ok ? 'isso!' : '#@%&?', Math.sin(t*2)*10)}${balao(790, cores.terra, ok ? 'isso!' : 'sinergia', Math.cos(t*2)*10)}
         ${boneco({ x: 290 + p*90, y:1440, s:.8, roupa:'#8d838a', longo:true, pele:tons[0], humor: ok ? 'feliz' : 'duvida', t })}
         ${boneco({ x: 790 - p*90, y:1440, s:.8, roupa:cores.terra, pele:tons[1], humor: ok ? 'feliz' : 'duvida', t })}`));
    };
  },
  // caça ao tesouro: lupa passeando sobre mensagens até achar uma que brilha
  async lupa({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const ach = prog(t, rev.ini, 1);
      const msgs = [...Array(5)].map((_, k) => `<rect x="${k%2 ? 420 : 180}" y="${900 + k*105}" width="480" height="80" rx="40" fill="${k===2 && ach > 0 ? cores.terra : '#fff'}"/><rect x="${k%2 ? 460 : 220}" y="${930 + k*105}" width="${300 - k*20}" height="20" rx="10" fill="${k===2 && ach > 0 ? '#fff' : '#cfc6ca'}"/>`).join('');
      const lx = lerp(540 + Math.sin(t*.9)*300, 660, ach), ly = lerp(1150 + Math.cos(t*.7)*190, 1150, ach);
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `<rect x="120" y="860" width="840" height="580" rx="60" fill="#e4dcdf"/>${msgs}
        <g transform="translate(${lx} ${ly})"><circle r="120" fill="#fff" opacity=".25"/><circle r="120" fill="none" stroke="${cores.preto}" stroke-width="26"/><rect x="72" y="84" width="46" height="170" rx="22" transform="rotate(-45 95 90)" fill="${cores.terra2}"/></g>`));
    };
  },
  // celular com o feed passando: o dedo pula vídeo até um segurar
  async feed({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const parou = t >= rev.ini, desloca = parou ? 0 : (Math.floor(t/1.3) + prog(t % 1.3, .9, .35)) * 560;
      const posts = [...Array(3)].map((_, k) => { const y = 860 + ((k*560 - desloca) % 1680 + 1680) % 1680 - 560; const cor = parou ? cores.terra : ['#c9bfc4','#a89ea4','#d9cfcc'][k];
        return `<rect x="330" y="${y}" width="420" height="540" rx="24" fill="${cor}"/><path d="M500 ${y+210} l120 70 l-120 70z" fill="#fff"/>`; }).join('');
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, `<rect x="300" y="840" width="480" height="620" rx="60" fill="${cores.preto}"/><clipPath id="tela"><rect x="320" y="862" width="440" height="576" rx="40"/></clipPath><g clip-path="url(#tela)">${posts}</g>
        <circle cx="810" cy="${parou ? 1300 : 1320 - (prog(t % 1.3, .9, .35))*220}" r="52" fill="${tons[0]}"/><rect x="790" y="${parou ? 1320 : 1340 - (prog(t % 1.3, .9, .35))*220}" width="120" height="70" rx="35" transform="rotate(35 800 1350)" fill="${tons[0]}"/>`));
    };
  },
  // loja em obra, ainda fechada, com a fila crescendo na calçada
  async obra({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const n = Math.min(6, 1 + Math.floor(t/7)), aberta = prog(t, rev.ini, 1);
      const fila = [...Array(n)].map((_, k) => boneco({ x: 180 + k*145, y:1440 - (aberta ? Math.abs(Math.sin(t*6+k))*20 : 0), s:.6, roupa:[cores.terra,'#8d838a',cores.terra2,cores.preto,'#d9a58a','#8d838a'][k], pele:tons[k%3], longo:k%2===0, humor:'feliz', t })).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="140" y="900" width="800" height="540" rx="24" fill="#fff"/><rect x="120" y="880" width="840" height="70" rx="20" fill="${cores.terra}"/>
        <text x="540" y="1040" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="66" fill="${cores.preto}">${aberta > .5 ? 'ABRIMOS!' : 'EM BREVE'}</text>
        <rect x="200" y="1090" width="680" height="350" fill="${aberta > .5 ? '#f6dccd' : '#cfc6ca'}"/>${aberta > .5 ? '' : `<path d="M200 1090 L880 1440 M880 1090 L200 1440" stroke="${cores.terra2}" stroke-width="30"/>`}${fila}`));
    };
  },

  // balança: o preço pesa sozinho até o valor entrar no outro prato
  async balanca({ palco, cena }) {
    const rev = cena('revela'), vir = cena('virada');
    return (t, id, i, soco) => {
      const p = prog(t, vir.ini, 1)*.4 + prog(t, rev.ini, 1.2)*.6, ang = lerp(-14, 9, p) + Math.sin(t*2)*1.2, r = ang*Math.PI/180;
      const prato = (lado, cor, txt, n) => { const x = 540 + lado*320*Math.cos(r), y = 1010 + lado*320*Math.sin(r);
        return `<path d="M${x} ${y} l-130 220 M${x} ${y} l130 220" stroke="#8d838a" stroke-width="10"/><path d="M${x-150} ${y+220} h300 q-30 70 -150 70 q-120 0 -150 -70z" fill="${cor}"/>
          ${[...Array(n)].map((_,k)=>`<rect x="${x-90+(k%3)*62}" y="${y+160-Math.floor(k/3)*62}" width="56" height="56" rx="12" fill="${cor}" stroke="#fff" stroke-width="5"/>`).join('')}<text x="${x}" y="${y+262}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="44" fill="#fff">${txt}</text>`; };
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, `<rect x="522" y="1000" width="36" height="420" fill="${cores.preto}"/><rect x="390" y="1400" width="300" height="44" rx="22" fill="${cores.preto}"/>
        <path d="M${540-320*Math.cos(r)} ${1010-320*Math.sin(r)} L${540+320*Math.cos(r)} ${1010+320*Math.sin(r)}" stroke="${cores.preto}" stroke-width="28" stroke-linecap="round"/><circle cx="540" cy="1010" r="34" fill="${cores.terra2}"/>
        ${prato(-1, '#8d838a', 'PREÇO', 1)}${prato(1, cores.terra, 'VALOR', Math.round(p*6))}`));
    };
  },
  // calendário de janeiro: dias vazios que vão sendo preenchidos
  async calendario({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const cheios = Math.floor(prog(t, vir.ini, rev.ini - vir.ini)*28) + (t >= rev.ini ? 7 : 0);
      const dias = [...Array(35)].map((_,k) => { const x = 150 + (k%7)*114, y = 1010 + Math.floor(k/7)*86, on = k < cheios;
        return `<rect x="${x}" y="${y}" width="96" height="70" rx="14" fill="${on ? (k%3 ? cores.terra : cores.terra2) : '#ece6e8'}"/><text x="${x+48}" y="${y+47}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="30" fill="${on ? '#fff' : '#a89ea4'}">${k<31 ? k+1 : ''}</text>`; }).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="110" y="880" width="860" height="580" rx="36" fill="#fff"/><rect x="110" y="880" width="860" height="100" rx="36" fill="${cores.preto}"/><text x="540" y="950" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="50" fill="#fff">JANEIRO</text>${dias}`));
    };
  },
  // rede de indicação: uma pessoa acende as outras
  async rede({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    const nos = [[540,1180],[310,1010],[780,1020],[230,1290],[850,1280],[430,1370],[660,1370],[120,1120],[960,1130],[520,930]];
    return (t, id, i, soco) => {
      const q = 1 + Math.floor(prog(t, vir.ini, rev.ini - vir.ini)*6) + (t >= rev.ini ? 3 : 0);
      const linhas = nos.slice(1).map(([x,y],k) => `<line x1="540" y1="1180" x2="${x}" y2="${y}" stroke="${k+1 < q ? cores.terra2 : '#d6cdd1'}" stroke-width="${k+1 < q ? 10 : 5}" stroke-dasharray="20 14" stroke-dashoffset="${-t*40}"/>`).join('');
      const gente = nos.map(([x,y],k) => { const on = k < q, r = k ? 56 : 84 + Math.sin(t*4)*5;
        return `<circle cx="${x}" cy="${y}" r="${r}" fill="${on ? cores.terra : '#c9bfc4'}"/><circle cx="${x}" cy="${y-r*.18}" r="${r*.34}" fill="${tons[k%3]}"/><path d="M${x-r*.55} ${y+r*.68} q0 -${r*.55} ${r*.55} -${r*.55} q${r*.55} 0 ${r*.55} ${r*.55}z" fill="#fff"/>`; }).join('');
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, linhas + gente));
    };
  },
  // prateleira lotada que vira três opções
  async cardapio({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const p = prog(t, rev.ini, .8), cores4 = [cores.terra,'#8d838a',cores.terra2,cores.preto,'#d9a58a','#a89ea4'];
      const muitos = [...Array(30)].map((_,k) => `<rect x="${170 + (k%6)*126}" y="${910 + Math.floor(k/6)*104 + Math.sin(t*3+k)*4}" width="100" height="80" rx="18" fill="${cores4[(k*5)%6]}" opacity="${1-p}"/>`).join('');
      const tres = [0,1,2].map(k => `<rect x="${170+k*260}" y="${1040 - (k===1?40:0)}" width="220" height="${300+(k===1?40:0)}" rx="30" fill="${k===1 ? cores.terra : '#8d838a'}" opacity="${p}"/><text x="${280+k*260}" y="1220" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="90" fill="#fff" opacity="${p}">${k+1}</text>`).join('');
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `<rect x="130" y="870" width="820" height="570" rx="36" fill="#fff"/>${muitos}${tres}`));
    };
  },
  // barra de busca e radar: ninguém é encontrado até a revelação
  async busca({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const ok = t >= rev.ini, termo = 'bolo no seu bairro', n = Math.floor((t*9) % (termo.length+12));
      const aneis = [0,1,2].map(k => { const p = (t*.5 + k/3)%1; return `<circle cx="540" cy="1230" r="${40+p*230}" fill="none" stroke="${cores.terra2}" stroke-width="8" opacity="${1-p}"/>`; }).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="140" y="880" width="800" height="120" rx="60" fill="#fff"/><circle cx="220" cy="940" r="28" fill="none" stroke="${cores.preto}" stroke-width="10"/><path d="M240 962 l28 28" stroke="${cores.preto}" stroke-width="10"/>
        <text x="300" y="956" font-family="Montserrat" font-weight="800" font-size="44" fill="${cores.preto}">${termo.slice(0, ok ? 99 : n)}</text>${aneis}
        <circle cx="540" cy="1230" r="100" fill="${ok ? cores.terra : '#c9bfc4'}"/><text x="540" y="1264" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="${ok?54:90}" fill="#fff">${ok ? 'VOCÊ' : '?'}</text>`));
    };
  },

  // retrospectiva: pódio em que o quieto passa o barulhento
  async podio({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const p = prog(t, rev.ini, 1.2), bloco = (x, h, cor, n) => `<rect x="${x}" y="${1440-h}" width="250" height="${h}" rx="24" fill="${cor}"/><text x="${x+125}" y="${1440-h+110}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="80" fill="#fff">${n}</text>`;
      const post = (x, y, cor, txt) => `<g transform="translate(${x} ${y + Math.sin(t*2+x)*8})"><rect x="-90" y="-200" width="180" height="200" rx="26" fill="#fff" stroke="${cor}" stroke-width="12"/><text y="-80" text-anchor="middle" font-size="76">${txt}</text></g>`;
      const h1 = lerp(360, 220, p), h2 = lerp(220, 380, p);
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, bloco(150, h2, p>.5 ? cores.terra : '#8d838a', p>.5?1:2) + bloco(415, h1, p>.5 ? '#8d838a' : cores.terra, p>.5?2:1) + bloco(680, 150, '#a89ea4', 3)
        + post(275, 1440-h2-20, p>.5?cores.terra:'#c9bfc4', '🔖') + post(540, 1440-h1-20, p>.5?'#c9bfc4':cores.terra, '❤️') + post(805, 1270, '#c9bfc4', '👀')));
    };
  },
  // stories: barrinhas no topo e gente saindo a cada tela
  async stories({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const passo = Math.floor(t/1.6)%5, frac = (t%1.6)/1.6, fica = t >= rev.ini ? 6 : t >= vir.ini ? 4 : Math.max(1, 6 - passo);
      const barras = [0,1,2,3,4].map(k => `<rect x="${262+k*114}" y="880" width="100" height="14" rx="7" fill="#fff" opacity=".45"/><rect x="${262+k*114}" y="880" width="${k<passo?100:k===passo?100*frac:0}" height="14" rx="7" fill="#fff"/>`).join('');
      const gente = [...Array(6)].map((_,k) => `<g opacity="${k<fica?1:.14}" transform="translate(${190+k*140} ${1380 - (k<fica ? Math.abs(Math.sin(t*4+k))*14 : 0)})"><circle r="38" fill="${tons[k%3]}"/><path d="M-55 110 q0 -74 55 -74 q55 0 55 74z" fill="${k%2?cores.terra:'#8d838a'}"/></g>`).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="240" y="850" width="600" height="440" rx="44" fill="${t>=rev.ini?cores.terra:['#8d838a','#a89ea4',cores.terra2,'#8d838a',cores.preto][passo]}"/>${barras}<text x="540" y="1120" text-anchor="middle" font-size="130">${['☕','🙂','📦','💬','🛍️'][passo]}</text>${gente}`));
    };
  },
  // caixa de correio antiga: cartas voltando
  async correio({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const carta = (x, y, a, cor, o) => `<g transform="translate(${x} ${y}) rotate(${a})" opacity="${o}"><rect x="-80" y="-52" width="160" height="104" rx="14" fill="#fff" stroke="${cor}" stroke-width="8"/><path d="M-80 -46 L0 14 L80 -46" fill="none" stroke="${cor}" stroke-width="8"/></g>`;
      const voam = [...Array(6)].map((_,k) => { const p = (t*.3 + k/6)%1, volta = t >= vir.ini;
        const x = volta ? lerp(120 + (k%3)*420, 540, p) : lerp(540, 120 + (k%3)*420, p), y = volta ? lerp(880 + (k%2)*120, 1170, p) : lerp(1170, 880 + (k%2)*120, p);
        return carta(x, y, Math.sin(t+k)*14, volta ? cores.terra : '#a89ea4', volta ? 1 : .8-p*.6); }).join('');
      const alegre = prog(t, rev.ini, .8);
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `<rect x="510" y="1260" width="60" height="180" fill="${cores.preto}"/><path d="M340 1300 v-90 q0 -110 110 -110 h180 q110 0 110 110 v90z" fill="${cores.terra}"/><rect x="420" y="1170" width="240" height="26" rx="13" fill="${cores.preto}"/>
        <rect x="740" y="${1200 - alegre*90}" width="22" height="100" fill="${cores.preto}"/><rect x="760" y="${1200 - alegre*90}" width="80" height="48" rx="8" fill="${cores.terra2}"/>${voam}`));
    };
  },
  // estúdio: o mesmo produto apagado e depois bem iluminado
  async estudio({ palco, cena }) {
    const rev = cena('revela'), vir = cena('virada');
    return (t, id, i, soco) => {
      const l = prog(t, vir.ini, 1)*.45 + prog(t, rev.ini, 1)*.55, flash = Math.max(0, 1 - ((t % 3.2))*5)*.5;
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="150" y="870" width="780" height="560" rx="40" fill="#b9aeb4"/><rect x="150" y="870" width="780" height="560" rx="40" fill="#fff" opacity="${l}"/>
        <path d="M170 890 L760 1400 L330 1400 Z" fill="#fff7e8" opacity="${l*.8}"/><circle cx="220" cy="940" r="55" fill="${l>.4?'#f4c9a9':'#8d838a'}"/>
        <ellipse cx="540" cy="1360" rx="220" ry="34" fill="#000" opacity="${.08+l*.12}"/><rect x="430" y="1090" width="220" height="270" rx="60" fill="${l>.4?cores.terra:'#7c5a52'}"/><rect x="480" y="1030" width="120" height="70" rx="18" fill="${cores.preto}"/><rect x="460" y="1180" width="160" height="90" rx="14" fill="#fff" opacity="${.4+l*.6}"/>
        <rect x="150" y="870" width="780" height="560" rx="40" fill="#fff" opacity="${flash}"/>`));
    };
  },
  // alvo: flechas no número errado até a revelação acertar o centro
  async alvo({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const aneis = [230,180,130,80,34].map((r,k) => `<circle cx="540" cy="1160" r="${r}" fill="${k%2 ? '#fff' : cores.terra}"/>`).join('');
      const flecha = (x, y, o) => `<g transform="translate(${x} ${y})" opacity="${o}"><path d="M0 0 L150 -150" stroke="${cores.preto}" stroke-width="18" stroke-linecap="round"/><path d="M150 -150 l50 4 l-24 24z M150 -150 l-4 -50 l-24 24z" fill="${cores.terra2}"/><circle r="14" fill="${cores.preto}"/></g>`;
      const erros = [[250,980],[840,1330],[260,1350],[860,990]].map(([x,y],k) => flecha(x + Math.sin(t*3+k)*3, y, prog(t, 1+k*3, .3))).join('');
      const p = prog(t, rev.ini, .5);
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, aneis + erros + (p > 0 ? flecha(lerp(1000, 540, p), lerp(700, 1160, p), 1) : '')));
    };
  },

  // tempestade de comentários que abre em sol quando a resposta chega
  async tempestade({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const c = prog(t, vir.ini, 1.5)*.5 + prog(t, rev.ini, 1)*.5;
      const nuvem = (x, y, e) => `<g transform="translate(${x} ${y}) scale(${e})" opacity="${1-c}"><circle r="80" fill="#8d838a"/><circle cx="90" cy="14" r="64" fill="#8d838a"/><circle cx="-90" cy="20" r="58" fill="#8d838a"/><rect x="-140" y="20" width="290" height="60" rx="30" fill="#8d838a"/></g>`;
      const chuva = [...Array(26)].map((_,k) => { const p = (t*.9 + k*.173)%1; return `<path d="M${180+(k*137)%720} ${1060+p*330} l-12 40" stroke="${cores.terra2}" stroke-width="10" stroke-linecap="round" opacity="${(1-c)*(1-p)}"/>`; }).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<circle cx="540" cy="1010" r="${90+c*60+Math.sin(t*3)*5}" fill="${cores.pessego}" opacity="${c}"/>${nuvem(320+Math.sin(t)*20,980,1)}${nuvem(760-Math.sin(t*.8)*20,1030,1.1)}${chuva}
        ${boneco({ x:540, y:1440, s:.8, roupa:cores.terra, pele:tons[0], longo:true, humor: c>.5?'feliz':c>.2?'duvida':'triste', t })}`));
    };
  },
  // cortina de teatro abrindo para os bastidores
  async cortina({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const a = prog(t, vir.ini, 1.2)*.65 + prog(t, rev.ini, 1)*.35, larg = lerp(420, 110, a);
      const pano = (x, w) => `<rect x="${x}" y="870" width="${w}" height="570" fill="${cores.terra}"/>${[1,2,3].map(k=>`<rect x="${x+k*w/4-6}" y="870" width="12" height="570" fill="${cores.terra2}"/>`).join('')}`;
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `<rect x="120" y="870" width="840" height="570" fill="#fff"/>
        <rect x="330" y="1270" width="420" height="40" rx="12" fill="${cores.preto}"/><rect x="380" y="1310" width="24" height="130" fill="${cores.preto}"/><rect x="676" y="1310" width="24" height="130" fill="${cores.preto}"/>
        ${boneco({ x:540, y:1440, s:.72, roupa:'#8d838a', pele:tons[2], longo:true, humor: a>.9?'feliz':'duvida', t })}<rect x="590" y="${1180+Math.sin(t*3)*10}" width="100" height="90" rx="16" fill="#d9a58a"/>
        ${pano(120, larg + Math.sin(t*1.5)*6)}${pano(960-larg - Math.sin(t*1.5)*6, larg + Math.sin(t*1.5)*6)}<rect x="90" y="840" width="900" height="60" rx="30" fill="${cores.preto}"/>`));
    };
  },
  // duas lojas vizinhas e uma ponte que vai sendo construída entre elas
  async ponte({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const n = Math.floor(prog(t, vir.ini, rev.ini - vir.ini)*7) + (t >= rev.ini ? 1 : 0);
      const loja = (x, cor, e) => `<rect x="${x}" y="1060" width="300" height="380" rx="24" fill="#fff"/><rect x="${x-14}" y="1040" width="328" height="60" rx="18" fill="${cor}"/><text x="${x+150}" y="1220" text-anchor="middle" font-size="100">${e}</text><rect x="${x+105}" y="1300" width="90" height="140" rx="10" fill="${cor}"/>`;
      const tabuas = [...Array(8)].map((_,k) => `<rect x="${390+k*38}" y="${1080 - Math.sin((k+.5)/8*Math.PI)*110}" width="34" height="26" rx="8" fill="${cores.terra2}" opacity="${k<n?1:.15}"/>`).join('');
      const vai = t >= rev.ini ? (t*.35)%1 : 0;
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, loja(90, cores.terra, '🎂') + loja(690, '#8d838a', '🎈') + tabuas
        + (t >= rev.ini ? `<g transform="translate(${390+vai*300} ${1050 - Math.sin(vai*Math.PI)*110})"><circle r="30" fill="${tons[1]}"/><path d="M-36 76 q0 -52 36 -52 q36 0 36 52z" fill="${cores.preto}"/></g>` : '')));
    };
  },
  // mural: três posts presos no topo do perfil
  async mural({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const n = t >= rev.ini ? 3 : Math.min(3, Math.floor(prog(t, vir.ini, rev.ini - vir.ini)*3.6));
      const tres = [0,1,2].map(k => { const on = k < n, x = 170 + k*255; return `<g transform="rotate(${on?0:Math.sin(t*2+k)*5} ${x+110} 930)"><rect x="${x}" y="920" width="230" height="290" rx="22" fill="${on?cores.terra:'#c9bfc4'}"/><text x="${x+115}" y="1100" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="90" fill="#fff">${on?k+1:'?'}</text><circle cx="${x+115}" cy="920" r="24" fill="${cores.preto}"/></g>`; }).join('');
      const resto = [...Array(6)].map((_,k) => `<rect x="${170+(k%3)*255}" y="${1235+Math.floor(k/3)*105}" width="230" height="90" rx="16" fill="#d9cfd3"/>`).join('');
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="140" y="870" width="800" height="590" rx="36" fill="#fff"/>${resto}${tres}`));
    };
  },
  // um botão enorme que ninguém aperta até existir um convite
  async botao({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const on = t >= rev.ini, aperta = on ? Math.abs(Math.sin((t-rev.ini)*4))*30 : 0;
      const gente = [0,1,2,3].map(k => boneco({ x: 190 + k*233, y:1440, s:.5, roupa:['#8d838a',cores.terra2,cores.preto,'#d9a58a'][k], pele:tons[k%3], longo:k%2===1, humor: on?'feliz':'duvida', t })).join('');
      const toques = on ? [0,1,2].map(k => { const p=((t-rev.ini)*.8+k/3)%1; return `<circle cx="540" cy="1090" r="${180+p*200}" fill="none" stroke="${cores.terra2}" stroke-width="9" opacity="${1-p}"/>`; }).join('') : '';
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `${toques}<ellipse cx="540" cy="1170" rx="270" ry="80" fill="${cores.preto}"/><rect x="310" y="${1040+aperta}" width="460" height="${130-aperta}" fill="${on?cores.terra:'#a89ea4'}"/><ellipse cx="540" cy="${1040+aperta}" rx="230" ry="68" fill="${on?cores.terra2:'#c9bfc4'}"/><text x="540" y="${1060+aperta}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="56" fill="#fff">${on?'CHAMAR':'. . .'}</text>${gente}`));
    };
  },

  // silhueta sem rosto num quadro, que ganha rosto e cor
  async retrato({ palco, cena }) {
    const vir = cena('virada'), rev = cena('revela');
    return (t, id, i, soco) => {
      const a = prog(t, vir.ini, 1.2)*.4 + prog(t, rev.ini, 1)*.6, y = Math.sin(t*2)*6;
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<rect x="240" y="860" width="600" height="580" rx="44" fill="#fff"/><circle cx="540" cy="1150" r="${220+Math.sin(t*3)*6}" fill="${cores.pessego}" opacity="${a*.5}"/>
        <g transform="translate(0 ${y})"><circle cx="540" cy="1090" r="130" fill="#a89ea4"/><path d="M320 1440 q0 -210 220 -210 q220 0 220 210z" fill="#a89ea4"/>
        <g opacity="${a}"><circle cx="540" cy="1090" r="130" fill="${tons[0]}"/><path d="M410 1090 q0 -150 130 -150 q130 0 130 150 q-50 -80 -130 -80 q-80 0 -130 80z" fill="${cores.preto}"/><circle cx="495" cy="1095" r="14" fill="${cores.preto}"/><circle cx="585" cy="1095" r="14" fill="${cores.preto}"/><path d="M490 1150 q50 45 100 0" stroke="${cores.preto}" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M320 1440 q0 -210 220 -210 q220 0 220 210z" fill="${cores.terra}"/></g>
        <text x="540" y="1135" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="130" fill="#fff" opacity="${1-a}">?</text></g>`));
    };
  },
  // labirinto: um ponto procurando o caminho até o pedido
  async labirinto({ palco, cena }) {
    const rev = cena('revela');
    const paredes = [[200,960,560,24],[320,1060,640,24],[200,1160,420,24],[700,1160,260,24],[300,1260,500,24],[200,1350,300,24],[620,1350,340,24],[320,980,24,100],[760,980,24,100],[480,1080,24,90],[840,1180,24,80],[200,1180,24,110],[560,1280,24,80]];
    const rota = [[240,920],[860,920],[900,1020],[260,1010],[240,1110],[660,1120],[650,1220],[260,1220],[250,1310],[860,1300],[880,1400]];
    return (t, id, i, soco) => {
      const reto = prog(t, rev.ini, 1), k = Math.floor(t*.7)%(rota.length-1), f = (t*.7)%1;
      const x = t >= rev.ini ? lerp(240, 880, prog(t, rev.ini+.6, 1.5)) : lerp(rota[k][0], rota[k+1][0], f), y = t >= rev.ini ? lerp(920, 1400, prog(t, rev.ini+.6, 1.5)) : lerp(rota[k][1], rota[k+1][1], f);
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, `<rect x="170" y="870" width="820" height="580" rx="36" fill="#fff"/><g opacity="${1-reto}">${paredes.map(([a,b,w,h])=>`<rect x="${a}" y="${b}" width="${w}" height="${h}" rx="12" fill="#8d838a"/>`).join('')}</g>
        <path d="M240 920 L880 1400" stroke="${cores.terra2}" stroke-width="22" stroke-dasharray="36 22" stroke-dashoffset="${-t*80}" opacity="${reto}"/><circle cx="${x}" cy="${y}" r="38" fill="${cores.terra}"/><text x="880" y="1424" text-anchor="middle" font-size="76">🛒</text>`));
    };
  },
  // trem das datas: vagões passando; a estação acende na revelação
  async trem({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const parou = Math.min(t, rev.ini + .5), desloca = (parou*150)%340;
      const vagoes = [...Array(5)].map((_,k) => { const x = -280 + k*340 + desloca, n = (k - Math.floor(parou*150/340))%4; const j = (n+4)%4;
        return `<rect x="${x}" y="1120" width="300" height="210" rx="34" fill="${[cores.terra,'#8d838a',cores.terra2,cores.preto][j]}"/><text x="${x+150}" y="1270" text-anchor="middle" font-size="120">${['🎭','🎒','💐','🎁'][j]}</text><circle cx="${x+70}" cy="1350" r="36" fill="${cores.preto}"/><circle cx="${x+230}" cy="1350" r="36" fill="${cores.preto}"/>`; }).join('');
      const on = t >= rev.ini;
      palco.innerHTML = svg(base('#f3ebe7', '#e2d9d6') + zoom(soco, `<rect x="0" y="1386" width="1080" height="18" fill="#8d838a"/>${vagoes}<rect x="750" y="900" width="20" height="490" fill="${cores.preto}"/><circle cx="760" cy="920" r="${56+(on?Math.sin(t*6)*8:0)}" fill="${on?cores.terra2:'#a89ea4'}"/><text x="760" y="940" text-anchor="middle" font-size="60">📅</text>`));
    };
  },
  // ampulheta que vira e desmascara o "só hoje"
  async ampulheta({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const ciclo = t >= rev.ini ? Math.min(.7, (t-rev.ini)/8) : (t%5)/5, gira = t < rev.ini ? prog(t%5, 4.5, .5)*180 : 0;
      const cor = t >= rev.ini ? cores.terra : '#8d838a';
      palco.innerHTML = svg(base('#e9e3e6', '#d9cfcc') + zoom(soco, `<g transform="rotate(${gira} 540 1150)"><path d="M370 900 H710 L560 1150 L710 1400 H370 L520 1150 Z" fill="#fff" stroke="${cores.preto}" stroke-width="16" stroke-linejoin="round"/>
        <path d="M${392+ciclo*140} ${915+ciclo*215} H${688-ciclo*140} L540 1135 Z" fill="${cor}"/><path d="M400 1385 H680 L540 ${1385-ciclo*200} Z" fill="${cor}"/><rect x="535" y="1140" width="10" height="240" fill="${cor}" opacity="${ciclo<.97?1:0}"/><rect x="330" y="870" width="420" height="36" rx="18" fill="${cores.preto}"/><rect x="330" y="1394" width="420" height="36" rx="18" fill="${cores.preto}"/></g>`));
    };
  },
  // corrida: quem responde primeiro chega na cliente
  async corrida({ palco, cena }) {
    const rev = cena('revela');
    return (t, id, i, soco) => {
      const ok = t >= rev.ini, p = (t*.12)%1;
      const xa = ok ? lerp(170, 760, prog(t, rev.ini, 1.6)) : 170 + p*620, xb = ok ? 300 : 170 + p*260;
      const pista = (y) => `<rect x="90" y="${y}" width="900" height="34" rx="17" fill="#d6cdd1"/>${[...Array(9)].map((_,k)=>`<rect x="${130+k*100 - (t*90)%100}" y="${y+13}" width="46" height="8" rx="4" fill="#fff"/>`).join('')}`;
      palco.innerHTML = svg(base(cores.gelo, '#e2d9d6') + zoom(soco, `${pista(1160)}${pista(1400)}<rect x="870" y="900" width="16" height="540" fill="${cores.preto}"/><path d="M886 900 h90 l-26 34 l26 34 h-90z" fill="${cores.terra2}"/>
        ${boneco({ x:xa, y:1170, s:.5, roupa:cores.terra, pele:tons[1], humor: ok?'feliz':'duvida', t: t*3 })}${boneco({ x:xb, y:1410, s:.5, roupa:'#8d838a', pele:tons[2], longo:true, humor: ok?'triste':'duvida', t: t*2 })}`));
    };
  },

};
