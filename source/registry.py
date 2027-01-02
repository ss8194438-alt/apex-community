"""Stable IDs are independent of the legacy browser dropdown positions."""
from dataclasses import dataclass, asdict

COMPANY = "APEX AEGIS — Enterprise AI Cybersecurity"
ROWS = [
 ("Executive Operations","Milestone brief","Confirm the owner and deadline"),
 ("Cybersecurity Governance","Consent checklist","Verify scope and expiry"),
 ("Security Operations Center","Alert report","Compare each alert with its original event"),
 ("Vulnerability Management","Remediation register","Require fix evidence before closure"),
 ("Security Research & Training","Exercise plan","Keep fixtures offline and disposable"),
 ("Digital Forensics","Evidence manifest","Record source, checksum and custody"),
 ("Incident Response","Recovery plan","Document impact and a supervised recovery drill"),
 ("Reverse Engineering & Binary Review","PE metadata","Inspect the built-in inert sample only"),
 ("Software Engineering","Change proposal","Require a regression test and rollback plan"),
 ("AI Engineering","Model evaluation","Compare mock outputs with expected labels"),
 ("Quality Assurance & Testing","Acceptance record","Check evidence against acceptance criteria"),
 ("Infrastructure & DevOps","Recovery checklist","Validate the backup before restoring"),
 ("Data & Knowledge Management","Source review","Check version, duplication and retention"),
 ("Client Services","Client brief","Limit the draft to the current fictional account"),
 ("Project Management","Dependency report","Review unfinished milestones before scheduling"),
 ("Finance & Resource Management","Capacity report","Record mock work units only, no transactions"),
 ("Marketing & Communications","Announcement draft","Describe fictional results without publishing"),
 ("Legal, Compliance & Ethics","Privacy checklist","Flag disclosure questions for human review")]
DEPTS = {f'D{i:02}':row for i,row in enumerate(ROWS,1)}
MODES = ('dormant','simulation','single-worker','limited-team','department','enterprise')
BLOCKED = ('autonomous_execution','background_workers','local_model_loading',
 'external_api_access','external_network_operations','external_security_testing',
 'automatic_publishing','automatic_financial_transactions','production_deployment',
 'automatic_agent_creation','automatic_code_execution')
DEFAULTS = dict.fromkeys(BLOCKED,False) | dict(system_mode='dormant',
 owner_approval_required=True,security_enforcement=True,mock_providers_enabled=True)
def config(values):
 if type(values)!=dict or values.keys()!=DEFAULTS.keys() or any(
    type(values[k])!=type(v) or values[k]!=v for k,v in DEFAULTS.items()):
    raise ValueError('Unsafe startup settings')
 return values.copy()

def team(company,client,dept):
 name,skill,limit=DEPTS[dept]
 key=f'{company}/{client}/{dept}'
 return dict(id=key+'/W1',name=name+' specialist',company=company,client=client,
   department=dept,manager=key+'/M1',reports_to='APEX Executive',role='Draft specialist',
   responsibility=limit,skills=[skill],capabilities=['draft'],tools=['fixture'],
   prohibited=list(BLOCKED),permission='scoped mock',provider='fixture-v1',
   units=1,queue=[],status='inactive',history=[],completed=0,
   approval='owner before assignment and final release',active=False,version=1)

def review_plugin(meta):
 required={'name','version','license','capabilities','permissions','dependencies'}
 if type(meta)!=dict or set(meta)!=required or not all(type(meta[k])==str and
    0<len(meta[k])<=64 for k in ('name','version','license')) or meta['permissions']!=[] or (
    meta['dependencies']!=[] or meta['capabilities']!=['draft']):
    raise ValueError('Unsupported manifest')
 return dict(name=meta['name'],status='needs human review',enabled=False)

