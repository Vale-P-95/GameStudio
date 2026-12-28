"""Borsa a destra e due pendenti per il fodero a sinistra, sulla cintura; parti separate con ossa proprie"""
import bpy,numpy as np,math
from mathutils import Vector
TW,TH=2048,1024
def quad(c,s,t):  # s,t in 0..1; angoli alto-sx, alto-dx, basso-dx, basso-sx in pixel del foglio
    c=np.array(c,float);p=(1-t)*((1-s)*c[0]+s*c[1])+t*((1-s)*c[3]+s*c[2]);return p[0]/TW,1-p[1]/TH
CU=lambda x,z:((1510+((x*2600)%520))/TW,1-(10+((z*2600)%1000))/TH)
class M:
    def __init__(s):s.v,s.f,s.u,s.m=[],[],[],[]
    def griglia(s,P,U,chiusa=False,mat=0,gira=False):
        n0=len(s.v);a,b=len(P),len(P[0]);s.v+=[tuple(p) for r in P for p in r]
        for i in range(a-1):
            for j in range(b-(0 if chiusa else 1)):
                q=[(i,j),(i+1,j),(i+1,(j+1)%b),(i,(j+1)%b)];uv=[U(*x) if not(chiusa and x[1]==0 and j==b-1) else U(x[0],b) for x in q]
                if gira:q=q[::-1];uv=uv[::-1]
                s.f.append([n0+x*b+y for x,y in q]);s.u.append(uv);s.m.append(mat)
    def oggetto(s,nome,mats,porta):
        me=bpy.data.meshes.new(nome);me.from_pydata([porta(Vector(p)) for p in s.v],[],s.f);l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',np.array([c for q in s.u for uv in q for c in uv],'f'))
        for i,k in enumerate(s.m):me.polygons[i].material_index=k
        for m in mats:me.materials.append(m)
        import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(50));o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o);return o
def striscia(g,linea,larg,sp,uvq,xc=0,nx=5,punta=0.,mat=0,cuoio=False):
    """nastro con spessore lungo una linea (y,z) nel piano, largo 'larg' in x"""
    L=np.array(linea,float);d=np.gradient(L,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.c_[-d[:,1],d[:,0]];q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];t=q/q[-1];H=[]
    def mezza(i):
        if not punta:return larg/2
        r=max(0,(q[i]-(q[-1]-punta))/punta);return larg/2*math.sqrt(max(1-r**2.6,.0004))
    giro=[(-1,1)]+[(-1+2*(k+.5)/nx*1.0,1) for k in range(nx)]+[(1,1),(1.03,0),(1,-1),(-1,-1),(-1.03,0)]
    P=[[(xc+mezza(i)*x,L[i,0]+n[i,0]*sp/2*y*(1 if abs(x)<.99 else .75),L[i,1]+n[i,1]*sp/2*y*(1 if abs(x)<.99 else .75)) for x,y in giro] for i in range(len(L))]
    def U(i,j):
        x,y=giro[j%len(giro)];
        if y<0 or cuoio:return CU(xc+mezza(i)*x+.3,q[i]+.1)
        return quad(uvq,.5+.5*np.clip(x,-1,1)*(mezza(i)/(larg/2))*.96,.015+.97*t[i])
    g.griglia(P,U,True,mat)
    for i in(0,len(L)-1):  # tappi
        n0=len(g.v);g.v+=[tuple(p) for p in P[i]];g.f.append(list(range(n0,n0+len(giro))));g.u.append([CU(.2+.001*k,.2) for k in range(len(giro))]);g.m.append(mat)
def toro(g,c,R,r,mat,asse='y',a=28,b=9):
    P=[]
    for i in range(a+1):
        t=2*math.pi*i/a;P.append([(c[0]+(R+r*math.cos(2*math.pi*j/b))*math.cos(t),c[1]+r*math.sin(2*math.pi*j/b),c[2]+(R+r*math.cos(2*math.pi*j/b))*math.sin(t)) for j in range(b)])
    g.griglia(P,lambda i,j:CU(.1,.1),True,mat)
def materiali():
    m=bpy.data.materials.new('wren_accessori');m.use_nodes=True;T=m.node_tree;b=T.nodes['Principled BSDF'];i=T.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('/tmp/wren-corpo/A_colore.png');T.links.new(i.outputs[0],b.inputs[0]);k=T.nodes.new('ShaderNodeTexImage');k.image=bpy.data.images.load('/tmp/wren-corpo/A_normale.png');k.image.colorspace_settings.name='Non-Color';n=T.nodes.new('ShaderNodeNormalMap');T.links.new(k.outputs[0],n.inputs[1]);T.links.new(n.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.56
    f=bpy.data.materials.new('wren_ferro');f.use_nodes=True;b=f.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.22,.20,.18,1);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=.42
    l=bpy.data.materials.new('wren_legno');l.use_nodes=True;b=l.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.23,.125,.06,1);b.inputs['Roughness'].default_value=.6;return [m,f,l]
def posto(ang,r0,z0,incl,scala):
    a=math.radians(ang);fu=Vector((math.sin(a),-math.cos(a),0));tg=Vector((math.cos(a),math.sin(a),0));gi=Vector((-fu.x*0,0,-1));c=Vector((0,.03,0))+fu*r0+Vector((0,0,z0));giu=(Vector((0,0,-1))+fu*incl).normalized();ou=tg.cross(giu);ou=ou if ou.dot(fu)>0 else -ou
    kx,ky,kz=scala  # misure della tavola 3: sotto la cintura i pezzi sono piu' piccoli
    return lambda p:tuple(c+tg*p.x*kx+ou*p.y*ky-giu*(p.z*(kz if p.z<0 else 1))),c,giu
def borsa():
    g=M();lw=lambda z:.066+.012*min(max(-z/.15,0),1);prof=lambda z:.020+.030*np.clip(-z/.11,0,1)**.8
    def dep(x,z):return prof(z)*(1-min(abs(x)/lw(z),1)**5)**.5
    # corpo: cuscino, davanti dalla tavola e fianchi in cuoio
    A,B=44,12;zc=-.078
    def contorno(t):
        c,s=math.cos(t),math.sin(t);e=.36;x=math.copysign(abs(c)**e,c);z=math.copysign(abs(s)**e,s);z_=zc+z*.074;return x*lw(z_),z_
    P=[];Q=(( 105,470),(598,520),(575,885),(88,840))
    R=[0,.25,.5,.7,.82,.9,.95,.98,1.,1.]
    for i,r in enumerate(R):
        riga=[]
        for j in range(A):
            x,z=contorno(2*math.pi*j/A);x,z=x*r,zc+(z-zc)*r;y=.004+prof(z)*(1-r**7)**.5 if i<len(R)-1 else 0;riga.append((x,y,z))
        P.append(riga)
    def U(i,j):
        x,y,z=P[i][j%A]
        return quad(Q,.5+x/.165,-z/.156) if R[i]<=.96 else CU(.05+j*.0115,.03+y+i*.002)
    g.griglia(P,U,True)
    # patta: parte dietro in alto, gira sopra e scende
    n,k=17,15;PT=[]
    prf=lambda s:(.0045+prof(-.012),.0)
    for i in range(n):
        r=[]
        for j in range(k):
            s=-1+2*j/(k-1);ang=min(i/5,1)
            if i<=5:a=math.pi*.5*i/5;yy=.002+(.026*math.sin(a));zz=.004+.006*math.sin(a*2) if i<5 else .001;w=.068;r.append((s*w,yy,zz))
            else:
                t=(i-5)/(n-6);fondo=.094-.030*abs(s)**4.5;z=.001-t*fondo;w=.068+.011*min(t*1.1,1);w*=1-.05*max(0,t-.8)/.2*0;x=s*w;y=.0055+max(dep(x*.93,z),.018*(1-t)+.006);r.append((x,y,z))
        PT.append(r)
    F=((205,342),(652,392),(575,668),(112,596))
    def UF(i,j):
        s=j/(k-1);t=max((i-3)/(n-4),0);x,y,z=PT[i][j];return quad(F,.02+.96*s,min(max(-z,0)/.098*.93+.03,1)) if i>3 else CU(s*.1+.05,i*.004)
    g.griglia(PT,UF)
    IN=[[(x*.985,y-.0028,z+(.0 if i>5 else -.0028)) for x,y,z in r] for i,r in enumerate(PT)];g.griglia(IN,lambda i,j:CU(j*.008,i*.006),gira=True)
    bordo=[(i,0) for i in range(n)]+[(n-1,j) for j in range(1,k)]+[(i,k-1) for i in range(n-2,-1,-1)];g.griglia([[PT[i][j] for i,j in bordo],[IN[i][j] for i,j in bordo]],lambda i,j:CU(j*.006,i*.003))
    # linguetta e piolo
    lin=[(.0085+max(dep(0,z),0),z) for z in list(np.linspace(-.052,-.102,7))+[-.106,-.110,-.113,-.115,-.116]];striscia(g,lin,.013,.0028,((318,556),(362,556),(345,770),(300,770)),nx=3,punta=.012)
    y0=.0085+dep(0,-.099)+.0055;C=[];
    for i in range(9):
        s=-1+2*i/8;rr=.0042*(1-.45*abs(s)**2.2);C.append([(s*.0155,y0+rr*math.cos(2*math.pi*j/8),-.099+rr*math.sin(2*math.pi*j/8)) for j in range(8)])
    g.griglia(C,lambda i,j:(0,0),True,2)
    # passanti attorno alla cintura
    for x in(-.044,.044):striscia(g,[(-.020,.030),(-.010,.037),(.003,.040),(.009,.038),(.0105,.028),(.0105,.012),(.010,-.004)],.017,.003,((236,280),(318,286),(300,345),(228,335)),xc=x,nx=2,cuoio=True)
    return g
def pendente(dx):
    g=M();o=dx;striscia(g,[(-.004,.040),(.003,.0465),(.0085,.044),(.0105,.036),(.0108,.022),(.0108,.006),(.0105,-.010)],.034,.0034,((900+o,196),(1010+o,190),(1046+o,362),(932+o,366)) if not o else ((1062,190),(1195,176),(1236,355),(1118,364)),nx=4)
    q=((950+o,372),(1040+o,372),(1040+o,428),(952+o,428)) if not o else ((1142,362),(1230,362),(1232,424),(1146,426));striscia(g,[(.0075,-.006),(.0085,-.014),(.0085,-.021),(.0060,-.0265),(.0025,-.024),(.002,-.012)],.022,.0028,q,nx=3)
    toro(g,(0,.0058,-.0365),.0155,.0021,1)
    q=((918+o,470),(1052+o,466),(1050+o,850),(914+o,850)) if not o else ((1118,470),(1250,466),(1262,858),(1122,858));striscia(g,[(.0025,-.060),(.0022,-.050),(.0060,-.0463),(.0095,-.050),(.0100,-.062)]+[(.0095,z) for z in list(np.linspace(-.074,-.134,7))+[-.1385,-.1425,-.1455,-.148,-.1498,-.151,-.1518,-.152]],.033,.0036,q,nx=4,punta=.016);return g
if __name__=='__main__':
    import json
    bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/wren.blend')
    for n in('w_borsa','w_pendente_1','w_pendente_2'):
        if n in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[n])
    mt=materiali();ossa={}
    for n,ang,r,z,inc,G in(('w_borsa',-58,.153,.972,.23,borsa()),('w_pendente_1',62,.156,.972,.24,pendente(0)),('w_pendente_2',86,.152,.972,.26,pendente(200))):
        f,c,giu=posto(ang,r,z,inc,(.76,.80,.72) if 'borsa' in n else (.80,1,.72));o=G.oggetto(n,mt,f);ossa[n]=[list(c),list(c+giu*.09)];print(n,len(o.data.polygons),sum(len(p.vertices)-2 for p in o.data.polygons))
    json.dump(ossa,open('/tmp/wren-corpo/accessori.json','w'));bpy.ops.wm.save_as_mainfile(filepath='/tmp/wren-corpo/wren_acc.blend')
