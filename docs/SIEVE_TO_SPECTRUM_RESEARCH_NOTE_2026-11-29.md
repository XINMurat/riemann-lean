# sieve-to-spectrum ile araştırma bağlantısı — 29 Kasım 2026

> **Güncel durum (29 Kasım):** KS-05–08 dört deneyin hepsi çalıştırıldı ve kendi ölçütlerini geçti; özet aşağıdaki son ekte. Aradaki "çalıştırılmadı" ve "bekliyor" ifadeleri tasarım ve ara anları kaydeder.

Bu not, kullanıcının talebiyle iki proje arasındaki karşılaştırmayı kaydeder. Lean kaynaklarında değişiklik yapılmadı. Tam derleme, çekirdek yeniden doğrulaması veya RH/GRH ispatının doğruluğuna ilişkin hüküm içermez. [K] kaynak/kayıt gözlemi, [H] yorum, [S] sınanmamış tohumdur.

## Karşı proje ve önceki okuma

Yerel proje: C:/TRAE/arastirma/sieve-to-spectrum. Önceki karşılaştırma docs/tr/11-alpoge-ispati-ve-merdiven.md içinde 26 Kasım 2026 tarihliydi. Aynı yazıya 29 Kasım güncellemesi, İngilizce eşine paralel ek ve yeni deney önerileri eklendi. Bu yollar yereldir; taşınabilir yayımlanmış bağlantı oldukları varsayılmaz.

## Yeni temaslar

- [K] CharFamily.lean:10–46, Λχ ramp toplamı, karaktere göre düzeltmeli Gchi, pozitif ağırlıklı Gm ve WindowHyp tanımlarını verir. [H] Karşı projenin Tohum 3 asal-zeta/log L hattı buraya bir öğretici hesapla uzatılabilir.
- [K] MellinRamp.lean:10–11 tek rampanın dönüşümünü n^(−s)/(s(s−1)) olarak verir (n≥1, Re s>1). [H] Frekans okumasından analitik tekilliğe geçişi açıklayan en somut temas budur. Sonsuz toplam/integral değişiminin koşulları korunmalıdır.
- [K] CoreGm.lean:12, EAtH/CoreAtH girdileri altında tek taraflı büyüme sınırı verir. [H] Karşı projenin theta körlüğü deneyi yalnız FFT tepe konumlarını ölçtüğünden, ayrı bir büyüme ölçümüyle tamamlanabilir. Bu sayısal RH sınaması değildir.
- [K] DataArith.lean:39–40 yer ağırlığını log N(w)/[K:ℚ] olarak tanımlar. P03'teki dallanma ağırlıklı log p normalizasyonu, karşı projenin Λ/normalizasyon bölümleriyle ilişkilidir. Ga, Gm ve shaLen eşitlenmez.
- [K] P01-KAPANIS, fills üretici/taşıma zincirini ve bir üst kullanım yolunu kaynak/export kayıtlarıyla izler. Export okumak bağımsız kernel replay değildir. Önceki karşılaştırmanın yalnız import grafiğine dayanan sınırı bu ölçüde güncellenmiştir.

## Önerilen deneyler ve geri bildirim

| Kimlik | Görev | Lean okumasına olası katkı |
|---|---|---|
| KS-05 [S] | Sonlu Λχ ramp toplamı ile Mellin hesabını karşılaştırma | Katsayı, asal kuvveti, düzeltme ve yakınsaklık ayrımını görünür kılma |
| KS-06 [S] | Sentetik sinyalde frekans ve büyümeyi ayrı ölçme | Büyüme sınırının FFT tepesinden farklı işini açıklama |
| KS-07 [S] | Pozitifliği kaldıran işaretli kopya kontrolü | a_pos ve kutup iptalsizliği ihtiyacına karşı örnek modeli |
| KS-08 [S] | İyi pencerelerde aynı, aralarda farklı iki fonksiyon | Pencere nicemi ile küresel sınırın ayrımı |

Hiçbiri çalıştırılmadı veya Mizan'a kilitli önkayıt olarak aktarılmadı. Dış literatür taraması yapılmadığı için bütün tohumlar [S]. KS-07 gerçek CharFamily koşulunu kasıtlı ihlal eden kontrol, KS-08 ise gerçek L-fonksiyonu olmayan sentetik modeldir; bunlar kaynak teoremlerinin karşıörnekleri değildir.

Karşı projedeki kayıtlar:

- docs/tr/12-lean-sonrasi-kiyas-tohumlari.md
- docs/en/12-post-lean-kiyas-seeds.md
- docs/kiyas-seeds-2026-11-29.yaml

Önerilen geri bildirim: KS-05 uygulaması sırasında görülen notasyon, düzeltme ve kesme hatası sorunları yeni bir sonuç notunda kaydedilsin; kaynak açıklaması ve deney sonucu ayrı tutulsun. Küçük (q,d) çiftleri PairGood/ölçek koşulları kontrol edilmeden gerçek Host/VWin örneği diye sunulmasın.

## Bu depodaki dayanaklar

- [P01 kapanışı](../rontgen-out/okuyucu-simulasyonu/yol-plani/P01-KAPANIS.md)
- [Yer ağırlıkları](../rontgen-out/okuyucu-simulasyonu/yol-plani/P03-LW-NORMALIZASYON.md)
- [Mellin/Landau açıklaması](../rontgen-out/okuyucu-simulasyonu/yol-plani/P06-ANALITIK-ALTYAPI.md)
- [Güncel okuma yolu](../rontgen-out/okuyucu-simulasyonu/yol-plani/OKUMA-YOLU.md)
- [Karakter ailesi tanımı](../lean/src/Development/AutomorphicArithmetic/DedekindLFunctions/CharFamily.lean)

Röntgen dosyaları yerel çıktı olabilir; bu notun başka kopyasında bulunmaları garanti edilmez. Ana matematiksel kaynak lean/src ağacıdır.

## KS-05 sonuç eki — 29 Kasım 2026

Karşı projede KS-05 çalıştırıldı; önceki “çalıştırılmadı” ifadesi tasarım aşamasını kaydeder. Kalibrasyon sonrası, hedeflerden önce tolerans 1e-30 olarak kilitlendi. N=32, modül 1 ve modül 5'in dört karakteri, s=2 ve 2+i için 10 birleşim 40/60 basamakta geçti. En büyük integral/sonlu toplam farkı 1.6043e-42; 16 hatalı kontrol ayrıldı, dört değişmez kontrol geçti. Modül 1'de N=32,64,128 kuyruk kontrollerinin altısı da analitik sınır altında kaldı. N=32,s=2 kesme hatası yaklaşık 0.01444: integral hassasiyetiyle karıştırılmamalı.

Rapor: C:/TRAE/arastirma/sieve-to-spectrum/docs/tr/13-deney-tohum5-ramp-mellin.md
Ham kayıt: C:/TRAE/arastirma/sieve-to-spectrum/audit/ks05-results/results.json

Bu yalnız ham sonlu ramp toplamı ve Re s=2 kontrolüdür. Gchi düzeltmeleri, gerçek CharFamily/VWin kuruluşu, kritik şerit, RH veya Lean çekirdeği doğrulanmadı. KS-06–08 henüz çalıştırılmadı. Kıyas'ın tarihsel S kaydı korunuyor.

## KS-06 sonuç eki — 29 Kasım 2026

Karşı projede tek frekanslı exp(β(u−orta))cos(γu) sentetik deneyinde 48/48 örnek ve 16/16 grup kontrolü geçti. β=0.3,0.5,0.7; γ=14,21; iki pencere, 2048 örnek; temiz ve %1 RMS toplamsal Gauss gürültüsü. Önceden sabit eşikler kullanıldı. En büyük FFT frekans hatası 0.00146325, zarf β hatası 0.00376407. Aynı γ grubunda β değişirken FFT tepe yayılımı en fazla 0.00082576; zarf tahminleri β'leri ayırdı.

Bu, yalnız FFT tepe konumunun büyüme üssünü ölçen işlem olmadığını gösteren sentetik kontroldür. Tüm Fourier spektrumunun β bilgisine kör olduğu, gerçek Gm'nin büyüme sınırının doğrulandığı veya RH sonucu çıkarıldığı söylenmez. Tam sinyal uyumu aynı gözlemleri, fakat daha güçlü model yapısını kullanır; üstünlük iddiası yoktur.

Rapor: C:/TRAE/arastirma/sieve-to-spectrum/docs/tr/14-deney-tohum6-frekans-buyume.md
Ham kayıt: C:/TRAE/arastirma/sieve-to-spectrum/audit/ks06-results/results.json
KS-07/08 bekliyor. Lean kaynakları ve çekirdek doğrulama durumu bu deneyle değişmedi.

## KS-07 sonuç eki — 29 Kasım 2026

Karşı projede 14/14 tam sembolik kontrol ve dört araç kontrolü geçti. Aynı katkının (1,−1) ağırlıklı kopyaları sıfırlanıyor; aynı sıfır olmayan rezidülü kopyaların pozitif ağırlıklı toplamında rezidü (a+b)c≠0 kalıyor. Farklı kutuplu c/(s−ρ₁)−c/(s−ρ₂) ifadesinin rezidüleri c ve −c; c≠0,ρ₁≠ρ₂ altında özdeş sıfır değil.

Önemli sınır: pozitif ağırlıklar tek başına iptali önlemez. Bileşen rezidüleri zaten zıtsa (1,1) ağırlıklarıyla da tam iptal olur. Gerçek analitik zincirde çokluk/rezidü yapısı ayrıca gerekir. Bu soyut kontrol gerçek L-fonksiyonları, poleData/Landau veya Lean çekirdeği denetimi değildir. Negatif ağırlık örneği CharFamily.a_pos koşulunu kasıtlı ihlal eder.

Rapor: C:/TRAE/arastirma/sieve-to-spectrum/docs/tr/15-deney-tohum7-pozitiflik-iptal.md
Ham kayıt: C:/TRAE/arastirma/sieve-to-spectrum/audit/ks07-results/results.json
KS-08 henüz çalıştırılmadı. Önceki bekliyor ifadeleri tarihsel kayıttır.

## KS-08 sonuç eki ve seri kapanışı — 29 Kasım 2026

Karşı projede 18/18 tam kontrol ve araç kontrolleri geçti. Y_n=2^(3^n) için W=∪[Y_n,Y_n²] pencerelerinde f=0 ile g eşit; pencere aralarında (örneğin x=2Y_n²) g(x)=x. Ayrı cebirsel gerekçe: her sabit θ<1 için g(X_n)/X_n^θ sınırsız büyür, dolayısıyla "her Y₀'dan sonra bir iyi pencere" bilgisi "bir X₀'dan sonra her x için sınır" bilgisini vermez. Keyfi g bir CharFamily'den gelen Gm değildir; bu Landau kriterinin karşıörneği değil, WindowHypOfRpow.lean:27'deki nicem sırasının öğretici kontrolüdür.

Rapor: C:/TRAE/arastirma/sieve-to-spectrum/docs/tr/16-deney-tohum8-pencere-korlugu.md
Ham kayıt: C:/TRAE/arastirma/sieve-to-spectrum/audit/ks08-results/results.json

| Deney | Lean okumasındaki karşılığı | Sınır |
|---|---|---|
| KS-05 | MellinRamp.lean:10–11 ve P06 toplam/integral değişimi | Sonlu toplam, Re s=2; Gchi düzeltmesi ve kritik şerit yok |
| KS-06 | CoreGm.lean:12 büyüme sınırı ile FFT tepesinin farkı | Sentetik tek frekans; gerçek Gm ölçülmedi |
| KS-07 | poleData rezidü argümanı (pozitif ağırlık + aynı kutup + çokluk) | Soyut kutuplar; gerçek L-sıfırları yok |
| KS-08 | WindowHypOfRpow.lean:27 pencere nicemi | Sentetik fonksiyon; Landau koşulları yok |

Dört deney, 29 Kasım'da bu oturumda geçici bir kopyada yeniden çalıştırıldı ve kayıtlı sonuçların aynısını verdi (KS-05 en büyük fark 1,6043×10⁻⁴²; KS-06 48/48 ve 16/16; KS-07 14/14; KS-08 18/18). Bu, aynı kodun aynı ortamda tekrarıdır; bağımsız bir uygulama değildir.

## Yayımlanmış karşılıklar

Yukarıdaki yerel yollar yayına çıktıktan sonra şu adreslerde okunabilir:

- Karşı projenin yazıları: https://github.com/XINMurat/sieve-to-spectrum/tree/main/docs/tr (12–16), ham kayıtlar: https://github.com/XINMurat/sieve-to-spectrum/tree/main/audit
- Bu depodaki Röntgen kayıtlarının dondurulmuş kopyaları: https://xinmurat.github.io/lean-reader/#tr (P01, P03, P06 ve okuma yolu dahil)

