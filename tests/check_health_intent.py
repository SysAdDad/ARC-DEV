"""Unused modules must not create failures for local-only records."""
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import monitoring as m
ctx={'pi_records':lambda:[{'id':'pi1','url':'http://192.0.2.1'}]}
item={'name':'dc.ad.example.test','category':'dns-only','dns':[{'target':'pi1','local':True,'type':'A','value':'192.0.2.10','label':'Local DNS'}]}
with patch.object(m,'dns_query',return_value=['192.0.2.10']):
 checks=m.check_one(ctx,item,{'error':'updater unavailable','rows':[]});assert m.overall(checks)=='pass';assert next(c for c in checks if c['kind']=='ddns')['status']=='unused';assert not any(c['kind']=='public-dns' for c in checks)
 checks=m.check_one(ctx,{**item,'ddns_expected':True},{'error':'updater unavailable','rows':[]});assert m.overall(checks)=='unknown'
 proxy={'enabled':False,'online':True,'host':'192.0.2.10','port':80,'scheme':'http','tls':False}
 with patch.object(m,'probe_web',side_effect=AssertionError('Disabled route should not be probed')),patch.object(m,'probe_backend',side_effect=AssertionError('Disabled route should not be probed')):
  checks=m.check_one(ctx,{**item,'category':'service','proxy':proxy,'proxy_expected':False},{'rows':[]});assert m.overall(checks)=='pass'
 with patch.object(m,'probe_web',return_value=[]),patch.object(m,'probe_backend',return_value=[]):
  checks=m.check_one(ctx,{**item,'category':'service','proxy':proxy,'proxy_expected':True},{'rows':[]});assert m.overall(checks)=='fail'
print('PASS: local-only AD DNS healthy despite unavailable unused DDNS; required DDNS stays unknown; intentional disabled proxy unused, expected-running disabled proxy fails.')
