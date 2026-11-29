from pathlib import Path
import json, sqlite3, hashlib
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'rontgen-out'; EXP=OUT/'lean-export'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
rows=load(EXP/'mapped-targets-round3.json')
# Editorial descriptions stay separate from measured edges. Both are carried into the panel.
notes=[
('Riemann hipotezi sonucunu rhOfAll üzerinden sunar.','Presents the Riemann hypothesis through rhOfAll.','rhOfAll','RiemannHypothesis'),
('EveryCharacter sonucunu RH sonucuna bağlar.','Connects EveryCharacter to RH.','allChi; Formalism.VW.rh_of_every','RiemannHypothesis'),
('Ana karakter sonucunu kısa bir adla sunar.','Exposes the main character result under a short name.','UpperTheory.FinalTheorems.everyCharacter','UpperTheory.EveryCharacter'),
('Galois satırını everyCharacter_of_row teoremine verir.','Supplies the Galois row to everyCharacter_of_row.','galoisLocalGlobalStrong_recParameter','UpperTheory.EveryCharacter'),
('Galois satırından literatür paketini ve VWin girdisini kurar.','Builds the literature package and VWin input from the Galois row.','h : Row0b (fun h rc => IsRecT h rc)','UpperTheory.EveryCharacter'),
('Theta girdisini Galois temsilleri sonucuna aktarır.','Passes the theta input to the Galois representation result.','galoisRepresentations_of_thetaLift; tLiftK','Row0b recT'),
('Aynı satır girdisini açık görüntü paketi ve VWin kuruluşunda kullanır.','Uses the same row input in the open-image package and VWin construction.','h; OpenImageCondition.mk h; baseChangeN','UpperTheory.Top.VWin'),
('Theta yükseltme sonucunu tLift_holds_k üzerinden sunar.','Exposes the theta-lift result through tLift_holds_k.','UpperTheory.TP.tLift_holds_k','UpperTheory.TP.TLiftK'),
('İki cisim arasındaki cebir yapısının modülünün torsiyonsuzluğunu sağlar.','Provides torsion-freeness of the module induced by an algebra structure between two fields.','{E Ω} [Field E] [Field Ω] [Algebra E Ω]','Module.IsTorsionFree E Ω'),
('Theta girdisini geometrik sonuçla birleştirerek Galois satırını elde eder.','Combines the theta input and a geometric result to obtain the Galois row.','up : TLiftK; geoOne_holds','Row0b recT'),
('Literatür paketi ve VWin girdisini karakter sonucunda birleştirir.','Combines the literature package and VWin in the character result.','O : OpenLiteratureStatements; hV : VWin','UpperTheory.EveryCharacter'),
('Araç paketini ve hgtEx_of_k stab2Cpt_k sonucunu theta teoremine verir.','Supplies the tools package and hgtEx_of_k stab2Cpt_k to the theta theorem.','tools_holds_k; hgtEx_of_k stab2Cpt_k','UpperTheory.TP.TLift_k'),
('Üç girdiye CM paketini ekleyerek VWin kuruluşuna aktarır.','Adds the CM package to three inputs and passes them to the VWin construction.','O : OpenImageCondition; bc : BaseChangeIsobaricN; gal : RowT','UpperTheory.Top.VWin')]
note_names=['riemannHypothesis', 'rhOfAll', 'allChi', 'UpperTheory.FinalTheorems.everyCharacter', 'UpperTheory.FinalTheorems.everyCharacter_of_row', 'UpperTheory.Gal.Int.galoisLocalGlobalStrong_recParameter', 'UpperTheory.One.vwin_of_row', 'UpperTheory.TP.K.tLiftK', 'UpperTheory.GalStar.RecNotion._proof_1', 'UpperTheory.Gal.Int.galoisRepresentations_of_thetaLift', 'UpperTheory.LiteratureTheorems.every_character_of_literature_of_vWin', 'UpperTheory.TP.tLift_holds_k', 'UpperTheory.One.Join.automorphic_window_of_inputs']
notes_by_name=dict(zip(note_names,notes))
assert set(x["name"] for x in rows)==set(notes_by_name), "Update editorial notes for changed selection"
with sqlite3.connect(ROOT/'rontgen-artifacts/solution-index/index.sqlite') as db:
    for x in rows:
        note=notes_by_name[x["name"]]
        d=json.loads(db.execute('SELECT body FROM declarations JOIN names ON names.id=declarations.name_id WHERE full=?',(x['name'],)).fetchone()[0])
        x['evidence']={'export':'solution.ndjson','type_expr_id':d['type'],'value_expr_id':d.get('value'),'reader':'scripts/lean_export/export_reader.py','reader_sha256':hashlib.sha256((ROOT/'scripts/lean_export/export_reader.py').read_bytes()).hexdigest()}
        x['explanation']={'summary':{'tr':note[0],'en':note[1]},'inputs':note[2],'output':note[3],'role':{'tr':note[0],'en':note[1]},'tier':'H','review':'author-only','open_question':{'tr':'Alt girdilerin matematiksel açıklaması ve bağımsız ikinci okuma açık.','en':'Mathematical explanation of lower inputs and independent second reading remain open.'}}
        if '_proof_1' in x['name']:
            x['explanation']['open_question']={'tr':'Üretildiği elaboration adımı ve kesin kaynak satırı bilinmiyor; universe seviyeleri çözülmedi.','en':'The elaboration step and exact source location are unknown; universe levels are unresolved.'}
        m=x['source_mapping']
        if isinstance(m,dict) and m.get('path'):
            data=(ROOT/'lean'/m['path']).read_bytes()
            assert hashlib.sha256(data).hexdigest()==m['file_sha256'],m['path']
            lines=data.decode('utf-8-sig').splitlines();start=m['line']-1
            end=start+1
            while end<len(lines) and lines[end].strip() and not lines[end].startswith(('theorem ','end')):end+=1
            x['source_excerpt']='\n'.join(lines[start:end]);x['excerpt_lines']=[start+1,end]
        else:x['source_excerpt']=None
        x['next_reading']= [n for n in x['proof_dependencies'] if n.startswith(('UpperTheory.','GlobalTheory.'))]
known={x['name'] for x in rows}
edges=[{'from':x['name'],'to':n,'kind':kind,'evidence':'export-direct-reference'} for x in rows for kind,key in [('type','type_dependencies'),('proof','proof_dependencies')] for n in x[key]]
frontier=sorted({e['to'] for e in edges}-known)
cov=load(OUT/'kapsam.json')
model={'schema_version':1,'updated':'2026-11-28','source_commit':'746d36d36c7341429356123d8177253f82549ea2','earlier_reading_commit':'54f24d40f22dda515b978dfacfb3164991d30317','export':{'url':'https://math.mit.edu/~drew/grh/','sha256':'5ea74b912147c5c93cc2b6d70cc727cf908df2f62ac6a20480a3fa02f6be244e','lean':'4.33.1','format':'3.1.0','hash_verified':True},'verification':{'kernel_rechecked':False,'source_semantic_equivalence':'not-independently-checked','tactic_trace':False,'second_reader':'not-performed'},'coverage':{'source_read_lines_recorded':cov['read_lines'],'source_total_lines':cov['source_lines'],'reading_ledger_date':'2026-11-26','note':'Historical reading ledger; export queries do not increase this count.','queried_declarations':len(rows),'source_matches':sum(bool(x['source_mapping'].get('path')) for x in rows)},'declarations':rows,'edges':edges,'frontier':frontier}
(EXP/'bildirimler.json').write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf-8')
# The guide and panel consume the same editorial records.
guide=['# Lean bildirimleri: okuma rehberi','', 'Güncelleme: 2026-11-28. Açıklamalar yazar yorumudur [H]; ikinci okuyucu denetimi yapılmadı. Doğrudan referanslar exporttan ölçüldü. Kaynak adı/namespace eşleşmesi anlamsal eşdeğerlik doğrulaması değildir.','',f"Kaynak commit: `{model['source_commit']}`. Export SHA-256: `{model['export']['sha256']}`.",'','[Panoya dön](../pano.html#declarations) · [Ortak veri](bildirimler.json)','','## Eski ve yeni incelemelerin ilişkisi','','| Kaynak okuma turu | Export incelemesinin katkısı | Açık kalan |','|---|---|---|','| 1: ana gövde | İlk export turu ana zincirin doğrudan referanslarını gösterdi. | Alt girdilerin tümü izlenmedi. |','| 2: VWin ve Galois kapıları | Export tur 2–3 paket kurucularını ve örtük yardımcı ispatı ayırdı. | Paketlerin tüm matematiksel içeriği açıklanmadı. |','| 3–4: VWin sayımları ve ev sahibi | Bu turlara yeni export doğrulaması yapılmadı. | Önceki kaynak açıklamalarının sınırları geçerli. |','| 5: Galois kaynakları | tLiftK → tLift_holds_k geçişi ve geometri girdisi incelendi. | Tools_k alanlarının matematiksel anlamı açık. |','| 6: cisim bağlantısı | Yeni export incelemesi yapılmadı. | İkinci okuyucu denetimi açık. |','','## Bildirim kartları','']
for i,x in enumerate(rows):
    e=x['explanation'];m=x['source_mapping']
    guide += [f"### {x['name']}",'',e['summary']['tr'], '',f"- Varsayımlar/girdiler (özet): `{e['inputs']}`",f"- Sonuç (özet): `{e['output']}`",f"- Zincirdeki rolü [H]: {e['role']['tr']}",f"- Açık soru: {e['open_question']['tr']}",'- İkinci okuyucu: yapılmadı.',f"- Export dayanağı: tip ifadesi `{x['evidence']['type_expr_id']}`, gövde ifadesi `{x['evidence']['value_expr_id']}`."]
    if m.get('path'):guide += [f"- Kaynak: [{m['path']}:{m['line']}](../../lean/{m['path']}); SHA-256 `{m['file_sha256']}`."]
    else:guide += ['- Kaynak satırı eşleştirilemedi. [Tip ağacı](generated-proof-type.json) kullanılabilir.']
    guide += ['- Sonraki okuma: '+(', '.join('`'+n+'`' for n in x['next_reading']) or 'Ham tip/gövde referanslarına bakın.'),'']
guide += ['','## Matematiksel geçiş eki','','[Aritmetik sınırdan sıfırsızlığa](MATEMATIKSEL-GECIS.md): pencere, integral ve epsilon seçimi; açık kalan alt ispatlarla birlikte.']
(EXP/'OKUMA-REHBERI.md').write_text('\n'.join(guide)+'\n',encoding='utf-8')
print('Built',len(rows),'cards,',len(edges),'typed edges,',len(frontier),'unqueried targets')
