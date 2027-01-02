import sys, tempfile, unittest, sqlite3
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source'))
from control import Desk,Denied,DEPTS,draft
from registry import DEFAULTS,config,review_plugin

class TestDesk(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p=Path(temp.name)/'test.sqlite'
        self.pw='fictional-lab-example'
        self.d=Desk(self.p,self.pw,True)
        self.addCleanup(self.d.close)
        mock=patch('control.capacity',return_value={'ready':True})
        mock.start()
        self.addCleanup(mock.stop)
        self.a=self.d.apply
        self.c=self.a('company')
        self.a('approve company',self.c)
        self.scope=(self.c,'store-a','D03')
        self.a('team',*self.scope)
        self.a('resume',*self.scope)
        self.j=self.a('plan',*self.scope)
    def start(self):
        self.a('simulation')
        self.a('authorize',self.j)
    def test_assisted(self):
        self.start()
        self.assertRaises(Denied,self.d.next_draft,self.c,'gym-b')
        self.assertEqual(self.d.next_draft(self.c,'store-a'),self.j)
        self.a('classify',self.j)
        j=self.d.view()['jobs'][self.j]
        self.assertEqual(j['advisory']['topic'],'backup')
        self.assertEqual(j['status'],'drafted')
        self.assertRaises(Denied,self.a,'release',self.j)
        for act in ('qa','security','release'):self.a(act,self.j)
        dest=(self.c,'store-a','D11')
        self.a('team',*dest)
        self.a('resume',*dest)
        self.assertRaises(Denied,self.a,'share summary',self.j,'gym-b','D11')
        self.a('share summary',self.j,'store-a','D11')
        self.assertNotIn('evidence',self.d.view()['jobs'][self.j]['offer'])
        self.a('withdraw',self.j,'store-a','D11')
        self.a('share summary',self.j,'store-a','D11')
        self.a('suspend',*dest)
        self.assertNotIn('offer',self.d.view()['jobs'][self.j])
    def test_classifier(self):
        from specialists import classify
        self.assertEqual(classify('account permission change'),'access')
        self.assertEqual(classify('unknown telemetry'),'visibility')
        self.assertEqual(classify('irrelevant'),'manual review')
    def test_release(self):
        self.assertRaises(Denied,self.a,'authorize',self.j)
        self.start()
        self.assertRaises(Denied,self.a,'release',self.j)
        for act in ['draft','qa','security','release']: self.a(act,self.j)
        self.assertEqual(self.d.view()['jobs'][self.j]['status'],'released')
        self.assertRaises(Denied,self.a,'release',self.j)
    def test_restart(self):
        self.start()
        dest=self.p.with_name('copy.sqlite')
        self.d.backup(dest)
        self.assertRaises(FileExistsError,self.d.backup,dest)
        self.assertRaises(Denied,Desk,dest,'invalid')
        d=Desk(dest,self.pw)
        self.addCleanup(d.close)
        self.assertEqual(d.mode,'dormant')
        d.apply('simulation')
        self.assertRaises(Denied,d.apply,'draft',self.j)
    def test_stop(self):
        self.start()
        self.a('stop')
        self.a('simulation')
        self.assertRaises(Denied,self.a,'draft',self.j)
        self.assertRaises(Denied,self.a,'plan',*self.scope)
    def test_revocation(self):
        self.start()
        self.a('revoke',*self.scope)
        self.assertRaises(Denied,self.a,'draft',self.j)
        self.assertRaises(Denied,self.a,'resume',*self.scope)
    def test_expiry(self):
        self.start()
        with patch('control.time.monotonic',return_value=float('inf')):
            self.assertRaises(Denied,self.a,'draft',self.j)
    def test_dependencies(self):
        self.start()
        k=self.a('plan',*self.scope,depends=self.j)
        self.assertRaises(Denied,self.a,'authorize',k)
        s=(self.c,'gym-b','D03')
        self.a('team',*s)
        self.a('resume',*s)
        self.assertRaises(Denied,self.a,'plan',*s,depends=self.j)
    def test_budget(self):
        self.a('simulation')
        for _ in range(10): self.a('authorize',self.a('plan',*self.scope))
        self.assertRaises(Denied,self.a,'authorize',self.j)
    def test_corruption(self):
        with self.d.db:self.d.db.execute("UPDATE state SET body=replace(body,'pending','released')")
        self.assertRaises(Denied,self.d.view)
    def test_pressure(self):
        self.start()
        with patch('control.capacity',return_value={'ready':False}):
            self.assertRaises(Denied,self.a,'draft',self.j)
        self.assertEqual(self.d.view()['jobs'][self.j]['status'],'assigned')
    def test_suspension(self):
        self.start()
        self.a('suspend',*self.scope)
        self.a('resume',*self.scope)
        self.assertRaises(Denied,self.a,'authorize',self.j)
    def test_registry(self):
        self.assertEqual(len(DEPTS),18)
        for d in DEPTS:self.assertTrue(draft('gym-b',d)['evidence'])
        self.assertIn('pe',draft('school-c','D08')['evidence'][1])
        self.assertRaises(ValueError,config,DEFAULTS|{'automatic_publishing':True})
        self.assertRaises(ValueError,review_plugin,{'permissions':['all']})
        self.assertRaises(Denied,self.a,'activate')

