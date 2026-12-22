from paes import *
n=sys.argv[1]; d=carica(n); t=d['testa']
for nm,mm,S in(('testa',t,4096),('corpo',~t,2048)):
    for q in('BC','N'):
        im=np.asarray(Image.open(f'{W}base/{n}_{nm}_{q}_raw.png')); m=raster(d['UV'][mm],im.shape[0]); 
        Image.fromarray(riempi(im,m)).save(f'{W}base/{n}_{nm}_{q}.png',compress_level=1)
