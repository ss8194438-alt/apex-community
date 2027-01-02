'use strict';
const templates=Object.freeze([
 ['Defensive cybersecurity',1,14],['Software development',4,14],
 ['AI research',10,11],['Digital media',11,13],['Professional services',13,14]
].map(Object.freeze));

function enterprise(ctx){
 const {catalog,agents,owner,apex,reviewer,services,request,step,snapshot,stopJob,audit,requireOK,token}=ctx;
 const portfolio=[];
 const profiles=[],people=new Map(),events=[],models=[];
 let project=null;
 const copy=x=>JSON.parse(JSON.stringify(x));
 const validName=s=>typeof s==='string'&&/^[\p{L}\p{M}\d .,()-]{3,85}$/u.test(s)&&s.trim().length>=3;
 function check(actor,needed,condition){
   requireOK(actor===needed&&!snapshot().stopped&&condition);
 }
 function record(action,subject){
   const event={seq:events.length+1,at:Date.now(),action,subject};
   events.push(event);audit(action,event.seq,'V4');
 }
 function propose(actor,name,objective,type,extra,teamLabel=''){
   check(actor,apex,validName(name)&&validName(objective)&&Number.isInteger(type)&&!!templates[type]&&
     Number.isInteger(extra)&&!!catalog[extra]&&(teamLabel===''||validName(teamLabel))&&profiles.length<24);
   const departments=[...new Set([...templates[type].slice(1),extra])];
   const id=profiles.length+1;
   profiles.push({id,name,objective,type,departments,teamLabel,policy:'Offline drafts / separate review',
     status:'proposed',slots:1,roles:departments.length*2});
   record('Company proposed',id);return id;
 }
 function decide(actor,id,approve){
   const c=profiles.find(x=>x.id===id);
   check(actor,owner,c?.status==='proposed'&&typeof approve==='boolean');
   c.status=approve?'approved':'rejected';record('Company '+c.status,id);
 }
 function configure(actor,t,d,context){
   const row=services.overview(owner).roster.find(x=>x.tenant===t&&x.department===d);
   check(actor,owner,row?.active&&[512,1024,2048].includes(context)&&models.length<120&&
     !people.get(row.id)?.terminated&&!busy(row.id));
   const config={version:models.length+1,model:'local-fixture-v1',context,cpuSlots:1,ramMiB:128,id:row.id};
   ctx.pauseRuntime(t,d,false);
   models.push(config);
   people.set(row.id,{...row,config:config.version,health:'ready',terminated:false,
      completed:people.get(row.id)?.completed||0});
   record('Runtime initialized',row.id);
 }
 function busy(id){return project?.status==='active'&&project.members.includes(id)}
 function runtime(actor,id,op){
   const person=people.get(id);
   requireOK(actor===owner&&person&&!person.terminated&&['suspend','terminate'].includes(op));
   if(busy(id))hold(actor,false);
   ctx.pauseRuntime(person.tenant,person.department,true);
   person.health=op==='terminate'?'terminated':'suspended';person.terminated=op==='terminate';
   if(person.terminated&&services.permitted(person.tenant,person.department))
     services.revoke(owner,person.tenant,person.department);
   record('Runtime '+person.health,id);
 }
 function ready(p){
   return p.members.every(id=>{
     const a=people.get(id);
     return a?.health==='ready'&&services.inScope(a.tenant,a.department)&&a.tenant===p.tenant;
   });
 }
 function plan(actor,id,tenant,title){
   const c=profiles.find(x=>x.id===id);
   check(actor,apex,c?.status==='approved'&&validName(title)&&['store-a','gym-b','school-c'].includes(tenant)&&
    portfolio.length<60&&(!project||['completed','dissolved'].includes(project.status)));
   if(project)portfolio.push(copy(project));
   const members=c.departments.map(d=>tenant+'/'+d);
   project={id:'P'+(events.length+1),company:id,tenant,title,status:'proposed',members,
     stages:c.departments.map((d,i)=>({dept:d,artifact:catalog[d][1],depends:i?i:null,status:'blocked',job:null})),
     report:null};
   record('Team and project proposed',project.id);
 }
 function start(actor){
   check(actor,owner,project&&['proposed','suspended'].includes(project.status)&&!project.escalation&&ready(project));
   project.status='active';project.stages.find(x=>x.status!=='verified').status='ready';
   record('Team approved',project.id);
 }
 function hold(actor,dissolve){
   requireOK(actor===owner&&project&&!['completed','dissolved'].includes(project.status)&&typeof dissolve==='boolean');
   for(const s of project.stages)if(s.status!=='verified'){
     if(s.job)stopJob(s.job);
     s.job=null;delete s.draft;s.status='blocked';
   }
   project.status=dissolve?'dissolved':'suspended';record('Team '+project.status,project.id);
 }
 function sync(){
   const state=snapshot();
   if(project?.status==='active'&&(!ready(project)||project.stages.some(s=>s.job&&
      ['expired','revoked','rejected'].includes(state.jobs[s.job-1].status)))){
     hold(owner,false);record('Interrupted scope or cancellation',project.id);
   }
 }
 function progress(actor,op){
   sync();
   requireOK(project?.status==='active'&&ready(project));
   const i=project.stages.findIndex(x=>x.status!=='verified'),s=project.stages[i];
   const t=project.tenant,d=s.dept,a=agents[t][d];
   requireOK(i===0||project.stages[i-1].status==='verified');
   if(op==='queue'){
     check(actor,apex,s.status==='ready');
     s.job=request(actor,d,t,s.artifact,true,token);s.status='pending';
   }else{
     requireOK(s.job&&['approve','reject','assign','draft','verify','escalate'].includes(op));
     const findings=op==='draft'&&d===1 ? services.assess(actor,t,s.job) : null;
     step(actor,s.job,t,op,token);
     if(op==='draft'){
       const previous=project.stages[i-1];
       const evidence=previous?.draft?.findings||[];
       const summary=findings ? findings.filter(x=>!x.passed).length+' of '+findings.length+' sample controls need review'
         : d===14&&evidence.length ? 'Review of job '+previous.job+' • '+evidence.filter(x=>!x.passed).length+' open sample findings'
         : 'Planning checklist only. No assessment performed. Review '+s.artifact+' for '+project.title;
       s.draft={summary,kind:findings?'fixture assessment':d===14&&evidence.length?'fixture review':'planning only',findings,reference:catalog[d][3],boundary:catalog[d][2]};
     }
     s.status=snapshot().jobs[s.job-1].status;
     if(s.status==='verified'){
       people.get(t+'/'+d).completed++;
       s.evidence={job:s.job,modelRevision:people.get(t+'/'+d).config,review:'fixture reviewer',time:Date.now()};
       if(project.stages[i+1])project.stages[i+1].status='ready';
       else{
         project.status='completed';
         project.report=project.stages.map(x=>({artifact:x.artifact,...x.draft,...x.evidence,source:'Sample '+t}));
         project.caseFile={billable:project.report.some(x=>x.kind==='fixture assessment'&&x.findings.length>0),items:project.report.flatMap((x,i)=>(x.findings||[]).filter(k=>!k.passed)
           .map(k=>({...k,job:x.job,department:project.stages[i].dept,state:'open',attempt:0}))),
           released:false,history:[],quote:null,invoice:null,receipts:[],due:0};
       }
     }
     if(op==='escalate')project.escalation={job:s.job,department:d};
     if(op==='escalate'||op==='reject')hold(owner,false);
   }
   record(op,project.id+' / '+(i+1));
 }
 // Volatile signals only. No message text, user-selected routes or executable content.
 const signals=new Map();
 function route(actor,tenant,job,op){
   sync();
   const state=snapshot(),j=state.jobs[jobIndex(job)];
   requireOK(!state.stopped&&project?.status==='active'&&project.tenant===tenant&&
     j?.managed&&j.scoped&&j.tenant===tenant&&j.status==='assigned'&&
     project.stages.some(x=>x.job===job&&x.status==='assigned'&&x.dept===j.dept)&&
     ready(project)&&services.inScope(tenant,j.dept));
   const pair=agents[tenant][j.dept],prior=signals.get(job);
   const send=actor===pair.worker&&op==='request-review'&&!prior;
   const ack=actor===pair.manager&&op==='acknowledge'&&prior?.status==='waiting';
   requireOK(send||ack,job);
   const next={tenant,job,department:j.dept,project:project.id,status:send?'waiting':'acknowledged'};
   signals.set(job,next);
   record(send?'Worker requested manager review':'Manager acknowledged request',project.id+' / '+tenant+' / job '+job);
   return copy(next);
 }
 function jobIndex(id){return Number.isSafeInteger(id)&&id>0?id-1:-1}
 function closeEscalation(actor,projectId,job){
   check(actor,owner,project?.status==='suspended'&&project.id===projectId&&
     !!project.escalation&&project.escalation.job===job);
   record('Owner closed escalation',project.id+' / job '+job);
   delete project.escalation;
 }
 function briefing(actor){
   requireOK(actor===owner||actor===apex);
   sync();
   const state=snapshot();
   const departments=catalog.map(([name,output],d)=>{
     const jobs=state.jobs.filter(j=>j.dept===d);
     const count=status=>jobs.filter(j=>j.status===status).length;
     return {name,output,status:state.seats[d],pending:count('pending'),assigned:count('assigned'),
       review:count('review'),escalated:count('escalated'),verified:count('verified')};
   });
   const messages=Array.from(signals.values(),m=>({...m,
      closed:state.jobs[m.job-1]?.status!=='assigned'||project?.id!==m.project||project.status!=='active'}));
   const gaps=(project?.members||[]).filter(id=>{
     const p=people.get(id);
     return !p||p.health!=='ready'||!services.inScope(p.tenant,p.department);
   });
   const next=state.stopped?'Stopped':(project?.status==='suspended'&&project.escalation||departments.some(d=>d.escalated))?'Review escalations':
      messages.some(m=>!m.closed&&m.status==='waiting')?'Manager review requested':
      departments.some(d=>d.pending)?'Owner decision pending':
      departments.some(d=>d.review)?'Reviewer decision pending':
      gaps.length&&['proposed','suspended','active'].includes(project?.status)?'Check staffing and scope':
      project?.status||'No current project';
   return copy({departments,messages,next,gaps,stopped:state.stopped});
 }
 function followUp(actor,t,id,op,index,ref,amount,invoiceRef){
   const p=[project,...portfolio].find(x=>x?.id===id&&x.tenant===t);
   requireOK(p?.status==='completed'&&!snapshot().stopped&&(op==='received'||ready(p)));
   const f=p.caseFile,r=f.items[index];
   if(['submit','accept','return'].includes(op)){
     requireOK(Number.isInteger(index)&&r&&!f.released);
     if(op==='submit'){
       check(actor,agents[t][r.department].manager,r.state==='open');
       r.attempt++;r.state='review';
       r.evidence='Fixture follow-up '+id+'/'+r.job+'/'+r.attempt+' • '+r.next;
     }else{
       check(actor,reviewer,r.state==='review'&&r.evidence);
       r.state=op==='accept'?'reviewed':'open';
     }
     f.history.push({job:r.job,attempt:r.attempt,op,time:Date.now()});
   }else if(op==='confirmClean'){
     check(actor,reviewer,f.billable&&!f.items.length&&!f.cleanReview&&!f.released);
     f.cleanReview=true;
     f.history.push({op,time:Date.now()});
   }else if(op==='release'){
     check(actor,owner,!f.released&&(!f.billable||f.items.length>0||f.cleanReview)&&f.items.every(x=>x.state==='reviewed'));
     f.released=true;
   }else if(op==='quote'){
     check(actor,apex,f.billable&&f.released&&!f.quote);
     f.quote=p.stages.length*10000;
   }else{
     check(actor,owner,f.released&&f.quote&&['invoice','received'].includes(op));
     requireOK(op==='invoice'?!f.invoice:!!f.invoice&&invoiceRef===f.invoice);
     const value=op==='invoice'?f.quote:amount;
     services.entry(actor,t,ref,op,value,id,token,op==='invoice'?ref:invoiceRef);
     if(op==='invoice')f.invoice=ref;
     else f.receipts.push({ref,invoiceRef,paise:value});
     f.due=services.balance(owner,t,id).due;
   }
   record('case '+op,id);
 }
 function view(actor){
   requireOK(actor===owner);sync();
   const specialists=Array.from(people.values(),p=>({...p,active:p.health==='ready'&&services.inScope(p.tenant,p.department),
     load:busy(p.id)?1:0,knowledge:catalog[p.department][0]}));
   return copy({profiles,project,portfolio,specialists,models,events,signals:[...signals.values()]});
 }
 return Object.freeze({followUp,propose,decide,configure,runtime,plan,start,hold,progress,view,briefing,route,closeEscalation});
}
if(typeof module!=='undefined')module.exports={enterprise,templates};
