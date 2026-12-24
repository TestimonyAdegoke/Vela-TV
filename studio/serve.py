import http.server,os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=root,**k)
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a): pass
    def do_POST(s):
        m=re.fullmatch(r'/save/([a-z]+)',s.path); n=int(s.headers.get('Content-Length',0))
        if not m or n>4_000_000 or s.headers.get('Origin') not in ('http://localhost:8765','http://127.0.0.1:8765'): s.send_error(400); return
        open(os.path.join(root,'img',m[1]+'.jpg'),'wb').write(s.rfile.read(n)); s.send_response(204); s.end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
