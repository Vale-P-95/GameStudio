"""Misure di un brano. Uso: music_measure.py file.mp3"""
import sys,subprocess,re,json,numpy as np,librosa
N='C C# D D# E F F# G G# A A# B'.split();MAJ=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);MIN=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def key(c):
    r=sorted(((np.corrcoef(np.roll(p,i),c)[0,1],N[i]+m) for i in range(12) for p,m in((MAJ,'magg'),(MIN,'min'))),reverse=True)[:3];return ' '.join(f'{b}:{a:.2f}' for a,b in r)
f=sys.argv[1];w=f.rsplit('.',1)[0]+'.22k.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','22050',w],check=True)
s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
g=lambda k:re.findall(k+r':\s+(-?[\d.]+|-inf)',s)[-1]
y,sr=librosa.load(w,sr=None);d=len(y)/sr;h=sr//20;r=np.sqrt((y[:len(y)//h*h].reshape(-1,h)**2).mean(1));db=20*np.log10(r+1e-9);a=np.where(db>db.max()-45)[0]
print(f,'dur %.1f LUFS %s LRA %s picco %s suono %.2f-%.2f'%(d,g('I'),g('LRA'),g('Peak'),a[0]/20,a[-1]/20))
C=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=1024);print('tonalita',key(C.mean(1)))
S=np.abs(librosa.stft(y,n_fft=4096,hop_length=1024))**2;fr=librosa.fft_frequencies(sr=sr,n_fft=4096);T=lambda t:int(t*sr/1024)
for t in range(0,int(d)-4,15):
    p=S[:,T(t):T(t+15)].sum(1);p/=p.sum();print(t,'dB %.1f'%(10*np.log10((y[t*sr:(t+15)*sr]**2).mean()+1e-9)),'<150 %.0f%% >2k %.1f%%'%(p[fr<150].sum()*100,p[fr>2000].sum()*100),key(C[:,T(t):T(t+15)].mean(1)))
o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=512);tg=librosa.autocorrelate(o-o.mean(),max_size=400);tg/=tg[0];k=[i for i in range(12,399) if tg[i]>tg[i-1] and tg[i]>tg[i+1]];k.sort(key=lambda i:-tg[i]);print('periodi',[f'{i*512/sr:.2f}s={60*sr/512/i:.0f}bpm r{tg[i]:.2f}' for i in k[:6]])
y2=y[:40*sr];p,v,q=librosa.pyin(y2,fmin=70,fmax=900,sr=sr,frame_length=2048,hop_length=1024);O=[]
for i,(x,z) in enumerate(zip(p,v)):
    n=librosa.hz_to_note(x) if z else '-'
    if O and O[-1][0]==n:O[-1][2]+=1
    else:O.append([n,i*1024/sr,1])
print('note',' '.join(f'{n}@{t:.1f}' for n,t,c in O if c>=5 and n!='-'))
w1=np.hanning(sr);hiss=[];mute=[]
for t in range(int(d)):
    x=y[t*sr:(t+1)*sr];v=20*np.log10(np.sqrt((x**2).mean())+1e-9);b=(np.abs(np.fft.rfft(x*w1))**2+1e-12)[1000:2500]
    if v<-50:mute.append(t)
    elif np.exp(np.log(b).mean())/b.mean()>.42:hiss.append(t)
print('fruscio (piu secondi di fila = rumore, non musica)',hiss,'muto',mute)
