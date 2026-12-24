# Kurulum ve işletim

## Nasıl çalışır?

| Parça | Nerede | Kota |
| --- | --- | --- |
| Toplama: yaklaşık 140 akış, piyasa, son 7 ve 35 günün olayları | GitHub Actions, `Haber verisi topla` | Antigravity kotası harcanmaz |
| Araştırma, seçim, sentez, yazı | Antigravity, hesap A veya B | Kotanın neredeyse tamamı |
| Kaynak doğrulaması: alıntı ve sayılar sayfada var mı? | GitHub Actions, `Kaynaklari dogrula` | Harcanmaz |
| Sayfa, grafik, dört dil, mobil | `araclar/uret.py` ve `sablon/sablon.html` | Harcanmaz |
| Yayın | `gh-pages` dalı, GitHub Pages | Harcanmaz |

| Dal | İçerik | Kim yazar |
| --- | --- | --- |
| `main` | Talimat, araçlar, şablon, belgeler | Yalnız sen |
| `veri` | Son toplama: başlık, adres, piyasa. Tek commit, zorla yazılır. | Actions |
| `taslak` | Yazılmakta olan sayı, kanıtlar, doğrulama sonucu | Antigravity ve Actions |
| `gh-pages` | `index.html`, `archive/`, `.nojekyll` | `yayinla` komutu, zorla yazma yok |

Repo herkese açık olduğu için `taslak` dalındaki taslak da herkese açıktır. Oraya kişisel bilgi yazılmaz.

## Bir kerelik kurulum

1. Paketteki dosyaları `main` dalına yükle. `.github/workflows/` klasörü gizli olduğu için sürükle bırakta unutulabilir; iki dosyanın da geldiğini kontrol et.
2. Settings > Actions > General > Workflow permissions: **Read and write permissions** seçili olsun.
3. Actions > `Haber verisi topla` > Run workflow. Birkaç dakika içinde `veri` dalı oluşur. Hata varsa günlüğün son satırlarına bak.
4. Settings > Pages kaynağının `gh-pages` ve `/ (root)` olduğunu doğrula.
5. İki Antigravity hesabındaki eski görevleri kapat ve aşağıdaki metinle yenilerini kur.
6. İlk çalıştırmadan sonra Actions sekmesinde `Kaynaklari dogrula` işinin de çalıştığını gör.

`dogrula.yml` dosyasını ileride değiştirirsen `taslak` dalını sil; sonraki çalıştırma yeni sürümle yeniden açar.

## Zamanlama

| Görev | Cron (Europe/Berlin) | Not |
| --- | --- | --- |
| Hesap A | `0 8,20 * * *` | Asıl görev |
| Hesap B | `45 8,20 * * *` | A bitirdiyse hemen durur; A yarıda kaldıysa taslaktan sürdürür |

İkisinde de `resume_current_conversation: false` ve `skip_if_still_running: true`. Yedek neden 20 değil 45 dakika sonra? A hâlâ yazarken B'nin başlamaması için. B, A'dan 40 dakika kayıt gelmediyse devralır. İki hesap aynı anda başlarsa yalnız biri sırayı alır. B, A çalışırken gelirse durur; bunun için B'ye isteğe bağlı üçüncü bir saat ekleyebilirsin: `30 9,21 * * *`.

### Görev metni (iki hesapta da aynı; yalnız harfi değiştir)

```text
Hesabın: A

Repo: https://github.com/Akifulutas/the-daily-briefing
1. Repoyu klonla veya var olan kopyada `git fetch origin && git checkout main && git reset --hard origin/main` çalıştır.
2. The-Daily-Briefing.md dosyasını baştan sona oku ve uygula. İlk komut: python3 araclar/brifing.py basla A
3. Komut "dur" derse hiçbir şey üretmeden bitir. Yayın yalnız `python3 araclar/brifing.py yayinla` ile yapılır.
4. main dalına yazma. Komutların dosyalarını değiştirme. Bir komut hata verirse çıktısını raporla, sonucu uydurma.
```

## Komutlar

| Komut | Ne yapar |
| --- | --- |
| `basla A` | Yayın veya çalışan hesap var mı bakar, sırayı alır, veriyi getirir. Çıkış kodu 10: yayın var, 11: diğer hesap çalışıyor, 3: veri yok |
| `kaydet haberler` | Taslağı `taslak` dalına yazar; devir ve doğrulama buradan çalışır |
| `denetle` | Yapı, kapsama, kaynak dengesi, tarih, grafik ve kanıt denetimi. HATA varsa yayın olmaz |
| `uret` | HTML'yi yalnız yerelde üretir |
| `yayinla` | Denetler, üretir, `gh-pages` dalına yazar |

## Sorun giderme

| Belirti | Anlamı ve çözüm |
| --- | --- |
| `VERI YOK` | `veri` dalı oluşmamış. Actions'ta toplama işini elle çalıştır. |
| `VERI DALI ... << ESKI` | Zamanlanmış iş gecikmiş. GitHub yoğun saatlerde cron'u geciktirebilir; ajan son saatleri aramayla tamamlar. |
| `GitHub kaynaklari aciyor` sonrası sonuç yok | `Kaynaklari dogrula` işi çalışmamış. Actions iznini ve `taslak` dalında `.github/workflows/dogrula.yml` olduğunu kontrol et. Yayın durmaz ama UYARI kalır. |
| `HATA ... kanit ifadesi sayfada yok` | Alıntı uydurma, yanlış sayfa veya sayfa değişmiş. Sayfa yeniden açılıp haber düzeltilir. |
| `HATA KAPSAMA` | En az 6 bağımsız yayının yazdığı olay sayıda yok. Eklenir veya `disarida` alanında gerekçelenir. |
| Çok sayıda `otomatik acilamadi` | Bazı siteler GitHub'ı engeller. Ajanın sayfayı kendi aracıyla açmış olması gerekir. |
| Zamanlanmış işler durdu | GitHub, 60 gün commit görmeyen herkese açık repolarda cron'u kapatabilir. Actions sekmesinden yeniden aç. |
| Yalnız “(yedek)” yayınlar geliyor | Asıl görev çalışmıyor. Hesap A'daki görevin geçmişine bak. |

Repoya yazmadan denemek için yalnız `topla` ve `uret` komutlarını kullan; `basla`, `kaydet`, `denetle` ve `yayinla` dallara yazabilir.
