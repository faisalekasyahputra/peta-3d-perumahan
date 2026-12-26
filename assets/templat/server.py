"""Lihat tur di peramban.
  python server.py [port]            web/ (dev), hanya komputer ini, port bawaan 5270
  python server.py [port] --dist     hasil build
  python server.py [port] --lan      juga dari ponsel di Wi-Fi yang sama (bisa digabung dengan --dist)
js, json, css, html dikirim dengan gzip."""
import gzip, http.server, io, os, socket, sys, threading
AKAR = os.path.dirname(os.path.abspath(__file__)); DIST = '--dist' in sys.argv
if not os.path.isdir(os.path.join(AKAR, 'dist' if DIST else 'web')): sys.exit('dist/ belum ada. Jalankan dulu: node build.mjs')
os.chdir(os.path.join(AKAR, 'dist' if DIST else 'web'))
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm', '.ktx2': 'image/ktx2'}
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def send_head(self):
        p = self.translate_path(self.path)
        if os.path.isfile(p) and p.endswith(('.js', '.json', '.css', '.html')) and 'gzip' in self.headers.get('Accept-Encoding', ''):
            d = gzip.compress(open(p, 'rb').read(), 6); self.send_response(200); self.send_header('Content-Type', self.guess_type(p)); self.send_header('Content-Encoding', 'gzip'); self.send_header('Content-Length', str(len(d))); self.end_headers(); return io.BytesIO(d)
        return super().send_head()
http.server.ThreadingHTTPServer.request_queue_size = 128
def alamat_wifi(): # alamat pada jalur internet utama; connect UDP tidak mengirim data apa pun
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try: s.connect(('192.0.2.1', 9)); return s.getsockname()[0]
        except OSError: return None
if __name__ == '__main__':
    port = next((int(a) for a in sys.argv[1:] if a.isdigit()), 5270); s = http.server.ThreadingHTTPServer(('127.0.0.1', port), H); print(f'{"dist/" if DIST else "web/"}  http://localhost:{port}/', flush=True)
    if '--lan' in sys.argv:
        ip = alamat_wifi()
        if not ip: sys.exit('Tidak ada jaringan. Sambungkan komputer ke Wi-Fi dulu.')
        lan = http.server.ThreadingHTTPServer((ip, port), H); threading.Thread(target=lan.serve_forever, daemon=True).start(); print(f'ponsel (Wi-Fi yang sama)  http://{ip}:{port}/', flush=True)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
