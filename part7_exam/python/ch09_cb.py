"""Run with WSL python3. FrontISTR axial modes and Craig-Bampton projection."""
import json, os, sys, subprocess, tempfile
from pathlib import Path
import numpy as np
from scipy.linalg import eigh
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'part3_vibration/python'))
import fistr_io as io

n = 16
x = np.linspace(0, 1000, n+1)
N = np.array([[a,y,z] for y,z in [(0,0),(10,0),(10,10),(0,10)] for a in x])
E = [[i+j*(n+1) for i in (k,k+1) for j in range(4)] for k in range(n)]
mat = dict(E=200000, nu=0., rho=7.8e-9)
def solve(mode):
    bc = [(i,k,0.) for i in range(len(N)) for k in (1,2)]
    bc += [(i,0,0.) for i in range(0,len(N),n+1)]
    bc += [(i,0,0. if mode else 1.) for i in range(n,len(N),n+1)]
    io.write_case('bar','axial',N,E,361,'SOLID','',mat,bc,[],out=['DISP, ON'],solver='DIRECT',
                  solution='EIGEN' if mode else 'STATIC',steps=['!EIGEN','6, 1.0E-9, 32'] if mode else [])
    d = io.ROOT/'bar'
    exe = os.environ.get('FISTR',str(Path.home()/'local/frontistr/bin/fistr1'))
    log = subprocess.check_output([exe],cwd=d,env={**os.environ,'OMP_NUM_THREADS':'1'})
    assert b'Completed' in log
    def shape(i):
        u = io.read_result(d/f'model.res.0.{i}')[0]['DISPLACEMENT'][:,0].reshape(4,-1)
        v = u.mean(axis=0)
        return v[1:]/v[1:].max() if not mode else v[1:]/v[1]
    return np.array([shape(i+1) for i in range(6 if mode else 1)]).T

with tempfile.TemporaryDirectory() as tmp:
    io.ROOT = Path(tmp)
    psi = solve(False)
    modes = solve(True)
dx = x[1]
B = np.diff(np.eye(n+1),axis=0)[:,1:]
K = B.T@B * mat['E']*100/dx
M = np.diag([1.]*(n-1)+[.5])*mat['rho']*100*dx
assert np.allclose(psi[:,0],x[1:]/1000)
for i,v in enumerate(modes.T):
    assert np.allclose(v,np.sin((i+1)*np.pi*x[1:]/1000)/np.sin((i+1)*np.pi/n),atol=1e-4)
freq = np.arange(0,6601,5)
def response(T):
    w2,U = eigh(T.T@K@T,T.T@M@T)
    V = T@U
    w = 2*np.pi*freq[:,None]
    H = (V[-1]**2/(w2-w*w+1j*w*1e-6*w2)).sum(axis=1)
    print(T.shape[1],np.sqrt(w2[:4])/(2*np.pi),abs(H[750])*1e6)
    return np.round(abs(H)*1e6,4).tolist()
data = [response(np.eye(n))]+[response(np.column_stack([psi,modes[:,:k]])) for k in [0,1,3,6]]
out = root/'part7_exam/fig/ch09'
(out/'bar.json').write_text(json.dumps(dict(shapes=np.round(np.c_[psi,modes/abs(modes).max(axis=0)].T,6).tolist(),curves=data)))

