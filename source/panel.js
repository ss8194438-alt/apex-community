const co=lab.company;
const notice=text=>{$('notice').textContent=text};
function run(fn){
 try{fn();scheduleAuto();notice('Updated in this session. Save a checkpoint to retain evidence.')}
 catch{notice('Blocked. Check the plan, assigned scope, worker status and free slot.')}
 render();
}
function node(parent,type,text,style=''){
 const el=document.createElement(type);el.textContent=text;el.className=style;parent.append(el);return el;
}
function button(parent,text,fn){
 const b=node(parent,'button',text);b.onclick=()=>run(fn);return b;
}
function options(id,pairs){
 const box=$(id),prev=box.value;
 box.replaceChildren();
 for(const [v,label] of pairs){const o=node(box,'option',label);o.value=String(v)}
 if(pairs.some(([k])=>String(k)===prev))box.value=prev;
}
const sections={structure:'Company map',companies:'Company & chart',teams:'Team builder',executive:'Executive brief',specialists:'Specialists & runtime',workflow:'Project approvals',cases:'Follow-up & billing',library:'Documents',samples:'Practice answers',history:'Work history'};
function show(id){
 for(const key of Object.keys(sections)){
   $(key).hidden=id!==key;
   $('nav'+key).className=key===id?'primary':'';
 }
}
for(const [key,label] of Object.entries(sections)){
 const b=node($('tabs'),'button',label);b.id='nav'+key;b.onclick=()=>{show(key);render()};
}
const groups=[
 ['कंपनी और क्लाइंट',[0,13,12]],['सुरक्षा और समीक्षा',[1,2,3]],
 ['निगरानी और खतरे',[5,6,7]],['सबूत और इंफ्रास्ट्रक्चर',[8,9,17]],
 ['सॉफ्टवेयर और AI',[4,10,11]],['गुणवत्ता और कारोबार',[14,15,16]]
];
for(const [category,ids] of groups){
 const box=node($('orgtree'),'article','');
 node(box,'h3',category);
 for(const d of ids){
   const [name,output,limit,review]=catalog[d];
   const row=node(box,'details','');
   node(row,'summary',name);
   node(row,'p',output+' · '+limit);
   node(row,'p','Review · '+review);
   node(row,'button','Open department controls').onclick=()=>{
     $('dept').value=String(d);
     render();
     $('dept').focus({preventScroll:true});
     $('dept').scrollIntoView({block:'center'});
   };
 }
}
show('companies');
for(const row of /*RESULTS*/){
 const el=node($('drafts'),'article','');
 node(el,'h3',row.task+' · '+row.elapsed+' s');
 const verdict=sampleVerdict(row);
 node(el,'strong',verdict);
 node(el,'p',row.answer);
 const detail=node(el,'details','');node(detail,'summary','Original task');node(detail,'p',row.prompt);
}
options('kind',templates.map((x,i)=>[i,x[0]]));
options('extra',catalog.map((x,i)=>[i,x[0]]));$('extra').value='14';
$('propose').onclick=()=>run(()=>co.propose(lab.apex,$('org').value,$('goal').value,+$('kind').value,+$('extra').value,$('unit').value));
$('plan').onclick=()=>run(()=>co.plan(lab.apex,+$('approved').value,choice()[0],$('purpose').value));
$('filter').oninput=()=>refreshStudio();
function rosterLine(parent,t,d,v){
 const p=v.specialists.find(x=>x.id===t+'/'+d),active=svc.inScope(t,d);
 const el=node(parent,'div','','row');
 node(el,'h3',catalog[d][0]+' / '+t);
 node(el,'p',catalog[d][1]+' worker · '+(active?'scope approved':'scope missing')+' · '+(p?.health||'not initialized'));
 node(el,'small','Assigned output only · '+(p?.completed||0)+' verified · Load '+(p?.load||0)+' / 1');
 const tools=node(el,'div','','tools');
 const registered=svc.overview(own).roster.some(r=>r.id===t+'/'+d);
 if(!svc.permitted(t,d)||lab.snapshot().seats[d]!=='enabled'){node(tools,'small','Disabled by policy');return}
 else if(!registered)button(tools,'Register',()=>svc.register(own,t,d));
 else if(!active)button(tools,'Approve 5 min scope',()=>svc.authorize(own,t,d,{contract:'DEMO-'+t,mandate:'ALLOW-'+t+'/'+d,supervisor:'fixture-reviewer',privacy:'synthetic-only',scope:catalog[d][1],expires:Date.now()+300000}));
 else if(!p||p.health!=='ready'||v.models[p.config-1].context!==+$('model').value)button(tools,'Approve runtime · '+$('model').value,()=>co.configure(own,t,d,+$('model').value));
 if(p&&!p.terminated)for(const op of ['suspend','terminate'])button(tools,op,()=>co.runtime(own,p.id,op));
}
$('model').onchange=()=>refreshStudio();
refreshStudio=()=>{
 const v=co.view(own),p=v.project,brief=co.briefing(own);
 $('priority').textContent=brief.next+(brief.gaps.length&&['active','proposed','suspended'].includes(p?.status)?' · Missing scope or runtime for '+brief.gaps.join(', '):'');
 const inbox=$('messages'),stats=$('departments');inbox.replaceChildren();stats.replaceChildren();
 for(const m of brief.messages.slice().reverse()){
   const line=node(inbox,'div',m.project+' / '+m.tenant+' / '+catalog[m.department][0]+' #'+m.job+' · '+m.status+(m.closed?' · closed':''),'row');
   if(!m.closed&&m.status==='waiting')button(line,'Simulate manager acknowledgement',()=>co.route(lab.agents[m.tenant][m.department].manager,m.tenant,m.job,'acknowledge'));
 }
 for(const d of brief.departments){
   const el=node(stats,'article',d.name+' · '+(brief.stopped?'stopped':d.status));
   node(el,'p',d.output);
   node(el,'small','Pending '+d.pending+' · Assigned '+d.assigned+' · Review '+d.review+' · Escalated '+d.escalated+' · Verified '+d.verified);
 }
 options('approved',v.profiles.filter(c=>c.status==='approved').map(c=>[c.id,c.name]));
 const book=$('portfolio');book.replaceChildren();
 for(const item of [...v.portfolio,...(p?[p]:[])].reverse()){
   const entry=node(book,'details','');
   node(entry,'summary',item.id+' · '+item.title+' · '+item.tenant+' · '+item.status);
   node(entry,'pre',JSON.stringify(item.report||item.stages,null,2));
 }
 const list=$('caseList');list.replaceChildren();
 const finished=[p,...v.portfolio].filter(x=>x?.caseFile);
 if(!finished.length)node(list,'p','Complete a project to review its findings.');
 for(const x of finished){
   const f=x.caseFile,box=node(list,'article','');
   node(box,'h3',x.id+' · '+x.tenant+' · '+x.title);
   const act=(a,op,i,ref,value)=>co.followUp(a,x.tenant,x.id,op,i,ref,value,f.invoice);
   f.items.forEach((r,i)=>{
     node(box,'p','#'+r.job+' · '+r.control+' · '+r.state+' · '+r.next);
     if(r.evidence)node(box,'small',r.evidence);
     if(r.state==='open')button(box,'Submit sample evidence',()=>act(lab.agents[x.tenant][r.department].manager,'submit',i));
     if(r.state==='review'){
       button(box,'Accept sample',()=>act(lab.reviewer,'accept',i));
       button(box,'Return for revision',()=>act(lab.reviewer,'return',i));
     }
   });
   if(f.billable&&!f.items.length&&!f.cleanReview)
     button(box,'Confirm clean assessment',()=>act(lab.reviewer,'confirmClean'));
   else if(!f.released&&f.items.every(r=>r.state==='reviewed'))button(box,'Approve internal report',()=>act(own,'release'));
   if(!f.billable)node(box,'p','Planning exercise only · no assessment or billing');
   if(f.billable&&f.released&&!f.quote)button(box,'Draft sample quote',()=>act(lab.apex,'quote'));
   if(f.quote){
     node(box,'p','Quote ₹'+(f.quote/100).toFixed(2)+(f.invoice?' · '+f.invoice+' · Due ₹'+(f.due/100).toFixed(2):' · awaiting owner'));
     for(const a of f.receipts)node(box,'small',a.ref+' · ₹'+(a.paise/100).toFixed(2)+' ');
     if(!f.invoice||f.due){
       const ref=node(box,'input','');ref.placeholder='Unique ref e.g. D520';
       ref.value='D'+(700000+Number(x.id.slice(1))*1000+(f.invoice?1+f.receipts.length:0));
       if(!f.invoice)button(box,'Approve sample invoice',()=>act(own,'invoice',null,ref.value));
       else{
         const confirmRef=node(box,'input','');confirmRef.placeholder='Type invoice reference to confirm';
         confirmRef.autocomplete='off';confirmRef.className='confirmInvoice';
         const amt=node(box,'input','');amt.placeholder='Amount in rupees';amt.value=(f.due/100).toFixed(2);
         button(box,'Record sample receipt',()=>{
           if(!/^\d{1,7}(\.\d{1,2})?$/.test(amt.value))throw Error('Invalid amount');
           const [a,b='']=amt.value.split('.');
           co.followUp(own,x.tenant,x.id,'received',null,ref.value,Number(a)*100+Number(b.padEnd(2,'0')),confirmRef.value.trim());
         });
       }
     }
   }
 }
 const plans=$('plans');plans.replaceChildren();
 for(const c of v.profiles.slice().reverse()){
   node(plans,'h3',c.name+' · '+c.status);
   node(plans,'p',c.objective+' · '+templates[c.type][0]+' · '+c.roles+' simulated roles · 1 shared slot');
   node(plans,'small','Founder → APEX → Managers → Workers · '+c.policy);
   if(c.teamLabel)node(plans,'p','Proposed unit only · '+c.teamLabel);
   const chart=node(plans,'div','','flow');
   for(const d of c.departments){
     const col=node(chart,'article',catalog[d][0]);node(col,'p',catalog[d][1]);node(col,'small',catalog[d][3]);
   }
   const draft=restored.get(c.id);
   if(draft){
     node(plans,'p','Recovered request · '+draft.tenant+' · '+draft.title+' · fresh approvals required');
     if(c.status==='approved')button(plans,'Propose fresh project',()=>{
       co.plan(lab.apex,c.id,draft.tenant,draft.title);
       $('client').value=draft.tenant;restored.delete(c.id);show('teams');
     });
   }
   if(c.status==='proposed')for(const ok of [true,false])button(plans,ok?'Approve plan':'Reject',()=>co.decide(own,c.id,ok));
 }
 const team=$('team'),g=$('graph'),roster=$('roster');for(const el of [team,g,roster])el.replaceChildren();
 node(roster,'p','Human owner · Independent reviewer · Qualified appointments pending. Local fixture only, 1 slot, 128 MiB planning limit. Client '+choice()[0]);
 catalog.forEach((r,d)=>{if(r.join(' ').toLowerCase().includes($('filter').value.toLowerCase()))rosterLine(roster,choice()[0],d,v)});
 if(p){
   for(const host of [team,g]){
     node(host,'h3',p.id+' / '+p.title+' · '+p.status);
     node(host,'small',p.tenant+' · One project at a time · independent review after each draft');
   }
   if(!['completed','dissolved'].includes(p.status))for(const s of p.stages)rosterLine(team,p.tenant,s.dept,v);
   if(p.status==='suspended'&&p.escalation){
     node(team,'p','Escalation #'+p.escalation.job+' · cancelled. Close before proposing a fresh assignment.');
     button(team,'Close escalation',()=>co.closeEscalation(own,p.id,p.escalation.job));
   }
   if(!p.escalation&&['proposed','suspended'].includes(p.status))button(team,'Approve team and objective',()=>{co.start(own);show('workflow')});
   if(p.status==='active')button(team,'Suspend team',()=>co.hold(own,false));
   if(!['completed','dissolved'].includes(p.status))button(team,'Dissolve team',()=>co.hold(own,true));
   const flow=node(g,'div','','flow');
   p.stages.forEach((s,i)=>{
     const col=node(flow,'article','Step '+(i+1)+' · '+s.status);
     node(col,'h3',s.artifact);node(col,'p',catalog[s.dept][0]);
     node(col,'small',i?'Requires verified step '+i:'Owner checkpoint');
     if(s.job)node(col,'p','Task #'+s.job);
     if(p.status!=='active')return;
     const a=lab.agents[p.tenant][s.dept];
     if(s.status==='assigned'&&!brief.messages.some(m=>m.job===s.job)){
       button(col,'Request manager review',()=>{co.route(a.worker,p.tenant,s.job,'request-review');show('executive')});
     }
     const actions={ready:[['Queue',lab.apex,'queue']],pending:[['Approve',own,'approve'],['Reject',own,'reject']],approved:[['Assign manager’s worker',a.manager,'assign']],assigned:[['Simulate draft',a.worker,'draft'],['Escalate',a.worker,'escalate']],review:[['Simulate reviewer sign-off',lab.reviewer,'verify']]};
     for(const [label,key,op] of actions[s.status]||[])button(col,label,()=>co.progress(key,op));
   });
   if(p.report){
     const report=JSON.stringify(p.report,null,2);
     node(g,'button','Download project report').onclick=()=>{
       const a=document.createElement('a');
       a.href=URL.createObjectURL(new Blob(['APEX fictional exercise only\n',report],{type:'text/plain'}));
       a.download='APEX-lab-report.txt';a.click();window.setTimeout(()=>URL.revokeObjectURL(a.href),1000);
     };
     node(g,'pre',report);
   }
 }else node(g,'p','Approve a company, then propose a team and project.');
 $('events').textContent=v.events.slice(-30).reverse().map(x=>x.seq+' · '+x.action+' · '+x.subject).join('\n');
 $('sources').textContent=svc.overview(own).cards.filter(c=>c.hash).map(c=>c.source+' · '+c.status+' · '+c.hash).join('\n');
};
$('importer').onclick=async()=>{
 try{
   const file=$('doc').files[0];if(!file||file.size>4096)throw Error();
   await svc.ingest(own,await file.text());
   const cards=svc.overview(own).cards;
   options('topic',cards.map(c=>[c.id,c.name+' '+c.id]));$('topic').value=cards.at(-1).id;
   notice('Staged for review under Defensive knowledge.');render();
 }catch{notice('Blocked. Check the approved sample, version order and duplicate status.')}
};
const restored=new Map();
let storage,automatic,timer,serial=Promise.resolve();
function scheduleAuto(){
 if(!automatic||!window.setTimeout)return;
 window.clearTimeout(timer);
 $('autos').textContent='Project snapshot pending. Keep this tab open.';
 timer=window.setTimeout(flushAuto,400);
}
function flushAuto(){
 window.clearTimeout(timer);
 serial=serial.then(async()=>{
   await automatic.save(lab);
   await loadHistory(automatic,'autoHistory');
   $('autos').textContent='Project snapshot saved locally. Recovery requires a new approval.';
 }).catch(()=>{$('autos').textContent='Automatic save failed. Keep this tab open and save manually.'});
 return serial;
}
async function loadHistory(source=storage,id='archives'){
 const list=$(id);list.replaceChildren();
 const rows=await source.read();
 for(const row of rows){
   const el=node(list,'details','');
   node(el,'summary','Revision '+row.revision+' · '+row.saved);
   node(el,'pre',JSON.stringify(row.work.project,null,2));
   if(Array.isArray(row.work.portfolio))for(const item of row.work.portfolio.slice(-60)){
     node(el,'pre',JSON.stringify(item,null,2));
   }
   button(el,'Propose from checkpoint',()=>{
     if(row.work.project){
       const draft=source.proposal(lab,own,row);
       restored.set(draft.company,draft);
     }else source.recover(lab,own,row);
     show('companies');
   });
 }
}
try{
 storage=archives(window.localStorage);
 automatic=archives(window.localStorage,true);
 loadHistory(automatic,'autoHistory').catch(()=>{$('autos').textContent='Invalid automatic snapshot. Check manual saves.'});
 if(storage.stopped()){lab.stop(own);notice('Stopped in this browser. Review saved evidence only.')}
 loadHistory().catch(()=>notice('Invalid archive. No plans loaded.'));
}catch{notice('Browser storage unavailable. Session only.')}
$('save').onclick=async()=>{
 try{const n=await storage.save(lab);await loadHistory();notice('Saved local revision '+n)}
 catch{notice('Checkpoint failed. Keep this page open and inspect storage.')}
};
if(typeof window.addEventListener==='function'){
 window.addEventListener('storage',event=>{
   if(event.key==='aegis-v4-halt'&&event.newValue!==null){
     lab.stop(own);notice('Emergency stop received from another tab.');render();
   }
 });
}
$('halt').onclick=()=>{
 lab.stop(own);
 try{storage.halt();notice('Stopped. No restart from this desk.')}catch{notice('Session stopped. Browser could not persist stop.')}
 render();
};
