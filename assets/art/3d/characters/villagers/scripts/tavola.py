import sys;sys.path[:0]=['/home/user/work','/home/user/work/s']
from paes import *; from rend import setup,shot
import pickle
n=sys.argv[1]; d=carica(n); bpy.ops.wm.read_factory_settings(use_empty=True)
ms=[mat('t',f'{W}base/{n}_testa_BC2.png',f'{W}base/{n}_testa_N.png'),mat('c',f'{W}base/{n}_corpo_BC2.png',f'{W}base/{n}_corpo_N.png')]
mesh('c',d['P'],d['F'],d['UV'],ms,~d['testa'])
for i,q in enumerate(pickle.load(open(f'{W}base/{n}_pezzi.pkl','rb'))):
    f=f'/tmp/{n}_{i}.png'; Image.fromarray(q['img'].astype(np.uint8)).save(f); mesh(q['nome'],q['P'],q['F'],q['UV'],[mat(q['nome'],f,rough=.25 if 'Occhio' in q['nome'] else .75)])
setup(False,12); P=d['P']; ims=[]
for v,az in(('front',0),('back',180)):
    ref=Image.open(f'{W}raw/viste/{n}/{v}_rgba.png'); bb=ref.getchannel('A').point(lambda a:255*(a>128)).getbbox(); hr=bb[3]-bb[1]; ref=ref.crop(bb); k=900/hr; ref=ref.resize((int(ref.width*k),900)); 
    c=Image.new('RGB',(900,960),(127,127,127)); c.paste(ref,((900-ref.width)//2,30),ref); ims.append(c)
    H=np.ptp(P[:,2]); shot('/tmp/t_%s.png'%n,az,0,(P[:,0].min()/2+P[:,0].max()/2,0,P[:,2].min()+H/2),H*960/900,(900,960)); ims.append(Image.open('/tmp/t_%s.png'%n).convert('RGB').copy())
o=Image.new('RGB',(3600,960)); [o.paste(i,(900*k,0)) for k,i in enumerate(ims)]; o.save(f'{W}cfr_{n}.jpg',quality=90)
