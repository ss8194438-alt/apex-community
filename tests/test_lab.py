import sys,json,unittest,tempfile,time,tracemalloc
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'source'))
from desk import Desk,fixture,report_text,tk
from engine import Lab,Denied,CLIENTS
T='store-a'

class Tests(unittest.TestCase):
    def setUp(self):
        self.l=Lab()
        self.s=self.l.spaces[T]
        self.m=self.s.staff['Manager']
        self.e=fixture()
        self.l.start()
    def test_scenarios(self):
        self.l.simulate(self.e)
        data=json.loads((HERE/'pilot.json').read_text(encoding='utf-8-sig'))
        self.assertEqual({t:list(s.findings.values()) for t,s in self.l.spaces.items()},data['expected'])
        self.assertIn('unknown',report_text(self.l,'school-c'))
    def test_repeat(self):
        self.l.simulate(self.e)
        self.l.review(T,'1','escalated')
        self.l.simulate(self.e)
        self.assertEqual(self.s.reviews,{'1':'escalated'})
        with self.assertRaises(Denied):self.l.review(T,'1','acknowledged')
    def test_isolation(self):
        for events in ([self.e[-1]],self.e):
            with self.assertRaises(Denied):self.l.enqueue(T,self.m,events)
        self.assertFalse(self.s.events)
        self.l.simulate(self.e)
        with self.assertRaises(Denied):self.l.report('gym-b',self.s.staff['Reporter'])
        self.assertNotIn('Access changed',report_text(self.l,T))
        self.assertNotIn('gym-b',str(self.s.audit))
    def test_role(self):
        for w in (self.s.staff['Access'],replace(self.m),None):
            with self.assertRaises(Denied):self.l.enqueue(T,w,[])
    def test_conflict(self):
        with self.assertRaises(Denied): self.l.enqueue(T,self.m,[self.e[0],dict(self.e[0],kind='access_changed')])
        self.assertFalse(self.s.queue)
    def test_budget(self):
        with self.assertRaises(Denied):self.l.enqueue(T,self.m,self.e[:1]*65)
        self.l.enqueue(T,self.m,self.e[:1])
        with patch('engine.monotonic',return_value=float('inf')):
            with self.assertRaises(Denied):self.l.step(T)
        self.assertFalse(self.s.findings)
    def test_invalid(self):
        for e in (dict(self.e[0],kind='run'),dict(self.e[0],id='../x'),dict(self.e[0],secret='example')):
            with self.assertRaises(Denied):self.l.enqueue(T,self.m,[e])
    def test_stop(self):
        self.l.enqueue(T,self.m,self.e[:1])
        self.l.stop()
        self.assertFalse(self.s.queue)
        with self.assertRaises(Denied): self.l.step(T)
        self.l.start()
        self.assertFalse(self.l.step(T))
        self.assertTrue(Lab().stopped)
    def test_revoke(self):
        self.l.enqueue(T,self.m,self.e[:1])
        self.l.lifecycle(T,'Manager','suspended')
        self.assertFalse(self.s.queue)
        self.l.stop()
        self.l.start()
        self.l.simulate(self.e)
        self.assertFalse(self.s.findings)
        self.l.lifecycle(T,'Manager','active')
        with self.assertRaises(Denied):self.l.enqueue(T,self.m,[])
    def test_retire(self):
        self.l.lifecycle(T,'Backup','suspended')
        self.l.lifecycle(T,'Backup','retired')
        with self.assertRaises(Denied):self.l.lifecycle(T,'Backup','active')
    def test_offboard(self):
        self.l.simulate(self.e)
        self.l.offboard(T)
        with self.assertRaises(Denied):report_text(self.l,T)
        self.assertIn('Access changed',report_text(self.l,'gym-b'))
    def test_audit(self):
        self.s.audit[0]=self.s.audit[0][:-1]+('edited',)
        with self.assertRaises(Denied):self.l.enqueue(T,self.m,[])
        self.assertTrue(self.l.stopped)
    def test_no_partial_report(self):
        self.l.enqueue(T,self.m,self.e[:1])
        with self.assertRaises(Denied):report_text(self.l,T)
    def test_ui(self):
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        app=Desk(root)
        app.startbtn.invoke()
        for t in CLIENTS:
            app.select(t)
            for page in ('Team','History','Findings'):
                app.page=page
                app.draw()
                root.update_idletasks()
                self.assertLess(root.winfo_reqheight(),640)
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'report.txt'
            with patch('desk.filedialog.asksaveasfilename',return_value=str(file)):
                app.export()
                self.assertIn('No telemetry',file.read_text())
                with self.assertRaises(Denied):app.export()
        app.toggle('Monitor')
        app.lab.stop()
        app.draw()
        app.startbtn.invoke()
        self.assertFalse(app.lab.stopped)

if __name__=='__main__':
    result=unittest.main(verbosity=2,exit=False)
    if not result.result.wasSuccessful():sys.exit(1)
    tracemalloc.start()
    events=fixture()
    cpu=time.process_time()
    wall=time.perf_counter()
    for _ in range(50):
        lab=Lab()
        lab.start()
        lab.simulate(events)
        for t in CLIENTS: report_text(lab,t)
        lab.stop()
    print("50 synthetic runs",round(time.process_time()-cpu,3),"CPU seconds",round(time.perf_counter()-wall,3),"wall seconds",tracemalloc.get_traced_memory()[1],"peak Python bytes")

