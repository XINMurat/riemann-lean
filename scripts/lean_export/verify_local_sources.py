from pathlib import Path
import hashlib,json,time
root=Path(r'C:\TRAE\riemann-lean');out=root/'rontgen-out'/'lean-export'
t=time.monotonic();ok=0;bad=[]
for line in (root/'manifests'/'files.sha256').read_text(encoding='utf-8').splitlines():
    if not line.strip():continue
    digest,name=line.split(None,1); name=name.strip()
    path=Path('\\?\'+str(root/name))
    try:
        with path.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=digest:bad.append(name)
        else:ok+=1
    except OSError as e:bad.append({'path':name,'error':str(e)})
    if (ok+len(bad))%25000==0:print('checked',ok+len(bad),'mismatches',len(bad),flush=True)
result={'manifest':'manifests/files.sha256','matched':ok,'mismatches':bad,'seconds':round(time.monotonic()-t,2),'scope':'local files against local published-archive manifest; not independent exporter/source correspondence'}
(out/'source-manifest-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
