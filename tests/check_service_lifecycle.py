"""Lifecycle orchestration using isolated inventories; no real providers contacted."""
import sys,copy,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import service_lifecycle as life
import dns_records,providers,service_workflow
name='dummy.example.com';dns=[{'id':'a','name':name,'type':'A','value':'8.8.8.8','editable':True,'ttl':1}];route={'id':7,'domain_names':[name],'modified_on':'one','enabled':True};tracked=True;writes=[]
def request(url,headers=None,data=None,method=None):
 global route
 if url.endswith('/disable'):route['enabled']=False;writes.append('disable');return True
 if url.endswith('/enable'):route['enabled']=True;writes.append('enable');return True
 return copy.deepcopy(route)
def inventory(ctx,ident):return {'rows':copy.deepcopy(dns),'revision':providers.fingerprint(dns)}
def remove(n):
 global tracked
 assert n==name;tracked=False;writes.append('ddns');return {'verified':True}
def dns_prepare(ctx,data):
 assert not tracked,'Tracking must stop first';assert data['record_id']=='a';return {'plan_id':'dns'}
def dns_commit(ctx,token):dns.clear();writes.append('dns');return {'verified':True}
def npm_delete(data):
 assert data['names']==[name];route.clear();writes.append('npm');return {'ok':True}
ctx={'DEMO':False,'LIVE_WRITE':True,'PROTECTED_DOMAINS':('ad.example.test',),'PROTECTED':set(),'npm_configured':lambda:True,'npm_routes':lambda:{'rows':[{'id':7,'names':route['domain_names']}] if route else []},'npm_api':lambda:'http://fixture/proxy','npm_headers':lambda:{},'request':request,'ddns_connection_info':lambda:{'status_url':'http://fixture'},'ddns_status':lambda:{'rows':[{'name':name,'provider':'Cloudflare','version':'ipv4','status':'volatile timestamp'}] if tracked else []},'ddns_write_enabled':lambda:True,'remove_ddns':remove,'npm_delete':npm_delete}
def inspect():return life.inspect(ctx,{'name':name})
def preview(i,action='delete',selected=None,all=False):return life.preview(ctx,{'inspection_id':i['inspection_id'],'action':action,'selected':selected if selected is not None else [r['key'] for r in i['entries']],'all':all})
def commit(p,**kw):return life.commit(ctx,dict(plan_id=p['plan_id'],confirm_name=name,acknowledge=True,**kw))
def rejects(fn):
 try:fn()
 except (ValueError,AssertionError):return
 raise AssertionError('Expected rejection')
with patch.object(dns_records,'capabilities',return_value={'destinations':[{'id':'cloudflare:example.com','name':'Public DNS','zone':'example.com'}]}),patch.object(dns_records,'inventory',side_effect=inventory),patch.object(providers,'list_configs',return_value=[]),patch.object(service_workflow,'configuration_revision',return_value='stable'),patch.object(dns_records,'prepare',side_effect=dns_prepare),patch.object(dns_records,'commit',side_effect=dns_commit):
 i=inspect();assert len(i['entries'])==3 and not writes
 rejects(lambda:preview(i,selected=[r['key'] for r in i['entries'] if r['module']=='dns']))
 p=preview(i,all=True);assert len(p['steps'])==3 and p['warnings'] and not writes
 rejects(lambda:life.commit(ctx,dict(plan_id=p['plan_id'],confirm_name='other.example.com',acknowledge=True)))
 dns[0]['value']='1.1.1.1';rejects(lambda:commit(p));assert not writes;dns[0]['value']='8.8.8.8'
 p=preview(inspect(),all=True);assert commit(p)['ok'];assert writes==['ddns','npm','dns'];rejects(lambda:commit(p))
 # Failure stops later actions; fresh inspection recovers only the remaining work.
 dns.append({'id':'a','name':name,'type':'A','value':'8.8.8.8','editable':True,'ttl':1})
 route.update(id=7,domain_names=[name],modified_on='failure',enabled=True);tracked=True;writes.clear()
 p=preview(inspect(),all=True)
 with patch.dict(ctx,{'npm_delete':lambda data:(_ for _ in ()).throw(OSError('fixture outage'))}):
  failed=commit(p);assert not failed['ok'];assert writes==['ddns'];assert dns and route
 assert len(inspect()['entries'])==2
 recovered=commit(preview(inspect(),all=True));assert recovered['ok'];assert writes==['ddns','npm','dns'];assert not dns and not route
 # Disable/re-enable only the route, leaving DNS/tracking alone.
 route.update(id=7,domain_names=[name],modified_on='two',enabled=True);writes.clear()
 i=inspect();keys=[r['key'] for r in i['entries'] if r['module']=='npm'];assert commit(preview(i,'disable',keys))['ok'];assert writes==['disable'] and route['enabled'] is False
 i=inspect();keys=[r['key'] for r in i['entries'] if r['module']=='npm'];assert commit(preview(i,'enable',keys))['ok'];assert writes==['disable','enable']
 route['domain_names']=[name,'shared.example.com'];i=inspect();assert i['entries'][0]['removable'] is False;rejects(lambda:preview(i,all=True))
 with patch.object(dns_records,'inventory',side_effect=OSError('unavailable')):
  i=inspect();assert i['errors'];rejects(lambda:preview(i,all=True))
 rejects(lambda:life.inspect(ctx,{'name':'dc.ad.example.test'}))
print('PASS: exact-name inspection, complete-scope removal, dependency acknowledgement, DDNS ordering, stale/one-use plans, isolated route disable/enable, shared-route protection and unavailable-inventory refusal.')
