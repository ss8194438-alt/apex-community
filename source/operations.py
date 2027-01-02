"""Fictional specialist calculations and bounded local resource checks."""
import shutil
import os
from registry import DEPTS

def capacity(path):
    free=shutil.disk_usage(path).free
    ram=None
    if os.name=='nt':
        import ctypes
        class Memory(ctypes.Structure):
            _fields_=[('size',ctypes.c_ulong),('load',ctypes.c_ulong),('available_fields',ctypes.c_ulonglong*7)]
        m=Memory()
        m.size=ctypes.sizeof(m)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            ram=m.available_fields[1]
    elif hasattr(os,'sysconf'):
        try:
            ram=os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
        except (ValueError,OSError):pass
    return dict(cpu_threads=os.cpu_count(),free_mib=free//2**20,
                available_ram_mib=ram//2**20 if ram is not None else None,
                gpu='not requested',concurrency=1,ready=free>=32*2**20 and
                ram is not None and ram>=128*2**20)

def derive_output(d,client,evidence):
    e=evidence[0]
    kind=e['kind']
    unknown=kind=='no_telemetry'
    backup=kind=='backup_failed'
    checks=[('Client matches fixture',client in ('store-a','gym-b','school-c')),
            ('Signal present',not unknown),('Evidence action recorded',bool(e['next']))]
    if d=='D08':return dict(layout=evidence[-1]['pe'],executed=False)
    return {
     'D01':dict(priority='verify signal' if unknown else 'review event',manager='D03'),
     'D02':dict(scope=client,allowed='fictional data',outside_access=False),
     'D03':dict(classification=kind,telemetry='unknown' if unknown else 'fixture'),
     'D04':dict(remediation=e['next'],closure='waiting for verification'),
     'D05':dict(expected=kind,exercise='Classify the event and justify the next step'),
     'D06':dict(source=client,reference=e['id'],custody='synthetic generator'),
     'D07':dict(escalate_to='D12' if backup else 'D03',recovery=e['next']),
     'D09':dict(test=f'Given {client}, expect {kind} once',change='review only'),
     'D10':dict(provider='fixture-v1',expected=kind,cost=0),
     'D11':dict(checks=checks,passed=sum(v for _,v in checks)),
     'D12':dict(restore='request last verified restore' if backup else 'no backup conclusion'),
     'D13':dict(source='engine.RULES',version=1,topic=kind,recommendation=e['next']),
     'D14':dict(draft=f'{client}: {kind}. {e["next"]}',sent=False),
     'D15':dict(milestones=['Review '+kind,e['next'],'Obtain owner decision']),
     'D16':dict(units=1,transactions=0,actual_cost=0),
     'D17':dict(draft='Practice reviewing synthetic '+kind.replace('_',' ')+' events.',published=False),
     'D18':dict(questions=['Is the scope documented?','Is sharing authorized?'],clearance=False)
    }[d]

def handoff(j,key):
    return {'sender':j['worker'].rsplit('/',1)[0]+'/M1','recipient':j['worker'],
            'client':j['client'],'task':key,'permission':'mock only','objective':j['objective']}

def check_scope(j,key):
    return j['message']==handoff(j,key) and j['requires']=='mock only' and (
        j['objective']==DEPTS[j['dept']][1] and j['units']==1)

