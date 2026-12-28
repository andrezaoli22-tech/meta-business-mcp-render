#!/usr/bin/env python3
"""Lista as fotos VERTICAIS (altura > largura, pelo menos 1000px de altura) de uma ou mais páginas.
Uso: python3 clientes/flamme/fotos.py URL [URL...]
Use para achar a foto da capa: a capa da Flamme só aceita foto vertical.
"""
import re,sys,subprocess,io
from PIL import Image
for u in sys.argv[1:]:
    r=subprocess.run(['curl','-sL','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf8','ignore')
    code=r.rsplit('\n',1)[-1]; h=r
    imgs=re.findall(r'https?://[^"\'\s>]+?\.(?:jpe?g|png|webp)',h)
    seen=[];[seen.append(x) for x in imgs if x not in seen]
    seen=[x for x in seen if not re.search(r'logo|icon|avatar|favicon|sprite|banner|-\d{2,3}x\d{2,3}\.',x,re.I)]
    print('==',code,u[:90],len(seen))
    for x in seen[:25]:
        b=subprocess.run(['curl','-sL','--max-time','15',x],capture_output=True).stdout
        try:
            w,hh=Image.open(io.BytesIO(b)).size
            if hh>w*1.05 and hh>=1000: print(f'  {w}x{hh} VERT {x}')
        except Exception: pass
