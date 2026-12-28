import cv2,numpy as np
t=cv2.imread('/tmp/wren-testa/T_colore_q.png');u=(np.load('/tmp/wren-testa/segniuv.npy')*[4096,-4096]+[0,4096]).astype(int);m=np.zeros(t.shape[:2],'u1');m[u[:,1].clip(0,4095),u[:,0].clip(0,4095)]=255;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9)))
ys,xs=np.where(m);a,b,c,d=ys.min()-60,ys.max()+60,xs.min()-60,xs.max()+60;s=t[a:b,c:d];g=s.mean(2).astype('f');med=cv2.medianBlur(s,71).mean(2);k=((g<med*.80)&(m[a:b,c:d]>0)).astype('u1');k=cv2.dilate(k,np.ones((9,9)));print(m.sum()//255,k.sum())
t[a:b,c:d]=cv2.inpaint(s,k,7,cv2.INPAINT_TELEA);cv2.imwrite('/tmp/wren-testa/T_colore_q.png',t,[16,1])
