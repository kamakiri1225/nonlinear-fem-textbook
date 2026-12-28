"""Generate the interactive feed-axis comparison from the chapter's servo model."""
from pathlib import Path
import json
import numpy as np
from servo import Axis, Servo, TS, KA, R, modes, notch
from servo_cmd import trap, smooth

HERE = Path(__file__).resolve().parent
assert TS == .00025
f0 = modes()[0][2] / (2*np.pi)
high = notch(f0, .5, .1)
data = []
for length in (.1, .4, .7):
    ka = 1 / (1/KA + (length-.4)/(205e9*np.pi*.016**2))
    axis = Axis(ka=ka)
    w, V = modes(ka=ka)
    runs = []
    for j, filters in enumerate(([], [high], [high, notch(113,.5,.1)], [high])):
        s = Servo(axis, 2, 100, None, filters, 1., 1.)
        cmd = smooth(.00886) if j == 3 else trap
        t, motor, speed, x, _ = s.run(801*TS, cmd)
        q = np.zeros(s.size)
        screw, table_speed, command = [], [], []
        for i, ti in enumerate(t):
            screw.append(V[1] @ q[:3])
            r,v,a = cmd(ti)
            assert np.isclose(V[2] @ q[:3], x[i], atol=1e-12)
            table_speed.append(1000 * (V[2] @ q[3:6]))
            command.append((1000*R*r, 1000*R*v))
            q = s.step(q, r, v, 0., a)
        err = (x-.01)*1e6
        bad = np.where(abs(err)>10)[0]
        settle = (bad[-1]+1)/4 if bad[-1]<800 else None
        peak = max(abs(err[440:]))
        rpm = max(abs(speed[440:]))*30/np.pi
        print(length,j,round(w[1]/(2*np.pi),2),round(w[2]/(2*np.pi),2),settle,round(peak,3),round(rpm,2))
        runs.append(dict(y=np.round(np.column_stack((err,motor*180/np.pi,
                         np.array(screw)*180/np.pi,speed*30/np.pi,table_speed,command)),6).tolist(),
                         settle=settle,peak=round(peak,2),rpm=round(rpm,1)))
    data.append(dict(k=round(ka/1e6,1),f=np.round(w[1:]/(2*np.pi),1).tolist(),runs=runs))

html = (HERE/'feed_template.html').read_text(encoding='utf-8-sig')
(HERE.parent/'fig/ch08/feed.html').write_text(
    html.replace('__DATA__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
