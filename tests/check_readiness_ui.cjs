const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
(async()=>{
 const root=path.join(__dirname,'..'),source=fs.readFileSync(path.join(root,'dashboard.js'),'utf8');
 const start=source.indexOf(' async function save('),end=source.indexOf('\n',start+1);let writes=0,prompts=0;
 const ctx={confirmPassword:async(...args)=>{assert.equal(args.length,0);prompts++;return null;},request:async()=>writes++};vm.createContext(ctx);vm.runInContext(source.slice(start,end),ctx);await assert.rejects(ctx.save('/monitor-settings',{}),/cancelled/);assert.equal(writes,0);assert.equal(prompts,1);
 assert(source.includes("id==='smtp-test'?request(path,smtpBody()):save(path,smtpBody())"));
 assert(source.includes("const editable=!r.missing"));assert(source.includes('...(editable?'));
 const life=fs.readFileSync(path.join(root,'service-lifecycle.js'),'utf8');assert(life.includes("function showEntries(){$('lifecycle-action').value='delete'"));
 const ui=fs.readFileSync(path.join(root,'management-ui.js'),'utf8');for(const ids of ["['cancel','apply']","['record-preview','record-cancel','record-commit']","['npm-route-lifecycle','npm-route-cancel','npm-route-save']"] )assert(ui.includes(ids));
 assert(fs.readFileSync(path.join(root,'.dockerignore'),'utf8').includes('!management-ui.js'));
 const html=fs.readFileSync(path.join(root,'index.html'),'utf8');assert(html.indexOf('/module-workspace.js')>html.indexOf('/dashboard.js'));assert(source.includes('if(row.missing)return details(row.name)'));
 console.log('PASS: confirmation cancel prevents writes; SMTP test bypasses save; missing edits suppressed; lifecycle action reset; consistent action order.');
})().catch(e=>{console.error(e);process.exit(1)});
