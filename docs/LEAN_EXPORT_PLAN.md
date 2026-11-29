# Röntgen — Lean ispat verisi entegrasyonu

Tarih: 2026-11-28
Amaç: Orijinal ispatı yeniden derlemeden yayımlanmış ispat terimlerini yerel kaynaklarla eşleştirip açıklama kapsamını artırmak. Bağımsız ispat doğrulaması yapılmayacak.

## Başlangıç
Kaynak commit: 746d36d36c7341429356123d8177253f82549ea2
Lean: 4.33.1; Mathlib: 0df444a360eaa60ab8c11dca51a86af692955474
Röntgen commit: 149404ed5d8c16bb26e0d0f0ea6cfe0fec181d77
RAM: 31.7 GiB; başlangıç boş disk: 226.5 GiB.
Hazır cache ile kaynak src ağacı kimliği farklı; eşleşme henüz kanıtlanmadı.

## Görevler ve kabul ölçütleri
- [x] P0: Yerel kaynakları ve kapasiteyi incele; planı oluştur.
- [x] P1: Yayın sayfası, gerçek indirme URL ve hash listesini al; erişim/boyut kontrolü yap.
- [x] P2: Küçük challenge verisiyle formatı sına. Challenge içindeki sorry ispat değildir. Bilinmeyen formatta dur.
- [x] P3: Disk tabanlı isim/ifade/bildirim indeksi kur. Tip ve gövde bağımlılıklarını ayır; pozitif/negatif/bozuk-girdi testlerini geçir.
- [x] P4: Pilot RAM/disk/süre ölçümü yap. En az 40 GiB boş disk koru; okuyucu RAM hedefi 8 GiB altı. Kaynak aşımında stratejiyi değiştir.
- [x] P5: Tam solution çıktısını devam ettirilebilir indir; boyut ve SHA-256 kontrolünü tamamla.
- [x] P6: Veriyi akışla indeksle; ilerlemeyi kaydet; tüm veriyi RAM'e alma.
- [x] P7: riemannHypothesis, rhOfAll, allChi, UpperTheory.FinalTheorems.everyCharacter için doğrudan bağımlılıkları çıkar.
- [ ] P8: Yayın provenance ve yerel kaynak eşleşmesini denetle. Kaynak eşleşmelerini kesin/aday/eşleşmedi ayır; üretilmiş isimlere satır uydurma.
- [x] P9: Ayrı sonda çıktısı ve açıklama raporu üret. Import, tip ve gövde bağlantılarını karıştırma; makine kapsamını okunan.tsv'ye katma.
- [ ] P10: Sonuçları kontrol et; çözülemeyen taktik-izi sorularını kaydet. Hazır Lean ortamını yalnız somut ihtiyaç varsa sonraki aşamaya al.

## Yerleşim
Plan: docs/LEAN_EXPORT_PLAN.md
Araçlar: scripts/lean_export/
Büyük veri ve indeks: rontgen-artifacts/ (Git dışında tutulacak)
Küçük ölçümler/provenance/raporlar: rontgen-out/lean-export/
Genel skill değişikliği: pilot başarılı olduktan sonra.

## Kaynaklar
https://math.mit.edu/~drew/grh/
https://github.com/homeowmorphism/riemann-hypothesis-original/blob/main/verification/CACHE.md
https://lean-lang.org/doc/reference/latest/External-Kernels/

## Günlük
2026-11-28: Plan oluşturuldu; indirme/kurulum henüz başlamadı.

2026-11-28: Challenge indirildi (46,881,299 bayt); sıkıştırılmış/açık SHA-256 doğrulandı. Export 3.1.0, Lean 4.33.1. Pilot 37.25 saniye, 6,112,241 ifade, 454,257,519 bayt disk; gözlenen RAM 182 MiB. İlk sorguda sorryAx bulundu. Tam indirme başladı; hız pilottan düşük, ölçüm sürüyor. P3 testleri henüz yalnız temel ifade testleri; genişletilecek.

Tam indirme tamamlandı: 7,699,933,588 bayt; SHA-256 doğrulandı. Paralel aşama yaklaşık 35 dakika. Kaynak denetimindeki UTF-8/uzun-yol hataları düzeltildi. Tam indeksleme başlatılıyor.

Kontrol: Tam indeksleme 5662.72 saniyede (94.38 dakika) tamamlandı. Açık veri SHA-256 eşleşti. Veri+indeks 74,193,299,396 bayt. Dört hedef sorgusu tamamlandı. P8 kaynak-bildirim eşleştirmesi ve P9 açıklama/sonda entegrasyonu henüz tamamlanmadı; taktik izleri elde edilmedi.

Altı bildirim için kaynak adı/namespace/satır eşleşmesi tamamlandı; anlamsal eşdeğerlik bağımsız denetlenmedi. rontgen-out/lean-export/EXPLANATION.md, mapped-targets.json ve sonda.json oluşturuldu. Sonda 3 dosya bağlantısı içeriyor; 33 eşleşmemiş referans oluşumu açıkça sayılıyor. 4 entegrasyon testi geçti. Mevcut pano/config değiştirilmedi. Taktik izleri ve ikinci okuyucu denetimi bekliyor.


İkinci açıklama turu: 11 bildirim sorgulandı, 10 kaynak adı/namespace eşleşmesi; üretilmiş _proof_1 kaynak eşleştirmesi açık. EXPLANATION-ROUND2.md ve mapped-targets-round2.json üretildi. Taktik geçmişi ve tam matematiksel yorum henüz yok.

Üçüncü tur: 13 bildirim, 12 kaynak adı/namespace eşleşmesi. _proof_1 tam tip ağacı çıkarıldı: Field/Algebra girdileri altında Module.IsTorsionFree E Ω. Universe kimlikleri korunuyor, seviyeler çözülmedi. EXPLANATION-ROUND3.md ve mapped-targets-round3.json oluşturuldu. Taktik geçmişi ve bağımsız doğrulama açık.


## Pano ve rehber uygulaması — 2026-11-28
- [x] Tek ortak veri: lean-export/bildirimler.json; 13 kart, 248 tip/gövde bağlantısı, 96 sorgulanmamış hedef.
- [x] pano.html: bildirim seçimi/arama, tip-gövde filtresi, bir adımlık bağımlılık görünümü, girişler/sonuç/rol/açık soru kartları, ham kanıt ayrıntısı, TR/EN.
- [x] Eski pano/index.html girişinden yeni bölüme bağlantı; üretim betiğinde de korunuyor.
- [x] Okuma rehberi: eski kaynak turları ile export turlarının eşleştirilmesi; kapsam dışı durumlarının güncellenmesi; bölüm bazında ikinci okuyucu durumu.
- [x] Kaynak tanımlarına dayalı sözlük ve kaynak/export kimlikleri.
- [x] Genel Röntgen: isteğe bağlı bildirim paneli, şema, kanıt sözleşmesi ve belge şablonu.
- [x] Kod kontrolleri: mevcut pano 20/20, yeni veri/gömme testleri 9/9, export okuyucu 4/4; üç örnek kart, filtre, sorgulanmamış hedef, dil ve arama kod düzeyinde sınandı.
- [x] Gerçek tarayıcıda görsel/dar ekran testi (2026-11-29): pano.html 127.0.0.1 üzerinden yerel HTTP ile açıldı; masaüstü ve mobil emülasyonda (sayfanın bildirdiği genişlik 552 px) konsol hatası yok, yatay taşma yok, TR→EN geçişi çalışıyor. Yalnız ilk ekran ve dil düğmesi sınandı; filtre/arama etkileşimleri tarayıcıda tek tek denenmedi.
- [ ] Bağımsız okuyucu/kullanılabilirlik deneyi: yapılmadı; başarı iddiası yok.

P8 tüm repo-export anlamsal eşdeğerliği anlamında tamamlanmış değildir. 12 eşleşme ad/namespace ve dosya hash'i düzeyindedir. P10 görsel test ve bağımsız okuyucu sınırlarıyla açık tutulur.

İkinci deney: yedi kaynak temelli matematiksel geçiş kartı ve ayrıntılı rehber panoya eklendi. Önceki girdiler tur2/onceki-girdiler altında hash doğrulamasıyla korundu. Aynı sekiz soruda yalnız Q2, yazar değerlendirmesinde 0→2 oldu. Nedensel/bağımsız öğrenme sonucu değildir. Ayrıntı: rontgen-out/okuyucu-simulasyonu/tur2/SONUC-V2.md.
