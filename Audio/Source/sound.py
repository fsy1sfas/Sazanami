import numpy as np,soundfile as sf
from scipy import signal as sg
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
R=48000
pi=np.pi
rng=np.random.default_rng(53661)
def rms(x): return np.sqrt(np.mean(x*x))
def norm(x):return x/(rms(x)+1e-12)
def rollnoise(n,lo,hi):
 f=np.fft.rfftfreq(n,1/R)
 return norm(np.fft.irfft(np.fft.rfft(rng.standard_normal(n))/np.sqrt(1+(f/hi)**6+(lo/(f+.001))**6),n))
def write(name,x,level=.14):
 x=x-np.mean(x,axis=0)
 x=x*min(.875/max(abs(x).max(),1e-7),level/rms(x))
 if name!='score':
  sf.write('../'+name+'.ogg',x,R,subtype='VORBIS',compression_level=.79)
  return
 import subprocess; sf.write('bounce.wav',x,R,subtype='PCM_24'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','bounce.wav','-c:a','libvorbis','-q:a','7',name+'.ogg'],check=True);os.replace(name+'.ogg','../'+name+'.ogg')
def samples():
 # Map measured changes of the second harmonic into one continuous cycle axis.
 x,s=sf.read('312.ogg',always_2d=True);x=x.mean(1)
 t=np.arange(len(x))/s
 marks=[(8.22,101),(8.51,101),(8.78,111),(9.03,120),(9.26,126),(9.52,130),(9.78,135),(10.03,142),(10.28,148),(10.53,161),(10.78,172),(11.03,183),(11.28,191),(11.55,202)]
 g=np.arange(8.23,11.55,.008)
 estimates=[]
 for i in g:
  a=x[round((i-.045)*s):round((i+.045)*s)]
  spec=np.abs(np.fft.rfft(a*np.hanning(len(a)),s))
  f=np.interp(i,*zip(*marks)); q=np.arange(f-6,f+6,.1)
  strength=sum(np.interp(q*j,np.arange(2400),spec[:2400])**.7 for j in range(2,11))
  estimates.append(q[np.argmax(strength)])
 hz=np.interp(t,g,sg.savgol_filter(estimates,11,2))
 axis=np.cumsum(hz)/s
 x=sg.sosfiltfilt(sg.butter(3,[145,9200],fs=s,btype='bandpass',output='sos'),x)
 return x,axis,np.interp([8.27,9.4,10.6,11.48],t,axis)
def engine():
 raw,axis,anchors=samples()
 for k,rpm in enumerate([1400,3200,5600,8200]):
  for driven in (0,1):
   hz=rpm/60
   n=round(4.8*R);t=np.arange(n)/R
   drift=rollnoise(n,.5,6)
   phase=t*hz+.013*drift+.002*rollnoise(n,6,25)
   turn=phase*2*pi
   # Continuous 12-cylinder firing with different collector lengths and per-cylinder variance.
   voice=np.zeros(n)
   for bank in [0,1]:
    p=turn*3+bank*pi+.04*rollnoise(n,2,14)+bank*.00019*hz*6*pi
    tone=np.zeros(n)
    for j in range(1,min(50,int(10400/(3*hz)))):
     f=3*j*hz
     gain=(.55+1.1*np.exp(-((f-450)/165)**2)+.6*np.exp(-((f-1160)/430)**2)) / (j**(.71 if driven else .94))
     tone+=gain*np.sin(j*p+.18*np.log(1+j)+.12*bank*j)
    voice+=tone*(1+.19*np.sin(turn*.5+bank)+.12*np.sin(turn*2+bank)+.06*rollnoise(n,2,24))*(1-.28*bank)
   throat=np.sin(2*turn)+.7*np.sin(1.5*turn+.1)+.37*np.sin(turn*3.5)+.29*np.sin(4*turn-.5)
   rumble=norm(np.tanh(.92*voice+.36*throat))
   # Pitch-normalised overlapping grains from the open-licensed field recording.
   field=np.zeros(n); w=np.zeros(n)
   stride=round(R*.225)
   for start in range(-stride,n,stride):
    idx=np.arange(max(start,0),min(start+2*stride,n))
    window=np.sin(pi*(idx-start)/(2*stride))**2
    low=anchors[max(0,k-2)]; high=anchors[min(3,k+1)]
    ref=rng.uniform(low+12,high-12)
    cycles=phase[idx]-round(phase[idx[0]])+round(ref)
    grain=np.interp(cycles,axis,raw)
    field[idx]+=norm(grain)*window; w[idx]+=window
   field=norm(field/w)
   air=rollnoise(n,370,3600)*(1+.35*np.sin(turn*6))+.6*rollnoise(n,130,550)
   y=rumble*(.84 if driven else .6)+throat*.35+field*([.30,.65,1.18,1.45][k])*(1 if driven else .59)+air*(.16 if driven else .13)
   if not driven:
    y+=.14*np.sin(4.5*turn+.3)+.15*np.sin(9*turn)
    for _ in range(k+2):
     u=(t-rng.random()*4.8)%4.8
     y+=np.exp(-u*53)*rollnoise(n,155,1040)*rng.uniform(.65,1.35)
   y=np.tanh(y*.54)
   # Tail folds onto the head over exactly 0.6 s = 14/32/56/82 revolutions.
   m=round(.6*R); z=y[m:].copy(); fade=np.linspace(0,pi/2,m)
   z[-m:]=y[-m:]*np.cos(fade)+y[:m]*np.sin(fade)
   write('v12_'+('on' if driven else 'off')+'_'+str(rpm),z,([.145,.166,.186,.198] if driven else [.117,.122,.135,.144])[k])
if __name__=='__main__':engine()


