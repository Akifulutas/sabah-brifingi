<h1 align="center">Dünya yansa haberin olur, korkma.</h1>

<p align="center">
  Günde iki kez hazırlanan kişisel haber gazetesi.<br>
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

| Ufuk | İçerik |
| --- | --- |
| **Bugün** | Belirleyici gelişmeler, hayatı etkileyen kararlar, Almanya, Türkiye ve dünya, kısa haberler, piyasalar |
| **Bu hafta** | Son 7 günün etkisi süren kararları ve bugünkü sonucu |
| **Bu ay** | Son 35 günün dönüm noktaları |
| **Önümüzdeki 7 gün** | Son tarihler, tatiller, etkinlikler |
| **İlgi alanları** | AI ölçümleri, Apple, mühendislik, mimarlık, bilim, GitHub, film ve dizi |

Her sayı tek başına tamdır; önceki sayıyı okumuş olmak gerekmez. Haberi cümleden hızlı anlatıyorsa grafik, zaman çizelgesi, karşılaştırma tablosu veya harita eklenir.

## Doğruluk nasıl korunuyor?

1. **Geniş tarama.** Yaklaşık 140 akış ve 110'dan fazla bağımsız yayın grubu okunur. Aynı olayı anlatan Türkçe, Almanca ve İngilizce başlıklar tek olayda birleşir.
2. **Önce kanıt.** Haberden önce kaynak sayfa açılır ve dayanak ifade kaydedilir.
3. **Bağımsız kontrol.** GitHub Actions her kaynağı yeniden açar; ifadeyi ve sayıları sayfada arar.
4. **Kapsama kontrolü.** Birçok yayının yazdığı bir olay sayıda yoksa yayın durur.
5. **İki kaynak kuralı.** Kriz, savaş, siyasi iddia ve hak haberlerinde birbirinden bağımsız iki kaynak gerekir.

Yazılar yapay zekâ ile hazırlanır ve hata içerebilir. Önemli bir karardan önce haberin altındaki kaynağı aç.

## Nasıl çalışıyor?

```mermaid
flowchart LR
  A[Haber akışları<br>ve kurumlar] -->|GitHub Actions| B[(veri dalı)]
  B --> C[Ajan: seçer,<br>doğrular, yazar]
  C --> D[(taslak dalı)]
  D -->|GitHub Actions| E{Kaynak ve<br>sayı kontrolü}
  E -->|hata| C
  E -->|temiz| F[Sabit şablon]
  F --> G[Canlı sayfa<br>ve arşiv]
```

Ajan yalnız araştırır ve yazar. Tasarım, dört dil, grafikler ve mobil görünüm sabit şablondan gelir. İki hesap birbirini yedekler: birinin kotası biterse diğeri son kayıttan sürdürür.

## Repo düzeni

| Yol | Görev |
| --- | --- |
| [`The-Daily-Briefing.md`](The-Daily-Briefing.md) | Ajanın okuduğu yayın talimatı |
| [`araclar/`](araclar) | Toplama, denetim, sayfa üretimi, yayın komutları |
| [`sablon/`](sablon) | Sabit tasarım ve harita verisi |
| [`docs/`](docs) | [Kurulum ve işletim](docs/OPERASYON.md), [tasarım notları](docs/TASARIM.md) |
| `gh-pages` dalı | Canlı sayfa ve arşiv |

Harita verisi: [Natural Earth](https://www.naturalearthdata.com/), [world-atlas](https://github.com/topojson/world-atlas) üzerinden.
