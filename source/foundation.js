'use strict';
const MANIFEST=Object.freeze({"5c5b38b33c6a2ad483199f642ce24a32f3f18172b9450170e03214750ca17f3d": {"id": "R01", "version": 1, "source": "backup-v1.txt"}, "953a9ccb5b13ccd6b5d81d19ea7be37df5cbaa36f6779a32447e78b2e8532f57": {"id": "R01", "version": 2, "source": "backup-v2.txt"}});
const topics=[["Web records", 1, "Label the pages that need a caching review before sharing client reports."], ["Sign-in checks", 1, "Confirm who owns each account recovery decision."], ["Access review", 1, "List the team responsible for periodic account review."], ["Device support", 4, "Use fictional device names in support screenshots."], ["API inventory", 4, "Record the owner of every documented response field."], ["Release notes", 4, "Describe the sample change and a reason to undo it."], ["Review evidence", 14, "Keep approval and test dates together."], ["Model feedback", 10, "Label claims that still need a human source."], ["Data handling", 4, "Record which information must stay within the example project."], ["System updates", 17, "Note when the last maintenance window closed."], ["Network records", 1, "List the contact for each approved service boundary."], ["Role changes", 1, "Record a review when a team member changes jobs."], ["Cloud records", 9, "List the owner of each shared test folder."], ["Trust review", 3, "Link public guidance to a review question."], ["Case records", 8, "Use a fictional reference for every training case."], ["Incident notes", 7, "Separate confirmed facts from uncertain observations."], ["Advisory tracking", 3, "Assign a follow-up date to each public notice."], ["Consent review", 12, "Check that each fictional permission has an end date."], ["Dependencies", 4, "Record a source and maintainer for each library."], ["Retention policy", 1, "Identify who reviews expired sample records."]].map(Object.freeze);
Object.freeze(topics);

function foundation(ctx){
 const {owner,reviewer,agents,tenants,catalog,audit,requireOK,live,cancel,jobs,expire}=ctx;
 const roster=new Map(), grants=new Map(), disabled=new Set(), ledger=new Map();
 const cards=topics.map(([name,dept,description],index)=>({
   id:'K'+String(index+1).padStart(2,'0'),name,dept,description,version:1,
   author:'APEX Community',source:'source/foundation.js',license:'Apache-2.0',
   category:catalog[dept][0],purpose:'Defensive checklist',safety:'Plain text only',
   authorization:'Owner approval and assigned worker',status:'quarantined',
   validation:[],updates:['v1 sample created']
 }));
 const index=new Map();
 const key=(t,d)=>t+'/'+d;
 const valid=(t,d)=>tenants.includes(t)&&Number.isInteger(d)&&d>=0&&d<catalog.length;
 const permitted=(t,d)=>valid(t,d)&&!disabled.has(key(t,d));
 const active=(t,d)=>permitted(t,d)&&live(d);
 function register(actor,t,d){
   requireOK(actor===owner&&active(t,d)&&!roster.has(key(t,d)));
   roster.set(key(t,d),Object.freeze({tenant:t,department:d,id:key(t,d),role:catalog[d][1]+' worker'}));
   audit('registered',d+1,'owner / '+t);
 }
 function authorize(actor,t,d,record){
   expire();
   requireOK(actor===owner&&active(t,d)&&roster.has(key(t,d))&&!inScope(t,d));
   const spec=['contract','mandate','supervisor','privacy','scope','expires'];
   requireOK(record&&Object.getPrototypeOf(record)===Object.prototype&&
     Object.keys(record).length===spec.length&&spec.every(k=>Object.getOwnPropertyDescriptor(record,k)?.value!==undefined));
   const {contract,mandate,supervisor,privacy,scope,expires}=record;
   requireOK(contract==='DEMO-'+t&&mandate==='ALLOW-'+key(t,d)&&supervisor==='fixture-reviewer'&&
     privacy==='synthetic-only'&&scope===catalog[d][1]&&Number.isSafeInteger(expires)&&
     expires>Date.now()&&expires<=Date.now()+300000);
   grants.set(key(t,d),Object.freeze({contract,mandate,supervisor,privacy,scope,expires,
     deadline:performance.now()+expires-Date.now()}));
   audit('scope approved',d+1,'owner / '+t);
 }
 function inScope(t,d){
   if(!active(t,d))return false;
   const g=grants.get(key(t,d));
   return !!g&&Date.now()<g.expires&&performance.now()<g.deadline;
 }
 function revoke(actor,t,d){
   requireOK(actor===owner&&valid(t,d)&&!disabled.has(key(t,d)));
   disabled.add(key(t,d));cancel(j=>j.tenant===t&&j.dept===d);
   audit('delegation revoked',d+1,'owner / '+t);
 }
 async function ingest(actor,raw){
   requireOK(actor===owner&&typeof raw==='string'&&raw.length<=4096&&live(1));
   const sha=typeof module==='undefined'?digestV4:require('./storage.js').digestV4;
   const hash=await sha(raw);
   const approved=MANIFEST[hash];
   requireOK(approved&&live(1)&&!cards.some(c=>c.hash===hash));
   const prev=cards.filter(c=>c.series===approved.id);
   requireOK(approved.version===prev.length+1);
   cards.push({dept:1,author:'Local backup fixture',category:catalog[1][0],purpose:'Restore evidence',
     safety:'Pinned plain text',authorization:'Owner approval and assigned worker',id:approved.id+'-'+approved.version,series:approved.id,version:approved.version,
     description:raw.trim(),name:'Backup evidence',hash,license:'Apache-2.0',
     source:approved.source,validation:['Matched pinned fixture and community manifest'],
     updates:[...prev.map(c=>'v'+c.version),'Received v'+approved.version],status:'quarantined'});
   audit('Document staged',cards.length,'owner / knowledge');
 }
 function review(actor,id,action){
   const c=cards.find(x=>x.id===id);
   requireOK(c&&live(c.dept));
   if(actor===reviewer&&action==='check'&&c.status==='quarantined'){
     c.status='checked';c.validation.push('Fixture review of source, use and content');
   }else if(actor===owner&&action==='approve'&&c.status==='checked'){
     if(c.series){
       requireOK(!cards.some(x=>x.series===c.series&&x.version>c.version&&x.status==='active'));
       for(const other of cards)if(other.series===c.series&&other.status==='active')other.status='withdrawn';
     }
     c.status='active';c.validation.push('Simulated owner approval');
     for(const word of (c.name+' '+c.description).toLowerCase().split(/[^a-z0-9]+/)){
       if(!index.has(word))index.set(word,new Set());
       index.get(word).add(c);
     }
   }else if(actor===owner&&action==='withdraw'&&c.status!=='withdrawn')c.status='withdrawn';
   else requireOK(false);
   audit(action,cards.indexOf(c)+1,actor===owner?'owner / knowledge':'reviewer / knowledge');
 }
 function search(actor,t,d,id,term){
   const j=jobs.find(x=>x.id===id);
   requireOK(inScope(t,d)&&actor===agents[t][d].worker&&j&&j.dept===d&&j.tenant===t&&
     j.scoped&&j.status==='assigned'&&performance.now()<j.until&&typeof term==='string'&&/^[a-z0-9]{2,32}$/i.test(term));
   audit('lookup',id,'worker / '+t);
   return [...(index.get(term.toLowerCase())||[])].filter(c=>c.status==='active'&&c.dept===d)
     .map(c=>({id:c.id,version:c.version,text:c.description}));
 }
 function entry(actor,t,ref,type,paise,project=null,key,invoiceRef=null){
   requireOK(project===null||(ctx.projectKey&&key===ctx.projectKey&&['invoice','received'].includes(type)));
   requireOK(actor===owner&&tenants.includes(t)&&live(15)&&permitted(t,15)&&
     typeof ref==='string'&&/^D[0-9]{1,8}$/.test(ref)&&!ledger.has(t+ref)&&
     ['invoice','received','expense','budget'].includes(type)&&Number.isSafeInteger(paise)&&
     paise>0&&paise<=100000000&&ledger.size<500);
   if(project!==null){
     const bill=ledger.get(t+invoiceRef);
     requireOK(type==='invoice'?invoiceRef===ref:
       typeof invoiceRef==='string'&&bill?.type==='invoice'&&bill.project===project&&bill.t===t);
   }
   const totals=balance(actor,t,project);
   requireOK(type!=='received'||totals.due>=paise);
   requireOK(type!=='expense'||totals.remaining>=paise);
   ledger.set(t+ref,{t,type,paise,project,invoiceRef,ref});audit(type,ledger.size,'owner / '+t);
 }
 function balance(actor,t,project){
   requireOK(actor===owner&&tenants.includes(t));
   const b={invoice:0,received:0,expense:0,budget:0};
   for(const r of ledger.values())if(r.t===t&&(project===undefined||r.project===project))b[r.type]+=r.paise;
   return {...b,due:b.invoice-b.received,remaining:b.budget-b.expense};
 }
 function assess(actor,t,id){
   const job=jobs.find(j=>j.id===id);
   requireOK(job&&job.tenant===t&&job.dept===1&&job.scoped&&job.status==='assigned'&&
     inScope(t,1)&&performance.now()<job.until&&actor===agents[t][1].worker);
   const samples={'store-a':[false,true],'gym-b':[true,false],'school-c':[true,true]};
   const checks=[['Change approval recorded','Ask the change owner for a review record.'],
     ['Restore drill documented','Schedule a supervised restore drill.']];
   audit('fixture check',id,'worker / '+t);
   return checks.map(([control,fix],i)=>({control,passed:samples[t][i],next:samples[t][i]?'Retain evidence.':fix}));
 }
 function overview(actor){
   requireOK(actor===owner);
   return {entries:[...ledger.values()].map(r=>({...r})),cards:cards.map(c=>({...c,validation:c.validation.slice(),updates:c.updates.slice()})),
     roster:[...roster.values()].map(x=>({...x,active:inScope(x.tenant,x.department)}))};
 }
 return Object.freeze({ingest,register,authorize,revoke,review,search,inScope,permitted,entry,balance,assess,overview});
}
function sampleVerdict(row){
 const text=typeof row.answer==='string'?row.answer.trim():'';
 if(row.task==='check'&&['CHANGE_APPROVAL','BACKUP_DRILL'].includes(text))
   return text==='CHANGE_APPROVAL'?'Matched this example only':'Rejected · wrong control';
 return 'Unverified · requires human review';
}
if(typeof module!=='undefined')module.exports={foundation,sampleVerdict};
