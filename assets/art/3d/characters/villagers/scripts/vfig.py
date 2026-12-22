"""vfig.py out.jpg nome,... [posa:fr] [az,az] [dettaglio]"""
import os
import gesti; from scheletro import *; from rend import setup,sheet,shot; import pickle; clip=gesti._clip
def monta(n,ps=None,attrezzo=False,lod=''):
    f=pickle.load(open(f'{W}fig/{n}{lod}.pkl','rb')); P=f['P']; ex=[q for q in f['pezzi'] if attrezzo or q['gruppo']=='corpo']
    if ps:
        BR,BT,_=lega(f['R']); T=riposo(BR,BT); tt,Q,H,_=clip(ps[0]); k=int(float(ps[1])*(len(tt)-1)); g=lambda p,w:posa(Q[k],H[k],BR,BT,T,rapporto(BT),w,p)[0]; P=g(P,f['W']); 
        for q in ex: q['P']=g(q['P'],q['W'])
    ms=[mat(n+'t',f'{W}fig/{n}_testa.png',f'{W}fig/{n}_testa_N.png'),mat(n+'c',f'{W}fig/{n}_corpo.png',f'{W}fig/{n}_corpo_N.png'),mat(n+'e',f'{W}fig/{n}_extra.png')]
    a=mesh(n,P,f['F'],f['UV'],ms[:2],~f['T']); b=0;PP=[];FF=[];UU=[]
    for q in ex: PP.append(q['P']);FF.append(q['F']+b);UU.append(q['UV']);b+=len(q['P'])
    e=mesh(n+'_x',np.concatenate(PP),np.concatenate(FF),np.concatenate(UU),ms[2:]); return a,e,P,f
if __name__=='__main__':
    out,nn=sys.argv[1],sys.argv[2].split(','); ps=sys.argv[3].split(':') if len(sys.argv)>3 and sys.argv[3]!='-' else None; az=[float(a) for a in (sys.argv[4] if len(sys.argv)>4 else '25').split(',')]; det=len(sys.argv)>5 and sys.argv[5]=='volto'
    bpy.ops.wm.read_factory_settings(use_empty=True); setup(False,8); ims=[]
    for n in nn:
        a,e,P,f=monta(n,ps,'attr' in sys.argv); Z=P[:,2].max(); hd=P[f['W'][:,OSSA.index('DEF-head')]>.6]; c=(hd.max(0)+hd.min(0))/2; h=np.ptp(hd[:,2])
        for z in az:
            if det: shot(f'/tmp/vf{os.getpid()}.png' if 0 else '/tmp/vf_%s.png'%n,z,0,(c[0],c[1],c[2]),max(h*1.35,.44),(600,600))
            else: shot('/tmp/vf_%s.png'%n,z,4,(0,0,.98),2.12,(480,640))
            ims.append(Image.open('/tmp/vf_%s.png'%n).convert('RGB').copy())
        for o in(a,e): bpy.data.objects.remove(o)
    w,h=ims[0].size; C=4 if det or len(ims)<=4 else 8 if len(ims)%8==0 else 6; R=(len(ims)+C-1)//C; o=Image.new('RGB',(w*min(C,len(ims)),h*R)); [o.paste(i,(w*(k%C),h*(k//C))) for k,i in enumerate(ims)]; o.save(out,quality=90)
