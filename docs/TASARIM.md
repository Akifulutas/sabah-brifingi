# Tasarım notları

Bu dosya insan içindir. Günlük çalıştırma onu okumaz; görünüşün tek kaynağı `sablon/sablon.html` dosyasıdır.

## Nerede ne değişir?

| İstek | Dosya |
| --- | --- |
| Renk, yazı boyu, boşluk, köşe | `sablon/sablon.html`, en üstteki `:root` değişkenleri |
| Mobil düzen | `sablon/sablon.html`, `@media (max-width: 700px)` bloğu |
| Bölüm adı, bölüm sırası, rozet | `araclar/uret.py`, `BOLUM` ve `ROZET` |
| Piyasa tablosunun satırları | `araclar/uret.py`, `PIYASA` |
| Yeni grafik türü | `araclar/uret.py` içinde `g_ad` işlevi, `GORSEL` listesi ve şablonda stili; `araclar/denetim.py` içinde değer sınırı; `sablon/ornekler.json` içinde örneği |
| Lab duyuruları ve Hacker News listesi | `araclar/uret.py`, `lab_satirlari`, `hn_satirlari` |
| Basından kısa haberler (`manset` cümleleri, ülke bölümlerinin sonuna karışır) | `araclar/uret.py`, `manset_haber` |

20 görsel türünün tamamı [galeri.html](galeri.html) sayfasında örnek veriyle durur; dosyayı indirip aç veya `python3 araclar/brifing.py galeri` ile yeniden üret.

Değişiklikten sonra son sayının verisiyle dene: `python3 araclar/brifing.py uret`. Çıkan dosyayı 360, 390, 768, 1280 ve 1440 piksel genişlikte, açık ve koyu modda, dört dilde aç.

## Bugünkü kararlar

- Renkler: zemin #F5F5F7, yüzey #FFFFFF, metin #1D1D1F, ikincil #636368, vurgu #0066CC. Koyu modda #000000, #1C1C1E, #F5F5F7, #AEAEB2, #64B5FF.
- Yazı tipi cihazın sistem yazı tipi. Dış yazı tipi, görsel, betik ve izleyici yok; dosya çevrimdışı açılır.
- Grafik renkleri sabit sırada: mavi, turuncu, yeşil, sonra gri. Üç renk renk körlüğü denetiminden geçti. Yalnız haberin anlattığı değer vurgu rengi alır, kalanı gridir.
- Her grafikte değerler yazıyla da görünür; bilgi yalnız renkle veya fareyle verilmez. Çizgi grafiğin altında sayı tablosu vardır.
- Telefonda piyasa tablosu hiçbir sütunu gizlemez: ad ve değer üstte, eğri ile gün, hafta ve ay altta durur.
- Görsel yalnız haberi cümleden hızlı anlatıyorsa kullanılır; her habere görsel koyma hedefi yoktur.
- Kaynak her haberde bir kez, en altta yazar. Grafik, zaman çizelgesi ve sayı kutusunun içinde kaynak gösterilmez.
- Meclis dağılımı en çok yedi parti rengi ve gri kullanır; her partinin adı ve sandalye sayısı yanında yazar.
- İki görünüm vardır, sağ üstteki anahtarla değişir: solda **Basic** (ilk açılış), sağda **Pro** (tam akış). Basic: ilk 4 piyasa satırı, en iyi 3 model, 3 AI ve 3 teknoloji haberi, 3 GitHub projesi, her ülke, hafta, ay ve takvimden 3 madde, 1 film ve 1 dizi. Büyük haber ve başlık değişmez. Seçim cihazda hatırlanır. Sayılar `araclar/uret.py` içindeki `BASIC` ve `BASIC_PIYASA`; önem puanı `onem`.
- Dil seçimi dünya simgesinin açtığı küçük penceredir: Mix, Türkçe, Deutsch, English.
- Bölüm içinde maddeler önem sırasıyla durur, `takvim` tarih sırasındadır. “Daha göster” düğmesi yoktur.
- Bölümler esnektir: boş bölüm görünmez, üçten az Avrupa haberi Dünya ile birleşir, dönemsel konu `dosya` alanıyla kendi bölümünü alır. Piyasaların hemen altında tek “Teknoloji ve AI” bölümü durur: en iyi üç model, AI haberleri, sonra teknoloji ve bilim; ardından GitHub gelir. “Günün gündemi”, “Günlük hayat” ve “Gözden kaçanlar” ayrı bölüm değildir: bu haberler `yer` alanına göre Almanya, Türkiye, Avrupa veya Dünya içine yerleşir, belirleyici olanlar bölümün başında durur. Kısa haberler de ayrı bölüm değildir: ait olduğu ülkenin sonunda küçük puntoyla durur. Her bölüm tek bloktur: blok içinde alt başlık veya ikinci liste açılmaz. Lab duyuruları, Hacker News konuları ve basından kısa haberler ilgili bölümün sıradan maddesidir; kökeni etikette yazar (OpenAI, Anthropic, Hacker News).
- Hiçbir satır yalnız başlık değildir: açıklaması yazılmayan lab veya Hacker News başlığı sayfaya basılmaz. Metin düz yazıyla gelir, kaynak adı sonunda bağlantıdır.
- Haber numarası ve harita başlığı yoktur. Aylık göstergeler (ifo, enflasyon) günlük değişimi olmadığı için ayrı tablodadır.
- Harita verisi Natural Earth 1:50m (world-atlas, `sablon/dunya.json`). Sayfaya yalnız gereken bölge girer.
- MIX görünümünde başlık ve gövde aynı dilden gelir; grafik metni de haberin dilini izler.

## Eski sanat yönetimi metni (4.6)

Aşağısı, şablondan önce her gün yeniden okunan metindir. Tasarım niyetini belgelediği için saklandı; şablonla çeliştiği yerde şablon geçerlidir.

### Sanat yönetimi ve dosya üretimi

“The Daily Briefing” adını yalnız tarayıcı sekmesindeki `<title>` içinde kullan. Okuma süresi, bölüm menüsü ve içindekiler oluşturma; en üstteki kutusuz tek satırlık şeritte (`0.72–0.75rem`, büyük harf, harf aralıklı, ikincil renk) yalnızca **solda gün ve tarih** (yıl olmadan, ör. `ÇARŞAMBA 23 ARALIK` / `MITTWOCH 23. DEZEMBER` / `WEDNESDAY 23 DECEMBER`), **en sağda** ise küçük vurgu renkli nokta (`●`) + yayın zamanı (`YAYIN HH:MM CET` / `VERÖFFENTLICHT HH:MM CET` / `PUBLISHED HH:MM CET`) ve hemen yanında aynı sade tipografide yan yana sıralı `🌐 MIX` (varsayılan, aktif) · `🇹🇷 TR` · `🇩🇪 DE` · `🇬🇧 EN` dil seçici (`role="group"`, `white-space: nowrap`, kaba kutu/ağır kenarlık yok) bulunur. Bu şeridin hemen altında, ana özet kartının üstünde kutusuz sade masthead yer alır: başlık (`Dünya yansa haberin olur, korkma.` / `DE` / `EN`) ve tek satırlık kısa hazırlayan/kaynak/veri bilgisi (`Mehmet Akif Ulutaş · X kaynaktan Y veriyle hazırlanmıştır.`). Referans ekran görüntülerini dosyaya gömme. Çıkarılan alanların yerine boşluk veya ayraç bırakma. Dar ekranda gün ve yayın saatini ilk satırda, dil grubunu hemen altındaki satırda tut. Bayrakları veya kelimeleri bölme. Otomatik kaydırma, yatay menü veya küçük puntolarla tek satıra zorlama.

#### Görsel yön — Apple News ve Apple Newsroom

İlk bakışta geniş bir haber fotoğrafı, güçlü siyah tipografi ve rahat bir okuma sırası hissedilsin. Ekran görüntüsündeki serin gri tuvali, kenardan kenara görsel taşıyan beyaz yüzeyleri ve Newsroom'un seyrek, sol hizalı dizgisini esas al. Referanslar olmadan da aşağıdaki ölçüleri uygula. Rakamlar tasarım hedefidir. Marka logosu, hava durumu, konum, kurumsal gezinme çubuğu, işlevsiz üç nokta veya örnek haber ekleme. Okurun gözü önce habere, sonra kaynağa gitsin.

**Tipografi**

- Tek bir yerel sistem ailesi kullan. CSS önceliği `font-family: -apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", "Helvetica Neue", Arial, sans-serif`. Apple cihazlarda yerel San Francisco görünümünü hedefle. Harici font indirme, SF font dosyası dağıtma veya gövdeye başka bir dekoratif aile karıştırma. `font-optical-sizing: auto` ve doğal kerning kullan. Türkçe İ/ı/ğ/ş ile Almanca ß/ä/ö/ü karakterlerini koru. Dil değişiminde ilgili metnin lang niteliğini de güncelle.
- Tipografiyi gerçek HTML metniyle kur. Her boyutu rem tabanlı ve akışkan uygula. Aşağıdaki px değerleri 16 px kök boyutunda görsel hedeftir. Satır yüksekliğini birimsiz tanımla. Metni büyütme tercihini engelleme.
- Ana manşet: 28–40 px, 700 ağırlık, 1.09 satır yüksekliği, −0.032em harf aralığı. Dar yan panelde 28–34 px. Görselsiz geniş manşette en fazla 48 px. Uzun başlıkta satır dengesi için text-wrap: balance kullan.
- Bölüm başlığı: 26–34 px, 700, 1.13, −0.025em. Cümle düzeninde, sola hizalı. Büyük harf yalnız kısa kategori ve yayın şeridinde. Kart başlığı 21–26 px, 650–700, 1.18, −0.02em. Küçük kartta 18–21 px. Ekranda başlık boyutları birbirinden net ayrılsın.
- Numaralı akışta 17–19 px, 1.45 satır aralığı. İlk cümle 600–650, kalan cümleler 400–450. Tek paragraf içinde ağırlık farkıyla vurgu yap. Başlığı ikinci kez yazma. Okuma satırı 60–72 karakteri hedeflesin. Kaynak, tarih ve numaralar 13–14 px, 500. Kategori üst etiketi yalnız bilgi taşıyorsa 12 px, 600, +0.045em. Sayılarda tabular-nums, fiyatlarda −0.02em.
- Başlıkları satır sayısına göre kesme. Üç nokta, line-clamp ve metne sabit yükseklik verme. Almancada gerektiğinde hyphens: auto ve uzun bağlantılarda overflow-wrap: anywhere kullan.

**Yerleşim ve görsel sırası**

1. İlk haberin görüntüsü varsa 900 px ve üzerindeki ekranlarda ana kartın sol %60–64'ünü kaplasın. Sağda küçük kaynak veya konu etiketi, ilk özet cümlesi ve alt kenarda tarih veya kaynak bağlantısı yer alsın. Metin alanına 24–36 px iç boşluk ver. Manşet uzadıkça kart büyüsün. İlk cümleyi tek h1 yap. Görseli yazının arkasına koyma.
2. Sonraki iki özet eşit iki sütunda. Her ikisinde de uygun fotoğraf varsa üstte 16:9 görsel, altında 20–24 px boşluklu metin alanı kullan. Yalnız birinde fotoğraf varsa onu yatay öne çıkan kart yapıp diğerini sade satır olarak sun. Özetlerde üç farklı olay sınırını koru. Tek olayın fotoğrafını akışta yeniden kullanma.
3. Fotoğraf bulunamazsa boş görsel alanını tamamen kaldır. Manşeti geniş tipografik düzene geçir, iki kısa özeti ince çizgilerle ayır. Dekoratif gradyan, uydurma illüstrasyon, stok görsel veya boş gri alanla yer doldurma. Önce içeriği ve bağlantıları bitir. Tasarım için fazladan araştırma turları açma.
4. Uzun akışta her haberi ayrı kart yapma. Bölüm içindeki haberleri ortak beyaz yüzeyde ince ayraçlarla sırala. Uygun fotoğraflı kısa haberde sağa 88–120 px küçük kare görsel ekleyebilirsin. Grafik, film, araç ve takvimlerin kendi düzenini koru. Her bölümde baskın tek bir öğe yeterli.
5. Fotoğraflar kartın dış kenarlarına sıfır otursun. Görüntü ile metin arasındaki iç köşeler düz kalsın. Dış sınırda taşan görseli kırp. Haber fotoğraflarında object-fit: cover ve anlamlı odak noktası, ürün ekran görüntülerinde contain, afişlerde 2:3 oran kullan. Metin, cihaz ve yüzleri kesme. Görselleri doğal oranda tut ve yüklenirken sayfanın sıçramaması için alanını önceden ayır.

HTML

- Tek, bağımsız UTF-8 dosya. Gömülü CSS, sistem yazı tipleri, gerekirse gömülü küçük görseller, satır içi SVG ve yalnızca çevrimdışı `MIX/TR/DE/EN` dil geçişi için küçük bir satır içi `<script>` (harici `src`, CDN, izleyici, `fetch()`/`XMLHttpRequest`, üçüncü taraf betikleri veya otomatik yönlendirme yok). İçeriğin tamamı JS kapalıyken de varsayılan `MIX` görünümünde okunabilsin; `TR`/`DE`/`EN` seçildiğinde tüm görünür metinler gömülü veriden güncellensin ve `<html lang>` ile `aria-pressed` değerleri senkronize edilsin. Kaynakları doğrudan mutlak HTTPS bağlantısı yap, sohbete özgü atıf kodu kullanma. Web'den gelen metni güvenli biçimde kaçışla, yalnız güvenli URL'leri ekle.
- Renkleri CSS değişkenlerinde bir kez tanımla. Varsayılan açık görünüm: tuval #F5F5F7, kart #FFFFFF, ana metin #1D1D1F, ikincil #636368, bağlantı ve seçili dil #0066CC, ayraç rgba(0,0,0,.10). prefers-color-scheme: dark etkinse tuval #000000, yüzey #1C1C1E, metin #F5F5F7, ikincil #AEAEB2, bağlantı #64B5FF, ayraç rgba(255,255,255,.14). Mavi yalnız etkileşim ve az sayıda kategori için. Metinde en az 4,5:1 kontrast. Yükseliş ve düşüşte işaret ve metni koru. Haber maddelerindeki kategori etiketleri (`.badge`, ör. `TOPLUM`, `DOĞRULANDI`, `GELİŞİYOR`, `UYARI`, `EKONOMİ`, `BİLİM`, `TAKVİM`, `FİLM`, `DİZİ`) sert gri kutu yerine Apple paletinden seçilmiş çok yumuşak, tatlı ve nude/pastel tonlarda (`border-radius: 999px`, `padding: 4px 10px`, `font-size: 11px`, `font-weight: 600`, ince yarı saydam kenarlık), açık ve koyu temada en az 4,5:1 kontrastla ve dil değişiminde rengi koruyacak `data-cat` özniteliğiyle biçimlendirilir: `sage` (doğrulandı/tasarruf/fırsat/dayanışma: açık `#E7F1EA`/`#2E5A43`, koyu `rgba(162,212,180,.16)`/`#B4DFC3`), `peach` (gelişiyor/öngörü/enerji/girişimcilik: açık `#F9EFE5`/`#7A4C2A`, koyu `rgba(235,192,156,.16)`/`#EFCBB0`), `rose` (uyarı/güvenlik/savunma: açık `#F8EAEB`/`#7D3E45`, koyu `rgba(232,172,178,.16)`/`#ECC2C6`), `sand` (takvim/bilgi/yerel yönetim/yaygın iddia: açık `#F2EDE7`/`#5A4E43`, koyu `rgba(220,208,196,.15)`/`#E0D4C8`), `lavender` (toplum/kültür/diplomasi/hukuk-AI: açık `#F1ECF5`/`#56456A`, koyu `rgba(204,186,224,.16)`/`#D8C9E8`), `mist` (ekonomi/veri/bilim/dil endeksi: açık `#E9F0F6`/`#34546E`, koyu `rgba(164,198,228,.16)`/`#BDD6EC`), `eucalyptus` (AI benchmark/açık kaynak/geliştirici/CLI/otomasyon: açık `#E7F1F1`/`#2D595C`, koyu `rgba(158,208,210,.16)`/`#B6DDE0`), `clay` (film: açık `#F6ECE8`/`#73473C`, koyu `rgba(228,184,170,.16)`/`#EAC6BA`), `mauve` (dizi: açık `#F4ECF2`/`#67415B`, koyu `rgba(220,180,208,.16)`/`#E3C3DA`).
- Ana alan ortalı, en fazla 1120 px. Dış boşluk telefonda 16–20 px, genişte 32–48 px. 4 px tabanlı boşluk düzeni. Kartlar arası 16–24 px, bölümler arası 40–56 px, mobilde 28–36 px. Bölüm başlığından sonra 16–20 px. Dış köşe yarıçapı manşette 24 px, standart kartta 20 px, küçük görselde 12 px, telefonda ana kartta 18 px. Aynı köşede iç içe iki yuvarlak çerçeve yapma. Yüzeyleri ton farkıyla ayır. Varsayılan gölge yok. Cam efekti, neon ve kalın kenarlık kullanma; her haber maddesinde en fazla tek bir yumuşak nude kategori etiketi (`.badge`) yer alsın.
- 900 px altında ana kart görsel üstte, metin altta. 700 px altında ikili haberler tek sütun. Üst özet kartında yinelenen KPI kartı ızgarası kullanma. Tablo taşarsa etiketli satırlara dönüştür, sütun gizleme. Grid hücrelerinde min-width: 0 kullan.
- Her habere kalıcı #haber-N hedefi ver. Üç cümlelik özetten ilgili haberlere doğrudan bağlantı ver. Kaynakları küçük okunaklı bağlantı etiketleri yap. Klavye odağı görünür olsun. Uzun içerikte okur yerini kaybetmesin.
- AI seçimleri tek panelde ince çizgilerle ayrılmış üç satır, önemli değer büyük. Uygunsa aynı ölçekli sıfır tabanlı yatay çubuklar ve sayısal etiket. Zaman serisi yoksa yapay eğri çizme. Takvimde tarih solda, GitHub'da bağlantılı depo ve kısa teknik bilgi, filmde solda küçük afiş sağda içerik. Doğrulanmış, kullanımı uygun fotoğraf ve afişi yalnız ilgili maddeye boyutlandırıp göm, alternatif metin ve kaynak ver. Görsel yoksa boş kutu bırakma. Belgeyi ekran görüntüsü veya üretilmiş metin görseli olarak verme.

#### Hareket ve etkileşim

- Animasyonu yalnız CSS ile yap. Dil değişimi dışında betik kullanma. Varsayılan HTML ilk anda görünür olsun. Hareket kapalıysa veya JS çalışmazsa içerik kaybolmasın.
- Yalnız hareketi azaltma tercihi olmayanlarda ana kart içeriğine bir kez 260 ms süren 5 px aşağıdan yerleşme ve hafif opaklık geçişi uygula. Diğer haberleri gecikmeli sıraya sokma. Eğri cubic-bezier(.22,1,.36,1). Hareket için yalnız transform ve opacity kullan. Metinler, ölçüler ve satır akışı sabit kalsın.
- Sadece (hover: hover) and (pointer: fine) koşulunda gerçekten tıklanabilen kartın fotoğrafı 320 ms içinde en fazla 1.025 ölçeğine büyüsün. Kart sınırı sabit kalsın. Bağlantı üzerine gelince alt çizgi, dil seçiminde ince etkin işareti kullan. Dokunmada 100 ms hafif basılma geri bildirimi ver. Dil seçimi sayfayı başa taşımamalı.
- Dil düğmelerine en az 44 × 44 px dokunma alanı, klavye odağına 3 px belirgin mavi dış çizgi ver. Aynı karta iç içe bağlantı koyma. prefers-reduced-motion: reduce için bütün animasyonları ve geçişleri kaldır, kaydırmayı anlık yap. Otomatik döngü, parallax, sayaç animasyonu, karusel veya okuma sırasında hareket eden katman kullanma.

Teslim öncesi

- Kod varsa HTML metnindeki bütün sayıları ve kaynak adreslerini kanıt kaydıyla makine olarak karşılaştır. Kayıtta olmayan her sayı ve adres için düzelt veya sil.
- HTML dosyasını aç. En üstteki sade şeritte solda gün/tarih, `●` yayın saati, sağda Basic/Pro anahtarı ve dil penceresini açan dünya simgesi bulunduğunu, altında sade masthead'de `Dünya yansa haberin olur, korkma.` başlığı ile gerçek sayıya dayanan `Mehmet Akif Ulutaş · X kaynaktan Y veriyle hazırlanmıştır.` satırının yer aldığını, üst özet kartında yinelenen KPI kartları olmadığını, son içerikle bittiğini ve menü içermediğini kontrol et. Tüm 4 dilde piyasa tablosundaki gösterge adlarının yanında tarih veya parantez içi açıklama olmadığını (ayrıntıların yalnız dipnotta olduğunu), tüm `.badge` etiketlerinin `data-cat` ile Apple nude/pastel paletini kullandığını, 4 dil verisinin eksiksizliğini ve `MIX/TR/DE/EN` geçişinin çalıştığını doğrula. Kesintisiz numaraları, özet hedeflerini, satır değerlerini, birimleri, tarihleri ve her haberin kaynaklarını doğrulanmış kayıtlarla karşılaştır. İmkân varsa 390 ve 1280 px genişlikte görüntüleyip kesilmeleri düzelt. Doğrulayamadığın kontrolü yapılmış sayma. Eksik veya bozuk dosyayı tamamlandı diye verme. Tasarımı mümkünse 360, 768 ve 1440 px genişliklerde, uzun Almanca başlıkla, açık/koyu temada ve hareket azaltılmış durumda da denetle. Görselsiz manşette boşluk, 200% metin büyütmede kırpılma ve dil seçiminde yatay taşma kalmasın.
- Sohbette önce HTML dosyasının gerçek bağlantısını, sonra en fazla üç cümlelik sabah özetini ver. Önemli bir erişim veya üretim sınırlaması varsa tek satırla belirt. Kapanış: “Hangi numara(lar) ilgini çekti, hangisini daha detaylı araştırmamı istersin? İstersen bu çıktıdan bugünün afişini de çıkarayım mı?”
- Numara seçersem ne oldu → zaman çizelgesi → farklı taraflar → kişisel ve piyasa etkisi → birincil kaynaklar. Afiş istersem tüm metin, tarih, numara ve değerleri koruyan, tek dosyalık dikey HTML tasarımı hazırla. Metni dizgiyle üret, piksel görseline yazdırarak bozma.

Bugüne özel ek takip (isteğe bağlı):

---
