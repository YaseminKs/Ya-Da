# Ya-Da - Araştırma ve Uygulama Planı

Son güncelleme: 17 Aralık 2026

## 1. Projenin amacı

Ürün listeleme, ürün arama, login/logout ve kullanıcıya ait sepet özelliklerinden oluşan küçük bir FastAPI uygulamasında otomatik güvenlik kontrollerini CI hattına entegre etmek; doğrulanmış bulguları, yanlış alarmları ve çalışma süresi maliyetini karşılaştırmak.

Hedef çıktı; pytest, SAST, SCA ve DAST kontrollerini çalıştıran, sonuçlarını raporlayan ve başarısızlık nedenlerini görünür kılan bir GitHub Actions CI hattıdır.

## 2. Yönerge ile proje tercihlerinin ayrımı

Kaynak: `test_instructions.pdf`, BLM7037 Yazılım Test Mühendisliği, 2026-2027 Güz Dönemi Proje Yönergesi. Özellikle genel koşullar için sayfa 1, 10 numaralı proje için sayfa 3, değerlendirme ve teslim koşulları için sayfa 6-7 esas alınır.

| Kategori | İçerik |
|---|---|
| Yönergede zorunlu genel koşullar | Açık araştırma sorusu veya hipotez; en az bir baseline ile karşılaştırma; en az beş akademik kaynak; ölçüm verileri ve grafikler; 5-10 sayfalık teknik rapor; tekrarlanabilirlik; etik ve güvenlik koşulları; yapay zekâ kullanımının beyanı; 10 dakika sunum ve 5 dakika soru-cevap. |
| 10 numaralı proje için önerilen yöntem | Örnek projede SAST, DAST ve bağımlılık taramaları; yanlış alarmların doğrulanması; süre maliyetinin ölçülmesi. |
| 10 numaralı projenin beklenen çıktısı | Çalışan CI hattı, güvenlik raporu ve karşılaştırma. |
| Bizim uygulama ve deney tercihlerimiz | Dört uygulama özelliği; Python/FastAPI/SQLite; Docker; A-D yapılandırmaları; her yapılandırma için beş ölçümlü tekrar. |

Yönergede bağımlılık tarama aracı olarak Dependency-Check listelenmiştir. Bu projede Python bağımlılıkları için pip-audit seçilmiştir; araç seçiminin gerekçesi raporda açıklanacaktır. Dört özellik, dört yapılandırma ve beş tekrar hocanın belirlediği zorunlu sayılar olarak sunulmayacaktır.

## 3. Uygulamanın kapsamı

| Özellik | Kullanıcı işlemi | Backend sorumluluğu |
|---|---|---|
| Ürün listeleme | Ürün adı, açıklama, görsel ve fiyatı görüntüleme | SQLite ürünlerini API üzerinden döndürme. |
| Ürün arama | Ürün adına göre arama | Girdiyi doğrulama ve parametreli SQL sorgusu kullanma. |
| Login/logout | Hazır test hesaplarıyla giriş ve çıkış | Mevcut şifre doğrulama, oturum doğrulama ve sunucu tarafında oturum iptali. |
| Sepet | Ürün ekleme, çıkarma ve kendi sepetini görüntüleme | Kullanıcıya bağlı sepet kayıtları; ürün fiyatlarının veritabanından alınması. |

Mevcut kayıt endpoint'i test hesaplarının hazırlanması ve API testleri için kullanılabilir. Yeni bir kayıt arayüzü bu kapsamın parçası değildir.

Veritabanı kullanıcılar, oturumlar, ürünler ve sepet kalemlerini içerir. Mevcut arayüz, geliştirilecek API'lere bağlanır.

Checkout, sipariş geçmişi, gerçek ödeme, kupon, admin paneli ve buluta otomatik deployment bu sürümün kapsamı dışındadır. Docker, izole uygulama ve tarama ortamı için kullanılır.

## 4. Teknolojiler

| Alan | Teknoloji |
|---|---|
| Backend | Python 3.13, FastAPI, Uvicorn |
| Veritabanı | SQLite |
| Arayüz | HTML, CSS, JavaScript |
| Otomatik testler | pytest, FastAPI TestClient/HTTPX |
| Şifre güvenliği | pwdlib ve Argon2 |
| SAST | Semgrep |
| SCA | pip-audit |
| DAST | OWASP ZAP |
| İzolasyon | Docker |
| Sürüm kontrolü ve CI | Git, GitHub, GitHub Actions |

Araçların kesin sürümleri ve tarama kuralları formal deneylerden önce sabitlenip kaydedilir.

## 5. Araştırma soruları

- **AS1:** Mevcut pytest-only hattına SAST, SCA ve DAST eklendiğinde hangi doğrulanmış güvenlik sorunları tespit edilir ve hangi yanlış alarmlar üretilir?
- **AS2:** Her CI yapılandırması, pytest-only baseline'a göre ne kadar çalışma süresi maliyeti ekler?

## 6. Güvenlik kuralları

- Şifreler Argon2 ile hash'lenir; şifre ve hash API yanıtlarında gösterilmez.
- Eksik, geçersiz, süresi dolmuş veya iptal edilmiş oturumlar korunan işlemlerde reddedilir.
- Kullanıcı kimliği doğrulanmış oturumdan alınır.
- Kullanıcı başka bir kullanıcının sepetini okuyamaz veya değiştiremez.
- Fiyat ürün tablosundan alınır; istemcinin gönderdiği fiyat güvenilir kabul edilmez.
- Kullanıcı girdileri SQL'e parametre olarak aktarılır.
- Deneyler yalnızca kendi uygulamamızın izole örneğinde, sahte hesaplar ve örnek verilerle yürütülür.

## 7. Adım adım çalışma planı

### Adım 1 - Araştırma ve deney planını kaydetme

Araştırma sorularını, dört uygulama özelliğini, tarama kapsamını, karşılaştırma yapılandırmalarını ve ölçümleri bu belgede tanımlayacağız. Akademik kaynak toplamaya bu aşamada başlayacağız.

**Tamamlanma ölçütü:** Neyin test edileceği ve sonuçların nasıl değerlendirileceği yazılı olacak.

### Adım 2 - Mevcut altyapıyı kontrol etme

Son birleştirmeleri kişisel geliştirme dalından GitHub'a göndereceğiz. Mevcut testlerin ve SCA işinin çalışmasını, SCA raporunun indirilebilmesini kontrol edeceğiz. Aynı isimle iki kez tanımlanan testi temizleyeceğiz.

**Tamamlanma ölçütü:** Mevcut kontroller başarılı ve raporları erişilebilir olacak.

### Adım 3 - Ürünleri SQLite'a ekleme

Ürün kimliği, ad, açıklama, görsel yolu ve fiyat içeren ürün tablosunu oluşturacağız. Mevcut görsellerle örnek ürünler hazırlayacağız. Fiyatları tam sayı sent/kuruş olarak saklayacağız.

`GET /api/products` ürünleri döndürecek. Arayüz, sabit JavaScript verileri yerine API'den gelen ürünleri gösterecek.

**Tamamlanma ölçütü:** Sayfadaki ürünler SQLite'tan gelecek.

### Adım 4 - Ürün aramasını geliştirme

Arama metnini backend'e göndereceğiz. Örneğin `GET /api/products?q=coat` ürün adına göre filtreleme yapacak. Normal arama, boş arama, sonuç bulunamaması ve özel karakterler için beklenen davranışları belirleyeceğiz. Parametreli SQL kullanacağız.

**Tamamlanma ölçütü:** Arama doğru sonuç verecek; girdi SQL komutu olarak yorumlanmayacak.

### Adım 5 - Login/logout işlemlerini arayüze bağlama

Mevcut backend ile basit bir giriş formu oluşturacağız. İki örnek kullanıcı hesabı hazırlayacağız. Arayüz giriş sonrası oturumu kullanacak; logout sunucudaki oturumu iptal edecek.

**Tamamlanma ölçütü:** Kullanıcı giriş yapabilecek; çıkıştan sonra eski token'ıyla korunan işlem yapamayacak.

### Adım 6 - Kullanıcıya ait sepeti oluşturma

Kullanıcı, ürün ve miktar ilişkisini saklayan sepet tablosunu ekleyeceğiz. Ürün ekleme, çıkarma ve kendi sepetini görüntüleme API'lerini geliştireceğiz. Kullanıcı kimliği oturumdan, fiyat ürün tablosundan alınacak. Aynı ürün farklı kullanıcıların sepetlerinde bağımsız bulunabilecek.

**Tamamlanma ölçütü:** A kullanıcısının işlemi B kullanıcısının sepetini değiştirmeyecek.

### Adım 7 - Yeni özelliklerin otomatik testlerini yazma

Ürün listeleme ve aramayı; geçersiz ürün ve miktarların reddini; oturumsuz sepet erişiminin engellenmesini; sepetlerin kullanıcılar arasında ayrılmasını test edeceğiz. Her özelliğin geliştirilmesi sırasında ilgili testleri de ekleyeceğiz; bu adımda kapsamı birlikte gözden geçireceğiz.

API testleri pytest ile çalışacak. Arayüzdeki giriş, arama ve sepete ekleme akışları tarayıcıda ayrıca kontrol edilecek. Elle yapılan arayüz kontrolleri, otomatik API testlerinden ayrı raporlanacak.

**Tamamlanma ölçütü:** Her özelliğin başarılı ve hatalı kullanım senaryoları doğrulanmış olacak.

### Adım 8 - Docker ile izole çalıştırmayı doğrulama

Mevcut Docker hazırlığıyla uygulamayı container içinde başlatacağız. CI deneyleri için örnek ürün ve hesapları bulunan bağımsız bir veritabanı hazırlayacağız.

**Tamamlanma ölçütü:** Uygulama temiz bir deney ortamında kurulup çalışabilecek; DAST bu ortama erişebilecek.

### Adım 9 - Semgrep ile SAST ekleme

Python uygulama kodu için seçilmiş kuralları yapılandıracağız. Araç sürümü ve kurallar kaydedilecek. Semgrep önce yerelde, ardından ayrı CI işi olarak çalışacak.

Kontrollü güvensiz SQL örneğini normal uygulamadan ayrı tutacağız. Seçilen kuralın bu örneği yakaladığını ve düzeltmeden sonra bulgunun kaybolduğunu sınayacağız.

**Tamamlanma ölçütü:** SAST raporu oluşacak; tanımlanan engelleyici bulgu kontrolü başarısız yapacak.

### Adım 10 - OWASP ZAP ile DAST ekleme

Çalışan uygulamanın OpenAPI tanımı üzerinden API taraması yapacağız. Oturum gerektiren sepet endpoint'lerine gerçekten erişildiğini kontrol edeceğiz. Erişilemeyen veya taranmayan alanları raporlayacağız. Kullanıcılar arası yetkilendirme testlerini pytest ile de sürdüreceğiz.

ZAP'ın otomatik olarak bütün güvenlik ve yetkilendirme hatalarını bulduğunu varsaymayacağız. API taramasının dışında kalan arayüz kapsamını sınırlılık olarak açıklayacağız.

**Tamamlanma ölçütü:** Tarama kapsamı belli olacak ve DAST raporu üretilecek.

### Adım 11 - Kontrolleri çalışan CI hattında birleştirme

GitHub Actions içinde `tests`, `sast`, `sca` ve `dast` işleri bulunacak. Belirlenen push ve PR olaylarında çalışacaklar. Mevcut SCA işi korunup bütün hatla birlikte doğrulanacak.

Engelleyici bulgular ve uyarılar için politika formal deneylerden önce tanımlanacak. Araç çalıştırma hataları başarısızlık sayılacak. Engelleyici olmayan bulgular da raporda korunacak. Raporlar başarısız taramalarda da mümkün olduğunda artifact olarak saklanacak.

**Tamamlanma ölçütü:** Başarılı ve kontrollü olarak başarısız çalıştırmaların nedenleri ve raporları görülebilecek.

### Adım 12 - Güvenlik bulgularını doğrulama

Formal bulgu deneyinden önce kontrol örneklerini, beklenen davranışlarını ve her aracın beklenen kapsamını kaydedeceğiz. Zafiyetli ve düzeltilmiş sürümleri karşılaştıracağız.

Her bulgu için etkilenen kod veya endpoint, yeniden üretme adımları, kanıt, sınıflandırma, ciddiyet, giderim önerisi ve düzeltme sonrası sonucu yazacağız. Sınıflandırma doğrulanmış sorun, yanlış alarm veya henüz doğrulanamayan bulgu olacak. Aynı soruna ait tekrar eden alarmlar ayrı açıklar gibi sayılmayacak.

Bir bulgunun çıkmaması ile aracın çalışmaması ayrı değerlendirilecek. Genel uygulama çapında recall iddiasında bulunulmayacak; kaçırma değerlendirmesi yalnızca bilinen ve ilgili aracın kapsamındaki kontrol örnekleri için yapılacak.

**Tamamlanma ölçütü:** Kanıtları olan bir bulgu değerlendirme tablosu oluşacak.

### Adım 13 - CI süre karşılaştırmasını yapma

Uygulama ve taramalar tamamlandıktan sonra aynı sabit commit üzerinde A-D yapılandırmalarını çalıştıracağız. Her yapılandırma için ölçümlere dahil edilmeyen bir hazırlık denemesi ve beş ölçümlü çalıştırma yapacağız.

Kurulum, uygulama başlatma, test, tarama ve toplam süreleri kaydedeceğiz. Yapılandırmaları dönüşümlü çalıştırıp yürütme sırasını kaydedeceğiz. Paralel iş sürelerini toplayarak toplam CI süresi hesaplamayacağız.

**Tamamlanma ölçütü:** Toplam 20 ölçüm; medyan, minimum, maksimum ve baseline'a göre süre farkı bulunacak. Güvenlik hatası deneyleriyle süre deneyleri ayrı tutulacak.

### Adım 14 - Sonuçları akademik rapora dönüştürme

Problem, araştırma soruları, ilgili çalışmalar, yöntem, deney ortamı, bulgular, grafikler ve sınırlılıkları yazacağız. Küçük örneklem, runner değişkenliği ve tarama kapsamı gibi geçerlilik tehditlerini açıklayacağız.

Rapor 5-10 sayfa olacak ve en az beş akademik kaynak içerecek. En az üç kaynağın son beş yıldan seçilmesi yönergede tercih olarak belirtilmiştir. Araçlar, sürümler, komutlar ve yapay zekâ kullanımı beyan edilecek.

**Tamamlanma ölçütü:** Başka biri deneyleri tarif edilen adımlarla yeniden çalıştırabilecek.

### Adım 15 - Sunumu ve teslim paketini hazırlama

On dakikalık sunumda problem, uygulama, CI hattı, bir başarısız/başarılı kontrol örneği ve karşılaştırma sonuçları gösterilecek. Beş dakikalık soru-cevap için araç seçimleri ve sonuçların sınırları açıklanabilecek.

Teslimde kod, README, deney dosyaları, raporlar, ham ölçümler, grafikler, teknik rapor ve sunum bulunacak. Geliştirmelerde birbirimizin PR'larını inceleyecek; ölçüm ve sonuç yorumlamasını birlikte yapacağız.

**Tamamlanma ölçütü:** Teslim dosyaları eksiksiz, kanıtlar erişilebilir ve sunum prova edilmiş olacak.

## 8. Karşılaştırma yapılandırmaları

| Yapılandırma | İçerik |
|---|---|
| A - Baseline | pytest |
| B | pytest + Semgrep SAST |
| C | pytest + Semgrep SAST + pip-audit SCA |
| D | pytest + Semgrep SAST + pip-audit SCA + OWASP ZAP DAST |

Her yapılandırmada aynı pytest kümesi çalışır. Baseline zaten mevcut güvenlik davranışı testlerini içerir; güvenlik testsiz bir hat olarak tanımlanmaz.

Süre deneylerinde uygulama commit'i, ortak bağımlılıklar, araç sürümleri, kurallar, örnek veriler, runner yapılandırması ve cache politikası sabit tutulur. Yalnızca yapılandırmanın gerektirdiği aşamalar değişir. DAST için uygulama başlatma maliyeti ayrıca kaydedilir.

Toplam workflow çalışma süresi ilk işin başlaması ile son işin bitmesi arasından hesaplanır. Kuyrukta bekleme ayrı kaydedilir. GitHub tarafından sağlanan runner'ların fiziksel donanımının birebir aynı olduğu iddia edilmez.

## 9. Kaydedilecek veriler ve kanıtlar

- Commit kimliği, yapılandırma, tekrar numarası ve workflow run kimliği.
- Çalıştırma sırası, runner ortamı, cache politikası ve araç/kuralların sürümleri.
- Kurulum, uygulama başlatma, pytest, her tarayıcı ve toplam workflow süreleri.
- Çalıştırma sonucu, zaman aşımı ve araç hataları.
- Ham tarama raporları ve benzersiz bulgu değerlendirme tablosu.
- Zafiyetli/düzeltilmiş örnekler, yeniden üretme adımları ve düzeltme kanıtları.
- CSV ölçüm verileri, medyan/minimum/maksimum karşılaştırması ve grafikler.

Sonuçlar deneyler tamamlandıktan sonra doldurulur; beklenen sonuçlar ölçülmüş bulgular gibi sunulmaz. Az sayıdaki tekrar üzerinden istatistiksel anlamlılık veya bütün projelere genellenebilirlik iddiası kurulmaz.

## 10. İkili çalışma ve teslim takvimi

Geliştirmeler kişisel dallarda yürütülür; ortak dala birleştirme PR ve karşılıklı incelemeyle yapılır. Mevcut katkılar korunur. Araştırma tasarımı, ölçümler, analiz ve raporun iki kişi tarafından anlaşılması sağlanır.

Sunum oturumu ve buna bağlı kesin takvim ayrıca netleştirilecektir. Yönergeye göre yükleme son tarihi seçilen sunumdan önceki pazar günü saat 23.59'dur.

Yapay zekâ kullanım beyanında kullanılan modeller, istemler, insan düzeltmeleri, bağımsız doğrulama ve sınırlılıklar açıklanır. Raporda gerçek kimlik bilgileri, canlı token'lar veya kişisel veriler yayımlanmaz.
