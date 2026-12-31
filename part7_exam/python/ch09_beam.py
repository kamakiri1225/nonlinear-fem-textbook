"""Run with WSL python3 from the repository. Outputs under ./beam_runs/."""
import os, sys, subprocess
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'part3_vibration/python'))
import fistr_io as io

io.ROOT = Path.cwd()/'beam_runs'
exe = os.environ.get('FISTR',str(Path.home()/'local/frontistr/bin/fistr1'))
a = brentq(lambda u: np.cos(u)*np.cosh(u)+1, 1, 2)
for h in (.01,.02):
    for coeff in (3.51,a*a):
        print('theory',h,coeff,coeff/(2*np.pi*.15**2)*np.sqrt(70e9*h*h/(12*2700)))
for n in (2,4,6):
    nx,ny,nz = 15*n,n,2*n
    X = np.array([[i*10/n,j*10/n-5,k*10/n-10] for i in range(nx+1)
                  for j in range(ny+1) for k in range(nz+1)])
    b = nz+1
    c = (ny+1)*b
    el = [[i*c+j*b+k+d for d in (0,c,c+b,b,1,c+1,c+b+1,b+1)]
          for i in range(nx) for j in range(ny) for k in range(nz)]
    name = f'hex{n}'
    io.write_case(name,'cantilever',X,el,361,'SOLID','',dict(E=70000,nu=.33,rho=2.7e-9),
                  [(i,k,0.) for i in range(c) for k in range(3)],[],out=['DISP, ON'],
                  solver='DIRECT',solution='EIGEN',steps=['!EIGEN','6, 1.0E-9, 32'])
    d = io.ROOT/name
    with (d/'solver.log').open('w') as f:
        subprocess.run([exe],cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True,
                       env={**os.environ,'OMP_NUM_THREADS':'2'})
    log = (d/'0.log').read_text(errors='replace')
    rows = log[log.index('  NO.  EIGENVALUE'):].splitlines()[2:8]
    print(*rows,sep='\n')
    modes = []
    for r in range(1,7):
        u = io.read_result(d/f'model.res.0.{r}')[0]['DISPLACEMENT'].reshape(-1,3)
        u = u/np.linalg.norm(u,axis=1).max()
        modes.append(u)
        print(r, 'tip mean XYZ, top/bottom Y',np.round(np.r_[u[-c:].mean(0),u[-1,1],u[-b,1]],4))
    np.savez(d/'modes.npz',X=X,U=modes,Hz=[float(l.split()[3]) for l in rows])
