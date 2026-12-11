# Retícula sobre a foto colorida — uso: halftone.py in.jpg out.jpg cell
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageChops
src,dst=sys.argv[1],sys.argv[2]; cell=int(sys.argv[3]) if len(sys.argv)>3 else 9
im=Image.open(src).convert('RGB')
W=1600; im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS)
im=ImageEnhance.Color(im).enhance(1.35); im=ImageEnhance.Contrast(im).enhance(1.12)
g=im.convert('L'); ang=45
r=g.rotate(ang,expand=1,fillcolor=255); w,h=r.size
dots=Image.new('L',(w,h),255); d=ImageDraw.Draw(dots)
sm=r.resize((w//cell+1,h//cell+1),Image.BOX); px=sm.load()
for y in range(sm.height):
    for x in range(sm.width):
        dark=1-px[x,y]/255.0
        rad=(0.18+0.82*dark)**0.6*cell*0.62
        cx,cy=x*cell+cell/2,y*cell+cell/2
        d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill=0)
dots=dots.rotate(-ang,expand=1,fillcolor=255)
l=(dots.width-im.width)//2; t=(dots.height-im.height)//2
dots=dots.crop((l,t,l+im.width,t+im.height))
# pontos escurecem a cor (multiplicação parcial)
mask=dots.point(lambda v: int(150+105*v/255))
res=ImageChops.multiply(im,Image.merge('RGB',(mask,mask,mask)))
res=ImageEnhance.Brightness(res).enhance(1.12)
res.save(dst,quality=90)
