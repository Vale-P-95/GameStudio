import sys; sys.argv=['x','raw/corpo.npz']
from sez import *
n=np.array([.25,.03,-.97]); n/=np.linalg.norm(n)
for z in np.arange(.90,.755,-.008):
    L=[(c,A) for c,A,w in sec(np.array([.40,0,z]),n) if c[0]>.28 and A>1e-5]; print('z%.3f'%z,len(L),[(np.round(c,3).tolist(),round(float(np.sqrt(A/np.pi)),4)) for c,A in sorted(L,key=lambda q:q[0][1])])
