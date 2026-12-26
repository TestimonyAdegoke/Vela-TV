import http.server,os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a): pass
    def do_GET(s):  # films are asked for in parts
        m=re.fullmatch(r'bytes=(\d+)-(\d*)',s.headers.get('Range','')); f=s.translate_path(s.path)
        if not m or not f.endswith('.mp4') or not os.path.isfile(f): return super().do_GET()
        n=os.path.getsize(f); i=int(m[1]); j=min(n-1,int(m[2] or n-1))
        if i>j: s.send_error(416); return
        s.send_response(206); s.send_header('Content-Type','video/mp4'); s.send_header('Accept-Ranges','bytes'); s.send_header('Content-Range',f'bytes {i}-{j}/{n}'); s.send_header('Content-Length',str(j-i+1)); s.end_headers()
        with open(f,'rb') as h:
            h.seek(i); left=j-i+1
            try:
                while left>0: d=h.read(min(65536,left)); s.wfile.write(d); left-=len(d)
            except OSError: pass
    def do_POST(s):
        m=re.fullmatch(r'/save/([a-z]+)',s.path); n=int(s.headers.get('Content-Length',0))
        if not m or n>4_000_000 or s.headers.get('Origin') not in ('http://localhost:8765','http://127.0.0.1:8765'): s.send_error(400); return
        open(os.path.join(root,'img',m[1]+'.jpg'),'wb').write(s.rfile.read(n)); s.send_response(204); s.end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
