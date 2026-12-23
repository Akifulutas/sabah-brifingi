# The Daily Briefing — Proje ve Yedek Operasyon Rehberi

Bu dosya, **The Daily Briefing** otomasyonunu başka bir ortamda veya yedek bir ajanda/zamanlayıcıda birebir kurmak ve sürdürmek için hazırlanmış operasyon rehberidir.

> **Önemli:** Bu repo kökünde `README.md` **operasyon dokümanıdır**, yayın promptu değildir. Canlı yayın promptu her çalıştırmada **`origin/main:The-Daily-Briefing.md`** dosyasından (yeniden adlandırıldıysa `README.md` hariç `origin/main` kökündeki tek `.md` dosyasından) okunur. Otomatik yedek keşif kuralının bozulmaması için `main` köküne üçüncü bir `.md` dosyası eklemeyin.

---

## 1. Proje Bilgileri ve Canlı Bağlantılar

| Alan | Değer |
| --- | --- |
| GitHub Reposu | `Akifulutas/the-daily-briefing` (`public`) |
| Repo URL | https://github.com/Akifulutas/the-daily-briefing |
| Varsayılan Dal | `main` (yalnız prompt + bu rehber) |
| Yayın Dalı | `gh-pages` (GitHub Pages kaynağı, kök `/`, `legacy` derleme) |
| Canlı Yayın URL | https://akifulutas.github.io/the-daily-briefing/ |
| Canlı Prompt Dosyası | `origin/main:The-Daily-Briefing.md` (`# The Daily Briefing · 4.5 \| Tek komut`) |
| Gömülü Toplayıcı | `The-Daily-Briefing.md` içindeki `# >>> topla.py BASLANGIC` – `# <<< topla.py BITIS` bloğu (satır 208–338) |
| Önceki Repo Adı | `Akifulutas/sabah-brifingi` (yeniden adlandırıldı) |

---

## 2. Zamanlama Ayarları

| Ayar | Birincil Görev | Yedek Görev |
| --- | --- | --- |
| `schedule_type` | `cron` | `cron` |
| `cron_expression` | `0 8,20 * * *` | `20 8,20 * * *` (yayın saatinden **20 dk sonra**) |
| `time_zone` | `Europe/Berlin` | `Europe/Berlin` |
| `resume_current_conversation` | `false` (her çalışma temiz başlar) | `false` |
| `skip_if_still_running` | `true` | `true` |

- Birincil görev her gün **08:00** ve **20:00** (`Europe/Berlin`) saatlerinde çalışır (yaz/kış saati `Europe/Berlin` üzerinden otomatik yönetilir).
- **Yedek kuralı (+20 dk):** Yedek görev her gün **08:20** ve **20:20** (`Europe/Berlin`) saatlerinde çalışır. İlk iş olarak `origin/gh-pages` dalına son 90 dakika içinde yeni bir `Briefing:` / `Brifing:` commit'i gelip gelmediğine bakar:
  - **Yayın varsa:** yeni sayı üretmez, "Birincil yayın güncel, yedek atlandı" raporu döndürür.
  - **Yayın yoksa:** yeni sayıyı baştan sona kendisi üretip doğrular ve `gh-pages` dalına yayınlar.
  - **Dikkat:** Yedek üretim yapacağında haber/film/dizi içeriğini eski sayılarla karşılaştırmaz; her sayı tamamen bağımsız üretilir. Push öncesinde `git fetch origin gh-pages` ile tekrar son commit kontrolü yapmak, gecikmiş bir birincil çalışmayla yarışı önler.

---

## 3. Dal ve Dosya Güvenlik Kuralları

### `main` dalı (Salt Okunur — Otomasyon Yazmaz)
- `The-Daily-Briefing.md` — canlı yayın ve tasarım promptu + gömülü `topla.py`.
- `README.md` — bu operasyon ve yedekleme rehberi.
- Zamanlanmış çalışmalar **`main` dalına ASLA yazmaz, commit veya push etmez.**

### `gh-pages` dalı (Yalnız Yayın Çıktıları)
- `.nojekyll` — **her zaman korunur** (Jekyll işlemesini kapatır).
- `index.html` — her çalışmada en güncel sayıyla üzerine yazılır.
- `archive/Briefing-YYYY-MM-DD-HHMM.html` — Berlin 24 saat biçiminde kalıcı arşiv kopyası; eski arşiv dosyaları silinmez.
- **Force push yapılmaz.**

### Repo Dışı Geçici Çalışma Dizini (`$WORK`)
Aşağıdaki dosyalar repo dışında (ör. `scratch/briefing-work`) oluşturulur ve **hiçbir dala eklenmez**:
- `topla.py`, `topla_out.txt`, `basliklar.txt`, `adaylar.tsv`, `kanit.tsv`
- Yayın öncesi ara `Briefing-YYYY-MM-DD-HHMM.html`

---

## 4. Her Çalışmada İzlenecek Adımlar

1. **Kimlik ve yetki doğrulama**
   - `gh auth status` çalıştır (`git` credential helper'ı da ayarlanır; `gh auth login` / `gh auth setup-git` çalıştırma).
   - `gh api repos/Akifulutas/the-daily-briefing --jq '{full_name, permissions}'` çıktısında `push: true` olduğunu doğrula. Yetki yoksa dur ve bildir.

2. **Repo eşitleme (çift dal fetch)**
   - Repoyu klonla veya mevcut yerel kopyayı kullan (eski klasör adı `sabah-brifingi` olabilir; `origin` URL'sini `https://github.com/Akifulutas/the-daily-briefing.git` olarak doğrula).
   - Tek dallı klonlarda `gh-pages` eksik kalabileceğinden açık refspec ile çek:
     ```bash
     git fetch origin +refs/heads/main:refs/remotes/origin/main +refs/heads/gh-pages:refs/remotes/origin/gh-pages --prune
     ```

3. **Promptu canlı okuma**
   - `git show origin/main:The-Daily-Briefing.md` ile oku.
   - Dosya yeniden adlandırıldıysa `git ls-tree --name-only origin/main` çıktısından `README.md` hariç kökteki tek `.md` dosyasını oku.
   - Prompt sürümünü ve kısa `origin/main` SHA bilgisini rapora yazmak üzere not al.

4. **Tamamen bağımsız üretim**
   - Her çalışma sıfırdan derlenir. `origin/gh-pages` içindeki önceki sayılar haber veya film/dizi elemesi/karşılaştırması için **kullanılmaz**.

5. **Berlin saati ve `topla.py` çalıştırma**
   - `TZ=Europe/Berlin` ile tarih/saat ve dosya zaman damgasını (`YYYY-MM-DD-HHMM`) sabitle.
   - Prompttaki `# >>> topla.py BASLANGIC` ile `# <<< topla.py BITIS` arasını birebir kesip `$WORK/topla.py` olarak kaydet.
   - Her seferinde çalıştır:
     ```bash
     timeout 180 python3 topla.py > topla_out.txt 2>&1
     ```
   - `topla_out.txt` (`AKIS DURUMU`, aday sayısı, `PIYASA`), `basliklar.txt` tamamı ve yalnız seçilen numaralar için `adaylar.tsv` kullan. `ERISILEMEDI` / `AKIS BOS` / `VERI YOK` veren kaynakları alternatif kaynaklarla tamamla.

6. **Araştırma, doğrulama ve HTML üretimi (güncel prompt kuralları, şu an v4.5)**
   - Prompttaki `GÜNLÜK` sıra, betik dışı masalar, ürün/platform kontrolü, ikinci manşet kontrolü ve `$WORK/kanit.tsv` (`A`/`B`/`C` sınıfı, A sınıfında iki bağımsız kaynak + tarafsız soru testi) kurallarını eksiksiz uygula.
   - **Bölüm adetleri:**
     - `Apple, Teknoloji, Mühendislik ve Bilim`: **6–8 madde** (en az 6)
     - `Radarımın Dışında`: **4–6 keşif** (en az 4; gürültü varsa ayrıca 2–4 yaygın iddia)
     - `Bugünden Önümüzdeki 7 Güne`: **4–8 olay** (en az 4)
     - `GitHub & Tools`: **6–10 `owner/repo`** (en az 6)
     - `Film ve Dizi`: **5 film + 5 dizi (toplam 10 yapım)**
   - **Tasarım ve dil seçici (`v4.5`):**
     - Apple News / Apple Newsroom paleti (açık `#F5F5F7` / `#FFFFFF` / `#1D1D1F` / `#636368` / `#0066CC`; koyu `#000000` / `#1C1C1E` / `#F5F5F7` / `#AEAEB2` / `#64B5FF`), `max-width: 1120px`, yerel sistem yazı tipi ailesi, gölgesiz düz yüzeyler, `24/20/12/18px` köşe yarıçapları.
     - Her haber 25–55 kelimelik tek blok: **ilk cümle yarı kalın (600–650), devamı normal (400–450)**.
     - Üst şerit (kutusuz, `0.72–0.75rem`, büyük harf): solda yıl olmadan gün/tarih; sağda `●` + Berlin yayın saati + `🌐 MIX` (varsayılan) · `🇹🇷 TR` · `🇩🇪 DE` · `🇬🇧 EN` satır içi dil seçici (dar ekranda alt satıra iner, bayrak/kelime bölünmez, butonlar min `44×44 px`, `3 px` mavi odak halkası). Yalnız küçük satır içi `<script>` (harici JS/CDN/fetch yok; JS kapalıyken `MIX` tam okunaklı). `"The Daily Briefing"` yalnız `<title>` içinde.
     - CSS-only hafif hareketler (`prefers-reduced-motion: reduce` uyumlu).
     - **Temiz piyasa adları:** 4 KPI kartında ve tablonun ilk sütununda tarih veya parantez içi açıklama yok; ayrıntılar (spot/vadeli, ECB/piyasa, seans içi, AuM) yalnız tablo altı dipnotta.
     - Piyasalarda `topla.py` çıktısını yeniden hesaplama; Yahoo Finance endekslerini ikinci kaynakla doğrula (`>%0,5` farkı araştır); AI UCITS ETF sepeti (`XAIX`, `AIAI`, `GOAI`, `WTAI`) AuM, TR 5Y CDS, DE ifo ve DE TÜFE doğrula. Eksik veri için `[VERİ DOĞRULANAMADI]`.
   - Prompttaki manuel sohbete yönelik "yayınlama" yasağını **yalnızca** bu reponun `gh-pages` dalına push adımı için geçersiz say.

7. **Doğrulama (push öncesi zorunlu)**
   - Python ile kontrol et: UTF-8, dengeli etiketler, sıfır harici `<script src=...>` / CDN / CSS / font / görsel / `fetch` / `XHR` (yalnız satır içi dil seçici `<script>` serbest), kesintisiz `#haber-1..N`, kırık `#` bağlantı olmaması, geçerli `https://` URL'ler, üst şerit + 4 dil verisi, KPI/tablo adlarında tarih/parantez olmaması, bölüm adetleri, sayı/URL'lerin `kanit.tsv` ve `topla_out.txt` ile eşleşmesi.
   - İmkân varsa tarayıcıda `360 / 390 / 768 / 1280 / 1440 px` taşma ve `MIX/TR/DE/EN` geçiş testi yap. Kritik hata varsa push etme.

8. **Yalnızca `gh-pages` dalına yayınla**
   ```bash
   git checkout -B gh-pages origin/gh-pages
   cp "$WORK/Briefing-YYYY-MM-DD-HHMM.html" index.html
   cp "$WORK/Briefing-YYYY-MM-DD-HHMM.html" "archive/Briefing-YYYY-MM-DD-HHMM.html"
   git status   # yalnız index.html ve yeni archive/*.html değişmiş olmalı; .nojekyll korunmalı
   git add index.html "archive/Briefing-YYYY-MM-DD-HHMM.html"
   git commit -m "Briefing: YYYY-MM-DD HH:MM Europe/Berlin"
   git push origin gh-pages
   git checkout main
   ```

9. **GitHub Pages kontrolü ve Türkçe rapor**
   - `gh api repos/Akifulutas/the-daily-briefing/pages/builds/latest --jq '{status, commit, updated_at, error}'` ile `status == "built"` ve `error.message == null` doğrula.
   - Kısa Türkçe özet döndür: Berlin saati, prompt adı/sürümü/`origin/main` SHA, `topla.py` özeti, öne çıkan 3–5 gündem, doğrulama/bölüm adetleri, Pages durumu, canlı site URL'si ve yeni arşiv URL'si (`https://akifulutas.github.io/the-daily-briefing/archive/Briefing-YYYY-MM-DD-HHMM.html`).

---

## 5. Kopyala-Yapıştır Yedek Görev Promptu

Yeni bir yedek zamanlanmış görev kurarken aşağıdaki metni doğrudan yapıştırabilirsiniz (yedek zamanlama: `20 8,20 * * *`, `Europe/Berlin`, `resume_current_conversation: false`, `skip_if_still_running: true`):

```text
Yedek zamanlanmış görev (her gün Europe/Berlin 08:20 ve 20:20 — yayın saatinden 20 dk sonra kontrol eder, yoksa kendisi üretir):

Public GitHub reposu `Akifulutas/the-daily-briefing` (canlı: `https://akifulutas.github.io/the-daily-briefing/`, dal: `gh-pages`) için güncel sayı yayınlanmış mı kontrol et; yayınlanmamışsa yeni The Daily Briefing sayısını üret, doğrula ve `gh-pages` dalına yayınla.

1. Kimlik ve repo eşitleme:
- `gh auth status` çalıştır (`gh auth login`/`setup-git` çalıştırma).
- `gh api repos/Akifulutas/the-daily-briefing --jq '{full_name, permissions}'` ile `push: true` teyit et. Hata varsa dur ve bildir.
- Repoyu klonla veya mevcut kopyayı eşitle (eski klasör adı `sabah-brifingi` ise remote'un `https://github.com/Akifulutas/the-daily-briefing.git` olduğunu doğrula).
- `git fetch origin +refs/heads/main:refs/remotes/origin/main +refs/heads/gh-pages:refs/remotes/origin/gh-pages --prune`.

2. +20 dk yayın kontrolü (önce bak, yoksa üret):
- `git log -10 --format="%ct %s" origin/gh-pages` ile son 90 dakika (`now - ct <= 5400`) içinde `Briefing:` veya `Brifing:` ile başlayan bir yayın commit'i olup olmadığını kontrol et.
- Eğer bu dönem için yeni yayın **zaten varsa**: yeni sayı üretme; "Birincil yayın güncel (<commit ve saat>), yedek çalışma atlandı" diyerek dur.
- Eğer **yoksa**: aşağıdaki adımlarla yeni sayıyı baştan sona kendin üret ve yayınla. (İçerik karşılaştırması/haber elemesi yapma.)

3. Promptu `origin/main` dalından canlı oku:
- `git show origin/main:The-Daily-Briefing.md` ile oku. Yeniden adlandırıldıysa `git ls-tree --name-only origin/main` çıktısından `README.md` hariç kökteki tek `.md` dosyasını oku.
- Prompt sürümünü ve kısa `origin/main` SHA'sını not al. `main` dalına ASLA yazma/push etme.

4. Bağımsız çalışma:
- Her çalışma tamamen bağımsızdır. Önceki `gh-pages` sayılarındaki haberleri veya film/dizileri eleme/karşılaştırma için okuma.

5. Berlin saati ve gömülü `topla.py`:
- `TZ=Europe/Berlin` ile tarih/saat ve `YYYY-MM-DD-HHMM` zaman damgasını sabitle.
- Repo dışında `$WORK` aç. Canlı prompttaki `# >>> topla.py BASLANGIC` ile `# <<< topla.py BITIS` arasını birebir `$WORK/topla.py` dosyasına kaydet ve `timeout 180 python3 topla.py > topla_out.txt 2>&1` çalıştır.
- `topla_out.txt`, `basliklar.txt` tamamı ve seçilen numaralar için `adaylar.tsv` kullan; erişilemeyen kaynakları alternatiflerle tamamla.

6. Araştırma, doğrulama ve HTML üretimi:
- Canlı prompttaki (v4.5 veya günceli) TÜM kuralları uygula.
- Bölüm adetleri: Apple/Teknoloji/Mühendislik/Bilim 6–8; Radarımın Dışında 4–6 (+ gürültü varsa 2–4 yaygın iddia); Bugünden Önümüzdeki 7 Güne 4–8; GitHub & Tools 6–10; Film ve Dizi 5 film + 5 dizi (toplam 10).
- Tasarım (v4.5): Apple News/Newsroom paleti ve tipografisi, ilk cümle yarı kalın / devamı normal, üst şeritte gün/tarih + `●` yayın saati + `🌐 MIX · 🇹🇷 TR · 🇩🇪 DE · 🇬🇧 EN` dil seçici (satır içi JS; harici JS/CDN/fetch yok), KPI ve piyasa tablosu adlarında tarih/parantez yok (ayrıntılar dipnotta), `"The Daily Briefing"` yalnız `<title>` içinde.
- `$WORK/kanit.tsv` tut (A/B/C; A'da iki bağımsız kaynak ve tarafsız soru kontrolü). Yahoo Finance endekslerini ikinci kaynakla kontrol et; AI UCITS ETF (XAIX/AIAI/GOAI/WTAI) AuM, TR 5Y CDS, DE ifo, DE TÜFE doğrula. Eksik veriye `[VERİ DOĞRULANAMADI]` yaz.
- Prompttaki "yayınlama" yasağını YALNIZCA bu reponun `gh-pages` dalına push için geçersiz say.

7. Doğrulama:
- Python ile doğrula: UTF-8, dengeli etiketler, sıfır harici script/CDN/font/görsel/fetch, kesintisiz `#haber-1..N`, kırık `#` yok, geçerli `https://` URL'ler, 4 dil verisi, temiz piyasa adları, bölüm adetleri ve `kanit.tsv`/`topla_out.txt` eşleşmesi. İmkân varsa 360/390/768/1280/1440 px ve dil geçiş testi yap. Kritik hata varsa push etme.

8. YALNIZCA `gh-pages` dalına push:
- Push öncesi `git fetch origin +refs/heads/gh-pages:refs/remotes/origin/gh-pages` ile son kez kontrol et; gecikmiş bir birincil yayın son 90 dk içinde geldiyse push etme ve atlandığını bildir.
- `git checkout -B gh-pages origin/gh-pages`; `.nojekyll` ve mevcut `archive/` dosyalarını koru.
- HTML'i `index.html` üzerine yaz ve `archive/Briefing-YYYY-MM-DD-HHMM.html` olarak kaydet.
- Yalnız bu iki dosyayı stage edip `Briefing: YYYY-MM-DD HH:MM Europe/Berlin` mesajıyla commit et, force push olmadan `git push origin gh-pages` çalıştır ve `git checkout main` ile dön.

9. Pages doğrulaması ve özet:
- `gh api repos/Akifulutas/the-daily-briefing/pages/builds/latest` ile `built` ve `error.message == null` doğrula.
- Kısa Türkçe özet, canlı URL (`https://akifulutas.github.io/the-daily-briefing/`) ve yeni arşiv URL'sini bildir.
```

---

## 6. Mevcut Durum Anlık Görüntüsü (23 Aralık 2026)

- **Güncel prompt commit'i (`main`):** `2f448ea` (`The-Daily-Briefing.md` v4.5, temiz `topla.py` korundu)
- **`gh-pages` HEAD:** `7965191` (`status: built`, son derleme `2026-12-23T07:40:17Z`, hata yok)
- **Mevcut arşiv dosyaları (`gh-pages/archive/`):**
  - `Briefing-2026-12-22-1817.html`
  - `Briefing-2026-12-22-1842.html`
  - `Briefing-2026-12-22-2010.html`
  - `Briefing-2026-12-23-0807.html` (şu an `index.html` olarak yayında)
- Bir sonraki planlı **v4.5** yayını: **23 Aralık 2026 Çarşamba, 20:00 CET**.

---

## 7. Bilinen Notlar ve Sorun Giderme

- **Tek dallı klon tuzağı:** Bazı ortamlarda `git clone` yalnızca `main` refspec'ini çeker; düz `git fetch origin` komutu `gh-pages`'i güncellemez. Yukarıdaki açık refspec komutunu kullanın.
- **`topla.py` zengin metin bozulması:** Promptu Notion/Google Docs gibi araçlardan yapıştırırken `topla.py` bloğu `https\://`, `\_`, `&#x20;` girintileri veya kırık kod çitiyle bozulabilir. `The-Daily-Briefing.md` güncellendiğinde `topla.py` bloğunu Python `compile()` ile doğrulayın.
- **Harici servis notları:** `api.github.com` bazı ortamlarda `HTTP 403` döndürebilir (`GitHub & Tools` için `https://github.com/trending?since=daily` ve depo sayfaları okunabilir). `topla.py` içindeki Yahoo Finance uç noktası resmî değildir; endeks seviyeleri ikinci kaynakla doğrulanır.
- **Repo yeniden adlandırması:** Eski klonlarda klasör adı `/home/antigravity/Akifulutas/sabah-brifingi` olarak kalmış olabilir; önemli olan `origin` uzak adresinin `https://github.com/Akifulutas/the-daily-briefing.git` olmasıdır.
