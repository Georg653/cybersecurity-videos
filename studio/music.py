import sys
import numpy as np,wave
from math import pi
rate=48000
rng=np.random.default_rng(7)
with wave.open(sys.argv[1]) as w:v=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.
m=np.zeros((len(v),2))
def add(t,z,p=0):
 a=int(rate*t);b=min(len(m),a+len(z))
 if b>a:m[a:b]+=z[:b-a,None]*np.sqrt([1-p,1+p])
def sec(s):return np.arange(int(rate*s))/rate
def ping(t,f,vol,p=0):
 x=sec(.55);add(t,vol*np.sin(2*pi*f*x)*np.exp(-10*x)*(1-np.exp(-350*x)),p)
N=max(len(v),int(56.5*rate));v=np.pad(v,(0,N-len(v)));m=np.zeros((N,2))
for k in range(28):
 a=k*2;f=[55,65.406,49,58.27,55,43.654,49,41.203][k%8]
 for j in range(8):
  b=a+.25*j
  if 3.34<b<5.2 or 20.86<b<21.72 or 51.05<b<53.4:continue
  if j in [0,3,6]:
   x=sec(.43);add(b,.093*np.exp(-10*x)*np.sin(2*pi*(f*x+1.6*(1-np.exp(-58*x)))))
   x=sec(.32);add(b,.059*np.exp(-6*x)*np.sin(2*pi*2*f*x))
  if j in [0,2,5,7]:
   hz=f*[8,6,12,9][[0,2,5,7].index(j)];x=sec(.68)
   z=(np.sin(2*pi*hz*x)+.23*np.sin(4*pi*hz*x))*.037*np.exp(-8*x)*(1-np.exp(-250*x))
   add(b,z,.26);add(b+.37,z*.24,-.64)
  if j%2==1 and k>2:
   x=sec(.1);add(b,.011*np.diff(rng.normal(size=len(x)+1))*np.exp(-68*x),-.25)
  if j in (2,6):
   x=sec(.13);add(b,.024*rng.normal(size=len(x))*np.exp(-35*x))
for a in [1.47,5.25,13.8,16.75,22.94,28.96,34.98,40.31,43.14,46.6,51.86]:
 x=sec(.45);noise=np.convolve(rng.normal(size=len(x)),np.ones(23)/23,'same')
 add(a-.3,noise*.119*np.exp(-((x-.27)/.10)**2))
for a in [8.2,9.5,11,13.45,14.95,15.45,15.95,48.48,48.84,49.2,49.56]:
 x=sec(.06);add(a,.102*rng.normal(size=len(x))*np.exp(-151*x))
for a in [18.96,53.79]:
 ping(a,784,.059);ping(a+.13,1046,.057)
for j,a in enumerate([1.51,3.54,21.06,24.34,28.93,30.77,32.26,33.52,35.22,41.36,45.9]):
 ping(a,[660,784,880,988,1175][j%5],.038)
m*=np.clip((56.5-np.arange(N)/rate)/1.2,0,1)[:,None]
mix=v[:,None]+m*.69
print(np.abs(mix).max(),np.std(v),np.std(m))
with wave.open(sys.argv[2],'wb') as w:
 w.setparams((2,2,rate,0,'NONE',''));w.writeframes((np.clip(mix,-.98,.98)*32767).astype('<i2').tobytes())
