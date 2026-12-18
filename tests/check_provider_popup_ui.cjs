// Exercise the real provider handlers offline; no live provider or credentials are used.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
(async()=>{
 const nodes=new Map();
 class Node{
  constructor(tag='div'){this.tagName=tag.toUpperCase();this.children=[];this.options=[];this.value='';this.disabled=false;this.open=false;this.listeners={};this.dataset={};}
  set id(v){this._id=v;nodes.set(v,this);}get id(){return this._id;}
  append(...items){this.children.push(...items);if(this.tagName==='SELECT'){this.options=this.children;this.value=this.options[0]?.value||'';}}
  replaceChildren(...items){this.children=[];this.append(...items);}
  setAttribute(){}before(){}reset(){}showModal(){this.open=true;}close(){this.open=false;}
  addEventListener(name,fn){this.listeners[name]=fn;}
  querySelector(selector){if(selector==='summary')return this.summary??=new Node('summary');return null;}
  querySelectorAll(){return [];}
 }
 const get=id=>{if(!nodes.has(id)){const n=new Node();n.id=id;}return nodes.get(id);};
 let writes=0,previewBody,confirmationCancel=false,releasePreview,holdPreview=false,previewCalls=0;
 const row={name:'service.example.test',type:'TXT',value:'"before"',editable:true,ttl:3600};
 const ctx={console,document:{getElementById:get,createElement:t=>new Node(t),body:new Node('body'),head:new Node('head')},window:{},inventory:{live_write:true,require_password:true},Option:class extends Node{constructor(text,value){super('option');this.textContent=text;this.value=value;}},confirmPassword:async()=>confirmationCancel?null:'fixture-admin',connectionResult(){},confirm:()=>true,fetch:async(url,opts)=>{
  let d;
  if(url.startsWith('/provider-inventory'))d={connection:{id:'fixture',name:'Fixture deSEC',provider:'desec'},rows:[row]};
  else if(url==='/provider-preview'){previewCalls++;previewBody=JSON.parse(opts.body);if(holdPreview)await new Promise(resolve=>releasePreview=resolve);d={plan_id:'fixture-plan',preview:previewBody,notice:'Preview only'};}
  else if(url==='/provider-commit'){const body=JSON.parse(opts.body);assert.equal(body.password,'fixture-admin');assert.equal(body.plan_id,'fixture-plan');writes++;d={message:'Change confirmed'};}
  else throw Error(url);
  return {ok:true,json:async()=>d};
 }};
 const source=fs.readFileSync(path.join(__dirname,'../provider-ui.js'),'utf8');vm.createContext(ctx);vm.runInContext(source.slice(0,source.indexOf('(async()=>{try{providerCatalog=')),ctx);
 get('provider-inventory-connection').value='fixture';await get('provider-refresh').onclick();
 const all=n=>[n,...n.children.filter(x=>x instanceof Node).flatMap(all)];
 const edit=()=>all(get('provider-inventory')).find(n=>n.textContent==='Edit value');
 edit().onclick();const dialog=get('provider-record-dialog');assert(dialog.open);assert.equal(get('provider-change-name').value,row.name);assert.equal(get('provider-change-value').value,row.value);assert.equal(get('provider-commit').textContent,'Save changes');
 get('provider-change-value').value='"discard"';dialog.children[2].onclick();assert(!dialog.open);assert.equal(writes,0);
 edit().onclick();assert.equal(get('provider-change-value').value,row.value);get('provider-change-value').value='"after"';holdPreview=true;const pending=get('provider-change-form').onsubmit({preventDefault(){}});await new Promise(setImmediate);assert.equal(previewCalls,1);dialog.children[0].children[1].onclick();assert(dialog.open);await get('provider-change-form').onsubmit({preventDefault(){}});assert.equal(previewCalls,1);releasePreview();await pending;holdPreview=false;assert.equal(previewBody.change.value,'"after"');assert.equal(writes,0);
 confirmationCancel=true;await get('provider-commit').onclick();assert(dialog.open);assert.equal(writes,0);confirmationCancel=false;await get('provider-commit').onclick();assert(!dialog.open);assert.equal(writes,1);await get('provider-commit').onclick();assert.equal(writes,1);
 edit().onclick();dialog.listeners.cancel({preventDefault(){}});assert(!dialog.open);assert.equal(writes,1);
 console.log('PASS: provider record dialogs prefill exact values, cancel/close/Escape make no writes, pending previews cannot be dismissed/repeated, and save retains administrator confirmation.');
})().catch(e=>{console.error(e);process.exit(1);});
