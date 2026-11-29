"""Resume the verified-source download with four bounded HTTP range workers."""
from pathlib import Path
import concurrent.futures, urllib.request, json, time, hashlib, shutil
import export_reader as r
NAME='solution.ndjson.zst';TOTAL=7699933588
p=r.ART/(NAME+'.part'); final=r.ART/NAME; state=r.ART/'download-ranges.json'
if final.exists():
    assert r.sha(final)==r.expected(NAME);print('Already complete');raise SystemExit
if state.exists():job=json.loads(state.read_text())
else:
    prefix=p.stat().st_size if p.exists() else 0
    step=(TOTAL-prefix+3)//4
    job={'prefix':prefix,'total':TOTAL,'ranges':[[start,min(start+step,TOTAL)-1] for start in range(prefix,TOTAL,step)]}
    state.write_text(json.dumps(job))

def fetch(item):
    n,(start,end)=item; part=r.ART/(NAME+f'.range{n}')
    for attempt in range(5):
        have=part.stat().st_size if part.exists() else 0
        if have==end-start+1:return
        if have>end-start+1:raise ValueError('Oversized range')
        req=urllib.request.Request(r.BASE+NAME,headers={'Range':f'bytes={start+have}-{end}'})
        try:
            with urllib.request.urlopen(req,timeout=90) as response:
                wanted=f'bytes {start+have}-{end}/{TOTAL}'
                if response.status!=206 or response.headers.get('Content-Range')!=wanted:raise ValueError('Range not honored: '+str(response.headers))
                with part.open('ab') as f:
                    while chunk:=response.read(1024*1024):
                        f.write(chunk)
                        if f.tell()>end-start+1:raise ValueError('Range overflow')
                        if shutil.disk_usage(r.ART).free<40*1024**3:raise RuntimeError('Disk reserve reached')
        except (OSError,TimeoutError) as e:
            if attempt==4:raise
            print('retry',n,str(e),flush=True);continue
    if part.stat().st_size!=end-start+1:raise ValueError('Short range')
t=time.monotonic()
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    futures=[pool.submit(fetch,item) for item in enumerate(job['ranges'])]
    while not all(f.done() for f in futures):
        concurrent.futures.wait(futures,timeout=15)
        total=job['prefix']+sum(x.stat().st_size for x in r.ART.glob(NAME+'.range*'))
        progress={'stage':'download','bytes':total,'total':TOTAL,'percent':round(total/TOTAL*100,2),'seconds':round(time.monotonic()-t)}
        (r.OUT/'solution-download-progress.json').write_text(json.dumps(progress));print(json.dumps(progress),flush=True)
    for f in futures:f.result()
# Restartable assembly into a separate file; input parts remain intact.
assembled=r.ART/(NAME+'.assembling')
with assembled.open('wb') as out:
    with p.open('rb') as inp:shutil.copyfileobj(inp,out,4*1024*1024)
    for n in range(len(job['ranges'])):
        with (r.ART/(NAME+f'.range{n}')).open('rb') as inp:shutil.copyfileobj(inp,out,4*1024*1024)
assert assembled.stat().st_size==TOTAL
assert r.sha(assembled)==r.expected(NAME),'Hash mismatch'
assembled.rename(final)
(r.OUT/'solution-download-complete.json').write_text(json.dumps({'bytes':TOTAL,'sha256':r.sha(final),'url':r.BASE+NAME,'verified':True}))
print('Download complete and SHA-256 verified',flush=True)
