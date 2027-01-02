"""Scrive e legge GLB senza passare da Blender: normali, pesi e forme restano quelli calcolati qui. Punti in assi Blender, file in assi glTF."""
import json,struct,numpy as np
TIPI={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32};QUANTI={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
C=np.array([[1.,0,0],[0,0,1],[0,-1,0]])   # Blender -> glTF
gira=lambda x:np.asarray(x)@C.T
def apri(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[20+n+8:]
def leggi(j,d,i):
    a=j['accessors'][i];t=TIPI[a['componentType']];k=QUANTI[a['type']];r=np.zeros((a['count'],k),t)
    if 'bufferView' in a:
        v=j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);assert not v.get('byteStride') or v['byteStride']==k*t().nbytes;r=np.frombuffer(d,t,a['count']*k,o).reshape(-1,k).copy()
    if 'sparse' in a:
        s=a['sparse'];vi,vv=[j['bufferViews'][s[q]['bufferView']] for q in('indices','values')];n=s['count'];ix=np.frombuffer(d,TIPI[s['indices']['componentType']],n,vi.get('byteOffset',0)+s['indices'].get('byteOffset',0));r[ix]=np.frombuffer(d,t,n*k,vv.get('byteOffset',0)+s['values'].get('byteOffset',0)).reshape(-1,k)
    if a.get('normalized'):r=r.astype('f')/np.iinfo(t).max
    return r
def pezzi(p):
    """nome -> lista di parti {attributi, 'i', 'forme':{nome:{POSITION,NORMAL}}}, in assi glTF"""
    j,d=apri(p);o={}
    for n in j['nodes']:
        if 'mesh' not in n:continue
        m=j['meshes'][n['mesh']];no=m.get('extras',{}).get('targetNames',[]);l=[]
        for q in m['primitives']:
            e={k:leggi(j,d,i) for k,i in q['attributes'].items()};e['i']=leggi(j,d,q['indices']).reshape(-1,3).astype(np.int64);e['forme']={a:{k:leggi(j,d,i) for k,i in t.items()} for a,t in zip(no,q.get('targets',[]))};l.append(e)
        o[n['name']]=dict(parti=l,ossa=[j['nodes'][i]['name'] for i in j['skins'][n['skin']]['joints']] if 'skin' in n else None)
    return o
class Scrivi:
    def __init__(s):s.j=dict(asset=dict(version='2.0',generator='wren corpo-nuovo'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[],skins=[]);s.d=bytearray()
    def acc(s,x,tipo,bers=None,norm=False):
        x=np.ascontiguousarray(x)
        while len(s.d)%4:s.d.append(0)
        v=dict(buffer=0,byteOffset=len(s.d),byteLength=x.nbytes)
        if bers:v['target']=bers
        s.j['bufferViews'].append(v);a=dict(bufferView=len(s.j['bufferViews'])-1,componentType=next(k for k,t in TIPI.items() if t==x.dtype),count=len(x),type=tipo)
        if norm:a['normalized']=True
        if tipo=='VEC3':a['min'],a['max']=x.min(0).tolist(),x.max(0).tolist()
        s.d+=x.tobytes();s.j['accessors'].append(a);return len(s.j['accessors'])-1
    def sparso(s,x):
        """una forma che sposta pochi punti: si scrivono solo quelli, il file pesa molto meno"""
        i=np.where(np.abs(x).max(1)>1e-6)[0]
        if len(i)>.7*len(x) or not len(i):return s.acc(x,'VEC3',34962)
        v=[]
        for y in(i.astype(np.uint32),x[i]):
            while len(s.d)%4:s.d.append(0)
            s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.d),byteLength=y.nbytes));s.d+=np.ascontiguousarray(y).tobytes();v.append(len(s.j['bufferViews'])-1)
        s.j['accessors'].append(dict(componentType=5126,count=len(x),type='VEC3',min=x.min(0).tolist(),max=x.max(0).tolist(),sparse=dict(count=len(i),indices=dict(bufferView=v[0],componentType=5125),values=dict(bufferView=v[1]))));return len(s.j['accessors'])-1
    def scheletro(s,ossa):
        """ossa: lista (nome, padre o None, matrice 4x4 a riposo in assi glTF)"""
        s.nomi=[o[0] for o in ossa];M={o[0]:np.asarray(o[2],float) for o in ossa};b0=len(s.j['nodes'])
        for n,p,m in ossa:
            l=np.linalg.inv(M[p])@m if p else m;R=l[:3,:3];w=quat(R);s.j['nodes'].append(dict(name=n,translation=l[:3,3].tolist(),rotation=w.tolist()))
        for i,(n,p,_) in enumerate(ossa):
            if p:s.j['nodes'][b0+s.nomi.index(p)].setdefault('children',[]).append(b0+i)
        inv=np.stack([np.linalg.inv(M[n]).T.ravel() for n in s.nomi]).astype('f');s.j['skins'].append(dict(joints=list(range(b0,b0+len(ossa))),inverseBindMatrices=s.acc(inv,'MAT4')))
        rad=[b0+i for i,o in enumerate(ossa) if not o[1]];s.j['nodes'].append(dict(name='Wren',children=rad));s.arm=len(s.j['nodes'])-1;s.j['scenes'][0]['nodes'].append(s.arm)
    def pezzo(s,nome,parti):
        """parti: POSITION NORMAL TEXCOORD_0 COLOR_0? JOINTS_0 (indici in s.nomi) WEIGHTS_0 i forme{nome:{POSITION,NORMAL}}; gia' in assi glTF"""
        pr=[];no=list(parti[0]['forme'])
        for e in parti:
            a={}
            for k,x in e.items():
                if k in('i','forme','materiale'):continue
                x=np.asarray(x);x=x.astype(np.uint8 if k=='JOINTS_0' and len(s.nomi)<256 else 'f');a[k]=s.acc(x,'VEC%d'%x.shape[1],34962)
            m=e.get('materiale','m');ms=[q['name'] for q in s.j['materials']]
            if m not in ms:s.j['materials'].append(dict(name=m));ms.append(m)
            q=dict(attributes=a,indices=s.acc(e['i'].astype(np.uint32).ravel()[:,None],'SCALAR',34963),material=ms.index(m))
            if no:q['targets']=[{k:s.sparso(np.asarray(x,'f')) for k,x in e['forme'][f].items()} for f in no]
            pr.append(q)
        m=dict(name=nome,primitives=pr)
        if no:m['extras']=dict(targetNames=no);m['weights']=[0.]*len(no)
        s.j['meshes'].append(m);s.j['nodes'].append(dict(name=nome,mesh=len(s.j['meshes'])-1,skin=0));s.j['nodes'][s.arm]['children'].append(len(s.j['nodes'])-1)
    def salva(s,f):
        while len(s.d)%4:s.d.append(0)
        s.j['buffers']=[dict(byteLength=len(s.d))];t=json.dumps(s.j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
        with open(f,'wb') as h:h.write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(s.d))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(s.d),b'BIN\0')+s.d)
def quat(R):
    from scipy.spatial.transform import Rotation;return Rotation.from_matrix(R).as_quat()
def quattro(W,idx):
    """pesi densi (colonne B) -> quattro ossa per punto; idx: colonna -> indice nello scheletro"""
    o=np.argsort(-W,1,kind='stable')[:,:4];w=np.take_along_axis(W,o,1);w=np.where(w>1e-5,w,0);return np.where(w>0,np.asarray(idx)[o],0),w/w.sum(1)[:,None]
