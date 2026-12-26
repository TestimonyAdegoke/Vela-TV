"""Turns finished frames into what Vela needs.

  python studio/film/pack.py words            app/tales.js (words, captions, lessons, questions) and voice/bible.bin
  python studio/film/pack.py film <story>…    film/tv/<story>.mp4 (for the TV app), film/<story>.mp4 (smaller, for the website), and the pictures in img/

Films stay out of git: they are large, and can be made again from this folder."""
import sys,os,json,io,re,unicodedata,subprocess
import imageio_ffmpeg
D=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(D)); FF=imageio_ffmpeg.get_ffmpeg_exe(); FPS=24
S=json.load(open(D+'/stories.json',encoding='utf8')); TM=json.load(open(D+'/kit/time.json',encoding='utf8')); ORDER=['creation','noah','david','christmas']
COL=dict(creation=('#3f8f9a','#07242e'),noah=('#4f7f9c','#0d2233'),david=('#c07a3a','#33190a'),christmas=('#4a5fb0','#0c1434')); COVER=dict(creation=('beasts',.55),noah=('end',.92),david=('meet',.8),christmas=('end',.665))
norm=lambda t:re.sub(r'[^a-z0-9%]+',' ',re.sub('[\u0300-\u036f]','',unicodedata.normalize('NFD',t)).lower()).strip()
q=lambda t:t.replace("'",'’')
def shots(st): return sorted({l[2] for l in S[st]['lesson']}|{x[3] for x in S[st]['quiz']})
def words():
    import soundfile as sf
    out=[]
    for st in ORDER:
        v,t=S[st],TM[st]; caps=[[round(s['start']/FPS+l['at'],2),round(s['start']/FPS+l['at']+l['len'],2),'' if l['who']=='N' else q(l['who']),q(l['text'])] for s in t['shots'] for l in s['lines']]
        out.append(dict(id=st,n=q(v['title']),d=q(v['ask']),tag=v['from'],c=COL[st][0],dk=COL[st][1],len=round((t['shots'][-1]['start']+t['shots'][-1]['frames'])/FPS,2),cuts=[round(s['start']/FPS,2) for s in t['shots']],caps=caps,lesson=[[q(a),q(b),c] for a,b,c in v['lesson']],verse=[q(v['verse'][0]),v['verse'][1]],do=q(v['try']),talk=q(v['talk']),quiz=[[l,q(a),[q(x) for x in o],s] for l,a,o,s in v['quiz']]))
    open(ROOT+'/app/tales.js','w',encoding='utf8',newline='\n').write('/* The Bible stories: words, captions, lessons and questions. Made by studio/film/pack.py from studio/film/stories.json. */\nwindow.VelaTales = [\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in out)+'\n];\n')
    data,ix=bytearray(),{}
    for st in ORDER:
        for t,(f,_) in TM[st]['extra'].items():
            if norm(t) in ix: continue
            a,r=sf.read(D+'/kit/say/'+f); b=io.BytesIO(); sf.write(b,a,r,format='OGG',subtype='OPUS',compression_level=.915); b=b.getvalue(); ix[norm(t)]=[len(data),len(b),round(len(a)/r*1000)]; data.extend(b)
    open(ROOT+'/voice/bible.bin','wb').write(data); p=ROOT+'/voice/list.json'; L=json.load(open(p,encoding='utf8')); L['bible']=ix; json.dump(L,open(p,'w'),separators=(',',':')); print('words',len(out),'stories,',len(ix),'recordings,',round(len(data)/1e6,2),'MB')
def frame(st,sh,at): n=next(s['frames'] for s in TM[st]['shots'] if s['id']==sh); return f'{D}/out/{st}/{sh}/{max(1,min(n,round(n*at))):04d}.png'
def film(st):
    T=TM[st]; miss=[f"{s['id']} {i}" for s in T['shots'] for i in range(1,s['frames']+1) if not os.path.exists(f"{D}/out/{st}/{s['id']}/{i:04d}.png")]
    if miss: sys.exit(f'{st}: {len(miss)} frames are missing, first: {miss[0]}')
    N=sum(s['frames'] for s in T['shots']); L=N/FPS; os.makedirs(ROOT+'/film/tv',exist_ok=True); src=[]
    for s in T['shots']: src+=['-framerate',str(FPS),'-start_number','1','-t',str(s['frames']/FPS),'-i',f"{D}/out/{st}/{s['id']}/%04d.png"]
    k=len(T['shots']); fades=f'fade=t=in:st=0:d=0.8,fade=t=out:st={L-1.4:.3f}:d=1.3,noise=alls=2:allf=t,format=yuv420p'; col='scale=in_range=pc:out_range=tv:out_color_matrix=bt709'
    fl=''.join(f'[{i}:v]' for i in range(k))+f'concat=n={k}:v=1[c];[c]{col},{fades},split[a][b];[b]scale=1280:720:flags=lanczos[w]'
    tag=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-g','48']; au=['-map',f'{k}:a','-af','volume=-1.5dB','-c:a','aac','-ar','48000','-t',f'{L:.3f}']
    subprocess.run([FF,'-y','-v','error','-stats']+src+['-i',f'{D}/kit/score/{st}.wav','-filter_complex',fl,'-map','[a]',*au,'-b:a','160k','-c:v','libx264','-preset','slow','-crf','20','-maxrate','7M','-bufsize','10M','-profile:v','high','-level','4.1',*tag,f'{ROOT}/film/tv/{st}.mp4','-map','[w]',*au,'-b:a','112k','-c:v','libx264','-preset','slow','-crf','24','-maxrate','1500k','-bufsize','4M','-profile:v','high','-level','3.1',*tag,f'{ROOT}/film/{st}.mp4'],check=True)
    pics(st); print(st,round(L,1),'s, TV',round(os.path.getsize(f'{ROOT}/film/tv/{st}.mp4')/1e6,1),'MB, web',round(os.path.getsize(f'{ROOT}/film/{st}.mp4')/1e6,1),'MB')
def pics(st):
    from PIL import Image
    def put(f,o,w,k=82): im=Image.open(f).convert('RGB'); im.resize((w,w*9//16),Image.LANCZOS).save(f'{ROOT}/img/{o}.jpg',quality=k,optimize=True,progressive=True)
    c=frame(st,*COVER[st]); put(c,'play-'+st,1600); put(c,f'play-{st}-s',480)
    for sh in shots(st): put(frame(st,sh,PICK.get((st,sh),.6)),f'tale-{st}-{sh}',1280,80)
PICK={('david','giant'):.7,('noah','dove'):.75,('noah','rainbow'):.85,('noah','end'):.9,('creation','light'):.8,('creation','land'):.9,('creation','lights'):.9,('david','sling'):.5,('david','stones'):.99,('christmas','visit'):.44}
if __name__=='__main__': words() if sys.argv[1]=='words' else [film(x) for x in sys.argv[2:]]
