"""Run after ch09_cb.py with Windows Python and Meiryo installed."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import matplotlib.pyplot as plt
out = Path(__file__).resolve().parents[1]/'fig/ch09'
data = json.loads((out/'bar.json').read_text())
frames = []
for t in np.arange(48)/48:
    im = Image.new('RGB',(880,585),'#f5f9fc')
    d = ImageDraw.Draw(im)
    def txt(x,y,s,size=26,c='#173854'):
        d.text((x,y),s,font=ImageFont.truetype('meiryo.ttc',size),fill=c,anchor='lm')
    txt(30,34,'棒の伸び縮みを見る　｜　橙の線は同じ断面を追跡',28)
    for k,(name,v) in enumerate(zip(['静的変形　右端を 1 mm 引いた形まで動かす','固定端 1 次　中央が大きく動く','固定端 2 次　左右が逆向きに動く'],data['shapes'])):
        y = 155+155*k
        txt(30,y-69,name)
        a = (1-np.cos(2*np.pi*t))/2 if not k else np.sin(2*np.pi*t)
        p = np.linspace(88,748,17)
        u = p+np.r_[0,v]*a*52
        d.rectangle((70,y-41,88,y+41),fill='#213852')
        if k:d.rectangle((748,y-41,766,y+41),fill='#213852')
        d.rectangle((88,y-23,u[-1],y+23),fill='#bce3ef',outline='#145778',width=2)
        for j,(x,b) in enumerate(zip(u,p)):
            d.line((b,y-35,b,y-25),fill='#75869b',width=2)
            d.line((x,y-23,x,y+23),fill='#c7480a' if j in [4,8,12,16] else '#145778',width=6 if j in [4,8,12,16] else 2)
    txt(30,545,'灰色の目盛りは変形前。変位は拡大し、再生周期は統一。',24)
    frames.append(im)
frames[0].save(out/'bar.gif',save_all=True,append_images=frames[1:],duration=65,loop=0)
plt.rcParams.update({'font.family':'Meiryo','font.size':14})
fig,axs=plt.subplots(2,1,figsize=(8,7.6),layout='constrained')
for ax,idx in zip(axs,[1,6]):
    f=np.arange(0,6601,5)
    ax.plot(f,data['curves'][0],lw=4,color='#214674',label='元の棒（16 自由度）')
    ax.plot(f,data['curves'][[0,1,3,6].index(idx)+1],'--',lw=2.5,color='#ce490d',label=f'内部モード {idx} 個 ＋ 右端')
    ax.set(xlim=(0,6600),ylim=(.1,1e4),yscale='log',ylabel='右端の片振幅 [nm]')
    ax.grid(alpha=.2)
    ax.legend(loc='upper right',fontsize=11)
    ax.axvspan(3500,4600,color='#efc049',alpha=.2)
axs[1].set_xlabel('加振周波数 [Hz]　／　右端に軸方向 1 N')
fig.savefig(out/'bar.png',dpi=145)

