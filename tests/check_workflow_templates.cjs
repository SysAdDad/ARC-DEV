const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const source=fs.readFileSync(path.join(__dirname,'../service-workflow.js'),'utf8'),nodes={};
const $=id=>nodes[id]??={value:'',checked:false,children:[],replaceChildren(){},querySelectorAll(){return [{value:'pi:one'}];}};
let invalidateCount=0;const events=[];
const c={$,Error,Number,URL,Object,sessionStorage:{setItem(){}},location:{hash:''},CustomEvent:class{constructor(type,options){this.type=type;this.detail=options.detail;}},dispatchEvent:e=>events.push(e),invalidate:()=>invalidateCount++,fields(){},wizardStep:3,busy:false};vm.createContext(c);
vm.runInContext(source.slice(source.indexOf(' function purpose(){'),source.indexOf(' function publicConnection(){')),c);
vm.runInContext(source.slice(source.indexOf(' function wizardSteps(){'),source.indexOf(' function renderWizard(){')),c);
vm.runInContext(source.slice(source.indexOf(' function backend(){'),source.indexOf(' function describe(')),c);
$('service-purpose').value='custom';$('module-access').value='public';$('service-name').value='media.example.test';$('service-backend').value='192.0.2.10';$('service-port').value='8096';$('service-scheme').value='http';$('service-certificate').value='none';$('service-enroll').checked=true;
for(let mask=1;mask<8;mask++){
 ['local','public','proxy'].forEach((r,i)=>$('module-'+r).checked=!!(mask&(1<<i)));
 const data=c.data(),steps=c.wizardSteps();
 assert.equal(data.local_targets.length,mask&1?1:0);
 assert.equal(steps.includes('service-public-step'),!!(mask&2));assert.equal(steps.includes('service-proxy-step'),!!(mask&4));assert.equal(steps.includes('service-local-step'),!!(mask&1));
 assert.equal(steps.includes('service-backend-step'),mask!==2);
 assert.equal(data.ddns,!!(mask&2));
}
$('service-purpose').value='public-web';$('service-include-local').checked=false;assert(!c.wizardSteps().includes('service-local-step'));$('service-include-local').checked=true;assert(c.wizardSteps().includes('service-local-step'));
$('service-purpose').value='local';assert(c.wizardSteps().includes('service-local-step'));assert(!c.wizardSteps().includes('service-public-step'));assert(!c.wizardSteps().includes('service-proxy-step'));
$('service-purpose').value='custom';
$('module-access').value='private';assert(c.privateProxy());$('service-enroll').disabled=true;assert.equal(c.data().ddns,false);
console.log('PASS: single outcome routing, optional local DNS and seven custom wizard/data combinations, skipped modules excluded, DNS-only skips backend, private access and disabled DDNS intent.');
