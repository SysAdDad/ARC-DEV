"""All seven module combinations with isolated provider fixtures; no network changes."""
import copy, itertools, json, os, runpy, tempfile
from pathlib import Path
from unittest.mock import patch
ns=runpy.run_path(str(Path(__file__).with_name('check_service_workflow.py')))
w,providers,ctx=ns['w'],ns['providers'],ns['ctx']
with tempfile.TemporaryDirectory() as tmp,patch.object(providers,'STATE',Path(tmp)/'providers.json'):
 w.STATE=Path(tmp)/'services.json'
 for local,public,proxy in itertools.product((False,True),repeat=3):
  if not any((local,public,proxy)):continue
  for key in ('local','public','routes','writes'):ns[key].clear()
  config={**ctx,'pi_records':lambda:[{'id':'pi1','name':'Office DNS','url':'http://fixture','password':'fixture'}] if local else [],'npm_configured':lambda:proxy}
  with patch.dict(os.environ,{'CF_ZONES':json.dumps({'example.com':'0'*32}) if public else '{}'}):
   data={**ns['public_data'],'purpose':'custom','modules':{'local':local,'public':public,'proxy':proxy},'proxy_access':'public','local_targets':['pi:pi1'] if local else [],'ddns':False}
   p=w.make_plan(config,data)
   expected=({'local'} if local else set())|({'public'} if public else set())|({'proxy'} if proxy else set())
   assert len(p['steps'])==sum((local,public,proxy)),p
   assert not ns['writes'],'Preview must never write'
   result=w.commit(config,p['plan_id']);assert result['ok'],result
   assert set(ns['writes'])==expected,(data,ns['writes'])
   if local:assert ns['local'][0][1]==('192.0.2.20' if proxy else '192.0.2.10')
 # Reject malformed intent and accidental hidden actions before writes.
 def reject(data):
  try:w.make_plan(ctx,data)
  except ValueError:return
  raise AssertionError('Expected rejection')
 base={**ns['public_data'],'purpose':'custom','modules':{'local':False,'public':False,'proxy':False},'local_targets':[],'proxy_access':'public'}
 reject(base);reject({**base,'modules':{'proxy':True}})
 reject({**base,'modules':{'local':False,'public':False,'proxy':True},'local_targets':['pi:pi1']})
 reject({**base,'modules':{'local':True,'public':False,'proxy':False},'local_targets':['pi:pi1'],'ddns':True})
 reject({**base,'modules':{'local':False,'public':False,'proxy':True},'proxy_access':'private','access_list_id':0})
print('PASS: seven standalone/combined module plans only write selected destinations; local DNS backend/proxy addressing; malformed choices, hidden destinations, incompatible DDNS and unrestricted private routes rejected.')
