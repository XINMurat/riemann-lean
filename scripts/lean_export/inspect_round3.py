from pathlib import Path
import sys,json,sqlite3,mmap,struct
sys.path.insert(0,r'C:\TRAE\riemann-lean\scripts\lean_export')
import export_reader as r
out=r.OUT
old=json.loads((out/'solution-targets.json').read_text(encoding='utf-8'))
targets=list(dict.fromkeys([x['name'] for x in old]+['UpperTheory.TP.tLift_holds_k','UpperTheory.One.Join.automorphic_window_of_inputs']))
r.query('solution',targets)
folder=r.ART/'solution-index'
with sqlite3.connect(folder/'index.sqlite') as db, (folder/'data.ndjson').open('rb') as raw, (folder/'expr-offsets.bin').open('rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as ix:
    def name(n):
        return db.execute('SELECT full FROM names WHERE id=?',(n,)).fetchone()[0]
    def expr(i):
        raw.seek(struct.unpack_from('<Q',ix,i*8)[0]);return json.loads(raw.readline())
    count=[0]
    def tree(i,ctx=()):
        count[0]+=1
        if count[0]>100000:raise RuntimeError('Type expansion budget exceeded')
        o=expr(i); result={'expr_id':i}
        for k,v in o.items():
            if k=='ie':continue
            if k in ('forallE','lam'):
                label=(name(v['name']) or '_')+'@'+str(len(ctx))
                result[k]={'binder':label,'binder_info':v.get('binderInfo'),'type':tree(v['type'],ctx),'body':tree(v['body'],ctx+(label,))}
            elif k=='app':result[k]={'fn':tree(v['fn'],ctx),'arg':tree(v['arg'],ctx)}
            elif k=='const':result[k]={'name':name(v['name']),'universe_ids':v['us']}
            elif k=='bvar':
                if v>=len(ctx):raise ValueError('Unbound variable')
                result[k]={'index':v,'binder':ctx[-1-v]}
            elif k=='sort':result[k]={'universe_id':v}
            else:raise ValueError('Unsupported type expression '+k)
        return result
    target='UpperTheory.GalStar.RecNotion._proof_1'
    row=db.execute('SELECT body FROM declarations JOIN names ON names.id=declarations.name_id WHERE full=?',(target,)).fetchone()
    d=json.loads(row[0]);t=tree(d['type'])
    (out/'generated-proof-type.json').write_text(json.dumps({'name':target,'scope':'Exact type expression structure with resolved names and bound-variable references; universe IDs retained, not pretty-printed Lean or kernel verification.','declaration':d,'type_tree':t},ensure_ascii=False,indent=2),encoding='utf-8')
    def show(t):
        if 'const' in t:return t['const']['name']
        if 'bvar' in t:return t['bvar']['binder']
        if 'sort' in t:return 'Sort(level#'+str(t['sort']['universe_id'])+')'
        if 'app' in t:return '('+show(t['app']['fn'])+' '+show(t['app']['arg'])+')'
        if 'forallE' in t:
            v=t['forallE'];return 'forall '+v['binder']+' : '+show(v['type'])+',\n'+show(v['body'])
        raise ValueError(t)
    s=show(t)
    (out/'generated-proof-type.txt').write_text('Diagnostic notation; universe arguments on constants omitted here; see JSON.\n'+s+'\n',encoding='utf-8')
    print(s)
