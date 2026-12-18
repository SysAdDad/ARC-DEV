/* Shared management action placement; existing handlers and forms stay intact. */
(()=>{
 const $=id=>document.getElementById(id);
 const style=document.createElement('style');style.textContent=`.management-actions{display:flex;align-items:center;justify-content:flex-end;gap:10px;flex-wrap:wrap;margin:18px 0 0;padding-top:14px;border-top:1px solid var(--line)}.management-actions button{margin:0!important;min-height:38px}.dialog-heading{display:flex;align-items:center;justify-content:space-between;gap:16px}.dialog-heading h2{margin:0}.action-danger{color:var(--text);border-color:#dc2626!important}.connection-group{margin:18px 0;padding:14px;border:1px solid var(--line);border-radius:10px}.connection-group>summary{font-weight:700;cursor:pointer}.connection-group .toolbar{align-items:end}`;document.head.append(style);
 function actions(ids){const nodes=ids.map($).filter(Boolean);if(!nodes.length)return;const bar=document.createElement('div');bar.className='management-actions';bar.setAttribute('aria-label','Management actions');nodes[0].before(bar);for(const node of nodes)bar.append(node);}
 actions(['cancel','apply']);
 actions(['npm-route-lifecycle','npm-route-cancel','npm-route-save']);
 actions(['internal-host-cancel','internal-host-save']);
 actions(['bulk-edit-close','bulk-edit-save']);
 actions(['proxy-edit-close','proxy-edit-save']);
 actions(['proxy-batch-close','proxy-batch-save']);
 actions(['record-preview','record-cancel','record-commit']);
 actions(['test-connections','save-connections']);
 actions(['lifecycle-preview','lifecycle-all']);
 actions(['npm-disconnect']);
 const npm=$('npm-account-form');if(npm){const bar=npm.querySelector('p');bar.classList.add('management-actions');const test=npm.querySelector('[value=test]'),save=npm.querySelector('[value=save]'),disconnect=$('npm-disconnect');bar.replaceChildren(disconnect,test,save);}
 const connections=$('pi-connections');if(connections){const start=connections.previousElementSibling,stop=$('npm-account-settings'),group=document.createElement('details');group.className='connection-group';group.open=false;const title=document.createElement('summary');title.textContent='Local & public DNS connections · Pi-hole / Cloudflare';group.append(title);start.before(group);let node=start;while(node&&node!==stop){const next=node.nextElementSibling;group.append(node);node=next;}}
 const npmSettings=$('npm-account-settings');if(npmSettings){const group=document.createElement('details');group.className='connection-group';group.append(Object.assign(document.createElement('summary'),{textContent:'Reverse proxy connection · Nginx Proxy Manager'}));npmSettings.before(group);group.append(npmSettings);}
 const setup=$('setup');if(setup){const group=document.createElement('details');group.className='connection-group';group.append(Object.assign(document.createElement('summary'),{textContent:'Import connection settings or DNS records'}));setup.before(group);group.append(setup);}
 const links=document.createElement('div');links.className='toolbar';const b=document.createElement('button');b.type='button';b.textContent='Choose or manage other providers';b.onclick=()=>dispatchEvent(new CustomEvent('arc-open-module',{detail:{id:'provider-setup'}}));links.append(b);const help=document.createElement('p');help.textContent='Choose compatible services independently. Test reads access without saving; saving always requires administrator confirmation.';$('admin-settings').prepend(links,help);
 const danger=()=>{for(const id of ['lifecycle-all','npm-disconnect','delete-selected','public-delete-selected'])$(id)?.classList.add('action-danger');};danger();
})();
