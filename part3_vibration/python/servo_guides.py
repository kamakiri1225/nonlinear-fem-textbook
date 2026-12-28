"""7・8 章の冒頭の見取り図。Windows で  python servo_guides.py"""
import guide_lib as g
from guide_lib import *
H='#f4b183'; L='#9fb6c6'
def axis(y):
 rect(60,y-55,190,y+55,H,R);text(125,y,'モーター',25)
 rect(190,y-14,232,y+14,L,B,3);rect(232,y-24,272,y+24,'#dfe7ec',B,3);line([(272,y),(890,y)],L,24)
 for x in range(285,885,16):line([(x,y-12),(x+9,y+12)],B,2)
 rect(872,y-32,902,y+32,L,B,3)
im=start('7.5','テーブルをぴたりと止めるには？',['テーブル 200 kg','ねじ 1 回転で 10 mm 進む','モーターの角度を測る'],['指令からの遅れと止まり方'],['指令から、どれだけ遅れる？','先に動きを伝えると、減る？'])
axis(330);rect(480,215,690,300);rect(540,300,630,362,H,R,3);text(585,258,'テーブル',30);text(585,335,'ナット',24)
arrow(690,190,800,190);text(745,155,'10 mm',28,R);text(300,205,'軸継手',26);line([(290,225),(256,302)],N,3);text(780,400,'ボールねじ',26)
oval(125,235,38,22,W,G);text(125,195,'角度を測る',25,G);line([(125,257),(125,275)],G,4)
line([(87,235),(28,235),(28,500),(330,500)],G,4);arrow(300,500,360,500,G,4);rect(365,465,585,535,'#d8efe2',G);text(475,500,'制御装置',29);line([(585,500),(640,500),(640,440),(160,440)],R,4);arrow(160,440,160,390,R,4);text(745,480,'回す力の指令',25,R);done(im,7)

# Chapter 8. Hold the position loop and the disturbance realization fixed.
import numpy as np
from servo import Axis, Servo, modes, notch, resp

fn = modes()[0][2]/(2*pi)
nf = notch(fn,.5,.1)
im=Image.new('RGB',(1500*S,920*S),W)
g.d=ImageDraw.Draw(im)
rect(0,0,1499,91,N,N)
g.d.text((50*S,46*S),'速度ゲインを 0.8 から 2.0 に上げると、なぜモーターが振動する？',font=font(37),fill=W,anchor='lm')
axis(226)
rect(520,113,710,198);rect(570,198,660,258,H,R,3);text(615,154,'テーブル',30)
for sign,x in ((1,125),(-1,390)):
 pts=[(x+62*sign*sin(t/10),226-95*cos(t/10)) for t in range(-7,8)]
 line(pts,R,6);arrow(*pts[-2],*pts[-1])
text(265,322,'軸継手がねじれる',27,R)
arrow(738,160,875,160,B);text(810,123,'外力',24,B)
text(729,303,'ボールねじ',26)
rect(951,106,1480,351,'#eef5fa','#eef5fa')
for i,t in enumerate(['テーブルを停止位置に保つ試験','同じ不規則な力を加えます。','速度のずれが 1 rad/s なら、','制御器が出すトルクは','0.8 N·m → 2.0 N·m です。']):
 text(974,138+i*45,t,27,[B,N,N,N,R][i],'lm')
line([(28,370),(1470,370)],C,3)
text(372,410,'① モーターの振動はいつ大きくなる？',29)
text(1120,410,'② ノッチはどの周波数を弱める？',29)
def label(x,y,t,size=24,c=N):
 g.d.text((x*S,y*S),t,font=font(size),fill=c,anchor='mm')
label(368,464,'回転速度の大きさ [rad/s]（10 ms ごとの最大値）',23)
label(1120,464,'トルク指令の倍率 [倍]',24)
def axes(x,ys,xs):
 for a,t in ys:
  y=724-212*a
  line([(x,y),(x+586,y)],C,2);label(x-49,y,t)
 for a,t in xs:
  u=x+586*a
  line([(u,724),(u,733)],N,2);label(u,754,t)
 line([(x,512),(x,724),(x+586,724)],N,3)
axes(109,[(i/5,str(i*5/100)) for i in range(6)],[(i/4,str(i*50)) for i in range(5)])
axes(850,[(0,'0'),(.1,'0.1'),(.5,'0.5'),(1,'1.0')],[(f/1200,str(f)) for f in (0,300,536,900,1200)])
for kv,col in ((.8,B),(2,R)):
 speed=Servo(Axis(),kv,100,None,[]).run(.2,noise=20.,seed=0)[2]
 peaks=np.abs(speed).reshape(20,40).max(1)
 pts=[(109+586*(i+.5)/20,724-212*v/.25) for i,v in enumerate(peaks)]
 line(pts,col,4)
 for x,y in pts:oval(x,y,4,4,col,col,1)
label(310,554,'速度ゲイン 2.0',26,R);label(300,628,'速度ゲイン 0.8',25,B)
line([(425,554),(571,554),(644,575)],R,2);line([(420,628),(476,628),(476,699)],B,2)
f=np.linspace(0,1200,601)
line([(850+586*fn/1200,512),(850+586*fn/1200,724)],M,2)
line([(850+586*u/1200,724-212*v) for u,v in zip(f,abs(resp(nf,f)))],G,6)
label(1265,677,'536 Hz で 0.1 倍',24,G)
label(402,799,'外力を加え始めてからの時間 [ms]',25)
label(1143,799,'トルク指令の周波数 [Hz]',25)
rect(24,835,1476,903,'#e7f5f2','#e7f5f2')
label(750,869,'左はノッチなしの計算結果。右は振動の原因となる周波数を狙ったフィルターの特性です。',26,G)
im.resize((1500,920),Image.Resampling.LANCZOS).save(root/'fig/ch08/00_計算の見取り図.png')
