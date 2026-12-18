const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
(async()=>{
 const source=fs.readFileSync(path.join(__dirname,'../dashboard.js'),'utf8');
 const start=source.indexOf(' async function load(){'),end=source.indexOf('\n',start+1);
 let fail=true,renders=0;const message={textContent:''};const c={$:()=>message,selected:null,editing:false,details(){},render(){renders++;},request:async()=>{if(fail)throw Error('Settings volume needs administrator attention.');return {services:[]};}};
 vm.createContext(c);vm.runInContext(source.slice(start,end),c);
 await c.load();assert(message.textContent.startsWith('✕'));assert.equal(renders,0);
 fail=false;await c.load();assert.equal(message.textContent,'');assert.equal(renders,1);assert.equal(c.data.services.length,0);
 console.log('PASS: actual dashboard refresh shows an error on failure and clears it after a successful retry.');
})().catch(e=>{console.error(e);process.exit(1);});
