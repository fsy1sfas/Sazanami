"""Original procedural V8 bank for Sazanami. Python 3, NumPy, SciPy, SoundFile.
All layers are synthesized. The program needs no source recordings.
"""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal
fs=48000
out=Path(__file__).resolve().parents[2]/'Game'/'Audio'
rng=np.random.default_rng(8840)
pi=np.pi
def power(x):return np.mean(x**2)**.5
def band(x,a,b):
 return signal.sosfilt(signal.butter(3,[a,b],btype='bandpass',output='sos',fs=fs),x)
def noise(n,a,b):
 v=band(rng.normal(size=n),a,b)
 return v/power(v)
def save(name,x,target):
 x-=x.mean()
 x*=min(.876/np.max(abs(x)),target/power(x))
 sf.write(out/(name+'.ogg'),x,fs,subtype='VORBIS',compression_level=.74)
 print(name,'peak',round(float(np.max(abs(x))),3),'rms',round(float(power(x)),3))
def motor(i,rpm,load):
 # Four evenly spaced firing events per revolution with individual runner harmonics.
 t=np.arange(round(fs*4.2))/fs;n=len(t)
 a=rpm/60
 flutter=.019*np.sin(2*pi*t*6.38)+.026*np.sin(2*pi*t*2.72)+.012*noise(n,1.,18.)
 crank=2*pi*t*a+flutter
 comb=np.zeros(n)
 for j in range(8):
  phase=(2*crank/(2*pi)-.5*j+.0014*np.sin(j*1.73))%4
  impulse=(np.exp(-phase*(9.-i*.57))-.83*np.exp(-phase*(34.-i)))*(.895+.18*np.sin(j*2.6))
  comb+=impulse*(1+.07*noise(n,6,72))
 comb=band(comb,44,8120);comb/=power(comb)
 flutter2=1+.05*np.sin(crank*.5+1.12)
 throb=.57*np.sin(2*crank+.71)+.32*np.sin(crank)+.24*np.sin(1.5*crank)+.22*np.sin(3*crank+.15)
 throat=np.sin(4*crank+.68+.2*np.cos(2*crank))+(.42+.12*i)*np.sin(8*crank+.51)+.24*np.sin(12*crank)
 valve=(.17*np.cos(5.5*crank+.31)+.14*np.sin(9*crank)+.19*np.sin(6*crank))
 low=noise(n,80,540)*(.17+.04*i)+noise(n,435,2100)*(.094+.012*i)
 hiss=noise(n,1460,7200)*(.05+i*.018)
 turbo=(.085*np.sin(crank*13.5+.17)+.048*np.sin(crank*21.5))*i/3.
 x=throb*(.93-.1*i)+throat*(.42+.043*i)+valve
 x+=comb*(.58 if load else .41)+low*flutter2+hiss+turbo*(1.3 if load else .31)
 if load:
  x+=.28*noise(n,212,950)*(.68+.32*np.cos(4*crank))
 else:
  for j in range(2*i+1):
   q=(t-rng.uniform(.3,3.6))%4.2
   x+=rng.uniform(.55,.97)*np.exp(-q*56)*(noise(n,99,1530)+np.sin(q*640))
  x+=.19*np.sin(crank*3.5-1.2)
 x=np.tanh(x*(.8 if load else .67))
 # Crossfade over a whole number of engine cycles on every reference pitch.
 m=round(fs*.6);y=x[m:].copy();a=np.linspace(0,pi/2,m)
 y[-m:]=x[-m:]*np.cos(a)**2+x[:m]*np.sin(a)**2
 save('v8_'+('on_' if load else 'off_')+str(rpm),y,([.142,.163,.186,.193] if load else [.116,.124,.138,.146])[i])
def dump_valve():
 t=np.arange(round(.41*fs))/fs
 x=noise(len(t),1120,7600)+.37*noise(len(t),690,1560)
 x+=.19*np.sin(2*pi*(1950*t-860*t**2))
 x*=np.minimum(1,t/.013)*np.exp(-9.2*t)*(1+.44*np.sin(2*pi*(24*t-14*t*t)))
 x*=np.minimum(1,(t[-1]-t)/.036)
 save('bypass',x,.116)
if __name__=='__main__':
 for j,pitch in enumerate([1400,3200,5600,8200]):
  for hot in (False,True):motor(j,pitch,hot)
 dump_valve()
