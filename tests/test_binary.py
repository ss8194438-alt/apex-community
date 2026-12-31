from pathlib import Path
import struct,sys,unittest,tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source'))
import binary_review as b
from desk import Desk,tk,Denied

class Viewer(unittest.TestCase):
    def test_layout(self):
        a=b.inspect(b.sample())
        self.assertEqual((a['Format'],a['CPU'],a['Type'],a['Sections']),('PE32+','x64','DLL',(('.demo',512),)))
        self.assertIn('Identical SHA-256',b.describe(a,a))
    def test_compare(self):
        data=bytearray(b.sample())
        struct.pack_into('<H',data,132,332)
        struct.pack_into('<HH',data,150,2,267)
        a=b.describe(b.inspect(data),b.inspect(b.sample()))
        for text in ('Different SHA-256','x64 -> x86','DLL -> EXE','PE32+ -> PE32'):
            self.assertIn(text,a)
    def test_bad(self):
        for size in (0,2,64,129,300,429,1023):
            with self.assertRaises(ValueError): b.inspect(b.sample()[:size])
        for pos in (60,128,134,148,152,408,412):
            data=bytearray(b.sample())
            data[pos:pos+4]=bytes([255])*4
            with self.assertRaises(ValueError):b.inspect(data)
    def test_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'fictional.dll'
            p.write_bytes(b.sample())
            self.assertEqual(b.read_local(p),b.sample())
            with p.open('ab') as f:f.truncate(b.LIMIT+1)
            with self.assertRaises(ValueError):b.read_local(p)
            with self.assertRaises(ValueError):b.read_local(p.with_suffix('.txt'))
    def test_desk(self):
        root=tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        app=Desk(root)
        app.page='Reverse'
        app.draw()
        with self.assertRaises(Denied):app.analyze('Sample')
        app.start()
        app.analyze('Sample')
        app.draw()
        root.update_idletasks()
        self.assertIn('.demo',app.analysis)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'sample.exe'
            p.write_bytes(b.sample())
            with patch('desk.filedialog.askopenfilename',return_value=str(p)):
                app.analyze('Compare')
                self.assertIn('Identical SHA-256',app.analysis)
        app.select('gym-b')
        self.assertIsNone(app.reference)
        app.page='Reverse'
        app.analyze('Sample')
        app.stop()
        self.assertIsNone(app.reference)
        self.assertNotIn('.demo',app.analysis)
        self.assertNotIn('.demo',str(app.lab.spaces))

if __name__=='__main__':unittest.main(verbosity=2)
