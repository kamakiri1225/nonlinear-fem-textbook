"""python chapter_guides.py （Windows の Python で動かす）。寸法・変形は説明用に強調。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import sin,cos,pi,atan2
root=Path(__file__).resolve().parents[1]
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
data=[
('1.11','片持ちはりの先端は何 mm 下がる？','左端を固定し、右端を','下向きに 10 N で押す','先端のたわみ','理論値は 0.1966 mm'),
('2.3','穴のどこに応力が集中する？','板の両端に 100 MPa の','引張応力をかける','穴の上下の引張応力','計算値は約 304 MPa'),
('3.7','どの振動数で大きく揺れる？','力の振幅を 100 N に保ち、','振動数を変える','先端の振幅','1 次共振で静たわみの約 25 倍'),
('1.10','引っ張る力を抜くと、応力も消える？','両端の引張応力を','150 MPa まで上げて戻す','除荷後の穴のふちの応力','約 270 MPa の圧縮が残る'),
('2.4','曲げた棒は、どれだけ元に戻る？','内側 2 か所を押し、','外側 2 か所で支える','中央を基準にした端の高さ','0.79 mm から 0.23 mm へ'),
('3.7','ブロック全体がすべるときの力は？','上から 1,000 N で押し、','上面を右に動かす','上面に必要な横向きの力','摩擦係数 0.3 で上限 300 N'),
('4.5','ゴム板を 2 倍に伸ばすと、穴のふちは？','長さ 100 mm のゴム板を','200 mm まで引き伸ばす','穴のふちの局所的な伸び','元の長さの 3.8 倍'),
('5.5','アーチの頂点はいつ急に下がる？','両端を固定し、頂点の','荷重を 20 N ずつ増やす','頂点の下向き変位','360 N から 380 N に増やすと','2.6 mm から 15.8 mm へ')]
USE={4: 1, 5: 2, 6: 3, 7: 4, 8: 5}   # 図の番号 → この部の章
for i,(sec,q,a,b,y,*z) in enumerate(data,1):
 if i not in USE:continue
 im=Image.new('RGB',(1500*S,590*S),W);d=ImageDraw.Draw(im)
 rect(0,0,1500,98,N,N);text(44,47,sec,32,'#99ead9','lm');text(185,47,q,40,W,'lm')
 rect(947,99,1499,589,'#f0f5f8','#f0f5f8')
 for h,t,s,c in [(163,'計算条件',27,R),(222,a,31,N),(270,b,31,N),(366,'結果を見る場所',27,G),(424,y,32,N)]+[(485+46*k,v,28,B) for k,v in enumerate(z)]:
  text(990,h,t,s,c,'lm')
 line([(990,319),(1450,319)],'#c3d3dd',2)
 text(45,548,'模式図',23,M,'lm')
 if i in (1,3):
  wall(154,322);rect(154,294,763,350);text(133,205,'固定',28)
  curve(154,763,322,lambda t:103*t*t*(3-t)/2)
  if i==3:curve(154,763,322,lambda t:-103*t*t*(3-t)/2)
  arrow(763,165,763,287);text(630,170,'10 N' if i==1 else '±100 N',31,R)
  if i==3:arrow(763,477,763,357)
  pin(763,425);text(845,422,'先端',27,G)
  text(468,505,'長さ 100 mm　高さ 10 mm　'+('厚さ 1 mm' if i==1 else '幅 20 mm'),27)
 elif i in (2,4):
  rect(194,176,752,452);r=28 if i==2 else 56;oval(473,314,r,r)
  for h in (204,277,351,424):
   arrow(191,h,77,h);arrow(755,h,869,h)
  for sign in (-1,1):pin(473,314+sign*r)
  text(473,136,'100 MPa で引っ張る' if i==2 else '引っ張った後、両端の力をゼロにする',26,R)
  text(473,496,'長さ 200 mm　幅 100 mm　穴径 10 mm' if i==2 else '長さ 100 mm　幅 50 mm　穴径 20 mm',27)
  text(473,546,'緑の点で、左右方向の応力を調べる',25,G)
 elif i==5:
  rect(84,272,864,337)
  for x in (279,669):arrow(x,167,x,268)
  for x in (117,831):arrow(x,443,x,341)
  text(474,156,'中央から左右 30 mm',27,R)
  text(474,458,'中央から左右 55 mm',27,R)
  curve(84,864,304,lambda t:95*(1-(2*t-1)**2))
  pin(474,399);pin(864,304);text(474,528,'棒の長さ 120 mm　断面 10 × 10 mm',27)
 elif i==6:
  rect(113,421,837,466,B,B);rect(272,229,672,421)
  for x in (300,388,476,564,652):arrow(x,148,x,226)
  text(470,314,'20 × 10 mm',31);text(470,362,'奥行き 1 mm',25)
  arrow(682,230,874,230);text(789,181,'上面の移動',25,R)
  line([(272,421),(672,421)],G,9);arrow(477,439,315,439,'#a6f4df')
  text(473,515,'台から受ける摩擦力は左向き',28,G)
 elif i==7:
  rect(302,136,642,306);oval(472,221,34,34);text(772,221,'引張前',28)
  rect(132,378,812,488);oval(472,433,101,20);pin(472,413);pin(472,453)
  arrow(129,433,37,433);arrow(815,433,907,433)
  text(472,342,'直径 20 mm の丸穴',25);text(472,540,'引張後の穴の上下に注目',27,G)
 else:
  wall(142,346);wall(829,346)
  curve(142,806,346,lambda t:-108*sin(pi*t)**2,B,19)
  curve(142,806,346,lambda t:65*sin(pi*t)**2,G,9)
  arrow(474,125,474,227);text(595,163,'荷重',28,R);pin(474,238);pin(474,411)
  text(475,309,'押す前',26,B);text(475,456,'飛び移った後',26,G)
  text(474,526,'支点間 200 mm　高さ 10 mm　厚さ 2 mm',26)
 im.resize((1500,590),Image.Resampling.LANCZOS).save(root/f'fig/ch{USE[i]:02}/00_計算の見取り図.png')
