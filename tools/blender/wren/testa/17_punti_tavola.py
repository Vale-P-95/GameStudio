import cv2,numpy as np,mediapipe as mp
fm=mp.solutions.face_mesh.FaceMesh(static_image_mode=True,refine_landmarks=True,min_detection_confidence=.2)
def L(a):
    q=fm.process(a[...,::-1].copy()).multi_face_landmarks
    return None if not q else np.array([(p.x*a.shape[1],p.y*a.shape[0]) for p in q[0].landmark])
i=cv2.imread('/tmp/wren-testa/A2_0_0.png',-1);a=i[...,3:]/255.;i=(i[...,:3]*a+112*(1-a)).astype('u1');np.save('mod.npy',L(i)*.92/2000+[-.46,0])
T=cv2.imread('/mnt/project-files/wren/tavole-definitive/6-capelli.png')
R={'fronte':(90,0,650,760),'alto':(1990,0,2640,760),'lato':(700,0,1300,760),'nuca':(1370,0,1940,760)}
for n,(x0,y0,x1,y1) in R.items():
    c=T[y0:y1,x0:x1];cv2.imwrite(n+'.png',c);k=cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);l=L(k)
    if n=='alto' and l is None:
        for z in(1,1.5,3):
            l=L(cv2.resize(c[250:],None,fx=z,fy=z)); 
            if l is not None:l=l/z*2+[0,500];break
    print(n,c.shape,None if l is None else (l/2)[[1,152,33,263]].round());
    if l is not None:np.save('p_'+n+'.npy',l/2)
