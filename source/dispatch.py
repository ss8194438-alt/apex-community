"""One foreground batch per operator. Only explicit grants can enter it."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from workforce import inputs, overview, validate_note
from operations import capacity
from engine import Denied

class Batch:
    def __init__(self,desk,company,client,model=None):
        self.desk=desk
        self.model=model
        self.proc=None
        self.out=None
        self.finished=[]
        self.key=None
        self.cancelled=False
        if desk.mode!='simulation':
            raise Denied('Enable simulation first')
        self.todo=[k for k in overview(desk.view(),company,client)['assignments']
                   if time.monotonic()<desk.grants.get(k,0)][:10]
        if not self.todo:
            raise Denied('No approved, unexpired assignments')

    def check(self):
        state=self.desk.view()
        j=state['jobs'][self.key]
        w=state['companies'][j['company']]['team'][j['client']+'/'+j['dept']]
        if (state['halt'] or self.desk.mode!='simulation' or w['status']!='approved'
            or j['status']!='assigned' or time.monotonic()>=self.desk.grants.get(self.key,0)):
            raise Denied('Approval expired or revoked')
        return inputs(state,self.key)

    def close(self):
        self.cancelled=True
        if self.proc is not None:
            if self.proc.poll() is None:self.proc.kill()
            self.proc.wait(timeout=3)
            self.proc=None
        if self.out is not None:
            self.out.close()
            self.out=None

    def tick(self):
        try:return self._advance()
        except BaseException:
            self.close()
            raise

    def _advance(self):
        if self.cancelled:return False
        if self.proc is None:
            if not self.todo:return False
            self.key=self.todo.pop(0)
            self.packet=self.check()
            if not capacity(self.desk.path.parent)['ready']:
                raise Denied('Low resource headroom')
            data=json.dumps(dict(packet=self.packet,model=self.model)).encode()
            if len(data)>16000:raise Denied('Input too long')
            self.out=tempfile.TemporaryFile()
            self.deadline=time.monotonic()+120
            with tempfile.TemporaryFile() as source:
                source.write(data)
                source.seek(0)
                self.proc=subprocess.Popen(
                    [sys.executable,'-I','-B',str(Path(__file__).with_name('workforce.py'))],
                    stdin=source,stdout=self.out,stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            return True
        if self.check()!=self.packet or time.monotonic()>=self.deadline:
            raise Denied('Stale assignment or timeout')
        if self.proc.poll() is None:return True
        if self.proc.returncode:
            raise Denied('Worker failed. For GGUF check local dependency, RAM and model digest.')
        self.out.seek(0)
        data=json.loads(self.out.read(32768))
        self.out.close()
        self.out=None
        self.proc=None
        if data['task']!=self.key or data['worker']!=self.packet['worker']:
            raise Denied('Unexpected worker response')
        entry={'packet':self.packet,'note':validate_note(data['note']),
               'model':self.model['sha256'] if self.model else 'rules-v1'}
        self.desk.apply('specialist',self.key,entry=entry)
        self.finished.append(self.key)
        return bool(self.todo)

