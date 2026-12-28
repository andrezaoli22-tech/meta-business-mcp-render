export const cores = { gelo:'#f1eef0', branco:'#ffffff', terra:'#922f11', terra2:'#b4441f', preto:'#241c20', cinza:'#8d838a', pessego:'#f4c9a9' };
export const clamp = (v,a=0,b=1) => Math.min(b, Math.max(a, v));
export const lerp = (a,b,k) => a + (b-a)*k;
export const suave = k => { k = clamp(k); return k*k*(3-2*k); };
export const mola = k => { k = clamp(k); const c = 1.7; return 1 + (c+1)*(k-1)**3 + c*(k-1)**2; };
/** progresso 0..1 de uma entrada que começa em t0 e dura d */
export const prog = (t,t0,d=.45) => clamp((t-t0)/d);
/** interpola quadros-chave [[t, valor|[...]], ...] */
export function chaves(t, ks){
  if (t <= ks[0][0]) return ks[0][1];
  for (let i=1;i<ks.length;i++) if (t <= ks[i][0]) {
    const [a,va] = ks[i-1], [b,vb] = ks[i], k = suave((t-a)/(b-a));
    return Array.isArray(va) ? va.map((v,j)=>lerp(v,vb[j],k)) : lerp(va,vb,k);
  }
  return ks[ks.length-1][1];
}
/** estilo de entrada: sobe e cresce; use em style="..." */
export const entra = (t,t0,extra='') => { const k = prog(t,t0); return `opacity:${clamp(k*2)};transform:translateY(${(1-mola(k))*80}px) scale(${.92+.08*mola(k)});${extra}`; };
