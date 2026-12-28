// Ilustração vetorial 2D (formatos "personagens", "comparação" e "celular"). Tudo devolve string SVG.
import { cores } from './util.js';
export const svg = conteudo => `<svg width="1080" height="1920" viewBox="0 0 1080 1920">${conteudo}</svg>`;
export const fundo = (cor=cores.gelo, chao='#e2d9d6') => `<rect width="1080" height="1920" fill="${cor}"/><rect y="1280" width="1080" height="640" fill="${chao}"/>`;
/** humor: 'feliz' | 'triste' | 'duvida' ; (x,y) = pés */
export function boneco({ x, y, s=1, roupa=cores.terra, pele='#c68a68', cabelo=cores.preto, longo=false, humor='feliz', t=0 }){
  const boca = humor==='feliz' ? 'M-22 -318 Q0 -296 22 -318' : humor==='triste' ? 'M-20 -306 Q0 -322 20 -306' : 'M-14 -310 L16 -314';
  const b = Math.sin(t*2.4 + x)*4, pisca = (t + x/300) % 3.2 < .12 ? 1.5 : 8;
  return `<g transform="translate(${x} ${y}) scale(${s})"><ellipse rx="80" ry="16" fill="#0002"/>
  <path d="M-30 -130 L-34 -6 M30 -130 L34 -6" stroke="${cores.preto}" stroke-width="30" stroke-linecap="round"/>
  <g transform="translate(0 ${b})">${longo?`<rect x="-78" y="-418" width="156" height="180" rx="70" fill="${cabelo}"/>`:''}
  <path d="M-62 -238 L-92 -140 M62 -238 L92 -140" stroke="${roupa}" stroke-width="30" stroke-linecap="round"/>
  <rect x="-66" y="-264" width="132" height="152" rx="44" fill="${roupa}"/>
  <circle cy="-345" r="70" fill="${pele}"/><path d="M-72 -355 Q-70 -430 0 -426 Q72 -428 72 -355 Q30 -395 -72 -355" fill="${cabelo}"/>
  <ellipse cx="-24" cy="-350" rx="7" ry="${pisca}" fill="${cores.preto}"/><ellipse cx="24" cy="-350" rx="7" ry="${pisca}" fill="${cores.preto}"/>
  <path d="${boca}" stroke="${cores.preto}" stroke-width="7" fill="none" stroke-linecap="round"/></g></g>`;
}
export function fachada({ x, y, nome, cor=cores.terra }){
  const toldo = [...Array(8)].map((_,i)=>`<path d="M${i*55} 150 h55 v45 a27.5 27.5 0 0 1 -55 0z" fill="${i%2?cores.branco:cor}"/>`).join('');
  return `<g transform="translate(${x} ${y})"><rect width="440" height="520" rx="18" fill="${cores.branco}"/><rect y="-20" width="440" height="50" rx="12" fill="${cor}"/>
  <text x="220" y="110" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="48" fill="${cores.preto}">${nome}</text>${toldo}
  <rect x="40" y="260" width="170" height="160" rx="10" fill="#bdd2e2"/><rect x="260" y="260" width="130" height="260" rx="10" fill="${cores.preto}"/></g>`;
}
export function celular({ x, y, s=1, tela='' }){
  return `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-230" y="-470" width="460" height="940" rx="70" fill="${cores.preto}"/><rect x="-210" y="-450" width="420" height="900" rx="52" fill="${cores.branco}"/><rect x="-65" y="-432" width="130" height="34" rx="17" fill="${cores.preto}"/>${tela}</g>`;
}
