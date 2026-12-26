"""75 s score for part 2: 120 bpm, D minor, one beat is 12 film frames so every cut lands on a beat.
Low strings, a cello line and war drums that grow from place to place, with build sounds and arrivals.
Run with cache/audioenv/bin/python score.py [OUT.wav]"""
import tinysoundfont,numpy as np,wave,random,sys
random.seed(21);rate=48000;beat=.5
OPEN,FIRST,OUT=84,36,96
HOPS=[36,36,24,24,24,24,24,24];PLACES=[('raikal',144),('ellandakunta',144),('deerpark',216),('ittower',144),('stadium',144),('court',144),('mahashakti',144),('university',144),('bavupet',144)]
# timeline in beats: (name, start, length)
cues=[];f=OPEN+FIRST
for i,(n,l) in enumerate(PLACES):
    cues.append((n,f/12,l/12));f+=l
    if i<8:cues.append(('hop',f/12,HOPS[i]/12));f+=HOPS[i]
cues.append(('end',f/12,OUT/12));total=(f+OUT)/24;places=[c for c in cues if c[0] not in('hop','end')];hops=[c for c in cues if c[0]=='hop']
synth=tinysoundfont.Synth(samplerate=rate,gain=-10);font=synth.sfload('cache/sf/GeneralUser-GS.sf2')
INST={'cello':(42,56,112),'strings':(48,64,86),'stacc':(45,76,84),'low':(43,60,104),'choir':(52,64,74),'horn':(60,48,86),'taiko':(116,64,112),'timp':(47,70,104),'flute':(73,80,92),'bell':(14,64,70),'sitar':(104,42,78)}
ch={}
for i,(n,(p,pan,vol)) in enumerate(INST.items()):c=i if i<9 else i+1;ch[n]=c;synth.program_select(c,font,0,p);synth.control_change(c,10,pan);synth.control_change(c,7,vol)
synth.program_select(9,font,128,0,True);synth.control_change(9,7,86)
events=[]
def note(n,at,k,l,v):
    c=9 if n=='kit' else ch[n];t=max(0,at*beat+random.uniform(-.005,.005));v=max(1,min(127,int(v+random.uniform(-5,5))));events.append((t,1,c,k,v));events.append((t+l*beat*.97,0,c,k,0))
# chords as root and thirds: Dm Bb F C | Dm Gm Bb A, one per 4 beats
PROG=[(50,(62,65,69)),(46,(62,65,70)),(53,(60,65,69)),(48,(60,64,67)),(50,(62,65,69)),(43,(62,67,70)),(46,(62,65,70)),(45,(61,64,69))]
N=int(total/beat);bars=N//4+1
chord=lambda b:PROG[int(b//4)%8]
def grow(b):return min(1,b/110)
start=places[0][1];end=cues[-1][1]
# opening: a single low drone, the border drawing itself, then roads
note('low',0,38,10,96);note('choir',2,62,8,60);note('strings',4,50,6,70)
for i,k in enumerate((62,65,64,62,57)):note('cello',2+i*1.5,k-12,1.6,84)
for i in range(8):note('timp',start-2+i*.25,38,.3,40+i*9)
MOT=[(0,0,1.5),(1.5,2,.5),(2,3,1),(3,2,1),(4,4,2),(6,3,1),(7,2,1),(8,1,1.5),(9.5,2,.5),(10,0,2)]
SC=[62,64,65,67,69,70,72,74,76,77]
for b in range(int(start),int(end)):
    r,tri=chord(b);g=grow(b);hop=any(c[1]<=b<c[1]+c[2] for c in hops)
    if b%4==0:
        note('low',b,r-12,4,80+20*g);note('strings',b,r,4,60+26*g)
        for k in tri:note('strings',b,k,4,46+34*g);b>60 and note('choir',b,k,4,40+30*g)
        if b>84:
            for k in tri:note('horn',b,k-12,4,50+30*g)
    # running eighths, the engine of the build-up
    for i,k in enumerate((r+12,tri[0],r+12,tri[1]) if b%2 else (r+12,tri[1],r+12,tri[2])):note('stacc',b+i*.25,k,.22,(50 if i%2 else 66)+24*g-(14 if hop else 0))
    if hop:
        for i in range(4):note('timp',b+i*.25,r-12 if r>47 else r,.25,44+i*8+16*g)
        continue
    if b%4==0:note('taiko',b,38,1,96+20*g);note('kit',b,36,.5,86)
    if b%4 in (2,):note('taiko',b,41,.8,72+22*g);note('taiko',b+.75,43,.4,60+20*g)
    if b>30 and b%4==3:note('taiko',b,43,.4,64+24*g);note('taiko',b+.5,45,.4,70+24*g)
    if b>70:
        for i in range(4):note('kit',b+i*.25,41 if i%2 else 45,.2,40+30*g+(18 if i==0 else 0))
# each place takes the melody in its own colour
VOICE={'raikal':'flute','ellandakunta':'cello','deerpark':'flute','ittower':'horn','stadium':'horn','court':'cello','mahashakti':'sitar','university':'flute','bavupet':'horn'}
for j,(n,at,l) in enumerate(places):
    v=VOICE[n];o={'flute':12,'cello':-12,'horn':0,'sitar':0}[v]
    for rep in range(2 if l>12 else 1):
        for b,d,q in MOT:
            if b+12*rep<l-.5:note(v,at+b+12*rep,SC[d+(j%3 if b<8 else 0)]+o,q,92);j>4 and note('strings',at+b+12*rep,SC[d]+12,q,56+8*j/2)
    note('bell',at,74,3,58)
note('taiko',end,38,3,120);note('timp',end,38,3,112);note('kit',end,49,3,70)
for k in (38,50,57,62,65,69,74):note('strings',end,k,7.6,84);k>50 and note('choir',end,k,7.6,76)
for i,(k,q) in enumerate(((69,1),(67,1),(65,1),(64,1),(62,4))):note('cello',end+i,k,q,96)
events.sort(key=lambda e:(e[0],e[1]));chunks=[];pos=0
def run(to):
    global pos
    n=int(to*rate)-pos
    if n>0:chunks.append(np.frombuffer(bytes(synth.generate(n)),np.float32).reshape(-1,2).copy());pos+=n
for t,on,c,k,v in events:
    if t>=total:break
    run(t);synth.noteon(c,k,v) if on else synth.noteoff(c,k)
run(total);dry=np.concatenate(chunks)[:int(total*rate)];dry/=np.abs(dry).max()
# ---- effects made from noise and sines ----
rng=np.random.default_rng(5);fx=np.zeros_like(dry)
def put(at,s,pan=0,g=1):
    i=int(at*rate);s=s[:max(0,len(fx)-i)];fx[i:i+len(s),0]+=s*g*(1-max(0,pan));fx[i:i+len(s),1]+=s*g*(1+min(0,pan))
def band(n,lo,hi,sweep=None):
    """Noise between two frequencies."""
    q=np.fft.rfft(rng.standard_normal(n));h=np.fft.rfftfreq(n,1/rate);q*=(1/(1+(lo/np.maximum(h,1))**4))*(1/(1+(h/hi)**4));s=np.fft.irfft(q,n);return s/np.abs(s).max()
def whoosh(d):
    n=int(d*rate);u=np.linspace(0,1,n);a=band(n,150,900);b=band(n,900,5000);return (a*np.sin(np.pi*u)**1.5+b*np.exp(-((u-.72)/.16)**2)*.7)
def boom(f=46,d=1.6):t=np.arange(int(d*rate))/rate;return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*9))/9*2))*np.exp(-t*2.6)+band(len(t),40,400)*np.exp(-t*14)*.5
def knock(f,d=.16):t=np.arange(int(d*rate))/rate;return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.63*t))*np.exp(-t*38)+band(len(t),700,6000)*np.exp(-t*90)*.7
for n,at,l in hops+[('hop',7,3)]:put(at*beat,whoosh(l*beat),random.uniform(-.4,.4),.42)
for n,at,l in places:put(at*beat,boom(),0,.55)
put(1.0,boom(38,2.4),0,.5);put(end*beat,boom(36,3),0,.8)
STONE={'ellandakunta':170,'court':210,'mahashakti':190,'university':200,'stadium':150,'deerpark':240,'ittower':420,'bavupet':330}
for n,at,l in places:   # pieces landing while things are being built
    if n in STONE:
        for i in range(16):t=at*beat+.5+i*.24+random.uniform(-.04,.04);put(t,knock(STONE[n]*random.uniform(.8,1.3)),random.uniform(-.6,.6),random.uniform(.10,.20))
at=dict((n,a*beat) for n,a,_ in places);n=int(3.4*rate);u=np.linspace(0,1,n);put(at['raikal']+2.6,band(n,250,7000)*np.minimum(1,u*3)*np.minimum(1,(1-u)*8),0,.30)   # the water comes down
n=int(3.6*rate);u=np.linspace(0,1,n);t=np.arange(n)/rate;put(at['bavupet']+2.3,(band(n,1800,5200)*.7+np.sin(2*np.pi*1250*t+3*np.sin(2*np.pi*31*t))*.12)*np.minimum(1,u*5)*np.minimum(1,(1-u)*8),.2,.17)   # saw in the stone
n=int(3*rate);u=np.linspace(0,1,n);put(at['stadium']+3,band(n,300,2200)*u*np.minimum(1,(1-u)*6),0,.22)   # crowd swell
for i in range(5):put(at['mahashakti']+4.0+i*.42,sum(np.sin(2*np.pi*f*np.arange(int(1.4*rate))/rate)*np.exp(-np.arange(int(1.4*rate))/rate*k) for f,k in ((880,3),(1770,4),(2640,6)))/3,(-1)**i*.3,.10)   # temple bell
for i in range(7):   # birds in the deer park
    n=int(.16*rate);t=np.arange(n)/rate;put(at['deerpark']+1+i*1.1,np.sin(2*np.pi*(2600*t+900*np.sin(2*np.pi*9*t)/9))*np.sin(np.pi*t/.16),random.uniform(-.7,.7),.05)
mix=dry*.8+fx*.62
n=int(2.6*rate);t=np.arange(n)/rate;size=1<<int(np.ceil(np.log2(len(mix)+n)));wet=np.zeros_like(mix)
for c in range(2):
    ir=np.convolve(rng.standard_normal(n),np.ones(8)/8,'same')*np.exp(-t*2.6);ir[:int(.02*rate)]=0;ir/=np.sqrt((ir**2).sum());wet[:,c]=np.fft.irfft(np.fft.rfft(mix[:,c],size)*np.fft.rfft(ir,size),size)[:len(mix)]
mix=np.tanh((mix+.24*wet)*1.5);mix*=.9/np.abs(mix).max();k=int(1.5*rate);mix[-k:]*=np.linspace(1,0,k)[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'renders/Reel2.wav'
with wave.open(out,'wb') as w:w.setparams((2,2,rate,0,'NONE','NONE'));w.writeframes((mix*32767).astype('<i2').tobytes())
print(out,'length',round(len(mix)/rate,2),'frames',total*24);print('RMS per 5 s',[round(float(np.sqrt((mix[i*5*rate:(i+1)*5*rate]**2).mean())),3) for i in range(int(total//5))])
