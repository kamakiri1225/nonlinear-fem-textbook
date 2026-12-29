"""python ch03_tank.py [OpenFOAM data directory containing mesh.npz and T.npz]"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parents[1]/"fig/ch03"
source = out/"case000_average.csv"
if len(sys.argv) > 1:
    raw = Path(sys.argv[1])
    vol = np.load(raw/"mesh.npz")["V"]
    field = np.load(raw/"T.npz")  # rise relative to 298.15 K
    assert len(vol)==274553 and np.all(vol>0)
    avg = 25 + field["T"] @ vol / vol.sum()
    np.savetxt(source,np.c_[field["times"],avg],delimiter=",",fmt="%.8f",
               header="time_s,OpenFOAM_volume_mean_C",comments="")
t,cfd=np.loadtxt(source,delimiter=",",skiprows=1).T
assert np.allclose(t,np.arange(101)*10) and abs(cfd[0]-25)<1e-4
capacity=71*4200
loss=10*(2*.5*.9+2*(.5+.9)*.16)
cool=25/60*4200
def tank(t, power=2200):
    return 25+power/(cool+loss)*(-np.expm1(-t*(cool+loss)/capacity))
calc=tank(t)
print('UA, tau, equilibrium',loss,capacity/(loss+cool),25+2200/(cool+loss))
print(np.c_[t,calc,cfd,calc-cfd][[0,10,30,60,100]])
print('MAE, max',abs(calc-cfd).mean(),abs(calc-cfd).max())
np.savetxt(out/"tank_comparison.csv",np.c_[t,calc,cfd,calc-cfd],delimiter=",",fmt="%.6f",
           header="time_s,lumped_C,OpenFOAM_volume_mean_C,lumped_minus_OpenFOAM_K",comments="")
header='time_s,tank_left_C,tank_center_C,tank_right_C,cooler_in_C,cooler_out_C,ambient_C,flow_L_min'
(out/'tank_blank.csv').write_text(header+'\n'+''.join(str(i)+','*7+'\n' for i in range(0,1001,10)),encoding='utf8')

plt.rcParams.update({'font.family':['Meiryo','Yu Gothic','Noto Sans CJK JP','DejaVu Sans'],'font.size':14})
fig,ax=plt.subplots(figsize=(8,4.65),layout="constrained")
ax.plot(t,calc,color='#006ba3',lw=3,label='1D CAE（どこも同じ温度と仮定）')
ax.plot(t,cfd,color='#be4804',lw=2,ls='--',marker='o',markevery=5,ms=5,label='OpenFOAM（体積平均）')
ax.set(xlim=(0,1000),ylim=(24.95,26.36),xlabel='運転開始からの時間 [s]',ylabel='液温 [℃]')
for y,c in [(calc,'#006ba3'),(cfd,'#be4804')]:
    ax.text(982,y[-1]+(.025 if c=='#006ba3' else -.12),f'{y[-1]:.2f} ℃',color=c,ha='right',weight='bold')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
ax.legend(loc='lower right',frameon=False)
fig.savefig(out/'tank_temperature.png',dpi=155)

# 1D CAE だけの結果
fig,ax=plt.subplots(figsize=(8,4.2),layout="constrained")
end=25+2200/(cool+loss)
ax.plot(t,calc,color='#006ba3',lw=3.5)
ax.axhline(end,color='#a53b00',ls='--',lw=2)
ax.text(20,end+.03,f'落ち着く温度 {end:.2f} ℃',color='#a53b00',weight='bold')
ax.text(330,25.86,'1D CAE の液温',color='#006ba3',weight='bold')
ax.set(xlim=(0,1000),ylim=(24.95,26.45),xlabel='運転開始からの時間 [s]',ylabel='液温 [℃]')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
fig.savefig(out/'coolant_1d.png',dpi=155)


# Home experiment: use only the observation times, not the interpolated measurement block.
cup_t,measured,model,delta=np.loadtxt(out/'cup_comparison.csv',delimiter=',',skiprows=1).T
assert np.allclose(model-measured,delta,atol=2e-6)
print('Cup RMSE',np.sqrt(np.mean(delta**2)))
fig,ax=plt.subplots(figsize=(8.6,5.2),layout='constrained')
flow=np.genfromtxt(out/'cup_power.csv',delimiter=',',names=True)
sel=flow['time_s']<=cup_t[-1]
ax.plot(flow['time_s'][sel]/60,flow['water_C'][sel],color='#006ba3',lw=3,label='水温（計算・15 W 一定）')
ax.scatter(cup_t/60,measured,c='#b53e00',s=44,marker='s',zorder=3,label='水温（実測 15 点）')
ax.axhline(27.6,color='#006951',ls='--',lw=2.4)
ax.text(35,26.95,'室温 27.6 ℃（計算の設定値・実測履歴なし）',ha='right',va='top',color='#006951',fontsize=13)
ax.set(xlim=(-.7,36),ylim=(25,42),xlabel='加熱開始からの時間 [分]',ylabel='桶の水の温度 [℃]',title='桶の水 288 mL を底から加熱したときの水温')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
ax.legend(loc='upper left',frameon=False,fontsize=13)
ax.annotate('35 分後の実測 40.1 ℃',xy=(35,40.1),xytext=(34,34),ha='right',color='#a63800',arrowprops=dict(arrowstyle='->',color='#a63800'))
fig.savefig(out/'cup_temperature.png',dpi=155)

# Separate hot-water experiment. Ambient temperature is a model setting.
seconds,water=np.loadtxt(out/'cup_cooling.csv',delimiter=',',skiprows=1).T
fig,ax=plt.subplots(figsize=(8.6,5.2),layout='constrained')
ax.plot(seconds/60,water,'o-',color='#aa420b',lw=2,ms=5,label='水温（実測 30 点）')
ax.axhline(27.6,color='#006951',ls='--',lw=2.4)
ax.text(59,25.8,'室温 27.6 ℃（計算の設定値・実測履歴なし）',ha='right',va='top',color='#006951',fontsize=13)
ax.set(xlim=(-1,61),ylim=(19,85),xlabel='水温の記録開始からの時間 [分]',ylabel='お湯の温度 [℃]',title='桶に入れたお湯を、加熱せずに置いたときの水温')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
ax.legend(loc='upper right',frameon=False)
for i in (0,10,-1):
    ax.annotate(f'{water[i]:.1f} ℃',(seconds[i]/60,water[i]),xytext=(-55 if i==-1 else 10,10 if i==-1 else -2),textcoords='offset points')
fig.savefig(out/'cup_cooling.png',dpi=155)
