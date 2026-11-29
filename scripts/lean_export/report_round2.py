from pathlib import Path
import json,hashlib
root=Path(r'C:\TRAE\riemann-lean');out=root/'rontgen-out'/'lean-export';src=root/'lean'
rows=json.loads((out/'solution-targets.json').read_text(encoding='utf-8'))
base='src/Development/AutomorphicArithmetic/'
paths={
'UpperTheory.One.vwin_of_row':base+'AutomorphicVarieties/ModularityArgument/ThresholdArguments/DenseThresholdCases/VwinOfRow.lean',
'UpperTheory.TP.K.tLiftK':base+'Foundations/GaloisRepresentations/ThetaParseval/ThetaKernels/TLiftK.lean',
'UpperTheory.Gal.Int.galoisRepresentations_of_thetaLift':base+'Foundations/GaloisRepresentations/IntegralStructures/GaloisRepresentationsOfThetaLift.lean',
'UpperTheory.LiteratureTheorems.every_character_of_literature_of_vWin':base+'ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/EveryCharacterOfLiteratureOfVWin.lean'}
prior={x['name']:x for x in json.loads((out/'mapped-targets.json').read_text(encoding='utf-8'))}
for x in rows:
    if x['name'] in prior:x['source_mapping']=prior[x['name']]['source_mapping'];continue
    if x['name'] not in paths:
        x['source_mapping']={'status':'generated-declaration-source-not-established'};continue
    path=paths[x['name']];data=(src/path).read_bytes();lines=data.decode('utf-8-sig').splitlines();short=x['name'].rsplit('.',1)[-1]
    hits=[(i+1,line) for i,line in enumerate(lines) if line.startswith('theorem '+x['name']+' ') or line.startswith('theorem '+short+' ')]
    assert len(hits)==1,(x['name'],hits)
    ln,decl=hits[0]
    if decl.startswith('theorem '+short+' '):assert 'namespace UpperTheory.Gal.Int' in lines[:ln]
    x['source_mapping']={'status':'declaration-name-and-namespace-matched','path':path,'line':ln,'file_sha256':hashlib.sha256(data).hexdigest(),'statement_equivalence':'not-independently-checked'}
(out/'mapped-targets-round2.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
report=['# İkinci tur: VWin, theta girdisi ve üretilmiş yardımcı ispat','','## Sonuç ve sınır','11 bildirim sorgulandı; 10 bildirim kaynak adı/namespace ile eşleşti. Üretilmiş RecNotion._proof_1 için kaynak satırı atanmadı. Bu rapor nihai terim referanslarını inceler; matematiksel doğruluk veya taktiğin çalışma geçmişi hakkında bağımsız onay vermez. İkinci okuyucu denetimi yapılmadı.','','## Yapısal bulgular','',
'1. `vwin_of_row`: Gövdede `automorphic_window_of_inputs`, `OpenImageCondition.mk` ve `baseChangeN` bulunuyor. Kaynakta aynı h girdisi hem paket kurucusuna hem son argümana veriliyor. Tipte görünen altyapı sabitleri ayrı tutuldu.',
'2. `tLiftK`: Gövde yalnız `UpperTheory.TP.tLift_holds_k` sabitine başvuruyor. Bu bildirim theta inşasının açıklaması değildir; okumayı o sonraki bildirime yönlendirir.',
'3. `galoisRepresentations_of_thetaLift`: Kaynak, theta girdisini `geoOne_holds` ile birlikte `galoisLocalGlobalStrong_of_geometry_lift` teoremine verir. Açık terim referansları bu bağlantıyla uyumlu.',
'4. `RecNotion._proof_1`: Tip bağımlılıklarında `Module.IsTorsionFree`; gövdede `Module.Flat.isTorsionFree`, serbest/düz modül ve halka örnekleri bulunuyor. Bu, yardımcı bildirimin cebirsel altyapı ile ilişkili olduğuna işaret eder. Tam nicemli ifade henüz okunmadığından daha güçlü bir matematiksel yorum yapılmadı. Hangi tactic/instance-search adımıyla üretildiği elde edilmedi.',
'5. `every_character_of_literature_of_vWin`: Kaynakta O ve hV girdilerini birleştiren uzun bir uygulama var. Açık gövde 27 doğrudan sabit referansı içeriyor; bunlar lemma adları kadar tip ve projeksiyonları da kapsar. Bu nedenle sayı “27 matematiksel adım” anlamına gelmez.','',
'## Kaynaklar ve ölçülen bağımlılıklar','']
for x in rows[6:]:
    m=x['source_mapping'];report += ['### '+x['name'],'']
    if 'path' in m:report += [f"[{m['path']}:{m['line']}]({(src/m['path']).as_posix()}:{m['line']})",'']
    else:report += ['Kaynak eşleştirmesi yok; yalnız export bildirimi incelendi.','']
    report += [f"Tip: {len(x['type_dependencies'])} sabit. Gövde: {len(x['proof_dependencies'])} sabit.",'','Gövde referansları: '+', '.join('`'+n+'`' for n in x['proof_dependencies']),'']
report += ['## Sonraki sınırlı inceleme','','- `tLift_holds_k` ile `automorphic_window_of_inputs` gövdelerini açmak.','- Yardımcı `_proof_1` tipini bağlayıcıları ve argümanlarıyla okunabilir biçimde çıkarmak.','- Projeksiyon ve tip örneği bağlantılarını matematiksel lemma bağlantılarından görsel olarak ayırmak; ham referansları korumak.']
(out/'EXPLANATION-ROUND2.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
plan=root/'docs'/'LEAN_EXPORT_PLAN.md'
with plan.open('a',encoding='utf-8') as f:f.write('\nİkinci açıklama turu: 11 bildirim sorgulandı, 10 kaynak adı/namespace eşleşmesi; üretilmiş _proof_1 kaynak eşleştirmesi açık. EXPLANATION-ROUND2.md ve mapped-targets-round2.json üretildi. Taktik geçmişi ve tam matematiksel yorum henüz yok.\n')
print('round2: declarations',len(rows),'mapped',sum('path' in x['source_mapping'] for x in rows))
