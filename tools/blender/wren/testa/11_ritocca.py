import cv2,numpy as np
R=4096;c=cv2.imread('/tmp/wren-testa/f_colore.png').astype('f4');o=cv2.imread('/tmp/wren-testa/f_orm.png').astype('f4');m=cv2.resize(np.load('/tmp/wren-testa/f_masch.npy').astype('f4'),(R,R),interpolation=cv2.INTER_LINEAR)
def mix(a,k,v):k=k[...,None];return a*(1-k)+np.array(v,'f4')[::-1]*k
c=mix(c,np.clip(m[...,1]*1.0,0,1)*.85,(196,128,112));c=mix(c,np.clip(m[...,2],0,1)*.95,(120,52,50))
g=np.clip(o[...,1]/255,.38,.8);g=g*(1-np.clip(m[...,1],0,1)*.6)+.22*np.clip(m[...,1],0,1)*.6;g=g*(1-np.clip(m[...,2],0,1))+.3*np.clip(m[...,2],0,1)
cv2.imwrite('/tmp/wren-testa/T_colore.png',np.clip(c,0,255).astype('u1'));cv2.imwrite('/tmp/wren-testa/T_rugosita.png',(g*255).astype('u1'));cv2.imwrite('/tmp/wren-testa/T_spessore.png',(np.clip(m[...,0],0,1)*255).astype('u1'))
