"""Read Lean export 3.1.0 without Lean. Analysis only, never a proof checker.
Stores NDJSON on disk, 8-byte expression offsets, names/declarations in SQLite.
"""
import argparse, hashlib, json, os, sqlite3, struct, time, shutil, urllib.request, sys, mmap
from pathlib import Path
from compression import zstd
sys.stdout.reconfigure(encoding='utf-8')
BASE='https://math.mit.edu/~drew/grh/'
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'rontgen-artifacts'; OUT=ROOT/'rontgen-out'/'lean-export'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def expected(name):
    for line in (OUT/'SHA256SUMS').read_text().splitlines():
        parts=line.split()
        if len(parts)==2 and parts[1]==name:return parts[0]
    raise ValueError('No published hash: '+name)
def download(name):
    ART.mkdir(exist_ok=True); p=ART/name; partial=ART/(name+'.part')
    if p.exists():
        if sha(p)!=expected(name):raise ValueError('Existing download hash mismatch')
        print('Already downloaded and verified',name,flush=True); return
    start=partial.stat().st_size if partial.exists() else 0
    req=urllib.request.Request(BASE+name,headers={'Range':f'bytes={start}-'} if start else {})
    with urllib.request.urlopen(req,timeout=90) as r:
        if start and (r.status!=206 or not r.headers.get('Content-Range','').startswith(f'bytes {start}-')):
            raise ValueError('Server did not honor resume range')
        total=start+int(r.headers['Content-Length']); t=time.monotonic(); last=t
        with partial.open('ab' if start else 'wb') as f:
            while chunk:=r.read(4*1024*1024):
                f.write(chunk)
                if time.monotonic()-last>15:
                    print(json.dumps({'downloaded':f.tell(),'total':total,'elapsed':round(time.monotonic()-t)}),flush=True); last=time.monotonic()
                if shutil.disk_usage(ART).free<40*1024**3:raise RuntimeError('40 GiB disk reserve reached')
    if partial.stat().st_size!=total or sha(partial)!=expected(name):raise ValueError('Download integrity failed')
    partial.rename(p); print('Verified download',name,total,flush=True)

def children(o):
    if 'app' in o:return [o['app']['fn'],o['app']['arg']]
    if 'lam' in o or 'forallE' in o:
        d=o.get('lam',o.get('forallE')); return [d['type'],d['body']]
    if 'letE' in o:
        d=o['letE'];return [d['type'],d['value'],d['body']]
    if 'proj' in o:return [o['proj']['struct']]
    if 'mdata' in o:return [o['mdata']['expr']]
    if any(k in o for k in ('bvar','sort','const','natVal','strVal')):return []
    raise ValueError('Unsupported expression '+str(o)[:200])

def build(stem):
    source=ART/(stem+'.ndjson.zst'); folder=ART/(stem+'-index')
    if sha(source)!=expected(source.name):raise ValueError('Compressed hash mismatch')
    folder.mkdir(exist_ok=True)
    if (folder/'complete.json').exists():print('Index already complete');return
    if any(folder.iterdir()):raise RuntimeError('Incomplete index exists; inspect before retry')
    db=sqlite3.connect(folder/'index.sqlite')
    try:
        db.executescript('PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-65536; CREATE TABLE names(id INTEGER PRIMARY KEY,parent INTEGER,part TEXT,full TEXT); INSERT INTO names VALUES(0,0,"",""); CREATE TABLE declarations(name_id INTEGER PRIMARY KEY,kind TEXT,body TEXT);')
        counts={}; h=hashlib.sha256(); t=time.monotonic(); offset=0; next_expr=0; last=t; lines=0
        with zstd.open(source,'rb',options={zstd.DecompressionParameter.window_log_max:30}) as inp, (folder/'data.ndjson').open('wb') as raw, (folder/'expr-offsets.bin').open('wb') as ix:
            for line in inp:
                o=json.loads(line); lines+=1; h.update(line); raw.write(line)
                if lines==1:
                    meta=o.get('meta',{});assert meta.get('format',{}).get('version')=='3.1.0',meta
                elif 'in' in o:
                    d=o.get('str',o.get('num')); parent=db.execute('SELECT full FROM names WHERE id=?',(d['pre'],)).fetchone()
                    if parent is None:raise ValueError('Missing parent name')
                    part=str(d.get('str',d.get('i'))); full=parent[0]+('.' if parent[0] else '')+part
                    db.execute('INSERT INTO names VALUES(?,?,?,?)',(o['in'],d['pre'],part,full));counts['names']=counts.get('names',0)+1
                elif 'ie' in o:
                    children(o)
                    if o['ie']!=next_expr:raise ValueError(f'Nonsequential expression index: {o["ie"]} expected {next_expr}')
                    ix.write(struct.pack('<Q',offset));next_expr+=1
                elif 'il' in o:counts['levels']=counts.get('levels',0)+1
                else:
                    kind=next(iter(o)); d=o[kind]
                    if kind=='inductive':
                        for sub in ('types','ctors','recs'):
                            for v in d[sub]:db.execute('INSERT INTO declarations VALUES(?,?,?)',(v['name'],sub,json.dumps(v,separators=(',',':'))))
                    elif kind in ('axiom','def','thm','opaque','quot'):
                        db.execute('INSERT INTO declarations VALUES(?,?,?)',(d['name'],kind,json.dumps(d,separators=(',',':'))))
                    else:raise ValueError('Unsupported record '+kind)
                    counts[kind]=counts.get(kind,0)+1
                offset+=len(line)
                if lines%100000==0:db.commit()
                if time.monotonic()-last>20:
                    db.commit(); status={'stem':stem,'lines':lines,'raw_bytes':offset,'expressions':next_expr,'seconds':round(time.monotonic()-t)}
                    (OUT/(stem+'-progress.json')).write_text(json.dumps(status));print(json.dumps(status),flush=True);last=time.monotonic()
                    if shutil.disk_usage(ART).free<40*1024**3:raise RuntimeError('40 GiB disk reserve reached')
        if h.hexdigest()!=expected(stem+'.ndjson'):raise ValueError('Uncompressed hash mismatch')
        db.execute('CREATE INDEX name_full ON names(full)');db.commit()
        result={'stem':stem,'meta':meta,'counts':counts,'expressions':next_expr,'lines':lines,'raw_bytes':offset,'seconds':round(time.monotonic()-t,2),'uncompressed_sha256':h.hexdigest(),'index_bytes':sum(p.stat().st_size for p in folder.iterdir()),'complete':True}
        (folder/'complete.json').write_text(json.dumps(result,indent=2));(OUT/(stem+'-metrics.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
    finally:
        db.close()

def query(stem,targets):
    folder=ART/(stem+'-index')
    if not (folder/'complete.json').exists():raise RuntimeError('Index incomplete')
    db=sqlite3.connect(folder/'index.sqlite')
    try:
        result=[]
        with (folder/'data.ndjson').open('rb') as raw,(folder/'expr-offsets.bin').open('rb') as fi:
            ix=mmap.mmap(fi.fileno(),0,access=mmap.ACCESS_READ)
            def expression(i):
                raw.seek(struct.unpack_from('<Q',ix,i*8)[0]);return json.loads(raw.readline())
            def deps(root):
                visited=set(); names=set();todo=[root]
                while todo:
                    i=todo.pop()
                    if i in visited:continue
                    visited.add(i)
                    if len(visited)>2000000:raise RuntimeError('Query budget exceeded; no partial success')
                    o=expression(i)
                    if 'const' in o:names.add(o['const']['name'])
                    if 'proj' in o:names.add(o['proj']['typeName'])
                    todo.extend(children(o))
                return sorted(db.execute('SELECT full FROM names WHERE id=?',(n,)).fetchone()[0] for n in names)
            for target in targets:
                row=db.execute('SELECT d.kind,d.body FROM declarations d JOIN names n ON n.id=d.name_id WHERE n.full=?',(target,)).fetchone()
                if not row:result.append({'name':target,'status':'not-in-export'});continue
                d=json.loads(row[1]);result.append({'name':target,'kind':row[0],'status':'export-observed','type_dependencies':deps(d['type']),'proof_dependencies':deps(d['value']) if 'value' in d else None,'source_mapping':'not-established','tactic_trace':'not-available'})
        ix.close()
        (OUT/(stem+'-targets.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
    finally:
        db.close()

def test():
    assert children({'ie':0,'app':{'fn':1,'arg':2}})==[1,2]
    assert children({'ie':0,'const':{'name':8,'us':[]}})==[]
    assert children({'ie':0,'letE':{'type':1,'value':2,'body':3}})==[1,2,3]
    try:children({'unknown':0})
    except ValueError:pass
    else:raise AssertionError('Unknown expression accepted')
    print('4/4 expression-reader tests passed')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['download','index','query','self-test']);p.add_argument('stem',nargs='?',default='challenge');p.add_argument('targets',nargs='*');a=p.parse_args()
    if a.action=='download':download(a.stem+'.ndjson.zst')
    elif a.action=='index':build(a.stem)
    elif a.action=='query':query(a.stem,a.targets or ['riemannHypothesis'])
    else:test()
