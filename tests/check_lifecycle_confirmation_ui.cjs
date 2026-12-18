const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
(async()=>{
 const source=fs.readFileSync(path.join(__dirname,'../service-lifecycle.js'),'utf8');
 const start=source.indexOf("$('lifecycle-commit').onclick=");const end=source.indexOf(" addEventListener('arc-manage-host'",start);
 for(const approval of [null,{arc_sso:true},'fixture-local-admin']){
  const nodes={},get=id=>nodes[id]??={value:'service.example.test',checked:true,disabled:false,hidden:false};let calls=0,prompted=0;
  const ctx={busy:false,plan:{plan_id:'reviewed',name:'service.example.test',writable:true},state:{},$:get,lock:v=>{ctx.busy=v;},message(){},table(){},refresh:async()=>{},ready(){},confirmPassword:async(...args)=>{assert.equal(args.length,0,'The existing SSO/local confirmation choices must remain available');prompted++;return approval;},request:async(route,body)=>{assert.equal(route,'/service-lifecycle-commit');assert.equal(body.plan_id,'reviewed');assert.equal(body.confirm_name,'service.example.test');assert.equal(body.acknowledge,true);assert.deepEqual(body.password,approval);calls++;return {ok:true,results:[]};}};
  vm.runInNewContext(source.slice(start,end),ctx);await get('lifecycle-commit').onclick();assert.equal(prompted,1);assert.equal(calls,approval===null?0:1);
 }
 console.log('PASS: lifecycle always prompts, supports existing SSO/local approvals, binds the reviewed action, and cancellation makes no write.');
})().catch(e=>{console.error(e);process.exit(1);});
