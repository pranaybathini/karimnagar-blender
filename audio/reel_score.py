"""72 s score at 80 bpm in raga Mohanam on D, played with GeneralUser GS samples.
Run with cache/audioenv/bin/python. Twelve sections of eight beats."""
import tinysoundfont,numpy as np,wave,random
random.seed(9);rate=48000;beat=.75;total=72.0
synth=tinysoundfont.Synth(samplerate=rate,gain=-9)
font=synth.sfload('cache/sf/GeneralUser-GS.sf2')
# channel: (program, pan 0-127, volume)
INST={'flute':(73,58,112),'sitar':(104,42,84),'harp':(46,86,82),'strings':(48,64,70),
      'pad':(89,64,62),'bass':(32,64,96),'bell':(14,70,66),'koto':(107,92,74),'taiko':(116,64,90)}
ch={}
for i,(name,(prog,pan,vol)) in enumerate(INST.items()):
 ch[name]=i;synth.program_select(i,font,0,prog);synth.control_change(i,10,pan);synth.control_change(i,7,vol)
synth.program_select(9,font,128,0,True);synth.control_change(9,7,82)
events=[]
def note(name,when,key,length,vel):
 c=9 if name=='kit' else ch[name]
 t=max(0,when*beat+random.uniform(-.006,.006));v=max(1,min(127,int(vel+random.uniform(-6,6))))
 events.append((t,1,c,key,v));events.append((t+length*beat,0,c,key,0))
S=[0,2,4,7,9]
def deg(i,base=62):return base+S[i%5]+12*(i//5)
# One chord per section (root offsets from D): D D Bm A(sus) D G-colour ...
CHORDS={0:(0,7,16),1:(0,7,16),2:(-3,4,12),3:(-5,2,9),4:(0,7,14),5:(-3,4,12),
        6:(-5,2,9),7:(2,9,16),8:(-3,4,12),9:(-5,2,9),10:(0,7,16),11:(0,7,16)}
for sec,chord in CHORDS.items():
 at=sec*8
 for semi in chord:
  note('pad',at,50+semi,8.2,46)
  if sec>=2 and sec!=8:note('strings',at,62+semi,8,38+sec*3)
 if sec>=1:
  for b,off,l in [(0,0,1.4),(1.5,0,.5),(2,7,1.5),(4,0,1.4),(5.5,12,.5),(6,7,1.5)]:
   if sec!=8 or b in (0,4):note('bass',at+b,38+chord[0]+off,l,78)
def line(name,sec,phrase,vel,base=62):
 for b,d,l in phrase:note(name,sec*8+b,deg(d,base),l,vel)
A=[(0,2,1.5),(1.5,3,.5),(2,4,1),(3,3,1),(4,5,1.5),(5.5,4,.5),(6,3,1),(7,2,1)]
B=[(0,5,1),(1,6,.5),(1.5,7,.5),(2,8,2),(4,7,1),(5,5,.5),(5.5,6,.5),(6,5,2)]
C=[(0,7,1.5),(1.5,8,.5),(2,10,2),(4,9,.5),(4.5,8,.5),(5,7,1),(6,5,2)]
END=[(0,5,1),(1,4,1),(2,3,1),(3,2,1),(4,5,4)]
line('flute',0,[(2,0,1.5),(3.5,2,.5),(4,3,3.5)],72,74)
for sec,ph in [(1,A),(2,B),(5,A),(6,B),(8,C),(10,C),(11,END)]:line('flute',sec,ph,92 if sec>=8 else 84,74)
for sec,ph in [(3,A),(4,B),(7,C),(9,B),(10,A)]:line('sitar',sec,ph,88,62)
for sec in range(12):
 # Rolling plucked figure under the melody.
 name='koto' if sec in (3,4,7,9) else 'harp'
 figure=[0,2,3,5,3,2] if sec%2==0 else [0,3,5,7,5,3]
 if sec<11:
  for i in range(16):note(name,sec*8+i*.5,deg(figure[i%6],50),.9,44 if sec in (0,8) else 56+(i%4==0)*14)
 # A short upward run leads into the next stop.
 if 0<sec<11:
  for i in range(5):note('harp',sec*8-.62+i*.12,deg(5+i,62),.5,48+i*7)
for sec in [0,4,7,11]:note('bell',sec*8,62 if sec!=7 else 69,6,70)
note('bell',92,74,4,64)
for sec in range(1,11):
 if sec==8:continue
 for b in range(8):
  at=sec*8+b
  if b%4==0:note('kit',at,36,.3,88)
  if b%4==2:note('kit',at,36,.3,66);note('kit',at+.75,36,.3,54)
  note('kit',at+.5,64,.3,58);note('kit',at+.75,63,.3,46)     # low and open conga
  if b%2==1:note('kit',at,62,.2,66)
  for k in range(4):note('kit',at+k*.25,70,.1,44 if k==0 else 26)  # shaker
  if sec>=3 and b%2==1:note('kit',at,54,.2,48)                # tambourine
  if sec in (5,6,9,10) and b%4==0:note('taiko',at,45,1,84)
for sec in (5,9,10):
 for i,v in enumerate([60,72,84,100]):note('taiko',sec*8-1+i*.25,45+i,.4,v)
note('taiko',88,38,3,104);note('kit',88,49,2,56)
for k in (50,57,62,66,69):note('strings',88,k,7,70);note('harp',92+(k%7)*.04,k,4,72)

events.sort(key=lambda e:(e[0],e[1]))
chunks=[];pos=0
def render(to):
 global pos
 n=int(to*rate)-pos
 if n>0:chunks.append(np.frombuffer(bytes(synth.generate(n)),np.float32).reshape(-1,2).copy());pos+=n
for t,on,c,key,vel in events:
 if t>=total:break
 render(t)
 synth.noteon(c,key,vel) if on else synth.noteoff(c,key)
render(total)
dry=np.concatenate(chunks)[:int(total*rate)]
# Soft hall: decaying, darkened noise as the impulse response.
rng=np.random.default_rng(3);n=int(2.2*rate);t=np.arange(n)/rate
size=1<<int(np.ceil(np.log2(len(dry)+n)))
wet=np.zeros_like(dry)
for c in range(2):
 ir=np.convolve(rng.standard_normal(n),np.ones(8)/8,'same')*np.exp(-t*3.2);ir[:int(.018*rate)]=0;ir/=np.sqrt((ir**2).sum())
 wet[:,c]=np.fft.irfft(np.fft.rfft(dry[:,c],size)*np.fft.rfft(ir,size),size)[:len(dry)]
mix=dry+.22*wet
mix*=.89/np.abs(mix).max()
mix[:int(.3*rate)]*=np.linspace(0,1,int(.3*rate))[:,None]
mix[-int(2*rate):]*=np.linspace(1,0,int(2*rate))[:,None]
with wave.open('renders/Reel.wav','wb') as w:
 w.setparams((2,2,rate,0,'NONE','NONE'));w.writeframes((mix*32767).astype('<i2').tobytes())
