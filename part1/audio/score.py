"""Original six-second bridge cue. All voices synthesized locally."""
import wave,random,array
from math import sin,exp,tau,tanh
random.seed(42)
rate=48000
mix=[0.]*(rate*6)
def voice(start,duration,fn):
 offset=round(start*rate)
 for i in range(min(len(mix)-offset,round(duration*rate))):
  t=i/rate
  mix[offset+i]+=fn(t)*min(1,(duration-t)*20)
def pluck(at,f,amp):
 for k in [1,2,3,4,6]:
  voice(at,3,lambda t:amp/k*sin(tau*t*f*k*(1+.00023*k*k))*exp(-t*(1.45+k*.52))*min(1,t*240))
for at,f in [(0,73.416),(.75,110),(1.5,146.83),(2.25,220),(3,293.66),(3.375,330),(3.75,440),(4.5,587.33),(4.5,146.83)]:
 pluck(at,f,.17)
for f in [73.416,110,146.83,220,293.66]:
 for det in [-.32,.32]:
  voice(0,6,lambda t:.042*sin(tau*(f+det)*t+.06*sin(28*t))*sin(t*3.14159/6)**.7)
for at,amp in [(0,.6),(.5625,.16),(.75,.35),(1.5,.48),(2.25,.62),(3,.33),(3.56,.2),(3.75,.35),(4.125,.24),(4.5,.74)]:
 voice(at,.9,lambda t:amp*exp(-7*t)*(sin(tau*(57*t-1.82*exp(-40*t)))+.28*sin(tau*163*t)+.28*random.uniform(-1,1)*exp(-110*t)))
for i in range(15):
 at=4.125*(.5-.5*__import__('math').cos(i*3.14159/14))
 voice(at,.15,lambda t:exp(-55*t)*(.09*sin(tau*1152*t)+.06*sin(tau*2789*t)+.1*random.uniform(-1,1)))
for i in range(12):
 pluck((83+2*i)/24,440*2**([0,2,5,7,9,12][i//2]/12),.033)
with wave.open('renders/Drive.wav','wb') as w:
 w.setparams((2,2,rate,0,'NONE','NONE'))
 samples=array.array('h')
 for i,v in enumerate(mix):
  for delay in (2961,4217):
   wet=v+sum(mix[i-k*delay]*.34**k for k in range(1,5) if i>=k*delay)
   samples.append(int(29000*tanh(wet)*min(1,(len(mix)-i)/18000)))
 w.writeframes(samples.tobytes())
