from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({'font.family':'Meiryo','font.size':15})
t = np.linspace(0, 20, 801)  # ms
angle = 2*np.pi*100*t/1000
fig, axes = plt.subplots(2, 1, figsize=(8, 5.8), layout='constrained')
fig.suptitle('定常状態の波形例  ／  100 Hz（周期 10 ms）', fontsize=19)
for ax, y, amp, label, c, peak in zip(
        axes, [np.cos(angle), 2*np.sin(angle)], [1, 2],
        ['加振力 [N]', 'モード座標 [μm]'], ['#b34812','#006974'], [10,12.5]):
    ax.set(xlim=(-.35,20.35), ylim=(-1.25*amp,1.65*amp),
           xticks=np.arange(0,21,2.5), yticks=[-amp,0,amp], ylabel=label)
    ax.spines[['top','right']].set_visible(False)
    ax.axhline(0,color='#8999aa',lw=1)
    for x in [10,12.5]:
        ax.axvline(x,color='#657589',ls='--',lw=1.4)
    ax.plot(t,y,color=c,lw=3)
    ax.scatter([peak],[amp],color=c,s=65,zorder=4)
    ax.annotate('',(10,amp*1.35),(12.5,amp*1.35),
                arrowprops=dict(arrowstyle='<->',color='#153657',lw=1.8))
    ax.text(12.9,amp*1.35,'2.5 ms の遅れ',va='center',color='#153657')
axes[1].set_xlabel('力が最大の瞬間からの時間 [ms]')
fig.savefig(Path(__file__).resolve().parents[1]/'fig/ch09/phase.png',dpi=165)
