import cv2,numpy as np,mediapipe as mp,sys
fm=mp.solutions.face_mesh.FaceMesh(static_image_mode=True,refine_landmarks=True,min_detection_confidence=.3)
def mis(p,box=None):
    i=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if box:i=i[box[1]:box[3],box[0]:box[2]]
    if i.shape[2]==4:
        A=i[...,3]>127;i=(i[...,:3]*(i[...,3:]/255.)+190*(1-i[...,3:]/255.)).astype('u1')
    else:
        bg=np.median(np.r_[i[:40,:40].reshape(-1,3),i[:40,-40:].reshape(-1,3)],0);A=np.abs(i[...,:3].astype(int)-bg).max(2)>14;A=cv2.morphologyEx(A.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)))>0
    q=fm.process(i[...,::-1].copy()).multi_face_landmarks[0].landmark;L=np.array([(a.x*i.shape[1],a.y*i.shape[0]) for a in q]);d=lambda a,b:np.linalg.norm(L[a]-L[b])
    P=d(468,473);w=lambda y:(lambda x:(x.max()-x.min()) if len(x) else 0)(np.where(A[int(y)])[0]);ey=(L[468,1]+L[473,1])/2;ny=L[2,1];my=(L[13,1]+L[14,1])/2;cy=L[152,1];top=np.where(A.any(1))[0].min()
    H=cy-ey
    return dict(pup_H=P/H,zig=d(234,454)/H,tempie_lm=d(127,356)/H,mand=d(172,397)/H,mento=d(150,379)/H,occhi_est=d(33,263)/H,naso=d(64,294)/H,bocca=d(61,291)/H,cranio_s=w(ey-.62*H)/H,mand_bocca_s=w(my)/H,alto=(ey-top)/H,naso_mento=(cy-ny)/H)
T='/mnt/project-files/wren/tavole-definitive/'
C=[('tav.rasata','/tmp/testa/v/1-fronte.png',None),('tav.capelli',T+'6-capelli.png',(90,0,650,560)),*[(f'A {d}',f'/tmp/wren-testa/A_0_{d}.png',None) for d in('0.68','1.5','3','0')]]
R=[(n,mis(p,b)) for n,p,b in C];print(' '*14,*[n.rjust(11) for n,_ in R])
for k in R[0][1]:print(k.ljust(14),*[f'{m[k]:11.3f}' for _,m in R])
