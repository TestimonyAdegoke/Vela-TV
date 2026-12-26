"""Music and sounds for the films, made here from nothing. score.py <story> -> kit/score/<story>.wav (48 kHz, music and effects under the voices, voices included)"""
import numpy as np,json,sys,os,wave,subprocess
D=os.path.dirname(os.path.abspath(__file__)); R=48000; rng=np.random.default_rng(5); FF=os.environ.get('FFMPEG') or __import__('imageio_ffmpeg').get_ffmpeg_exe()
hz=lambda n:440*2**((n-69)/12); T=lambda s:np.arange(int(s*R),dtype=np.float32)/R
def conv(a,b): n=len(a)+len(b)-1; m=1<<int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(a,m)*np.fft.rfft(b,m),m)[:n].astype(np.float32)
def low(x,fc,o=1):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/np.sqrt(1+(f/fc)**(4*o)),len(x)).astype(np.float32)
def band(x,a,b): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/np.sqrt(1+(f/b)**6)/np.sqrt(1+(a/np.maximum(f,1))**6),len(x)).astype(np.float32)
HALL=[(lambda t:rng.standard_normal(len(t)).astype(np.float32)*np.exp(-t*2.3)*np.minimum(1,t/.02))(T(2.6)) for _ in range(2)]; HALL=[low(h,5200)/np.sqrt((h**2).sum()) for h in HALL]
def harp(n,g=1,s=2.6):
    f=hz(n); t=T(s); return g*sum(np.sin(2*np.pi*f*k*t+k)/k**1.5*np.exp(-t*(1.3+.9*k)*(f/260)**.5) for k in range(1,9))*np.minimum(1,t/.003)
def strings(n,s,g=1,br=1):
    f=hz(n); t=T(s); x=0; env=np.minimum(1,t/.7)*np.minimum(1,(s-t)/.8)
    for d in(-.9,-.3,.35,1.0):
        fm=f*2**(d*6/1200)*t+.0016*f/5.2*np.sin(2*np.pi*(5.0+d*.2)*t+d)*np.minimum(1,t/1.0); x=x+sum(np.sin(2*np.pi*k*fm+k*d*3)/k**(1.75-.35*br) for k in range(1,11 if f<500 else 6))
    return g*x*env*.25
def choir(n,s,g=1):
    f=hz(n); t=T(s); x=0; env=np.minimum(1,t/1.0)*np.minimum(1,(s-t)/1.0)
    for d in(-1,-.2,.6,1.2):
        ph=f*2**(d*8/1200)*t+.0022*f/4.6*np.sin(2*np.pi*(4.6+.2*d)*t+d*2)
        for k in range(1,14): fk=f*k; a=np.exp(-((fk-620)/190)**2)+.5*np.exp(-((fk-1080)/220)**2)+.18*np.exp(-((fk-2600)/500)**2)+.12/k; x=x+a*np.sin(2*np.pi*k*ph+k*d)
    return g*x*env*.22
def flute(n,s,g=1):
    f=hz(n); t=T(s); env=np.minimum(1,t/.09)*np.minimum(1,(s-t)/.18); v=.004*np.sin(2*np.pi*5.1*t)*np.minimum(1,t/.5); ph=2*np.pi*f*t+v*f/5.1*.8; return g*env*(np.sin(ph)+.22*np.sin(2*ph)+.06*np.sin(3*ph)+.02*band(rng.standard_normal(len(t)),f*.8,f*2.5))
def bell(n,g=1): f=hz(n); t=T(3.2); return g*sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,a,d in((1,.7,1.5),(2,.4,2.2),(3.01,.2,3.5),(5.4,.08,6)))*np.minimum(1,t/.002)
from functools import lru_cache
strings,choir,harp,flute,bell=[lru_cache(600)(f) for f in(strings,choir,harp,flute,bell)]
def drum(n=38,g=1): t=T(1.4); f=hz(n); return g*np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*22))/22))*np.exp(-t*3.6)+g*.15*low(rng.standard_normal(len(t)),500)*np.exp(-t*30)
class Mix:
    def __init__(s,L): s.n=int(L*R)+R*4; s.d=np.zeros((2,s.n),np.float32); s.w=np.zeros((2,s.n),np.float32)
    def add(s,t,x,pan=0,wet=.35,g=1):
        i=int(t*R); 
        if i<0: x=x[-i:]; i=0
        x=x[:s.n-i]*g
        if len(x)<=0: return
        for c,p in((0,np.sqrt((1-pan)/2)),(1,np.sqrt((1+pan)/2))): s.d[c,i:i+len(x)]+=x*p; s.w[c,i:i+len(x)]+=x*p*wet
    def out(s): return np.stack([s.d[c]+conv(s.w[c],HALL[c])[:s.n] for c in(0,1)])
# chords for each mood, as notes above the key; tunes are (beat, note, length)
MOOD=dict(
 calm=dict(ch=[(0,4,7),(5,9,12),(0,4,7),(7,11,14),(9,12,16),(5,9,12),(7,11,14),(0,4,7)],tune=[(0,12,2),(2,16,1),(3,19,3),(8,17,2),(10,16,1),(11,14,3),(16,16,2),(18,14,1),(19,12,3),(24,14,2),(26,11,2),(28,12,4)],st=.5,hp=1,fl=.8,cho=0),
 wonder=dict(ch=[(0,4,7),(4,7,11),(5,9,12),(0,4,7),(5,9,12),(2,5,9),(7,11,14),(7,11,17)],tune=[(0,19,3),(4,23,3),(8,24,2),(10,21,2),(12,19,4),(16,21,2),(18,17,2),(20,14,2),(22,17,2),(24,19,4)],st=.6,hp=1,fl=.5,cho=.55,be=.5),
 sad=dict(ch=[(9,12,16),(5,9,12),(2,5,9),(4,8,11),(9,12,16),(2,5,9),(4,8,11),(9,12,16)],tune=[(0,21,3),(4,19,2),(6,17,2),(8,16,3),(12,16,2),(14,20,2),(16,21,4),(24,16,4)],st=.75,hp=.45,fl=.5,cho=0),
 dark=dict(ch=[(9,12,16),(9,12,16),(5,8,12),(5,8,12),(2,5,9),(2,5,9),(4,8,11),(4,8,11)],tune=[],st=.95,hp=.15,fl=0,cho=.25,dr=.7),
 tense=dict(ch=[(9,12,16),(9,12,16),(10,14,17),(10,14,17),(5,8,12),(5,8,12),(4,8,11),(4,8,11)],tune=[],st=.9,hp=0,fl=0,cho=0,dr=1.0,os=.7),
 joy=dict(ch=[(0,4,7),(7,11,14),(9,12,16),(5,9,12),(0,4,7),(5,9,12),(7,11,14),(0,4,7)],tune=[(0,12,1),(1,14,1),(2,16,2),(4,19,1),(5,16,1),(6,14,2),(8,16,1),(9,19,1),(10,21,2),(12,19,4),(16,24,2),(18,19,1),(19,16,1),(20,21,2),(22,17,2),(24,19,1),(25,17,1),(26,16,1),(27,14,1),(28,12,4)],st=.6,hp=1.1,fl=1,cho=.2,dr=.35,be=.35,pl=1),
 glory=dict(ch=[(0,4,7),(5,9,12),(9,12,16),(7,11,14),(0,4,7),(5,9,12),(7,11,14),(0,4,7)],tune=[(0,19,2),(2,24,2),(4,21,2),(6,24,2),(8,28,3),(11,26,1),(12,26,4),(16,28,2),(18,24,2),(20,29,2),(22,28,2),(24,26,2),(26,23,2),(28,24,4)],st=1.0,hp=.8,fl=.6,cho=1.0,dr=.5,be=.4))
def play(mood,L,key,bpm,env):
    m=MOOD[mood]; M=Mix(L); b=60/bpm; bar=4*b; k=0; t=0.
    while t<L+.5:
        if env[max(0,int((t-1)*R)):int((t+bar+2.5)*R)].max(initial=0)<=0: t+=bar; k+=1; continue
        c=m['ch'][k%8]; root=key+c[0]
        for j,n in enumerate(c): M.add(t-.35,strings(key+n+(0 if n<12 else -12),round(bar+.9,3),.17*m['st'],.7 if mood in('dark','tense') else .4),(-.4,.1,.45)[j],.5)
        M.add(t-.3,strings(root-(12 if root-12>=36 else 0),bar+.8,.26*m['st'],.2),-.1,.4); 
        if m.get('cho'): [M.add(t-.4,choir(key+12+(n%12),bar+1.0,.12*m['cho']),(-.5,0,.5)[j],.8) for j,n in enumerate(c)]
        if m.get('hp'):
            up=[c[0],c[1],c[2],c[0]+12,c[1]+12,c[2],c[0]+12,c[1]]; [M.add(t+i*b/2+rng.normal(0,.006),harp(key+n,.15*m['hp']*(1 if i%4==0 else .72)),.35*np.sin(i),.35) for i,n in enumerate(up)]
        if m.get('os'): [M.add(t+i*b/2,strings(root-12,.42,.55*m['os']*(1 if i%2==0 else .6),1.2)*np.exp(-T(.42)*4),-.2,.25) for i in range(8)]
        if m.get('dr'): [M.add(t+i*b,drum(36,.42*m['dr']*(1 if i==0 else .5)),0,.5) for i in((0,) if mood!='tense' else (0,2,3))]
        if m.get('be') and k%2==0: M.add(t,bell(key+24+c[2]%12,.055*m['be']),.4,.7)
        for (bt,n,ln) in m['tune']:
            if k%8*4<=bt<k%8*4+4 and m['fl']: M.add(t+(bt-k%8*4)*b,flute(key+n,ln*b*.96,.10*m['fl']),-.15,.55)
        t+=bar; k+=1
    return M.out()
def noise_(s,a,b): return band(rng.standard_normal(int(s*R)),a,b)
def norm(x): return x/(np.sqrt((x**2).mean())+1e-9)
def wavy(t,f,a,p=0): return 1-a+a*(.5+.5*np.sin(2*np.pi*f*t+p))
def fx(kind,s):
    """Sounds that last a whole shot"""
    t=T(s); 
    if kind=='sea': return .030*norm(noise_(s,90,1100))*wavy(t,.13,.65)+.014*norm(noise_(s,800,5000))*wavy(t,.13,.9,-.9)
    if kind=='storm': return .055*norm(noise_(s,60,700))*wavy(t,.21,.5)+.045*norm(noise_(s,1500,9000))+.030*norm(noise_(s,250,500))*wavy(t,.31,.8)
    if kind=='rain': return .034*norm(noise_(s,1500,9000))+.010*norm(noise_(s,200,700))
    if kind=='wind': return .022*norm(noise_(s,200,620))*wavy(t,.17,.7)
    if kind=='night':
        x=np.zeros(len(t),np.float32)
        for p,f in((0,4300),(.37,4700)): u=(t+p)%.86; x+=.0075*np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*27*t)>0)*np.exp(-((u-.18)/.10)**2)
        return low(x,6000)+.007*norm(noise_(s,150,500))
    if kind=='day': 
        x=np.zeros(len(t),np.float32)
        for i in range(int(s*.9)):
            t0=rng.uniform(0,max(.1,s-.6)); f0=rng.uniform(2500,4200)
            for j in range(rng.integers(2,5)): u=T(.09); y=.011*np.sin(2*np.pi*np.cumsum(f0*(1+.18*np.sin(u*70+j)))/R)*np.sin(np.pi*u/.09); a=int((t0+j*.13)*R); x[a:a+len(y)]+=y[:max(0,len(x)-a)]
        return x+.006*norm(noise_(s,200,700))
    if kind=='water': return .020*norm(noise_(s,500,2600))*wavy(t,.7,.3)+sum(.007*np.sin(2*np.pi*(700+260*k)*t+6*np.sin(t*(7+k)))*np.maximum(0,np.sin(t*(3.1+k*1.7)+k))**6 for k in range(4))
    if kind=='under': return .040*norm(noise_(s,50,240))+sum(.006*np.sin(2*np.pi*(320+140*k)*t*(1+.02*np.sin(t*3)))*np.maximum(0,np.sin(t*(1.7+k*.9)+k*2))**24 for k in range(5))
    if kind=='fire': x=.010*norm(noise_(s,80,400)); c=(rng.random(len(t))>1-14/R).astype(np.float32)*rng.uniform(.3,1,len(t)); return x+.16*conv(c,noise_(.02,900,6000)*np.exp(-T(.02)*260))[:len(t)]+fx('night',s)
    if kind=='town': return .012*norm(noise_(s,250,900))*wavy(t,.5,.4)+fx('night',s)*.7
def hit(kind):
    if kind=='thunder': t=T(4.5); return .34*norm(low(rng.standard_normal(len(t)),170))*np.exp(-t*1.1)*(1-np.exp(-t*30))*(1+.6*np.sin(2*np.pi*2.7*t))*.32
    if kind=='knock': t=T(.25); return .16*(np.sin(2*np.pi*190*t)*np.exp(-t*30)+.5*noise_(.25,300,1800)*np.exp(-t*60))
    if kind=='hammer': t=T(.3); return .10*(np.sin(2*np.pi*430*t)*np.exp(-t*38)+.5*np.sin(2*np.pi*1130*t)*np.exp(-t*50)+.8*noise_(.3,500,4000)*np.exp(-t*90))
    if kind=='boom': t=T(2.2); return .62*(np.sin(2*np.pi*(44*t+3*(1-np.exp(-t*12))))*np.exp(-t*2.8)+.35*low(rng.standard_normal(len(t)),260)*np.exp(-t*4))
    if kind=='thump': t=T(1.6); return .5*np.sin(2*np.pi*(52*t+3*(1-np.exp(-t*20))))*np.exp(-t*5)+.10*noise_(1.6,150,1600)*np.exp(-t*6)
    if kind=='swell': t=T(3.4); return .05*norm(noise_(3.4,500,6000))*(t/3.4)**3*np.minimum(1,(3.4-t)/.25)
    if kind=='shine': x=np.zeros(int(3.6*R),np.float32); [x.__setitem__(slice(int(i*.07*R),int(i*.07*R)+len(b)),x[int(i*.07*R):int(i*.07*R)+len(b)]+b[:len(x)-int(i*.07*R)]) for i,b in((i,bell(79+[0,2,4,7,9,12,14,16,19,21,24][i],.05)) for i in range(11))]; return x
    if kind=='whirl': s=.24; return .06*norm(noise_(s,400,1500))*np.sin(np.pi*T(s)/s)**2
    if kind=='tok': t=T(.2); return .13*(np.sin(2*np.pi*880*t)*np.exp(-t*45)+.6*np.sin(2*np.pi*1730*t)*np.exp(-t*60))
    if kind=='pebble': return hit('tok')
    if kind=='roar':
        s=1.5; t=T(s); f=105-26*t+7*np.sin(t*30); x=np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*(.7+.3*rng.random(len(t))); return .20*(band(x.astype(np.float32),90,900)*.6+.5*band(rng.standard_normal(len(t)),150,1100))*np.sin(np.pi*np.minimum(1,t/s))**.6
    if kind=='baa':
        s=.75; t=T(s); f=(410-60*t)*(1+.035*np.sin(2*np.pi*13*t)); x=sum(np.sin(2*np.pi*k*np.cumsum(f)/R)*(np.exp(-((k*400-950)/420)**2)+.12) for k in range(1,9)); return .040*x*np.sin(np.pi*t/s)**.5*(.72+.28*np.sin(2*np.pi*13*t))
    if kind=='trumpet': s=1.0; t=T(s); f=520+180*np.sin(np.pi*t/s); return .035*sum(np.sin(2*np.pi*k*np.cumsum(f)/R)/k**.8 for k in range(1,7))*np.sin(np.pi*t/s)**.7
    if kind=='cheer':
        s=5; t=T(s); x=np.zeros(len(t),np.float32)
        for i in range(26): f=rng.uniform(170,420)*(1+.10*np.sin(2*np.pi*rng.uniform(.3,.9)*t+i)); x+=sum(np.sin(2*np.pi*k*np.cumsum(f)/R+i)*np.exp(-((f.mean()*k-750)/420)**2) for k in range(1,6))*np.maximum(0,np.sin(2*np.pi*rng.uniform(.25,.6)*t+i))
        return (.010*x+.012*norm(noise_(s,500,2600)))*np.minimum(1,t/.5)*np.minimum(1,(s-t)/1.6)
    if kind=='creak': s=1.8; t=T(s); f=95+30*np.sin(t*2.2); return .07*band((np.sin(2*np.pi*np.cumsum(f)/R)>.92).astype(np.float32),200,1800)*np.sin(np.pi*t/s)
    if kind=='door': return np.concatenate([hit('creak')*1.3,hit('boom')*.6])
# what plays in every shot: mood, sound underneath, and single sounds (kind, second)
PLAN=dict(
 christmas=(60,66,dict(home=('calm','day',[('baa',3.4)]),angel=('wonder',None,[('swell',-2.4),('shine',.9)]),yes=('wonder',None,[]),road=('calm','wind',[]),walk=('calm','day',[]),town=('calm','town',[]),door=('sad','town',[('knock',.1),('knock',.38)]),stable=('calm','night',[('baa',3)]),born=('wonder','night',[('shine',.6)]),manger=('wonder',None,[]),hills=('calm','fire',[('baa',2.2)]),news=('glory',None,[('swell',-3.0),('boom',.35),('shine',.4)]),sky=('glory',None,[('shine',.2),('shine',2.6)]),run=('joy','night',[('baa',1),('baa',2.4)]),visit=('wonder',None,[('baa',4)]),star=('wonder','wind',[('shine',.8)]),gifts=('wonder',None,[('shine',4.8)]),end=('glory','night',[('shine',2)]))),
 noah=(58,68,dict(sad=('sad','wind',[]),noah=('calm','day',[('baa',3.6)]),call=('wonder','wind',[('shine',.8)]),build=('joy','day',[('hammer',.36+.85*i) for i in range(10)]+[('hammer',.73+.9*i) for i in range(9)]),laugh=('joy','day',[('hammer',.36+.85*i) for i in range(8)]),ready=('glory','day',[]),two=('joy','day',[('baa',1),('trumpet',2.8),('baa',5.2)]),door=('dark','wind',[('door',3.4),('thunder',5.9)]),storm=('dark','storm',[('thunder',1.65),('thunder',5.45),('thunder',8.95)]),inside=('calm','rain',[('creak',.8),('baa',2.6),('creak',4)]),calm=('calm','sea',[]),dove=('wonder','sea',[('shine',4.4)]),land=('joy','day',[('creak',.5),('baa',2.6),('baa',3.4),('trumpet',5)]),thanks=('calm','fire',[]),rainbow=('glory','day',[('shine',1.0)]),end=('glory','day',[('baa',2)]))),
 david=(62,70,dict(sheep=('calm','day',[('baa',2.2),('baa',6)]),lion=('tense','wind',[('roar',4.25),('baa',3.6)]),bread=('calm','day',[]),valley=('dark','wind',[]),giant=('dark','wind',[('boom',.6),('boom',1.5),('boom',2.4),('boom',3.3),('boom',4.2)]),afraid=('sad','wind',[]),go=('wonder','wind',[]),king=('calm',None,[]),armour=('joy',None,[('hammer',.8),('hammer',1.42),('hammer',2.04),('hammer',2.66),('hammer',3.3),('door',5.0)]),stones=('calm','water',[]),meet=('tense','wind',[]),name=('glory','wind',[]),sling=('tense','wind',[]),fall=('dark','wind',[('tok',.9)]),cheer=('joy',None,[('cheer',.2),('cheer',2.8)]),end=('glory','day',[('baa',2.4)]))),
 creation=(57,63,dict(dark=('dark','sea',[]),light=('glory','sea',[('swell',-.9),('boom',2.7),('shine',2.8)]),skies=('wonder','sea',[('shine',.8)]),land=('glory','sea',[('boom',.6),('boom',1.6),('boom',2.6),('boom',3.6)]),grow=('joy','day',[('shine',2.2)]),lights=('wonder','night',[('shine',4.4),('shine',6.6)]),fish=('calm','under',[]),birds=('joy','sea',[]),beasts=('joy','day',[('baa',1.5),('trumpet',3),('roar',5.4)]),people=('wonder','day',[('shine',1.2)]),good=('glory','day',[]),rest=('calm','sea',[]),end=('glory',None,[('shine',.6)]))))
def flac(p): return np.frombuffer(subprocess.run([FF,'-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32)
def main(st):
    TM=json.load(open(D+'/kit/time.json',encoding='utf8'))[st]; key,bpm,plan=PLAN[st]; L=TM['shots'][-1]['start']/24+TM['shots'][-1]['frames']/24; n=int(L*R); mus=np.zeros((2,n),np.float32); sf=np.zeros((2,n+R*6),np.float32); vo=np.zeros(n+R*4,np.float32); t=np.arange(n)/R; env={}
    for s in TM['shots']:
        a=s['start']/24; b=a+s['frames']/24; md,under,hits=plan[s['id']]; e=np.clip((t-a+.5)/1.0,0,1)*np.clip((b+.5-t)/1.0,0,1) if True else 0; env[md]=np.maximum(env.get(md,0),0)+e
        if under: d=b-a+.8; x=fx(under,d); x=x*np.minimum(1,T(d)[:len(x)]/.4)*np.minimum(1,(d-T(d)[:len(x)])/.4); i=max(0,int((a-.4)*R)); y=x[:sf.shape[1]-i]; sf[0,i:i+len(y)]+=y; q=np.roll(y,1900); sf[1,i:i+len(y)]+=q
        hs=list(hits)
        if st=='david' and s['id']=='sling': r0=s['lines'][0]['at']+s['lines'][0]['len']*.93; hs+=[('whirl',2.7+k) for k in np.cumsum(np.linspace(.5,.22,int(max(3,(r0-2.7)/.36))))-.4 if 2.7+k<r0]+[('swell',r0-3.3)]
        if st=='david' and s['id']=='fall': hs.append(('thump',s['lines'][0]['at']+s['lines'][0]['len']*.62))
        if st=='david' and s['id']=='stones': hs+=[('pebble',s['lines'][0]['at']+s['lines'][0]['len']*(.56+.092*i)) for i in range(5)]
        for k,at in hs:
            y=hit(k); w=conv(y,HALL[0])*.35; w[:len(y)]+=y; i=max(0,int((a+at)*R)); w=w[:sf.shape[1]-i]; sf[:,i:i+len(w)]+=w*np.array([[.75],[.72]],np.float32)
        for l in s['lines']:
            y=flac(D+'/kit/say/'+l['file']); y=y/np.sqrt((y[np.abs(y)>.02]**2).mean())*.115; i=int((a+l['at'])*R); y=y[:len(vo)-i]; vo[i:i+len(y)]+=y
            if l['who'] in('Angel','Angels','N') and s['id'] in('news','sky') or l['who']=='Goliath': w=conv(y,HALL[1])*.16; w=w[:len(vo)-i]; vo[i:i+len(w)]+=w
    for md,e in env.items(): x=play(md,L,key,bpm,e)[:,:n]; mus+=x*np.clip(e,0,1)
    mus/=np.sqrt((mus**2).mean()); v=np.abs(vo[:n]); k=int(.35*R); v=np.convolve(v[::48],np.ones(k//48)/(k//48),'same'); v=np.interp(np.arange(n),np.arange(len(v))*48,v); duck=1-.62*np.clip(v/.03,0,1)
    out=mus*.060*duck+sf[:,:n]*(1-.35*np.clip(v/.03,0,1))+vo[:n]; out*=np.clip(t/.8,0,1)*np.clip((L-t)/2.0,0,1); out=np.tanh(out*1.15)/1.15; pk=np.abs(out).max(); out*=min(1.6,.94/pk); os.makedirs(D+'/kit/score',exist_ok=True)
    with wave.open(D+f'/kit/score/{st}.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((out.T*32767).astype('<i2').tobytes())
    print(st,round(L,1),'peak',round(float(pk),2),'voice',round(float(np.sqrt((vo[:n]**2).mean())),3),'effects',round(float(np.sqrt((sf**2).mean())),3))
if __name__=='__main__': [main(a) for a in sys.argv[1:]]
