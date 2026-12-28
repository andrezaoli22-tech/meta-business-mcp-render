// Mundo 3D low-poly (formatos "cidade" e "metáfora").
import * as THREE from 'three';
import { cores } from './util.js';
export { THREE };
const mats = {};
export const mat = c => mats[c] ||= new THREE.MeshLambertMaterial({ color: c });
export function caixa(w,h,d,cor,x=0,y=0,z=0){ const m = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat(cor)); m.position.set(x,y+h/2,z); m.castShadow = m.receiveShadow = true; return m; }
export function mundo(palco, { fundo = cores.gelo } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias:true, preserveDrawingBuffer:true });
  renderer.setSize(1080,1920); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  palco.appendChild(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(fundo); scene.fog = new THREE.Fog(fundo, 45, 110);
  const camera = new THREE.PerspectiveCamera(38, 1080/1920, .1, 300);
  scene.add(new THREE.HemisphereLight('#ffffff', '#d9c4bb', 2.1));
  const sol = new THREE.DirectionalLight('#fff1e8', 1.6); sol.position.set(12,24,16); sol.castShadow = true;
  sol.shadow.mapSize.set(2048,2048); Object.assign(sol.shadow.camera, { left:-35, right:35, top:35, bottom:-35 }); scene.add(sol);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300,300), mat('#e6dfdc')); chao.rotation.x = -Math.PI/2; chao.receiveShadow = true; scene.add(chao);
  return { scene, camera,
    olhar(pos, alvo){ camera.position.set(...pos); camera.lookAt(...alvo); },
    render(){ renderer.render(scene, camera); } };
}
export function rua(scene, z=3, largura=5){
  scene.add(caixa(200,.04,largura,'#5a5055',0,0,z));
  for (let x=-60;x<60;x+=4) scene.add(caixa(1.8,.02,.18,cores.branco,x,.04,z));
}
export function placa(texto, { largura=4, fundo=cores.preto, cor=cores.branco } = {}){
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256;
  const g = c.getContext('2d'); g.fillStyle = fundo; g.fillRect(0,0,1024,256);
  g.fillStyle = cor; g.textAlign = 'center'; g.textBaseline = 'middle';
  let s = 130; do { g.font = `800 ${s}px Montserrat`; s -= 4; } while (g.measureText(texto).width > 940);
  g.fillText(texto, 512, 136);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  return new THREE.Mesh(new THREE.PlaneGeometry(largura, largura/4), new THREE.MeshBasicMaterial({ map: tx }));
}
export function loja({ nome, cor=cores.terra, parede=cores.branco }){
  const g = new THREE.Group();
  g.add(caixa(6,4.6,3.4,parede), caixa(6.3,.4,3.7,cor,0,4.6,0));
  g.add(caixa(1.3,2.3,.1,cores.preto,0,0,1.72));
  for (const x of [-1.95,1.95]) g.add(caixa(1.7,1.8,.1,'#bdd2e2',x,.6,1.72));
  for (let i=0;i<8;i++) g.add(caixa(.72,.16,1, i%2 ? cores.branco : cor, -2.52+i*.72, 2.75, 2.1));
  const p = placa(nome, { largura:5.2, fundo:cor }); p.position.set(0,3.75,1.73); g.add(p);
  return g;
}
export function predio(x,z,h,cor){ const g = new THREE.Group(); g.add(caixa(3,h,3,cor)); const t = new THREE.Mesh(new THREE.ConeGeometry(2.3,1.4,4), mat(cores.terra2)); t.position.y = h+.7; t.rotation.y = Math.PI/4; t.castShadow = true; g.add(t); g.position.set(x,0,z); return g; }
export function arvore(x,z){ const g = new THREE.Group(); g.add(caixa(.22,.9,.22,'#8a6456')); const c = new THREE.Mesh(new THREE.IcosahedronGeometry(.75,0), mat('#b9c2ae')); c.position.y = 1.4; c.castShadow = true; g.add(c); g.position.set(x,0,z); return g; }
/** personagem articulado; anima com p.andar(fase) */
export function pessoa({ roupa=cores.terra, pele='#c68a68', cabelo=cores.preto, longo=false } = {}){
  const g = new THREE.Group();
  const bola = (r,c,y,z=0) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r,20,16), mat(c)); m.position.set(0,y,z); m.castShadow = true; return m; };
  const membro = (x,y,h,cor) => { const p = new THREE.Group(); p.position.set(x,y,0); p.add(caixa(.17,h,.19,cor,0,-h,0)); g.add(p); return p; };
  const pernas = [-.13,.13].map(x => membro(x,.65,.65,cores.preto));
  const bracos = [-.36,.36].map(x => membro(x,1.32,.6,roupa));
  g.add(caixa(.52,.74,.32,roupa,0,.63,0), bola(.27,pele,1.66), bola(.285,cabelo,1.74,-.06));
  if (longo) g.add(caixa(.54,.5,.14,cabelo,0,1.22,-.22));
  for (const x of [-.09,.09]) { const o = bola(.032,cores.preto,1.68,.26); o.position.x = x; g.add(o); }
  g.andar = (fase, forca=1) => { pernas[0].rotation.x = Math.sin(fase)*.6*forca; pernas[1].rotation.x = -pernas[0].rotation.x; bracos[0].rotation.x = -pernas[0].rotation.x*.8; bracos[1].rotation.x = -bracos[0].rotation.x; };
  return g;
}
