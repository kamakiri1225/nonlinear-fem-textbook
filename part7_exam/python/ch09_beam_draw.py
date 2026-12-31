"""Windows: python ch09_beam_draw.py PATH_TO_hex6/modes.npz"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
out=Path(__file__).resolve().parents[1]/'fig/ch09'
data=np.load(sys.argv[1])
X=data['X'].reshape(91,7,13,3)
U=data['U'].reshape(6,*X.shape)
blue='#153553'
@lru_cache(None)
def font(n):
    return ImageFont.truetype('meiryo.ttc',n)
def text(x,y,s,n=25,c=blue):
    d.text((x,y),s,font=font(n),anchor='lm',fill=c)
def line(p,c=blue,w=3):
    d.line([tuple(a) for a in p],fill=c,width=w)
def beam(P,x,y,k):
    # Oblique projection. Show front, top and free end.
    Q=np.stack([x+k*(P[...,0]+P[...,1]*.76),y-k*(P[...,2]+P[...,1]*.45)],axis=-1)
    for grid,color in [(Q[:,-1,:,:],'#c7e5ed'),(Q[:,:, -1,:],'#7cced2'),(Q[:,0,:,:],'#94c8ec'),(Q[-1,:,:,:],'#ffd3a5')]:
        g=grid[::3,::3]
        corners=np.concatenate((g[:,0],g[-1,1:],g[-2::-1,-1],g[0,-2:0:-1]))
        d.polygon(list(map(tuple,corners)),fill=color)
        for arr in (g,g.swapaxes(0,1)):
            for row in arr: line(row,'#3c6684',2)
    line(Q[-1, :, -1],'#a7470c',4)
    d.rectangle((x-20,y-60,x-4,y+60),fill=blue)
im=Image.new('RGB',(880,350),'#f3f8fb')
d=ImageDraw.Draw(im)
text(23,35,'片持ちはりの自由振動　｜　外力なし',29)
beam(X,60,162,3.35)
text(20,83,'固定端');text(442,83,'自由端')
text(163,243,'長さ 150 mm（X）')
d.rectangle((665,103,737,247),fill='#ffd3a5',outline=blue,width=3)
text(603,74,'幅 10 mm（Y）')
text(748,153,'高さ');text(748,189,'20 mm');text(748,225,'（Z）')
text(595,275,'自由端の断面（拡大）',23)
text(22,318,'E = 70 GPa　  ρ = 2700 kg/m³　  ポアソン比 0.33（仮定）',24)
im.save(out/'beam_setup.png')
frames=[]
for t in np.arange(44)/44:
    im=Image.new('RGB',(880,985),'#f3f8fb')
    d=ImageDraw.Draw(im)
    text(20,30,'FrontISTR　固有モード',29)
    text(617,30,'先端を正面から',24)
    for r,name in enumerate(['左右曲げ 1 次','上下曲げ 1 次','左右曲げ 2 次','ねじり 1 次']):
        y=175+r*217
        text(25,y-98,f"{r+1}　{name}　 {data['Hz'][r]:,.2f} Hz",26)
        P=X+np.cos(2*np.pi*t)*U[r]*(4 if r==3 else 13)
        beam(P,50,y,3.28)
        d.rectangle((677,y-36,713,y+36),outline='#70869e',width=2)
        q=P[-1,:,:,1:]*[3.6,-3.6]+[695,y]
        line(np.concatenate([q[:,0],q[-1,:],q[::-1,-1],q[0,::-1]]),'#a7470c',4)
        line(q[:,-1],'#a7470c',7)
        line([(620,y),(770,y)],'#70869e',1)
        line([(695,y-83),(695,y+83)],'#70869e',1)
    text(20,950,'灰枠は変形前。振幅を拡大し、再生周期をそろえています。',24)
    frames.append(im)
frames[0].save(out/'beam_modes.gif',save_all=True,append_images=frames[1:],duration=70,loop=0)
