"""Monta il filmato di riferimento di un brano dalle tavole. Uso: music_film.py <brano> <secondi> <uscita.mp4>

Secondi consigliati: 60 (oltre, il modello musicale lascia buchi muti). Servono le tavole vere (git lfs pull)."""
import subprocess,sys,glob,pathlib
R=str(pathlib.Path(__file__).resolve().parents[2]/'assets/art/concept')+'/'
E=R+'environments/';C=R+'creatures/';A=(0,0,1,1)
def c(n):return C+f'{n}/{n}_concept_in_scena.jpg'
P=(.025,.05,.635,.95)
B={
'hollow_plains':(120,[('hollow-plains',A),('hollow-plains-emptied-village-concept',(.03,.06,.70,.94)),('hollow-plains-estensione-3-granai',A),('hollow-plains-insieme-piazza-mercato',(.03,.06,.645,.94)),('hollow-plains-insieme-borgo-sotto-rovina',P),('hollow-plains-estensione-2-veduta',A)]),
'eight_vales':(120,[('eight-vales-estensione-4-eremo',A),('04-eight-vales-bambu',(.025,.05,.69,.95)),('06-eight-vales-borgo',P),('eight-vales-estensione-2-veduta',A),('eight-vales-eight-doors-concept',(.025,.05,.71,.95)),('eight-vales',A)]),
'narrows':(120,[('narrows-estensione-2-veduta',A),('09-narrows-porto',P),('narrows-estensione-3-terrazza',A),('narrows-estensione-4-osservatorio',A),('stretto-gorgo-concept',(.025,.05,.715,.95)),('narrows-banco-eclissi-concept',(.035,.06,.965,.72))]),
'floe':(120,[('floe-estensione-2-veduta',A),('10-floe-costa',(.01,.02,.635,.98)),('floe-estensione-3-sorgente',A),('floe-estensione-4-cacciatori',A),('floe-arene-concept',(.515,.03,.985,.65)),('floe-estensione-2-veduta',A)]),
'scrivenhold':(120,[('scrivenhold-mura-porta-concept',(.02,.04,.77,.70)),('07-scrivenhold-viale',P),('08-scrivenhold-mercato',(.015,.04,.625,.96)),('scrivenhold-sale-cancelleria-concept',P),('scrivenhold-estensione-2-veduta',A),('scrivenhold-tetti-concept',(.02,.05,.98,.77))]),
'stillmere':(60,[('stillmere-estensione-2-veduta',A),('03-stillmere-ontani',(.0,.0,.635,.995)),('05-stillmere-palafitte',(.02,.05,.62,.95)),('stillmere-estensione-3-torbiera',A),(R+'key-plates/04-stillmere.jpg',A),('stillmere-the-landing-concept',A)]),
'combattimento':(90,[(c(n),A) for n in('hodag','tarantasio','humbaba','khodumodumo','orochi','hodag')]),
}
L=B[sys.argv[1]][1];T=float(sys.argv[2]);X=1.2;D=(T+X*(len(L)-1))/len(L);inp=[];f=[]
for i,(n,(x0,y0,x1,y1)) in enumerate(L):
    p=n if n[0]=='/' else E+n+'.jpg'
    if not glob.glob(p): p=glob.glob(E+'**/'+n+'.jpg',recursive=True)[0]
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','csv=p=0',p],text=True).split(','))
    px,py,pw,ph=x0*w,y0*h,(x1-x0)*w,(y1-y0)*h
    k=.88;cw=min(pw*k,ph*k*16/9);ch=cw*9/16;t=f't/{D:.3f}'
    dx,dy=pw-cw,ph-ch;u=[f'{t}',f'(1-{t})'][i%2]
    inp+=['-loop','1','-framerate','24','-t',f'{D:.3f}','-i',p]
    f.append(f"[{i}:v]crop={int(cw)//2*2}:{int(ch)//2*2}:x='{px:.1f}+{dx:.1f}*{u}':y='{py:.1f}+{dy:.1f}*(1-{t})',scale=1280:720,setsar=1,format=yuv420p[v{i}]")
a='v0'
for i in range(1,len(L)):
    f.append(f'[{a}][v{i}]xfade=duration={X}:offset={i*(D-X):.3f}[x{i}]');a=f'x{i}'
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(f),'-map',f'[{a}]','-t',str(T),'-c:v','libx264','-preset','veryfast','-crf','25','-movflags','+faststart',sys.argv[3]],check=True)
