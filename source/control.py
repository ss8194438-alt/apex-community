"""One trusted local operator. No remote listeners. Transactions never launch a process."""
import hashlib, hmac, json, os, secrets, sqlite3, time
from pathlib import Path
from contextlib import closing
from registry import COMPANY, DEPTS, team, config, DEFAULTS
from engine import Lab, CLIENTS, RULES, Denied
import binary_review
from workforce import inputs, PROJECTS, validate_note, produce
from specialists import advisory, connect_offer
from operations import capacity, derive_output, handoff, check_scope

def need(ok):
    if not ok:
        raise Denied('Action blocked. Check role, state, scope, expiry and capacity.')

def derive(pw,salt):
    return hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,600000)

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()

def draft(client,dept):
    label,output,check=DEPTS[dept]
    event={'store-a':'backup_failed','gym-b':'access_changed','school-c':None}[client]
    lab=Lab()
    lab.start()
    try:
        lab.simulate([dict(tenant=client,id='1',kind=event)] if event else [])
        findings=lab.report(client,lab.spaces[client].staff['Reporter'])
        evidence=[dict(id=k,kind=v,state=s,next=RULES[v][1]) for k,v,s in findings]
    finally:
        lab.stop()
    if dept=='D08':
        evidence.append(dict(pe=binary_review.describe(binary_review.inspect(binary_review.sample()))))
    return dict(source='Fictional exercise',client=client,department=label,
                output=output,check=check,evidence=evidence,
                result=derive_output(dept,client,evidence))

class Desk:
    def __init__(self,path,pw,create=False):
        config(DEFAULTS)
        self.path=Path(path).absolute()
        if create:
            need(len(pw)>=12)
            with self.path.open('xb'): pass
        self.db=sqlite3.connect(self.path.as_uri()+'?mode=rw',uri=True,timeout=1)
        self.db.execute('PRAGMA trusted_schema=OFF')
        self.db.execute('PRAGMA synchronous=FULL')
        self.mode='dormant'
        self.grants={}
        try:
            if create:
                salt=secrets.token_bytes(16)
                s=dict(version=1,companies={},jobs={},audit=[],halt=False)
                with self.db:
                    self.db.execute('CREATE TABLE state(id INTEGER PRIMARY KEY CHECK(id=1),salt BLOB, verifier BLOB, body TEXT)')
                    self.db.execute('INSERT INTO state VALUES(1,?,?,?)',(salt,derive(pw,salt),json.dumps(s)))
            salt,key=self.db.execute('SELECT salt,verifier FROM state WHERE id=1').fetchone()
            need(hmac.compare_digest(key,derive(pw,salt)))
            self.identity=key
            self.view()
        except BaseException:
            self.db.close()
            raise

    def close(self):
        self.grants.clear()
        self.mode='dormant'
        self.db.close()

    def view(self):
        key,body=self.db.execute('SELECT verifier,body FROM state WHERE id=1').fetchone()
        need(hmac.compare_digest(self.identity,key))
        s=json.loads(body)
        need(s['version']==1)
        prev='root'
        for i,e in enumerate(s['audit']):
            need(e['seq']==i and e['prev']==prev and digest(e['data'])==e['hash'])
            prev=digest(e)
        if not s['audit']:
            need(s==dict(version=1,companies={},jobs={},audit=[],halt=False))
        if s['audit']:
            need(s['audit'][-1]['data']['state']==digest({k:v for k,v in s.items() if k!='audit'}))
        return s

    def apply(self,action,key='',client='',dept='',name=COMPANY,depends='',budget=10,entry=None):
        grant=None
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            s=self.view()
            companies,jobs=s['companies'],s['jobs']
            actor='Owner'
            if action=='stop':
                s['halt']=True
                self.mode='dormant'
                self.grants.clear()
                for j in jobs.values():
                    j.pop('offer',None)
                    if j['status'] not in ('released','cancelled'):
                        j['status']='cancelled'
                for c in companies.values():
                    for w in c['team'].values():
                        if w['status'] not in ('retired','revoked'):
                            w.update(status='suspended',queue=[])
            elif action=='simulation':
                s['halt']=False
            elif action in ('share summary','withdraw'):
                need(key in jobs)
                j=jobs[key]
                c=companies[j['company']]
                need(client==j['client'] and dept in DEPTS)
                who=client+'/'+dept
                need(who in c['team'])
                if action=='withdraw':
                    need(j.get('offer',{}).get('recipient')==c['team'][who]['id'])
                    j.pop('offer')
                else:
                    need(self.mode=='simulation' and not s['halt'] and 'offer' not in j
                        and c['team'][client+'/'+j['dept']]['status']=='approved'
                        and j['status']=='released' and digest(j['report'])==j['checksum'])
                    j['offer']=connect_offer(j,c['team'][who])
                j['history'].append(action)
            elif action=='company':
                need(type(name)==str and 3<=len(name.strip())<=80 and name.isprintable()
                     and type(budget)==int and 1<=budget<=100 and len(companies)<20)
                key='C'+str(len(companies)+1)
                companies[key]=dict(name=name,status='draft',team={},budget=budget,used=0)
            elif action=='project':
                need(key in companies and not s['halt'] and client in CLIENTS and name in PROJECTS)
                c=companies[key]
                need(c['status']=='approved' and len(jobs)+len(PROJECTS[name])<=500)
                parent=''
                for d in PROJECTS[name]:
                    who=client+'/'+d
                    if who not in c['team']:
                        c['team'][who]=team(key,client,d)
                    w=c['team'][who]
                    need(w['status'] in ('inactive','approved'))
                    jid='J'+str(len(jobs)+1)
                    j=dict(company=key,client=client,dept=d,worker=w['id'],
                           objective=DEPTS[d][1],requires='mock only',depends=parent,
                           status='pending',history=['project'],units=1,project=name)
                    j['message']=handoff(j,jid)
                    jobs[jid]=j
                    w['queue'].append(jid)
                    parent=jid
                actor='APEX Executive planner'
            elif action=='approve company':
                need(key in companies and companies[key]['status']=='draft' and not s['halt'])
                companies[key]['status']='approved'
            elif action in ('team','suspend','retire','resume','revoke','plan'):
                need(key in companies and client in CLIENTS and dept in DEPTS)
                c=companies[key]
                who=client+'/'+dept
                if action=='team':
                    need(not s['halt'] and c['status']=='approved' and who not in c['team'])
                    c['team'][who]=team(key,client,dept)
                else:
                    need(who in c['team'])
                    w=c['team'][who]
                    if action=='plan':
                        need(not s['halt'] and w['status']=='approved' and len(jobs)<500)
                        if depends:
                            need(depends in jobs and jobs[depends]['client']==client and jobs[depends]['company']==key)
                        jid='J'+str(len(jobs)+1)
                        jobs[jid]=dict(company=key,client=client,dept=dept,worker=w['id'],
                            objective=DEPTS[dept][1],requires='mock only',depends=depends,
                            status='pending',history=[],units=1)
                        jobs[jid]['message']=handoff(jobs[jid],jid)
                        key=jid
                        w['queue'].append(key)
                        actor='APEX Executive (mock)'
                    elif action=='resume':
                        need(not s['halt'] and w['status'] in ('suspended','inactive'))
                        w['status']='approved'
                    else:
                        need(w['status'] not in ('retired','revoked'))
                        w['status']={'retire':'retired','revoke':'revoked','suspend':'suspended'}[action]
                        for record in jobs.values():
                            offer=record.get('offer',{})
                            if w['id'] in (offer.get('recipient'),offer.get('sender')):
                                record.pop('offer')
                        for jid in w['queue']:
                            jobs[jid]['status']='cancelled'
                            self.grants.pop(jid,None)
                        w['queue']=[]
                    w['history'].append(action)
            else:
                need(key in jobs)
                j=jobs[key]
                client,dept=j['client'],j['dept']
                c=companies[j['company']]
                w=c['team'][client+'/'+dept]
                need(check_scope(j,key) and key in w['queue'] and w['id']==j['worker'])
                if action=='cancel':
                    j['status']='cancelled'
                    w['queue'].remove(key)
                    self.grants.pop(key,None)
                else:
                    need(not s['halt'] and self.mode=='simulation' and w['status']=='approved'
                         and c['status']=='approved' and (not j['depends'] or
                         jobs[j['depends']]['status']=='released'))
                    now=time.monotonic()
                    if action=='authorize':
                        need(j['status'] in ('pending','assigned','drafted','checked','reviewed')
                             and (j['status']!='pending' or c['used']<c['budget']))
                        if j['status']=='pending':
                            j['status']='assigned'
                            c['used']+=1
                        grant=(key,now+300)
                    else:
                        need(now<self.grants.get(key,0))
                        if action=='classify':
                            need(j['status']=='drafted' and 'advisory' not in j and
                                 digest(j['report'])==j['checksum'] and capacity(self.path.parent)['ready'])
                            j['advisory']=advisory(j['report'])
                            actor='local classifier'
                        elif action in ('draft','specialist'):
                            need(j['status']=='assigned')
                            need(capacity(self.path.parent)['ready'])
                            actor=w['id']
                            j['report']=draft(client,dept)
                            j['checksum']=digest(j['report'])
                            if action=='specialist':
                                need(type(entry)==dict and set(entry)=={'packet','note','model'}
                                     and entry['packet']==inputs(s,key))
                                note=validate_note(entry['note'])
                                model=entry['model']
                                if model=='rules-v1':
                                    need(note==produce(entry['packet'],j['report'])['note'])
                                else:
                                    need(isinstance(model,str) and len(model)==64 and
                                         all(x in '0123456789abcdef' for x in model))
                                j['specialist']=dict(note=note,model=model,packet=entry['packet'],
                                                     authority='untrusted draft only')
                                j['draft_hash']=digest(j['specialist'])
                            j['status']='drafted'
                        elif action in ('qa','security','release'):
                            before,after,actor={'qa':('drafted','checked','QA mock'),
                               'security':('checked','reviewed','AEGIS mock'),
                               'release':('reviewed','released','Owner')}[action]
                            need(j['status']==before and j['checksum']==digest(j['report'])
                                and j['report']==draft(client,dept) and
                                ('advisory' not in j or j['advisory']==advisory(j['report'])))
                            if 'specialist' in j:
                                need(j['draft_hash']==digest(j['specialist']) and
                                     j['specialist']['packet']==inputs(s,key))
                            j['status']=after
                            if action=='release':
                                w['completed']+=1
                                w['queue'].remove(key)
                        else:
                            raise Denied('Unknown request')
                        need(time.monotonic()<self.grants[key])
                j['history'].append(action)
                w['history'].append(action)
            log=s['audit']
            data=dict(action=action,target=key,client=client,dept=dept,actor=actor,
                time=int(time.time()),state=digest({k:v for k,v in s.items() if k!='audit'}))
            log.append(dict(seq=len(log),prev=digest(log[-1]) if log else 'root',
                            data=data,hash=digest(data)))
            self.db.execute('UPDATE state SET body=? WHERE id=1',(json.dumps(s),))
        if grant:
            self.grants[grant[0]]=grant[1]
        if action=='simulation':
            self.mode='simulation'
        return key

    def next_draft(self,company,client):
        # This command processes at most one already-authorized item.
        for key,j in self.view()['jobs'].items():
            if (j['company'],j['client'],j['status'])==(company,client,'assigned') and (
                    time.monotonic()<self.grants.get(key,0)):
                return self.apply('draft',key)
        raise Denied('No authorized draft in this client queue')

    def backup(self,destination):
        self.view()
        with Path(destination).open('xb'): pass
        with closing(sqlite3.connect(destination)) as out:
            self.db.backup(out)
            need(out.execute('PRAGMA integrity_check').fetchone()==('ok',))

