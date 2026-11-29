import contextlib, hashlib, importlib.util, io, json, tempfile, unittest
from pathlib import Path
from compression import zstd
import export_reader as reader

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.old=(reader.ART,reader.OUT)
        reader.ART=Path(self.tmp.name)/'art';reader.OUT=Path(self.tmp.name)/'out'
        reader.ART.mkdir();reader.OUT.mkdir()
    def tearDown(self):
        reader.ART,reader.OUT=self.old;self.tmp.cleanup()
    def fixture(self, bad=False):
        records=[{'meta':{'format':{'version':'3.1.0'},'lean':{'version':'4.33.1'}}},
          {'in':1,'str':{'pre':0,'str':'Goal'}},{'in':2,'str':{'pre':0,'str':'lemma'}},
          {'in':3,'str':{'pre':0,'str':'unused'}},{'in':4,'str':{'pre':0,'str':'result'}},
          {'ie':0,'sort':0},{'ie':1,'const':{'name':1,'us':[]}},
          {'ie':2,'const':{'name':2,'us':[]}},
          {'ie':3,'app':{'fn':2,'arg':1}},
          {'axiom':{'name':1,'type':0}}, {'axiom':{'name':2,'type':1}},
          {'axiom':{'name':3,'type':1}},
          {'thm':{'name':4,'type':1,'value':3}}]
        if bad:records[7]['ie']=99
        raw=b''.join((json.dumps(r,separators=(',',':'))+'\n').encode() for r in records)
        packed=zstd.compress(raw);(reader.ART/'test.ndjson.zst').write_bytes(packed)
        (reader.OUT/'SHA256SUMS').write_text(hashlib.sha256(packed).hexdigest()+'  test.ndjson.zst\n'+hashlib.sha256(raw).hexdigest()+'  test.ndjson\n')
    def test_index_and_query(self):
        self.fixture()
        with contextlib.redirect_stdout(io.StringIO()):reader.build('test');reader.query('test',['result','missing'])
        result=json.loads((reader.OUT/'test-targets.json').read_text())
        self.assertEqual(result[0]['type_dependencies'],['Goal'])
        self.assertEqual(result[0]['proof_dependencies'],['Goal','lemma'])
        self.assertNotIn('unused',result[0]['proof_dependencies'])
        self.assertEqual(result[1]['status'],'not-in-export')
    def test_bad_index_has_no_success_marker(self):
        self.fixture(True)
        with self.assertRaises(ValueError):reader.build('test')
        self.assertFalse((reader.ART/'test-index'/'complete.json').exists())
    def test_corrupted_download_rejected(self):
        self.fixture();p=reader.ART/'test.ndjson.zst';p.write_bytes(p.read_bytes()+b'bad')
        with self.assertRaises(ValueError):reader.build('test')
    def test_expression_cases(self):
        self.assertEqual(reader.children({'lam':{'type':1,'body':2}}),[1,2])
        self.assertEqual(reader.children({'proj':{'struct':3}}),[3])
        self.assertEqual(reader.children({'mdata':{'expr':4}}),[4])
        with self.assertRaises(ValueError):reader.children({'unknown':1})
if __name__=='__main__':unittest.main()
