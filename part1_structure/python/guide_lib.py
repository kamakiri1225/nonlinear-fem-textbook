"""章の冒頭の見取り図を描く部品（Windows のメイリオを使う）"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import sin,cos,pi,atan2
root=Path(__file__).resolve().parents[1]
d=None
N='#14314b'; B='#23587a'; C='#d3e7f4'; R='#c44516'; G='#00766b'; M='#516d80'; W='#ffffff'
S=2
@lru_cache(None)
def font(size):return ImageFont.truetype('meiryob.ttc',size*S)
def points(p):return [(round(x*S),round(y*S)) for x,y in p]
def text(x,y,t,s=30,c=N,a='mm'):
 f=font(s)
 l,_,r,_=d.textbbox((x*S,y*S),t,font=f,anchor=a)
 assert l>=0 and r<1500*S and (r<=947*S if x<947 else True),t
 d.text((x*S,y*S),t,font=f,fill=c,anchor=a)
def line(p,c=N,w=4):d.line(points(p),fill=c,width=w*S,joint='curve')
def rect(x,y,u,v,c=C,o=B,w=4):d.rectangle(points([(x,y),(u,v)]),fill=c,outline=o,width=w*S)
def oval(x,y,a,b,c=W,o=B,w=4):d.ellipse(points([(x-a,y-b),(x+a,y+b)]),fill=c,outline=o,width=w*S)
def arrow(x,y,u,v,c=R,w=6):
 r=atan2(v-y,u-x)
 line([(x,y),(u-6*cos(r),v-6*sin(r))],c,w)
 d.polygon(points([(u,v)]+[(u-23*cos(r+t),v-23*sin(r+t)) for t in (.43,-.43)]),fill=c)
def pin(x,y):oval(x,y,12,12,G,W,3)
def wall(x,y):
 rect(x-23,y-77,x,y+77,B,B)
 for j in range(-70,75,20):line([(x-23,y+j),(x-39,y+j+14)],B,3)
def curve(x,u,y,f,c=G,w=6):
 line([(j,y+f((j-x)/(u-x))) for j in range(x,u+1)],c,w)

def start(sec,q,cond,look,ans):
 """左に絵、右に計算条件と結果を見る場所。cond, look, ans は行の一覧"""
 global d
 im=Image.new('RGB',(1500*S,590*S),W);d=ImageDraw.Draw(im)
 rect(0,0,1500,98,N,N);text(44,47,sec,32,'#99ead9','lm');text(185,47,q,40,W,'lm')
 rect(947,99,1499,589,'#f0f5f8','#f0f5f8');y=150
 for title,rows,c,z in (('計算条件',cond,R,30),('結果を見る場所',look,G,30)):
  text(990,y,title,27,c,'lm');y+=50
  for r in rows:text(990,y,r,z,N,'lm');y+=45
  line([(990,y-8),(1450,y-8)],'#c3d3dd',2);y+=28
 for r in ans:text(990,y,r,28,B,'lm');y+=44
 assert y<600,q
 text(45,560,'模式図',23,M,'lm')
 return im
def done(im,ch,name='00_計算の見取り図'):
 p=root/f'fig/ch{ch:02}/{name}.png';p.parent.mkdir(parents=True,exist_ok=True);im.resize((1500,590),Image.Resampling.LANCZOS).save(p)
def wave(x,y,n=3,w=26,c=R,up=-1):
 """立ちのぼる熱の波線"""
 for k in range(n):
  X=x+k*w;line([(X+7*sin(t/4),y+up*t*2.2) for t in range(0,26)],c,5)
