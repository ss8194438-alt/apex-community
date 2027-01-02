'use strict';
async function digestV4(text){
 const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));
 return Array.from(new Uint8Array(bytes),v=>v.toString(16).padStart(2,'0')).join('');
}
// Archives are untrusted evidence. No function restores authority or active jobs.
function archives(store,auto=false){
 const key=auto?'aegis-v4-auto':'aegis-v4-records',halt='aegis-v4-halt';
 async function read(){
   const raw=store.getItem(key);
   if(raw===null)return [];
   if(raw.length>2000000)throw Error('Oversized archive');
   const list=JSON.parse(raw);
   if(!Array.isArray(list)||list.length>5)throw Error('Invalid archive');
   const verified=[];
   for(const row of list){
     if(typeof row.body!=='string'||await digestV4(row.body)!==row.hash)throw Error('Archive checksum failed');
     const v=JSON.parse(row.body);
     if(v.format!==4||!Array.isArray(v.work?.profiles)||!Number.isSafeInteger(v.revision))throw Error('Bad version');
     verified.push(v);
   }
   return verified;
 }
 async function save(lab){
   const before=store.getItem(key);
   const work=lab.company.view(lab.owner),state=lab.snapshot();
   const history=await read();
   const revision=(history[0]?.revision||0)+1;
   const body=JSON.stringify({format:4,revision,saved:new Date().toISOString(),work,
      jobs:state.jobs,log:state.log,stopped:state.stopped});
   if(body.length>350000)throw Error('Checkpoint full');
   const hash=await digestV4(body);
   if(store.getItem(key)!==before)throw Error('Concurrent change');
   const next=[{body,hash},...JSON.parse(before||'[]').slice(0,auto?0:4)];
   const encoded=JSON.stringify(next);
   if(encoded.length>2000000)throw Error('Archive full');
   store.setItem(key,encoded);
   return revision;
 }
 function recover(lab,actor,row){
   if(actor!==lab.owner||row.format!==4)throw Error('Denied');
   const c=row.work.profiles.find(x=>x.id===row.work.project?.company)||row.work.profiles.at(-1);
   if(!c||!Array.isArray(c.departments)||!c.departments.length||store.getItem(halt)!==null)
     throw Error('No available plan');
   return lab.company.propose(lab.apex,c.name,c.objective,c.type,c.departments.at(-1),c.teamLabel);
 }
 // A recovered title is data only. Never import actors, status, grants or completed stages.
 function proposal(lab,actor,row){
   if(actor!==lab.owner||row.format!==4||store.getItem(halt)!==null)throw Error('Denied');
   const p=row.work.project;
   if(!p||!row.work.profiles.some(c=>c.id===p.company)||
     !['store-a','gym-b','school-c'].includes(p.tenant)||typeof p.title!=='string'||
     !/^[\p{L}\p{M}\d .,()-]{3,85}$/u.test(p.title)||p.title.trim().length<3)throw Error('Invalid project');
   const company=recover(lab,actor,row);
   return Object.freeze({company,title:p.title,tenant:p.tenant});
 }
 return {save,read,recover,proposal,halt:()=>store.setItem(halt,'stopped'),stopped:()=>store.getItem(halt)!==null};
}
if(typeof module!=='undefined')module.exports={archives,digestV4};
