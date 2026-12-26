"""Records the films' narration with Kokoro into kit/say, and writes kit/time.json: when each shot starts, and when each line in it is spoken."""
import json,os,sys,hashlib,numpy as np,soundfile as sf
D=os.path.dirname(os.path.abspath(__file__)); HOME=os.path.expanduser('~/.cache/kokoro/'); OUT=D+'/kit/say/'; os.makedirs(OUT,exist_ok=True); R=24000; FPS=24
# voice, speed, pitch (below 1 is deeper), room (0 to 1)
CAST={'N':('bf_emma',.88,1,0),'N2':('bm_george',.88,1,0),'Angel':('bf_isabella',.84,1,.5),'Mary':('bf_alice',.88,1.03,.1),'Joseph':('bm_lewis',.9,1,.08),'Keeper':('bm_daniel',.92,.97,.1),'Shepherd':('bm_fable',1,1.02,.1),
 'Neighbour':('bm_daniel',.98,1.04,.1),'David':('bf_lily',.9,1.12,.12),'Saul':('bm_lewis',.86,.94,.18),'Goliath':('bm_george',.84,.78,.45)}
TEACH={'christmas':'N','noah':'N2','david':'N2','creation':'N'}
def room(x,w):
    if not w: return x
    n=int(1.6*R); h=np.random.default_rng(3).standard_normal(n)*np.exp(-np.arange(n)/R*4.2); h=np.convolve(h,np.ones(7)/7,'same'); h/=np.sqrt((h**2).sum()); m=len(x)+n
    return np.pad(x,(0,n))+w*.55*np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(h,m),m)
def tidy(a):
    e=np.convolve(np.abs(a),np.ones(240)/240,'same'); on=np.where(e>max(.004,e.max()*.02))[0]; a=a[max(0,on[0]-480):on[-1]+1900].copy(); a[:140]*=np.linspace(0,1,140); a[-900:]*=np.linspace(1,0,900)
    a*=.115/np.sqrt(np.mean(a[np.abs(a)>.01]**2)); return a
k=None
def say(who,text):
    global k; v,sp,pi,ro=CAST[who]; f=OUT+hashlib.sha1(f'{CAST[who]}|{text}'.encode()).hexdigest()[:14]
    if not os.path.exists(f+'.flac'):
        if k is None:
            import onnxruntime as rt; from kokoro_onnx import Kokoro
            o=rt.SessionOptions(); o.intra_op_num_threads=6; k=Kokoro.from_session(rt.InferenceSession(HOME+'kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),HOME+'voices-v1.0.bin')
        a,r=k.create(text,voice=v,speed=sp/pi,lang='en-gb'); a=tidy(np.array(a,float))
        if pi!=1: a=np.interp(np.arange(0,len(a)-1,pi),np.arange(len(a)),a)
        dry=len(a)/R; a=room(a,ro); a*=min(1,.95/np.abs(a).max()); sf.write(f+'.flac',a,R); json.dump(dry,open(f+'.len','w'))
    return f+'.flac',json.load(open(f+'.len'))
def main():
    S=json.load(open(D+'/stories.json',encoding='utf8')); T={}
    for key,s in S.items():
        t=0; rows=[]
        for n,sh in enumerate(s['shots']):
            at=2.6 if n==0 else .7; ls=[]        # the title is shown first
            for i,(who,tx) in enumerate(sh[1:]):
                if i: at+=.45
                f,d=say(TEACH[key] if who=='N' else who,tx); ls.append(dict(who=who,text=tx,at=round(at,3),len=round(d,3),file=os.path.basename(f))); at+=d
            end=at+(3.2 if n==len(s['shots'])-1 else .9); fr=round(end*FPS); rows.append(dict(id=sh[0],start=t,frames=fr,lines=ls)); t+=fr
        extra=[(TEACH[key],x) for x in [s['title'],s['verse'][0],s['try'],s['talk'],'What did we learn?','Try this today.','Talk about it together.','Well done!']+[f'{a}. {b}' for a,b,_ in s['lesson']]+[q[1] for q in s['quiz']]+[o for q in s['quiz'] for o in q[2]]+['Yes! '+q[2][0]+'.' for q in s['quiz']]+['Not quite. Let us look again.']]
        T[key]=dict(shots=rows,frames=t,extra={x:[os.path.basename(say(w,x)[0]),say(w,x)[1]] for w,x in extra}); print(key,round(t/FPS),'s')
    json.dump(T,open(D+'/kit/time.json','w',encoding='utf8'),indent=1)
main()
