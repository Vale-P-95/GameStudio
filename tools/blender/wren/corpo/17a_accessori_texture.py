"""Texture di borsa e pendenti: i due pezzi della tavola 7 su un solo foglio, col fondo sostituito dal cuoio vicino"""
import cv2,numpy as np;from scipy import ndimage as nd
P=cv2.imread('/mnt/project-files/wren/tavole-definitive/7-vestito-smontato.png');W=np.zeros((1024,2048,3),'u1');K=2.5
def pezzo(x,y,w,h):
    a=cv2.resize(P[y:y+h,x:x+w],None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4);f=a.astype(int);bg=(f.min(2)>150)&(f.max(2)-f.min(2)<30);bg=nd.binary_dilation(nd.binary_opening(bg,iterations=2),iterations=6);l,n=nd.label(bg);t=np.bincount(l.ravel());bg&=t[l]>1500
    i=nd.distance_transform_edt(bg,return_distances=False,return_indices=True);return a[i[0],i[1]]
a=pezzo(1736,680,311,382);W[:955,:777]=a[:955,:777];b=pezzo(2315,721,279,362);W[:905,790:790+697]=b[:905,:697]
# cuoio liscio dal bracciale steso
S7=2688/1600;c=P[int(480*S7):int(590*S7),int(560*S7):int(720*S7)];c=cv2.resize(c,(540,370),interpolation=cv2.INTER_LANCZOS4);c=np.vstack([c,c[::-1],c]);W[:1024,1500:2040]=c[:1024];W[:,2040:]=W[:,2039:2040]
cv2.imwrite('A_colore.png',W);g=W.astype('f4').mean(2);h=np.clip(cv2.GaussianBlur(g,(0,0),1)-cv2.GaussianBlur(g,(0,0),7),-16,16);N=np.dstack([-cv2.Sobel(h,5,1,0)/8*.035,cv2.Sobel(h,5,0,1)/8*.035,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2)[...,None];cv2.imwrite('A_normale.png',((N*.5+.5)*255).astype('u1')[...,::-1])
