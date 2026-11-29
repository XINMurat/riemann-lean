from pathlib import Path
import json,hashlib,subprocess
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'rontgen-out'/'lean-export'; SRC=ROOT/'lean'
rows=json.loads((OUT/'solution-targets.json').read_text(encoding='utf-8'))
main='src/Main.lean'; kernels='src/Supplements/Kernels/MainTheorems.lean'
conclusion='src/Development/AutomorphicArithmetic/CharacterBoxes/MainConclusion.lean'
row='src/Development/AutomorphicArithmetic/Foundations/GaloisRepresentations/IntegralStructures/RowSrc.lean'
mapping={'riemannHypothesis':(main,4),'rhOfAll':(kernels,9),'allChi':(kernels,7),'UpperTheory.FinalTheorems.everyCharacter':(conclusion,10),'UpperTheory.FinalTheorems.everyCharacter_of_row':(conclusion,7),'UpperTheory.Gal.Int.galoisLocalGlobalStrong_recParameter':(row,6)}
# Keep the first report scoped to its six declarations as queries expand.
by_name = {x['name']: x for x in rows}
missing = sorted(set(mapping) - set(by_name))
if missing:
    raise ValueError(f'Required first-round declarations missing: {missing}')
rows = [by_name[name] for name in mapping]
for x in rows:
    path,line=mapping[x['name']];data=(SRC/path).read_bytes();lines=data.decode('utf-8-sig').splitlines();decl=lines[line-1]
    short=x['name'].rsplit('.',1)[-1]
    assert decl.startswith('theorem ') and (x['name'] in decl or ('theorem '+short+' ') in decl)
    if x['name'].startswith('UpperTheory.Gal.Int.'):
        assert 'namespace UpperTheory.Gal.Int' in lines[:line]
    x['source_mapping']={'status':'declaration-name-and-namespace-matched','path':path,'line':line,'file_sha256':hashlib.sha256(data).hexdigest(),'statement_equivalence':'not-independently-checked'}
(OUT/'mapped-targets.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
edges=set();omitted=0;same=0
for x in rows:
    for name in x['proof_dependencies']:
        if name not in mapping:omitted+=1;continue
        a=mapping[x['name']][0];b=mapping[name][0]
        if a==b:same+=1;continue
        edges.add((a,b))
probe={'sonda':'lean-export-direct-proof-references','commit':'746d36d36c7341429356123d8177253f82549ea2','tier':'K','oz_test':'4/4 integration tests passed','kontrol':'Synthetic result uses lemma; unused excluded; corrupted input and nonsequential expression ID rejected. Challenge riemannHypothesis contains sorryAx; solution riemannHypothesis references rhOfAll.','edges':[{'from':a,'to':b} for a,b in sorted(edges)],'scope':'Only six mapped declarations, direct constant references in proof terms, not tactic trace or independent proof verification','unmapped_reference_occurrences':omitted,'same_file_reference_occurrences':same,'export_sha256':'5ea74b912147c5c93cc2b6d70cc727cf908df2f62ac6a20480a3fa02f6be244e'}
(OUT/'sonda.json').write_text(json.dumps(probe,ensure_ascii=False,indent=2),encoding='utf-8')
text=['# Röntgen: açık ispat terimleri — ilk altı bildirim','','## Kapsam','Bu rapor yayımlanmış ispat verisinden doğrudan sabit referanslarını çıkarır. Lean derlenmedi, ispat yeniden doğrulanmadı. Kaynak eşleşmesi bildirim adı ve namespace düzeyindedir; kaynak ile ispat terimi arasında bağımsız anlamsal eşdeğerlik kontrolü yapılmadı. Taktik ara hedefleri bu çıktıda yok. Açıklama ikinci bir okuyucu tarafından denetlenmedi.','','## Kaynak bağlantıları','']
for x in rows:
    m=x['source_mapping'];text += [f"### {x['name']}",f"Kaynak: [{m['path']}:{m['line']}]({(SRC/m['path']).as_posix()}:{m['line']})",'',f"Tipte {len(x['type_dependencies'])}, gövdede {len(x['proof_dependencies'])} doğrudan sabit referansı bulundu.",'', 'Gövde: '+', '.join('`'+d+'`' for d in x['proof_dependencies']), '']
text+=['## Kaynak taramasına eklenen bilgi','','`everyCharacter_of_row` için kaynakta kısa görünen kurulum, açık terimde `UpperTheory.LiteratureTheorems.OpenLiteratureStatements.mk` paket kurucusuna dönüşüyor. Kaynakta doğrudan yazılmayan `UpperTheory.GalStar.RecNotion._proof_1` ve alan/topoloji örnekleri de terimde yer alıyor. Bunlar ek matematiksel buluş veya taktiğin arama geçmişi olarak yorumlanmamalı.','','`galoisLocalGlobalStrong_recParameter` gövdesi yalnız `galoisRepresentations_of_thetaLift` ve `tLiftK` sabitlerine doğrudan referans veriyor. Tipindeki çok sayıda altyapı referansı ayrı tutuluyor.','','## Sonda kullanımı','','`sonda.json` dosyası mevcut Röntgen config dosyasının `probe_results` listesine eklenebilir. Repo kökü `lean/` olmalı; yollar `src/` ile başlıyor. Mevcut config ve pano bu çalışmada değiştirilmedi. Bildirim düzeyi ayrıntılar `mapped-targets.json` içinde korunur. Dosya grafiğinde aynı dosya bağlantıları atlanır; eşleştirilmemiş bağımlılıklar raporda sayılır.','','## Sonraki açıklama soruları','','- `every_character_of_literature_of_vWin` ve `vwin_of_row` içindeki gerçek matematiksel geçişleri açmak.','- `RecNotion._proof_1` üretilmiş bildirimini sorgulamak; kaynak satırı uydurmadan görevini anlamak.','- `tLiftK` ve `galoisRepresentations_of_thetaLift` için tip/gövde karşılaştırmasını sürdürmek.','- Yalnız nihai terimin yetmediği adımlar için taktik izini ayrıca toplamak.']
(OUT/'EXPLANATION.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
print('Mapped',len(rows),'declarations; file edges',len(edges),'unmapped reference occurrences',omitted)
