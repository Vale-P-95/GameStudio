import bpy,numpy as np,pickle
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Q
X=np.load('X.npy');bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/uv.blend');me=bpy.data.objects['wren_testa'].data;V=np.array([v.co[:] for v in me.vertices])
ear=V[(V[:,0]>.222)&(V[:,2]>.45)&(V[:,2]<.75)];print('orecchio',ear.min(0),ear.max(0))
C=pickle.load(open('cam.pkl','rb'))
def fit(P3,P2,r0,s0,fix=None):
    P3,P2=np.array(P3),np.array(P2)
    def f(q):
        if fix:q=np.array(q);q[3]=s0/700
        R=Q.from_rotvec(q[:3]).as_matrix()[:2]@r0;return np.r_[((P3@R.T*q[3]*700+q[4:6]*100)-P2).ravel(),q[2]*20*0]
    c0=P2.mean(0)-P3.mean(0)@r0[:2].T*s0;q=least_squares(f,np.r_[0,0,0,s0/700,c0/100],loss='soft_l1',f_scale=5).x;R=Q.from_rotvec(q[:3]).as_matrix()@r0;q[3]=s0/700 if fix else q[3];return q[3]*700,R[:2],q[4:6]*100,np.linalg.norm(f(q)[:-1].reshape(-1,2),axis=1).round(1)
lobo=ear[ear[:,2].argmin()];cima=ear[ear[:,2].argmax()];die=ear[ear[:,1].argmax()];naso=V[V[:,1].argmin()];sel=V[(abs(V[:,0])<.03)&(V[:,2]>.25)&(V[:,2]<.36)];men=sel[sel[:,1].argmin()]
A=np.array([naso,men,lobo,cima,X[473],X[291]]);B=np.array([(62,357),(97,480),(359,389),(395,265),(171,279),(146,422)],float)
sk=V[V[:,2]>.6];sm=V[(abs(V[:,0])<.04)&(V[:,1]<-.1)&(V[:,2]<.4)];fx=np.polyfit([naso[1],sk[:,1].max()],[62,535],1);gz=X[152][2];fz=np.polyfit([-1,-gz],[60,508],1);print('lato scala y,z',fx.round(),fz.round());s=732.;R=np.array([[0,fx[0]/s,0],[0,0,-fz[0]/s]]);c=np.array([fx[1],fz[1]]);print((np.linalg.norm(A@R.T*s+c-B,axis=1)).round(1));C['lato']=(s,R,c)
p=np.radians(55);r0=np.array([[1,0,0],[0,-np.sin(p),-np.cos(p)],[0,np.cos(p),-np.sin(p)]])
s,R,c,e=fit(X[[1,152,61,291,64,294]],[(359,612),(352,656),(304,607),(396,609),(315,577),(394,572)],r0,732,1);print('alto',round(s),R.round(2).tolist(),c.round(),e);C['alto']=(s,R,c)
# nuca: opposta alla fronte
s=760.;C['nuca']=(s,np.array([[-1,0,0],[0,0,-1.]]),np.array([283,420+s*.527]))
pickle.dump(C,open('cam2.pkl','wb'))
