#!/usr/bin/env python3
"""AILASH // ULTRON CORE server with phone-camera WebRTC signalling.
Run: python server.py  (HTTPS; phone and PC on same Wi-Fi)
     python server.py --http (localhost/ADB testing only; phone camera needs HTTPS)
"""
import argparse, datetime, http.server, ipaddress, json, shutil, socket, ssl, subprocess, sys, urllib.parse, urllib.request, threading, time
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parent; LIB=ROOT/'lib'; PAGE=ROOT/'ailash-ultron-core.html'; PHONE=ROOT/'phone-camera.html'
UA={'User-Agent':'Mozilla/5.0 AILASH-server'}
THREE='https://cdn.jsdelivr.net/npm/three@0.128.0/'; MP='https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/'; MODEL='https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
DOWNLOADS=[(THREE+p,LIB/'three'/p) for p in ['build/three.min.js','examples/js/shaders/CopyShader.js','examples/js/shaders/LuminosityHighPassShader.js','examples/js/postprocessing/EffectComposer.js','examples/js/postprocessing/RenderPass.js','examples/js/postprocessing/ShaderPass.js','examples/js/postprocessing/UnrealBloomPass.js']]
DOWNLOADS += [(MP+'vision_bundle.mjs',LIB/'mp'/'vision_bundle.mjs')]
DOWNLOADS += [(MP+'wasm/'+f,LIB/'mp'/'wasm'/f) for f in ['vision_wasm_internal.js','vision_wasm_internal.wasm','vision_wasm_nosimd_internal.js','vision_wasm_nosimd_internal.wasm']]
DOWNLOADS += [(MODEL,LIB/'mp'/'hand_landmarker.task')]
rooms=defaultdict(list); lock=threading.Condition()
def fetch_libs():
 for url,dest in DOWNLOADS:
  if dest.exists() and dest.stat().st_size: continue
  dest.parent.mkdir(parents=True,exist_ok=True); print(' downloading',dest.relative_to(ROOT))
  try:
   req=urllib.request.Request(url,headers=UA)
   with urllib.request.urlopen(req,timeout=90) as r,open(dest,'wb') as f: shutil.copyfileobj(r,f)
  except Exception as e:
   dest.unlink(missing_ok=True);sys.exit(f'Download failed: {url}\n{e}')
def lan_ip():
 s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
 try:s.connect(('8.8.8.8',80));return s.getsockname()[0]
 except OSError:return '127.0.0.1'
 finally:s.close()
def make_cert(ip):
 cert,key,stamp=ROOT/'cert.pem',ROOT/'key.pem',ROOT/'cert.ip'
 if cert.exists() and key.exists() and stamp.exists() and stamp.read_text()==ip:return cert,key
 print(' creating self-signed certificate for',ip)
 try:
  from cryptography import x509
  from cryptography.x509.oid import NameOID
  from cryptography.hazmat.primitives import hashes,serialization
  from cryptography.hazmat.primitives.asymmetric import rsa
  k=rsa.generate_private_key(public_exponent=65537,key_size=2048); now=datetime.datetime.now(datetime.timezone.utc)
  n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'AILASH ULTRON CORE')])
  c=(x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=825)).add_extension(x509.SubjectAlternativeName([x509.DNSName('localhost'),x509.IPAddress(ipaddress.ip_address(ip))]),False).sign(k,hashes.SHA256()))
  key.write_bytes(k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.TraditionalOpenSSL,serialization.NoEncryption()));cert.write_bytes(c.public_bytes(serialization.Encoding.PEM))
 except ImportError:
  if not shutil.which('openssl'):sys.exit('Install cryptography or openssl to create HTTPS certificate')
  subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','825','-keyout',str(key),'-out',str(cert),'-subj','/CN=AILASH','-addext',f'subjectAltName=DNS:localhost,IP:{ip}'],check=True,stderr=subprocess.DEVNULL)
 stamp.write_text(ip);return cert,key
class Handler(http.server.SimpleHTTPRequestHandler):
 extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.wasm':'application/wasm','.mjs':'text/javascript','.js':'text/javascript','.task':'application/octet-stream'}
 def __init__(self,*a,**k):super().__init__(*a,directory=str(ROOT),**k)
 def send_json(self,obj,status=200):
  b=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  u=urllib.parse.urlparse(self.path);q=urllib.parse.parse_qs(u.query);path=u.path
  if path in ('/','/index.html'):
   html=PAGE.read_text(encoding='utf-8')
   html=html.replace('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/+esm','/lib/mp/vision_bundle.mjs').replace('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm','/lib/mp/wasm').replace('https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task','/lib/mp/hand_landmarker.task').replace('https://cdn.jsdelivr.net/npm/three@0.128.0/','/lib/three/')
   b=html.encode('utf-8');self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
  elif path=='/phone':
   b=PHONE.read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
  elif path=='/api/signal':
   room=q.get('room',['ailash-ultron'])[0][:80];since=int(q.get('since',['0'])[0]);deadline=time.time()+20
   with lock:
    while True:
     msgs=[m for m in rooms[room] if m['id']>since]
     if msgs or time.time()>=deadline:break
     lock.wait(max(0,deadline-time.time()))
   self.send_json({'messages':msgs,'cursor':msgs[-1]['id'] if msgs else since})
  elif path.startswith('/lib/'):super().do_GET()
  else:self.send_error(404)
 def do_POST(self):
  u=urllib.parse.urlparse(self.path)
  if u.path!='/api/signal':self.send_error(404);return
  q=urllib.parse.parse_qs(u.query);room=q.get('room',['ailash-ultron'])[0][:80]
  try:
   n=int(self.headers.get('Content-Length','0'))
   if n>200000:raise ValueError('message too large')
   data=json.loads(self.rfile.read(n));msg=data.get('message')
   if not isinstance(msg,dict):raise ValueError('invalid message')
  except Exception as e:self.send_json({'error':str(e)},400);return
  with lock:
   seq=rooms[room][-1]['id']+1 if rooms[room] else 1;rooms[room].append({'id':seq,'from':str(data.get('from','unknown'))[:12],'message':msg});rooms[room]=rooms[room][-500:];lock.notify_all()
  self.send_json({'ok':True,'id':seq})
 def log_message(self,*a):pass
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--http',action='store_true');ap.add_argument('--port',type=int);a=ap.parse_args()
 if not PAGE.exists() or not PHONE.exists():sys.exit('Keep server.py, ailash-ultron-core.html and phone-camera.html in the same folder.')
 print('AILASH // ULTRON CORE');fetch_libs();ip=lan_ip();port=a.port or (8080 if a.http else 8443);srv=http.server.ThreadingHTTPServer(('0.0.0.0',port),Handler)
 if a.http:url=f'http://localhost:{port}';phone='Use ADB reverse only; phone camera over Wi-Fi requires HTTPS.'
 else:
  cert,key=make_cert(ip);ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(cert,key);srv.socket=ctx.wrap_socket(srv.socket,server_side=True);url=f'https://{ip}:{port}';phone=f'{url}/phone'
 print(f'\n PC ULTRON CORE: {url}');print(f' PHONE CAMERA:    {phone}');print(' Open both on the same Wi-Fi. Accept the self-signed certificate on the phone, then tap ACTIVATE PHONE CAMERA. On PC tap CONNECT PHONE CAMERA.');print('\n Ctrl+C to stop.\n')
 try:
  import qrcode
  for label,u in [('PC',url),('PHONE',phone)]:
   print(label);q=qrcode.QRCode(border=1);q.add_data(u);q.print_ascii(invert=True)
 except ImportError:print('(Optional QR: pip install qrcode)')
 try:srv.serve_forever()
 except KeyboardInterrupt:print('bye')
if __name__=='__main__':main()
