# The background music: an original piece, calculated from scratch here (no recordings, samples or other music are used). Run in the main folder: python tools/music.py
import numpy as np, soundfile as sf, subprocess
sr=44100; T=64; n=sr*T; rng=np.random.default_rng(4); out=np.zeros((n*2,2))
f=lambda m:440*2**((m-69)/12)
def env(t,a,d,r): return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
ch=[[38,50,57,61,64,66],[35,47,54,57,62,66],[31,43,50,59,62,66],[33,45,52,57,62,64]]*2
def put(x,s,pan):
    i=int(s*sr); out[i:i+len(x),0]+=x*np.cos(pan*np.pi/2); out[i:i+len(x),1]+=x*np.sin(pan*np.pi/2)
for b,c in enumerate(ch):
    d=11.0; t=np.arange(int(d*sr))/sr
    for j,m in enumerate(c):
        for det,p in((-.05,.2),(.05,.8),(0,.5)):
            fr=f(m+det); x=sum(np.sin(2*np.pi*fr*h*t+rng.random()*6.28)*(.5**(h-1))*np.exp(-fr*h/1500) for h in range(1,7))
            put(x*np.sin(np.pi*np.clip(t/d,0,1))**1.2*(.075 if j else .12)*(1+.15*np.sin(2*np.pi*.21*t+j)),b*8,p)
sc=[62,64,66,69,71,74,76,78,81]
s=2.0; k=4
while s<T-.5:
    k=int(np.clip(k+rng.integers(-2,3),0,8)); t=np.arange(int(3.2*sr))/sr; fr=f(sc[k])
    x=(np.sin(2*np.pi*fr*t)+.35*np.sin(2*np.pi*fr*2.001*t)*np.exp(-t*3)+.12*np.sin(2*np.pi*fr*4.02*t)*np.exp(-t*8))*np.exp(-t*1.7)*np.clip(t/.012,0,1)
    put(x*.055*(.6+.4*rng.random()),s,.2+.6*rng.random()); s+=rng.choice([1,1,1.5,2,2,3])
L=int(3.5*sr); t=np.arange(L)/sr; w=np.zeros((n*2+L,2))
for c in(0,1):
    ir=rng.normal(size=L)*np.exp(-t*1.9); ir=np.convolve(ir,np.ones(9)/9,'same'); ir/=np.sqrt((ir**2).sum()); N=2**21*4
    N=1<<int(np.ceil(np.log2(n*2+L))); w[:,c]=np.fft.irfft(np.fft.rfft(out[:,c],N)*np.fft.rfft(ir,N),N)[:n*2+L]
mix=out*.7+w[:n*2]*.55; loop=mix[:n]+mix[n:2*n]   # tail folds back so the loop is seamless
loop/=np.abs(loop).max()/.7; sf.write('music.wav',loop,sr)
subprocess.run(['ffmpeg','-v','error','-y','-i','music.wav','-af','lowpass=f=7000','-b:a','96k','tools/audio/music.mp3'],check=True)
