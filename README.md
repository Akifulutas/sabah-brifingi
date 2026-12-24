<h1 align="center">Dünya yansa haberin olur, korkma.</h1>

<p align="center">
  Her gün tam 08:00 ve 20:00'de çıkan kişisel haber gazetesi.<br>
  Kaynağı açılmış haberler, dört dil görünümü, sıfır reklam ve izleyici.
</p>

<p align="center">
  <a href="https://akifulutas.github.io/the-daily-briefing/"><b>Bugünün sayısını oku</b></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://github.com/Akifulutas/the-daily-briefing/tree/gh-pages/archive">Arşiv</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="docs/OPERASYON.md">Kurulum ve işletim</a>
</p>

<p align="center">
  <a href="https://akifulutas.github.io/the-daily-briefing/"><img src="docs/onizleme.png" alt="Gazetenin masaüstü ve telefon görünümü" width="900"></a>
</p>

## Bir sayıda ne var?

| Sırayla | İçerik |
| --- | --- |
| **Günün haberi** | En önemli gelişme ve iki kısa yönlendirme |
| **Piyasalar ve ekonomi** | Altın, döviz, endeksler, CDS, ifo, enflasyon |
| **Teknoloji ve AI** | En iyi üç model, AI haberleri ve lab duyuruları, sonra Apple, Hacker News, mühendislik, mimarlık, bilim |
| **GitHub'da yükselenler** | Günün öne çıkan projeleri |
| **Almanya, Türkiye, Avrupa, Dünya** | Belirleyici gelişmeler, günlük hayatı etkileyen kararlar, gözden kaçanlar ve sonda kısa haberler, ait olduğu ülkede |
| **Bu hafta, Bu ay** | Son 7 ve 30 günün en önemli haberleri |
| **Önümüzdeki 7 gün** | En değerli olaylar: son tarihler, tatiller, spor, konser, teknoloji etkinlikleri |
| **Ne izlesem?** | Beş film, beş dizi, IMDb puanı ve nerede izlendiği |

Sayfa **Basic** görünümle açılır: her bölümün en önemli üç maddesi. **Pro** bütün akışı gösterir. Dil (Mix, Türkçe, Deutsch, English) dünya simgesinden seçilir.

Her sayı tek başına tamdır; önceki sayıyı okumuş olmak gerekmez. Haberi cümleden hızlı anlatıyorsa grafik, zaman çizelgesi, karşılaştırma tablosu veya harita eklenir.

## Doğruluk nasıl korunuyor?

1. **Geniş tarama.** Saatte bir yaklaşık 150 akış, 110'dan fazla bağımsız yayın grubu, 18 yapay zekâ lab'i ve Hacker News okunur. Aynı olayı anlatan Türkçe, Almanca ve İngilizce başlıklar tek olayda birleşir.
2. **Önce kanıt.** Haberden önce kaynak sayfa açılır ve dayanak ifade kaydedilir.
3. **Bağımsız kontrol.** GitHub Actions her kaynağı yeniden açar; ifadeyi ve sayıları sayfada arar.
4. **Kapsama kontrolü.** Birçok yayının yazdığı bir olay sayıda yoksa denetim uyarır.
5. **İki kaynak kuralı.** Kriz, savaş, siyasi iddia ve hak haberlerinde birbirinden bağımsız iki kaynak gerekir.
6. **Başlık haber değildir.** AI lab duyuruları ve Hacker News konuları dahil her satır, bağlantıya tıklamadan anlaşılan en az bir iki cümledir. Yalnız başlığı bilinen olay ya araştırılıp yazılır ya da sayfaya girmez. Alman ve Türk basınının öne çıkardığı olaylar da tek cümleyle ilgili ülkenin sonunda yer alır.
7. **Film, dizi ve GitHub her sayıda bulunur.** Beş film, beş dizi ve en az altı depo; adları ve sayıları hazır gelir. Eksik bölüm yayını durdurmaz, uydurma içerikle de doldurulmaz.

Yazılar yapay zekâ ile hazırlanır ve hata içerebilir. Önemli bir karardan önce haberin altındaki kaynağı aç.

## Nasıl çalışıyor?

```mermaid
flowchart LR
  A[Haber akışları<br>ve kurumlar] -->|GitHub Actions| B[(veri dalı)]
  B --> C[Ajan: seçer,<br>doğrular, yazar]
  C --> D[(taslak dalı)]
  D -->|GitHub Actions| E{Kaynak ve<br>sayı kontrolü}
  E -->|hata| C
  E -->|temiz| F[Sırada bekler]
  F -->|GitHub Actions<br>son piyasa verisi| G[08:00 ve 20:00<br>canlı sayfa ve arşiv]
```

Ajan yalnız araştırır ve yazar. Tasarım, dört dil, grafikler ve mobil görünüm sabit şablondan gelir. İki hesap birbirini yedekler: birinin kotası biterse diğeri son kayıttan sürdürür. Saat geldiğinde sayı bitmemişse yalnız doğrulanmış haberlerle kısa sayı çıkar, tam sayı bitince yerine geçer.

## Gün içinde ne zaman ne olur?

| Saat (Berlin) | Ne olur | Kim yapar |
| --- | --- | --- |
| Saatte bir | Akışlar, lab duyuruları, Hacker News ve piyasa toplanır | GitHub Actions |
| 07:00 ve 19:00 | Yeni sayı araştırılır ve yazılır | Hesap A |
| 07:10, 07:40, 08:10, 08:40 ve akşam aynısı | Kontrol; A başlamadıysa veya yarıda kaldıysa işi sürdürür | Hesap B |
| 07:55 ve 19:55 | Piyasa verisi son kez yenilenir | GitHub Actions |
| **08:00 ve 20:00** | **Sayı yayına girer** | GitHub Actions |

## Repo düzeni

| Yol | Görev |
| --- | --- |
| [`The-Daily-Briefing.md`](The-Daily-Briefing.md) | Ajanın okuduğu yayın talimatı |
| [`AGENTS.md`](AGENTS.md) | Repoyu açan her ajan için kısa kural |
| [`araclar/`](araclar) | Toplama, denetim, sayfa üretimi, yayın komutları |
| [`sablon/`](sablon) | Sabit tasarım, 20 görsel türünün örnekleri, harita verisi |
| [`docs/`](docs) | [Kurulum ve işletim](docs/OPERASYON.md), [tasarım notları](docs/TASARIM.md), [görsel galerisi](docs/galeri.html) |
| [`.github/workflows/`](.github/workflows) | `topla` (saatte bir), `dogrula` (kaynak kontrolü), `yayin` (tam saatinde yayın) |
| `veri`, `taslak`, `gh-pages` dalları | Toplanan veri, yazılmakta olan sayı, canlı sayfa ve arşiv |

Harita verisi: [Natural Earth](https://www.naturalearthdata.com/), [world-atlas](https://github.com/topojson/world-atlas) üzerinden.
