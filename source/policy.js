'use strict';
// Department, allowed draft, boundary, proposed acceptance test.
const catalog = Object.freeze([
 ['Executive Management','Priority brief','No policy changes','Every item has an owner'],
 ['Cyber Defense','Control gap summary','No system changes','Every gap cites evidence'],
 ['Authorized Security Assessment','Scope checklist','No testing or network access','All scope fields checked'],
 ['Vulnerability Research','Advisory triage','Published defensive notes only','Every note has a source'],
 ['Secure Software Development','Patch proposal','No merge or execution','Every proposal includes a regression test'],
 ['Security Operations Center','Alert grouping','No live telemetry','No duplicate alert IDs'],
 ['Threat Intelligence','Source digest','Public fixtures only','Every claim has a date'],
 ['Incident Response','Response timeline','No containment actions','Every event has a timestamp'],
 ['Digital Forensics','Evidence index','No evidence acquisition','Every item has custody metadata'],
 ['Cloud Security','Configuration checklist','No credentials','Every recommendation names a control'],
 ['AI Security','Model risk register','No model or tool access','Every risk has a mitigation'],
 ['Research and Development','Experiment plan','No autonomous experiments','Every plan defines a stop condition'],
 ['Legal and Compliance','Contract questions','No legal approval','All questions routed to counsel'],
 ['Client Management','Project summary','No client messages','Zero cross-client references'],
 ['Quality Assurance','Test summary','No self-certification','All failures have a disposition'],
 ['Finance and Business Management','Budget proposal','No payment or purchasing','Every amount reconciles'],
 ['Open-Source Community','Issue summary','No private access or publishing','No private fields in drafts'],
 ['Infrastructure Management','Restore checklist','No infrastructure changes','Every restore requires a verification step']
].map(Object.freeze));

function createLab() {
  // Bootstrap stays with the isolated test host. Never pass it to an agent.
  const owner=Symbol(), apex=Symbol(), reviewer=Symbol();
  const tenants=['store-a','gym-b','school-c'];
  const seats=catalog.map(()=>({status:'enabled'}));
  const agents=Object.freeze(Object.fromEntries(tenants.map(t=>[t,
    Object.freeze(catalog.map(()=>Object.freeze({manager:Symbol(),worker:Symbol()})))])));
  const jobs=[], log=[],token=Symbol();
  let stopped=false;
  function audit(action,id,role){
    log.push(Object.freeze({sequence:log.length+1,action,id,role}));
  }
  function requireOK(valid,id){
    if(!valid){audit('denied',Number.isSafeInteger(id)?id:0,'policy'); throw Error('Denied')}
  }
  const build=typeof module==='undefined'?foundation:require('./foundation.js').foundation;
  const paused=new Set();
  function pauseRuntime(t,d,value){
    if(value){
      paused.add(t+'/'+d);cancel(j=>j.tenant===t&&j.dept===d);
    }else paused.delete(t+'/'+d);
  }
  const services=build({projectKey:token,owner,reviewer,agents,tenants,catalog,audit,requireOK,cancel,jobs,expire,
    live:d=>!stopped&&seats[d].status==='enabled'});
  function request(actor,dept,tenant,task,scoped=false,link){
    requireOK(typeof scoped==='boolean'&&jobs.length<120&&services.permitted(tenant,dept)&&!paused.has(tenant+'/'+dept)&&
      (!scoped||services.inScope(tenant,dept)));
    requireOK(!stopped && actor===apex && Number.isInteger(dept) && dept>=0 &&
      dept<seats.length && seats[dept].status==='enabled' &&
      tenants.includes(tenant) && task===catalog[dept][1]);
    const id=jobs.length+1;
    jobs.push({id,managed:link===token,dept,tenant,task,scoped,status:'pending',until:performance.now()+300000});
    audit('requested',id,'APEX');
    return id;
  }
  function expire(){
    for(const j of jobs) if(!terminal(j) && (performance.now()>=j.until||(j.scoped&&!services.inScope(j.tenant,j.dept)))){
      j.status='expired'; audit('expired',j.id,'policy');
    }
  }
  function terminal(j){return ['rejected','revoked','verified','expired'].includes(j.status)}
  function step(actor,id,tenant,action,link){
    expire();
    const j=Number.isSafeInteger(id) && jobs[id-1];
    requireOK(j && (!j.managed||link===token) && tenant===j.tenant && !stopped && !terminal(j),id);
    const s=agents[tenant][j.dept];
    if(action==='escalate'){
      requireOK(actor===s.worker&&j.status==='assigned',id);
      j.status='escalated';audit(action,id,'worker');return;
    }
    const routes=[
      ['escalated','reject',owner,'rejected','owner'],
      ['pending','approve',owner,'approved','owner'],
      ['pending','reject',owner,'rejected','owner'],
      ['approved','assign',s.manager,'assigned','manager'],
      ['assigned','draft',s.worker,'review','worker'],
      ['review','verify',reviewer,'verified','reviewer']
    ];
    const route=routes.find(([from,op,key])=>from===j.status && op===action && key===actor);
    requireOK(route && seats[j.dept].status==='enabled' &&
      !(action==='assign' && jobs.some(x=>x.status==='assigned')),id);
    j.status=route[3]; audit(action,id,route[4]);
  }
  function restrict(actor,dept,action){
    if(action==='resume'){
      requireOK(actor===owner&&!stopped&&Number.isInteger(dept)&&seats[dept]?.status==='suspended');
      seats[dept].status='enabled';audit(action,dept+1,'owner / department');return;
    }
    requireOK(actor===owner && Number.isInteger(dept) && dept>=0 && dept<seats.length &&
      ['suspend','revoke'].includes(action) && seats[dept].status!=='revoked');
    seats[dept].status=action==='suspend'?'suspended':'revoked';
    audit(action,dept+1,'owner / department');
    cancel(j=>j.dept===dept);
  }
  function cancel(matches){
    for(const j of jobs) if(!terminal(j) && matches(j)){
      j.status='revoked'; audit('cancelled',j.id,'policy');
    }
  }
  function stop(actor){
    requireOK(actor===owner);
    stopped=true; cancel(()=>true); audit('stop',0,'owner');
  }
  function snapshot(){
    expire();
    return {stopped,jobs:jobs.map(j=>({...j})),log:log.slice(),seats:seats.map(s=>s.status)};
  }
  const maker=typeof module==='undefined'?enterprise:require('./enterprise.js').enterprise;
  const company=maker({catalog,agents,owner,apex,reviewer,services,request,step,snapshot,
    pauseRuntime,stopJob:id=>cancel(j=>j.id===id),audit,requireOK,token});
  return Object.freeze({company,owner,apex,reviewer,request,step,restrict,stop,snapshot,
    agents,services});
}
if(typeof module!=='undefined') module.exports={catalog,createLab};
