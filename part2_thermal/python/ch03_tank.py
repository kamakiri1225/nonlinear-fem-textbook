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
ax.plot(t,calc,color='#006ba3',lw=3,label='1D CAE（完全混合）')
ax.plot(t,cfd,color='#be4804',lw=2,ls='--',marker='o',markevery=5,ms=5,label='OpenFOAM（体積平均）')
ax.set(xlim=(0,1000),ylim=(24.95,26.36),xlabel='運転開始からの時間 [s]',ylabel='液温 [℃]')
for y,c in [(calc,'#006ba3'),(cfd,'#be4804')]:
    ax.text(982,y[-1]+(.025 if c=='#006ba3' else -.12),f'{y[-1]:.2f} ℃',color=c,ha='right',weight='bold')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
ax.legend(loc='lower right',frameon=False)
fig.savefig(out/'tank_temperature.png',dpi=155)


# Home experiment: use only the observation times, not the interpolated measurement block.
cup_t,measured,model,delta=np.loadtxt(out/'cup_comparison.csv',delimiter=',',skiprows=1).T
assert np.allclose(model-measured,delta,atol=2e-6)
print('Cup RMSE',np.sqrt(np.mean(delta**2)))
fig,ax=plt.subplots(figsize=(8,4.4),layout='constrained')
ax.plot(cup_t/60,model,color='#006ba3',lw=3,label='OpenModelica')
ax.scatter(cup_t/60,measured,c='#b53e00',s=44,marker='s',zorder=3,label='実測（15 点）')
ax.set(xlim=(-.7,36),ylim=(26.5,41.5),xlabel='加熱開始からの時間 [分]',ylabel='水温 [℃]')
ax.spines[['right','top']].set_visible(False)
ax.grid(alpha=.22)
ax.legend(loc='upper left',frameon=False)
ax.annotate('10 分後の差 1.10 ℃',xy=(10,32.2),xytext=(14,29),arrowprops=dict(arrowstyle='->'))
fig.savefig(out/'cup_temperature.png',dpi=155)
