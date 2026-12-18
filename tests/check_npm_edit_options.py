"""Proxy edits preserve assigned options unless an explicit valid change is requested."""
import sys,copy
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
route={'id':1,'domain_names':['media.example.com'],'modified_on':'one','certificate_id':7,'access_list_id':2,'advanced_config':'location = /admin { return 403; }','enabled':True}
cert={'id':7,'nice_name':'Assigned certificate','domain_names':['media.example.com'],'expires_on':'2035-01-01T00:00:00Z'};saved=[]
def request(url,headers=None,data=None,method=None):
 if method=='PUT':saved.append(copy.deepcopy(data));return {'id':1}
 if url.endswith('/certificates'):return [cert]
 if url.endswith('/access-lists'):return [{'id':2}]
 return copy.deepcopy(route)
base=dict(action='edit',id=1,revision='one',names=route['domain_names'],new_names='media.example.com',scheme='http',host='192.0.2.5',port=8096)
with patch.object(app,'npm_configured',return_value=True),patch.object(app,'npm_api',return_value='http://proxy/api/nginx/proxy-hosts'),patch.object(app,'npm_headers',return_value={}),patch.object(app,'npm_settings',return_value={'url':'http://proxy'}),patch.object(app,'request',side_effect=request):
 app.npm_save_route(base);assert 'certificate_id' not in saved[-1] and 'access_list_id' not in saved[-1] and 'advanced_config' not in saved[-1]
 app.npm_save_route({**base,'certificate_mode':'existing','certificate_id':7,'access_list_id':2,'websocket':False,'ssl_forced':True});assert saved[-1]['certificate_id']==7 and saved[-1]['access_list_id']==2 and saved[-1]['allow_websocket_upgrade'] is False
 app.npm_save_route({**base,'certificate_mode':'none','ssl_forced':True});assert saved[-1]['certificate_id']==0 and saved[-1]['ssl_forced'] is False
 before=len(saved)
 for change in [{'certificate_mode':'existing','certificate_id':99},{'access_list_id':99},{'websocket':'false'}]:
  try:app.npm_save_route({**base,**change})
  except ValueError:pass
  else:raise AssertionError('Invalid selection accepted')
 assert len(saved)==before
print('PASS: backend-only edit retains assigned TLS/access/custom rules; explicit certificate/access/WebSocket changes validated; invalid selections rejected.')
