from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys
d=Path(__file__).resolve().parents[1]/'fig/ch03'
t,level,_,water=np.loadtxt(sys.argv[1],delimiter=',',skiprows=1).T
obs,temp=np.loadtxt(d/'cup_cooling.csv',delimiter=',',skiprows=1).T
start=t[np.flatnonzero(level>=0.020)[0]]
assert t[-1]>=start+obs[-1]
print("First sample below 40 C [min]",(t[(t>=start)&(water<40)][0]-start)/60)
pred=np.interp(obs+start,t,water)
diff=pred-temp
np.savetxt(d/'cup_cooling_compare.csv',np.c_[obs,obs+start,temp,pred,diff],delimiter=',',fmt='%.6f',header='elapsed_s,simulation_s,observed_C,simulated_C,sim_minus_obs_K',comments='')
print(start,np.sqrt(np.mean(diff**2)),np.max(abs(diff)),obs[np.argmax(abs(diff))])
print(np.c_[obs,temp,pred,diff][[0,1,10,20,-1]])
plt.rcParams.update({'font.family':'Meiryo','font.size':14})
fig,ax=plt.subplots(figsize=(8.8,5.5),layout='constrained')
sel=(t>=start)&(t<=start+3600)
ax.plot((t[sel]-start)/60,water[sel],color='#00619a',lw=3,label='OpenModelica')
ax.scatter(obs/60,temp,color='#b33d06',marker='s',zorder=4,label='水温の実測（30 点）')
ax.axhline(27.6,color='#006951',ls='--',lw=2)
ax.text(59,26.2,'室温 27.6 ℃（計算の設定値）',ha='right',va='top',color='#006951')
ax.set(xlim=(-1,61),ylim=(20,85),xlabel='経過時間 [分]　実測は記録開始、計算は水深 20 mm 到達を 0 分とする',ylabel='お湯の温度 [℃]',title='加熱をせずに置いた桶のお湯は、どう冷める？')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.2)
ax.legend(frameon=False)
ax.annotate(f'10 分後　計算 {pred[10]:.1f} ℃ ／ 実測 55.0 ℃',xy=(10,pred[10]),xytext=(17,64),arrowprops=dict(arrowstyle='->'))
fig.savefig(d/'cup_cooling_compare.png',dpi=160)
