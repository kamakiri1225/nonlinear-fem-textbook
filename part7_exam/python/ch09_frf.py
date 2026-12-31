"""Single-mode receptance, in micrometres per newton."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams.update({'font.family':['Meiryo','Yu Gothic','Noto Sans CJK JP','sans-serif'],'font.size':13})
fig,(a,b)=plt.subplots(2,1,figsize=(8,7),height_ratios=[1,1.55],layout='constrained')
a.set(xlim=(0,10),ylim=(0,4));a.axis('off')
a.add_patch(Rectangle((.65,1.65),8.4,.26,color='#546d86'))
a.add_patch(Rectangle((.4,.7),.45,2.2,color='#243951'))
a.text(.62,.45,'固定',ha='center',va='top')
a.text(5,3.6,'片持ちはりの周波数応答試験（模式図）',ha='center',weight='bold')
for x,y,t,c in [(4,3.08,'加振点 j   力 Fⱼ','#b44a12'),(8.8,3.08,'測定点 i   変位 Xᵢ','#006b74')]:
    a.annotate('',(x,y),(x,1.8),arrowprops=dict(arrowstyle='-|>',color=c,lw=3))
    a.plot(x,1.8,'o',color=c)
    a.text(x-.25,2.53,t,ha='right',color=c,weight='bold')
a.text(5.3,.85,'上向きを正とし、加振周波数を変えて変位を測る',ha='center')
fr=100.5
def amplitude(f,eta):
    return 1/np.hypot(1-(f/fr)**2,eta)
f=np.linspace(97,104,1401)
for eta,c in [(.01,'#006b74'),(.02,'#b44a12')]:
    b.plot(f,amplitude(f,eta),label=f'損失係数 {eta:.2f}',lw=2.5,color=c)
g=np.arange(97,105)
b.scatter(g,amplitude(g,.01),c='#26374f',s=42,zorder=4,label='1 Hz 刻み（0.01）')
b.set(xlabel='加振周波数 f [Hz]',ylabel='コンプライアンスの大きさ [μm/N]',xlim=(97,104),ylim=(0,115))
b.set_title('1 モードの計算例　固有振動数 100.5 Hz',weight='bold')
b.grid(alpha=.2);b.legend(loc='upper left',fontsize=10)
b.annotate('100 μm/N',(100.5,100),(101.25,98),arrowprops=dict(arrowstyle='->'))
b.annotate('約 71 μm/N',(100,amplitude(100,.01)),(97.3,48),arrowprops=dict(arrowstyle='->'))
print(amplitude(g,.01).max())
fig.savefig(Path(__file__).resolve().parents[1]/'fig/ch09/frf.png',dpi=175)