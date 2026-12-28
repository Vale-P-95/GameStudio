# ciglia vere: nastri affusolati dall'orlo delle palpebre; caruncola nell'angolo interno
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
OR=pickle.load(open('/tmp/wren-testa/orli2.pkl','rb'));rg=np.random.default_rng(4);vv=[];ff=[];UPS=np.array([0,0,1.])
for k,(c,R) in pickle.load(open('/tmp/wren-testa/occhi.pkl','rb')).items():
    for ramo,quante,lung,verso in((OR[k][0],85,8.6,1),(OR[k][1],55,5.2,-1)):
        P=np.array(ramo);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s/=s[-1];sg=1 if k=='l' else -1
        if (P[0]-P[-1])[0]*sg>0:P=P[::-1];s=1-s[::-1]          # 0 = angolo interno, 1 = esterno
        gr=np.sort(rg.uniform(.10,.985,quante));cen=np.linspace(.1,.98,quante//4)
        for t in gr:
            q=cen[np.abs(cen-t).argmin()];p=np.array([np.interp(t,s,P[:,i]) for i in range(3)]);p[1]-=.0006;L=lung/U*(.45+.75*math.sin(math.pi*min(t*.62+.12,1)))*rg.uniform(.75,1.1)
            fan=(t-.42)*1.25*sg+(q-t)*5*sg+rg.normal(0,.06);d=np.array([fan,-1.,-.30*verso]);d/=np.linalg.norm(d);x=p.copy();b=len(vv);m=5
            for i in range(m):
                w=.085/U*(1-i/(m-1))**.8;lat=np.cross(d,UPS);lat/=np.linalg.norm(lat)
                if i<m-1:vv+=[tuple(x-lat*w),tuple(x+lat*w)]
                else:vv.append(tuple(x))
                x=x+d*L/(m-1);d=d+np.array([fan*.05,0,verso*.36]);d/=np.linalg.norm(d)
            for i in range(m-2):a=b+2*i;ff.append((a,a+1,a+3,a+2))
            a=b+2*(m-2);ff.append((a,a+1,a+2))
d=bpy.data.meshes.new('wren_ciglia');d.from_pydata(vv,[],ff);ml,t,bl=mat('wren_ciglia');bl.inputs['Base Color'].default_value=(.012,.008,.006,1);bl.inputs['Roughness'].default_value=.5;d.materials.append(ml);x=bpy.data.objects.new('wren_ciglia',d);sc.collection.objects.link(x);print('ciglia tri',sum(len(f)-2 for f in ff))
mk,t,bk=mat('wren_caruncola');bk.inputs['Base Color'].default_value=(.46,.22,.18,1);bk.inputs['Roughness'].default_value=.22;bk.inputs['Subsurface Weight'].default_value=.3;bk.inputs['Subsurface Scale'].default_value=.004
for k,(c,R) in pickle.load(open('/tmp/wren-testa/occhi.pkl','rb')).items():
    P=np.array(OR[k][0]+OR[k][1]);i=np.abs(P[:,0]).argmin();p=P[i];sg=1 if k=='l' else -1
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1);y=bpy.context.object;y.name='wren_caruncola_'+k;y.scale=(3.6/U,1.8/U,1.5/U);y.location=(p[0]+sg*1.6/U,p[1]+1.6/U,p[2]+.1/U);y.rotation_euler=(0,sg*.15,sg*.5);y.data.materials.append(mk);bpy.ops.object.shade_smooth();bpy.ops.object.transform_apply(location=False)
