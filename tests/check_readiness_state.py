"""Intentional deletion must not look like an unexpected service outage."""
import sys,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import monitoring as m
name='removed.example.test'
with tempfile.TemporaryDirectory() as tmp,patch.object(m,'ROOT',Path(tmp)):
 old={'name':name,'dns':[{'target':'pi:1','type':'A','value':'192.0.2.1'}], 'proxy':{'id':12},'monitoring':True,'status':'fail','failures':3}
 m.write('monitor-services.json',{name:old})
 m.mark_removed(name);row=m.services()[name]
 assert row['missing'] and row['removed'] and row['dns']==[] and row['proxy'] is None
 assert row['last_known']['dns']==old['dns']
 assert m.overall(m.check_one({},row,{}))=='paused'
 assert 'Intentionally removed' in row['checks'][0]['detail']
 row.pop('removed');assert m.check_one({},row,{})[0]['status']=='fail'
 # A discovery started before deletion cannot revive its stale inventory.
 from types import SimpleNamespace
 ctx={'inventory':lambda:{'pi1':{'rows':[(name,'192.0.2.1','A')]}},'npm_routes':lambda:{'rows':[]},'DEMO':False,'npm_configured':lambda:False,'providers':SimpleNamespace(list_configs=lambda:[]),'service_workflow':SimpleNamespace(configs=lambda c:{'local':[],'public':[]})}
 def in_flight():
  m.mark_removed(name)
  return {'pi1':{'rows':[(name,'192.0.2.1','A')]}}
 ctx['inventory']=in_flight;m.discover(ctx);assert m.services()[name]['removed']
 m.save_service({'name':name,'action':'archive'});assert name not in m.services()
print('PASS: intentional removal preserves historical context without stale active records; unexpected disappearance still fails; archive works.')
