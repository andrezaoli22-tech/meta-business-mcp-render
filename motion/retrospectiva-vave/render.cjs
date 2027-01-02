#!/usr/bin/env node
/* Renderiza index.html quadro a quadro direto em H.264 (sem arquivos PNG intermediários).
   Uso: node render.cjs [--saida final.mp4] [--escala 2] [--fps 30] [--partes 3]
   escala 2 = 3840×2160 (4K). Usa vários navegadores em paralelo e junta as partes. */
const {chromium}=require('playwright');const {spawn,execFileSync}=require('child_process');const path=require('path');const fs=require('fs');
const a={};const v=process.argv.slice(2);for(let i=0;i<v.length;i++)if(v[i].startsWith('--'))a[v[i].slice(2)]=v[i+1];
const HTML=path.resolve(__dirname,'index.html'),SAIDA=path.resolve(a.saida||'retrospectiva_vave_4k.mp4');
const ESC=+(a.escala||2),FPS=+(a.fps||30),N=+(a.partes||3);
async function parte(k,total,dir){
  const ini=Math.floor(total*k/N),fim=Math.floor(total*(k+1)/N);
  const b=await chromium.launch({args:['--font-render-hinting=none','--allow-file-access-from-files']});
  const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:ESC});
  p.on('pageerror',e=>console.error('erro:',e.message));
  await p.goto('file://'+HTML);await p.evaluate(()=>window.PRONTO);
  const out=path.join(dir,`p${k}.mp4`);
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','png','-i','-',
    '-c:v','libx264','-preset','slow','-crf','10','-tune','animation','-pix_fmt','yuv420p',
    '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],{stdio:['pipe','inherit','inherit']});
  for(let f=ini;f<fim;f++){await p.evaluate(t=>renderFrame(t),f/FPS);
    const buf=await p.screenshot({type:'png'});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if((f-ini)%150===0)console.error(`parte ${k}: ${f-ini}/${fim-ini}`);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();return out;}
(async()=>{
  const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+HTML);await p.evaluate(()=>window.PRONTO);
  const dur=await p.evaluate(()=>DURACAO);await b.close();const total=Math.round(dur*FPS);
  const dir=fs.mkdtempSync(path.join(path.dirname(SAIDA),'.partes-'));const t0=Date.now();
  const partes=await Promise.all([...Array(N)].map((_,k)=>parte(k,total,dir)));
  fs.writeFileSync(path.join(dir,'l.txt'),partes.map(x=>`file '${x}'`).join('\n'));
  execFileSync('ffmpeg',['-y','-loglevel','error','-f','concat','-safe','0','-i',path.join(dir,'l.txt'),'-c','copy','-movflags','+faststart',SAIDA]);
  // efeitos sonoros: o index.html lista os eventos (window.SONS); sons.py monta a faixa
  if(a.audio!=='nao'){
    const b2=await chromium.launch();const p2=await b2.newPage();await p2.goto('file://'+HTML);await p2.evaluate(()=>window.PRONTO);
    const sons=await p2.evaluate(()=>window.SONS||[]);await b2.close();
    const js=path.join(dir,'sons.json'),wav=path.join(dir,'sons.wav'),mudo=path.join(dir,'mudo.mp4');
    fs.writeFileSync(js,JSON.stringify(sons));
    const musOrig=path.join(__dirname,'midias','musica_original.wav'), mus=path.join(dir,'musica.wav');
    const args=[path.join(__dirname,'sons.py'),js,String(dur),wav];
    if(fs.existsSync(musOrig)){ execFileSync('python3',[path.join(__dirname,'musica.py'),musOrig,String(dur),mus],{stdio:'inherit'}); args.push(mus); }
    execFileSync('python3',args,{stdio:'inherit'});
    fs.renameSync(SAIDA,mudo);
    execFileSync('ffmpeg',['-y','-loglevel','error','-i',mudo,'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-shortest','-movflags','+faststart',SAIDA]);
  }
  fs.rmSync(dir,{recursive:true});console.error(`${total} quadros em ${((Date.now()-t0)/1000).toFixed(0)}s → ${SAIDA}`);
})();
