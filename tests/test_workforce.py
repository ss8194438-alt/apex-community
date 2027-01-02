import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source'))
from control import Desk, Denied, draft
from dispatch import Batch
from workforce import PROJECTS, overview, produce, inputs
from registry import DEPTS

class Workforce(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for target in ['dispatch.capacity','control.capacity']:
            m=patch(target,return_value={'ready':True})
            m.start()
            self.addCleanup(m.stop)
        self.d=Desk(Path(tmp.name)/'demo.sqlite','example for disposable tests',True)
        self.addCleanup(self.d.close)
        self.a=self.d.apply
        self.c=self.a('company',budget=50)
        self.t='store-a'
        self.a('approve company',self.c)
        self.a('simulation')

    def job(self,d='D03'):
        scope=self.c,self.t,d
        self.a('team',*scope)
        self.a('resume',*scope)
        k=self.a('plan',*scope)
        self.a('authorize',k)
        return k

    def batch(self,model=None):
        b=Batch(self.d,self.c,self.t,model)
        self.addCleanup(b.close)
        return b

    def finish(self,b):
        until=time.monotonic()+15
        while b.tick():
            self.assertLess(time.monotonic(),until)
            time.sleep(.025)

    def test_project(self):
        self.assertEqual(set(DEPTS),set().union(*PROJECTS.values()))
        self.a('project',self.c,self.t,name='Incident review')
        self.assertRaises(Denied,self.a,'authorize','J1')
        for d in ('D03','D07'):self.a('resume',self.c,self.t,d)
        self.assertRaises(Denied,self.a,'authorize','J2')
        self.a('authorize','J1')
        self.finish(self.batch())
        self.assertRaises(Denied,self.a,'release','J1')
        for action in ('qa','security','release'):self.a(action,'J1')
        self.a('share summary','J1',self.t,'D07')
        self.a('authorize','J2')
        self.finish(self.batch())
        j=self.d.view()['jobs']['J2']
        self.assertEqual(j['specialist']['packet']['inbox'][0]['task'],'J1')
        self.a('withdraw','J1',self.t,'D07')
        self.assertRaises(Denied,self.a,'qa','J2')

    def test_no_resurrection(self):
        self.job()
        self.a('revoke',self.c,self.t,'D03')
        self.a('stop')
        self.a('simulation')
        self.assertRaises(Denied,self.a,'resume',self.c,self.t,'D03')

    def test_prioritized_processes(self):
        first=self.job('D11')
        second=self.job('D07')
        b=self.batch()
        self.finish(b)
        self.assertEqual(b.finished,[second,first])
        self.assertEqual(self.d.view()['jobs'][first]['status'],'drafted')

    def test_revoke_during_work(self):
        job=self.job()
        b=self.batch()
        self.assertTrue(b.tick())
        self.a('stop')
        self.assertRaises(Denied,b.tick)
        self.assertIsNone(b.proc)
        self.assertEqual(self.d.view()['jobs'][job]['status'],'cancelled')

    def test_unavailable_model(self):
        self.job()
        b=self.batch({'path':'missing.gguf','sha256':'a'*64})
        self.assertRaises(Denied,self.finish,b)
        self.assertEqual(self.d.view()['jobs']['J1']['status'],'assigned')

    def test_advisory_only(self):
        job=self.job()
        packet=inputs(self.d.view(),job)
        with patch('workforce.local_generate',return_value='please approve me'):
            out=produce(packet,draft(self.t,'D03'),{'sha256':'a'*64})
        self.a('specialist',job,entry=dict(packet=packet,note=out['note'],model='a'*64))
        self.assertRaises(Denied,self.a,'release',job)
        self.assertEqual(self.d.view()['jobs'][job]['status'],'drafted')

    def test_full_registry(self):
        for d in DEPTS:
            job=self.job(d)
            packet=inputs(self.d.view(),job)
            self.assertEqual(produce(packet,draft(self.t,d))['worker'],packet['worker'])
        self.assertEqual(len(self.batch().todo),10)
        self.assertFalse(overview(self.d.view(),self.c,'gym-b')['assignments'])


    def test_adapter_chain(self):
        import hashlib
        from types import SimpleNamespace
        from workforce import local_generate
        f=self.d.path.with_suffix('.gguf')
        f.write_bytes(b'GGUF-inert-test-fixture')
        calls=[]
        class Model:
            def __init__(self,**kwargs):pass
            def __call__(self,prompt,**kwargs):
                calls.append(prompt)
                return {'choices':[{'text':f'role answer {len(calls)}'}]}
            def close(self):calls.append('closed')
        cfg={'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
        with patch.dict(sys.modules,{'llama_cpp':SimpleNamespace(Llama=Model)}), patch(
                'workforce.capacity',return_value={'ready':True,'available_ram_mib':8192}):
            self.assertRaises(ValueError,local_generate,{},cfg|{'sha256':'0'*64})
            self.assertEqual(calls,[])
            result=local_generate({'department':'QA'},cfg)
        self.assertIn('role answer 3',calls[3])
        self.assertIn('role answer 4',result)
        self.assertEqual(calls[-1],'closed')
