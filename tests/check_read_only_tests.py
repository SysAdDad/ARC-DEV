"""Read-only tests need login but not a change-confirmation password."""
import sys,os,tempfile,json,base64
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request,urlopen
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.update(DEMO='0',LIVE_WRITE='0',EDITOR_PASSWORD='fixture-admin',PIHOLES='[]',CF_ZONES='{}')
import app
with tempfile.TemporaryDirectory() as tmp,patch.object(app,'inventory',return_value={}),patch.object(app,'npm_account_change',return_value={'verified':True}),patch.object(app,'ddns_status',return_value={'rows':[]}):
 app.CONNECTIONS=Path(tmp)/'connections.json';app.DDNS_CONNECTION=Path(tmp)/'ddns.json';app.AUDIT_DB=str(Path(tmp)/'audit.sqlite3');server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler);t=Thread(target=server.serve_forever,daemon=True);t.start()
 def req(path,body,auth=True):
  h={'Content-Type':'application/json'}
  if auth:h['Authorization']='Basic '+base64.b64encode(b'admin:fixture-admin').decode()
  try:
   with urlopen(Request('http://127.0.0.1:'+str(server.server_port)+path,data=json.dumps(body).encode(),headers=h)) as r:return r.status
  except HTTPError as e:return e.code
 try:
  assert req('/connections',{'save':False},False)==401
  assert req('/connections',{'save':False})==200
  assert req('/connections',{'save':True})==403
  assert req('/npm-account',{'action':'test'})==200
  assert req('/npm-account',{'action':'save'})==403
  assert req('/ddns-connection',{'save':False,'status_url':'http://fixture/'})==200
  assert req('/ddns-connection',{'save':True,'status_url':'http://fixture/'})==403
  assert req('/monitor-check',{})==200
  assert not app.CONNECTIONS.exists() and not app.DDNS_CONNECTION.exists()
 finally:server.shutdown();server.server_close();t.join()
print('PASS: login required, connection/NPM/DDNS/health tests password-free and non-persistent; configuration saves still require confirmation.')
