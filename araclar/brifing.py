#!/usr/bin/env python3
"""Gunluk brifing komutlari. Depo kokunden calistir:

  python3 araclar/brifing.py basla HESAP      sirayi al, veriyi getir (HESAP: A veya B)
  python3 araclar/brifing.py sayfa URL ...    makale metnini kaydet (ag varsa)
  python3 araclar/brifing.py kaydet ASAMA     taslagi GitHub'a yaz: yedek + devir + kaynak dogrulamasi
  python3 araclar/brifing.py denetle          yapi, kapsama, kanit ve gorsel denetimi
  python3 araclar/brifing.py uret             HTML'yi yerelde uret (yayinlamaz)
  python3 araclar/brifing.py iskelet BOLUM    hazir kalip: github, ekran, kisa
  python3 araclar/brifing.py guncelle         yayindaki sayiyi ayni saatle duzelt
  python3 araclar/brifing.py yayinla          denetle + uret; saat gelmediyse siraya koy, geldiyse hemen yayinla

GitHub Actions icin: topla, dogrula, saatinde. 'bekci' komutunu basla kendisi acar. Butun calisma dosyalari calisma/ altindadir ve git'e girmez.
"""
import contextlib, copy, fcntl, glob, io, json, os, re, shutil, subprocess, sys, time, uuid
from datetime import datetime, timedelta

ARAC = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(ARAC); sys.path.insert(0, ARAC)
import topla as T
import uret as S
import denetim as N

CAL = os.environ.get("BRIFING_CALISMA", os.path.join(KOK, "calisma"))
DEPO = os.path.join(CAL, "depo")
TASLAK = ("icerik.json", "kanit.tsv", "durum.json", "hazir.html")
SURE = 20            # dakika: bu kadar kayit gelmezse sira devredilir
SAAT = {"sabah": 8, "aksam": 20}   # yayin saatleri, Europe/Berlin
ERKEN = 120          # dakika: yayina bundan cok varsa baslama (gunduz denemesi aksam sayisini yakmasin)
PAY = 45             # saniye: GitHub Pages derlemesi icin saatten bu kadar once yaz
HAZIRLIK = 300       # saniye: GitHub piyasa verisini saatten bu kadar once tazelemeye baslar
ARA_EN_AZ = 10       # yarim taslaktan kisa sayi cikmasi icin gereken dogrulanmis madde


def git(*a, cwd=None, sus=False):
    r = subprocess.run(["git", *a], cwd=cwd or DEPO, capture_output=True, text=True)
    if r.returncode and not sus: raise SystemExit(f"GIT HATASI: git {' '.join(a[:3])}\n{(r.stderr or r.stdout).strip()[:500]}")
    return r.stdout.strip() if not r.returncode else None


def simdi(): return datetime.now(T.B)
def dilim(t=None): t = t or simdi(); return f"{t.date()}-{'sabah' if t.hour < 14 else 'aksam'}"
def hedef(): return simdi().replace(hour=SAAT[dilim().rsplit("-", 1)[1]], minute=0, second=0, microsecond=0)
def kalan(): return (hedef() - simdi()).total_seconds()      # saniye; eksi ise saat gecmis


def adres():
    if os.environ.get("BRIFING_REPO"): return os.environ["BRIFING_REPO"]
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=KOK, capture_output=True, text=True)
    return r.stdout.strip() or T.REPO


def depo():
    """Calisma klasorunde ayri bir klon: ana klasorundeki dosyalara dokunulmaz"""
    os.makedirs(CAL, exist_ok=True)
    if not os.path.isdir(DEPO): git("clone", "-q", "--no-checkout", "--depth", "30", "--no-single-branch", adres(), DEPO, cwd=CAL)
    else: git("fetch", "-q", "--prune", "--depth", "30", "origin", "+refs/heads/*:refs/remotes/origin/*")
    if not git("config", "user.email", sus=True): git("config", "user.email", "daily-briefing@users.noreply.github.com"); git("config", "user.name", "Daily Briefing")


def dal(ad): return git("rev-parse", "-q", "--verify", f"origin/{ad}", sus=True)
def goster(ad, yol): return subprocess.run(["git", "show", f"origin/{ad}:{yol}"], cwd=DEPO, capture_output=True).stdout


def yayinlandi(ara=False):
    """Bu dilimde gh-pages'e giden tam sayi. Commit basligi: Briefing: YYYY-AA-GG SS:DD Europe/Berlin
    "(ara)" ile biten kisa sayidir; tam sayi onun yerine gecebilir."""
    for s in (git("log", "origin/gh-pages", "-40", "--format=%s", sus=True) or "").splitlines():
        m = re.search(r"(\d{4}-\d\d-\d\d)[ _-](\d\d):?(\d\d)", s)
        if m and (ara or not s.endswith("(ara)")) and dilim(datetime.fromisoformat(f"{m[1]}T{m[2]}:{m[3]}")) == dilim(): return s


def durum():
    try: return json.loads(goster("taslak", "taslak/durum.json"))
    except Exception: return {}


def yaz_durum(hesap, asama, yeni=False, **ek):
    """oturum: ayni hesabin iki gorevi de birbirini ezmesin diye her calistirmanin kendi kimligi"""
    e = {} if yeni else N.oku("durum.json", {}); z = simdi().isoformat()[:16]
    json.dump(dict(dilim=dilim(), hesap=hesap, oturum=e.get("oturum") or uuid.uuid4().hex[:8], asama=asama, bas=e.get("bas") or z, zaman=z, **ek), open("durum.json", "w", encoding="utf8"), ensure_ascii=False)


def mesgul(d): return d.get("dilim") == dilim() and d.get("asama") not in ("bitti", "hazir") and _yas(d) < SURE


def gonder(ileti):
    """Taslagi taslak dalina yaz. Zorla yazma yok: iki hesap ayni anda baslarsa yalniz biri kazanir."""
    ag = os.path.join(CAL, "agac-taslak"); ben = json.load(open("durum.json", encoding="utf8"))
    for deneme in range(3):
        git("fetch", "-q", "--depth", "30", "origin", "+refs/heads/*:refs/remotes/origin/*")
        d = durum()
        if d.get("oturum") != ben["oturum"] and (mesgul(d) or d.get("dilim") == ben["dilim"] and d.get("asama") in ("hazir", "bitti")):
            print(f"DUR: bu dilim hesap {d['hesap']} tarafinda ({d['asama']}, {_yas(d):.0f} dk once). Calismayi birak."); sys.exit(11)
        git("worktree", "remove", "--force", ag, sus=True); shutil.rmtree(ag, ignore_errors=True); git("worktree", "prune")
        git("worktree", "add", "-q", "--force", "--detach", ag, "origin/taslak" if dal("taslak") else "origin/main")
        os.makedirs(f"{ag}/taslak", exist_ok=True)
        for f in TASLAK:
            if os.path.exists(f): shutil.copy(f, f"{ag}/taslak/{f}")
            elif os.path.exists(f"{ag}/taslak/{f}"): os.remove(f"{ag}/taslak/{f}")
        if ben["asama"] in ("hazir", "bitti"):       # film ve dizi listesi: sonraki sayi yarida kalirsa bu liste gosterilir
            I = N.oku("icerik.json", {}); E = [h for h in I.get("haberler", []) if h.get("bolum") == "ekran"]
            if min(sum(h.get("rozet") == r for h in E) for r in ("film", "dizi")) >= 3: json.dump(dict(tarih=I["tarih"], haberler=E), open(f"{ag}/taslak/ekran_son.json", "w", encoding="utf8"), ensure_ascii=False)
        if ben["asama"] in ("hazir", "bitti") and ben.get("bas"):       # gercek sureler: baslama saatini buna gore gec tut
            with open(f"{ag}/taslak/sureler.tsv", "a", encoding="utf8") as f: f.write(f"{ben['dilim']}\t{ben['hesap']}\t{ben['bas'][11:]}\t{ben['zaman'][11:]}\t{(datetime.fromisoformat(ben['zaman']) - datetime.fromisoformat(ben['bas'])).total_seconds() / 60:.0f} dk\t{ben['asama']}\n")
        git("add", "-A", "taslak", cwd=ag); git("commit", "-q", "--allow-empty", "-m", ileti, cwd=ag)
        r = subprocess.run(["git", "push", "-q", "origin", "HEAD:refs/heads/taslak"], cwd=ag, capture_output=True, text=True)
        if not r.returncode: return True
        time.sleep(2)
    print("TASLAK YAZILAMADI:", r.stderr.strip()[:300]); return False


def _yas(d):
    try: return (simdi() - datetime.fromisoformat(d["zaman"]).replace(tzinfo=T.B)).total_seconds() / 60
    except Exception: return 1e9


# ---------------------------------------------------------------- komutlar
def basla(hesap="A", erken=""):
    depo(); y = yayinlandi(); k = kalan() / 60
    if y: print(f"YAYIN VAR: {y}\nBu dilim tamam. Hicbir sey yapma, dur."); sys.exit(10)
    d = durum(); ayni = d.get("dilim") == dilim()
    if ayni and d.get("asama") == "hazir":
        if k > -5: print(f"HAZIR: sayi yazildi, {hedef():%H:%M}'de GitHub yayina alacak. Hicbir sey yapma, dur."); sys.exit(10)
        open("hazir.html", "wb").write(goster("taslak", "taslak/hazir.html")); _bas("hazir.html", d["saat"])     # GitHub isi calismadiysa: arastirma gerekmez
        print("HAZIR SAYI YAYINLANDI: GitHub isi gecikmisti. Baska bir sey yapma, dur."); sys.exit(10)
    if mesgul(d): print(f"CALISIYOR: hesap {d['hesap']}, asama '{d['asama']}', son kayit {_yas(d):.0f} dk once. {SURE} dk kayit gelmezse sonraki kontrolde devralinir. Simdi dur."); sys.exit(11)
    if k > ERKEN and erken != "erken": print(f"ERKEN: yayin {hedef():%H:%M}'de, {k:.0f} dk var. Dur. (Bilerek erken baslatmak icin: basla {hesap} erken)"); sys.exit(12)
    # her sayi bagimsiz: onceki dilimin dosyalari silinir
    if not os.path.exists("dilim.txt") or open("dilim.txt").read() != dilim():
        for f in glob.glob("*"):
            if f != "depo": shutil.rmtree(f) if os.path.isdir(f) else os.remove(f)
        open("dilim.txt", "w").write(dilim())
    devam = False
    if ayni:
        for f in ("icerik.json", "kanit.tsv"):
            b = goster("taslak", "taslak/" + f)
            if b: open(f, "wb").write(b); devam = True
    yaz_durum(hesap, d["asama"] if devam else "basladi", yeni=True)
    if not gonder(f"Taslak: {dilim()} hesap {hesap} {'devraldi' if devam else 'basladi'}"): print("UYARI: kilit yazilamadi; yazma izni var mi? Devir ve kaynak dogrulamasi calismaz.")
    if T.ag(): print("AG ACIK: akislar burada toplaniyor.\n"); _yerel()
    elif dal("veri"):
        _veri_bekle()
        for f in T.DOSYA:
            b = goster("veri", f)
            if b: open(f, "wb").write(b)
        z = open("zaman.txt").read().strip(); s = (T.NOW - T.when(z)).total_seconds() / 3600
        print(f"VERI DALI: {s:.1f} saat once toplandi" + (" << ESKI: Actions sekmesine bak; son saatleri arama araciyla tamamla" if s > 3 else "") + "\n"); print(open("topla_out.txt", encoding="utf8").read())
    else: print("VERI YOK: veri dali henuz olusmamis. GitHub > Actions > 'Haber verisi topla' bir kez calistirilmali. Akislari sayfa acma araciyla tara."); sys.exit(3)
    print(("DEVAM: diger hesabin taslagi geldi (asama: %s). icerik.json ve kanit.tsv hazir; eksik kalan yerden surdur." % d["asama"]) if devam else "BASLA: yeni sayi. calisma/ icinde icerik.json ve kanit.tsv yaz.")
    print(f"YAYIN SAATI {hedef():%H:%M}, {k:.0f} dk var. 'yayinla' en gec {hedef() - timedelta(minutes=10):%H:%M}'de calissin." if k > 15 else "SAAT DAR VEYA GECTI: once kriz, hayat, bolgeler ve ai; hazir olunca hemen 'yayinla'.")


    _bekci_ac()


def _veri_bekle(yas=40, en_cok=5):
    """'basla' kaydi GitHub'da yeni bir toplama baslatir (zamanlanmis is gecikebilir). Veri eskiyse onu bekle."""
    y = lambda: (datetime.now(T.Z.utc) - T.when(goster("veri", "zaman.txt").decode().strip())).total_seconds() / 60
    if y() <= yas: return
    print(f"Veri {y():.0f} dk eski; GitHub yenisini topluyor, en cok {en_cok} dk bekleniyor...", flush=True)
    for _ in range(en_cok * 4):
        time.sleep(15); git("fetch", "-q", "--depth", "30", "origin", "+refs/heads/*:refs/remotes/origin/*")
        if y() <= yas: return


def _bekci_ac(): subprocess.Popen([sys.executable, os.path.abspath(__file__), "bekci"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def bekci():
    """Arka planda kendiliginden kayit: dosyalar degistikce taslagi yazar, ajan komutu ve kota gerekmez.
    Ajan durursa dosya degismez, kayit kesilir ve sira SURE dakika sonra devredilir."""
    ilk = N.oku("durum.json", {}); im = lambda: tuple(os.path.getmtime(f) if os.path.exists(f) else 0 for f in ("icerik.json", "kanit.tsv")); son = (0, 0)
    while kalan() > -3600:
        time.sleep(120)
        d = N.oku("durum.json", {})
        if d.get("oturum") != ilk.get("oturum") or d.get("asama") in ("hazir", "bitti"): return
        if im() == son or not _gecerli(): continue
        with kilit(bekle=False) as tamam:
            if not tamam: continue
            depo(); son = im(); yaz_durum(d.get("hesap", "A"), "yazim"); gonder(f"Taslak: {dilim()} kendiliginden [skip ci]")


@contextlib.contextmanager
def kilit(bekle=True):
    """Ayni klasorde komut ile bekci birbirinin git agacini bozmasin"""
    f = open(os.path.join(CAL, ".kilit"), "w")
    try: fcntl.flock(f, fcntl.LOCK_EX | (0 if bekle else fcntl.LOCK_NB)); yield True
    except BlockingIOError: yield False
    finally: f.close()


def _gecerli():
    try: N.oku("icerik.json", {}); return True
    except ValueError: return False


def _sure(): k = kalan() / 60; return f"Yayina {k:.0f} dk var." if k > 0 else f"Yayin saati {-k:.0f} dk once gecti: hazir olunca hemen 'yayinla'."


def _yerel():
    if dal("veri"):
        for f in ("arsiv.tsv", "olay_gunlugu.tsv", "piyasa.json", "ai_lablar.json", "ai_lablar.txt", "hn.json", "hn.txt", "github.json", "ekran.json"):
            b = goster("veri", f)
            if b: open(f, "wb").write(b)
    s = io.StringIO()
    with contextlib.redirect_stdout(s): T.calistir()
    open("topla_out.txt", "w", encoding="utf8").write(s.getvalue()); print(s.getvalue())


def tazele():
    """Yazim surerken toplanan yeni veri: piyasa ve buyuk olaylar. Son dakika olayi denetimde KAPSAMA olarak gorunur."""
    if T.ag() or not dal("veri"): return
    z = goster("veri", "zaman.txt").decode().strip()
    if z and (not os.path.exists("zaman.txt") or z > open("zaman.txt").read().strip()):
        for f in ("olaylar.json", "olaylar.txt", "adaylar.tsv", "piyasa.json", "ai_lablar.json", "ai_lablar.txt", "hn.json", "hn.txt", "github.json", "ekran.json", "zaman.txt"):
            b = goster("veri", f)
            if b: open(f, "wb").write(b)
        print(f"VERI TAZELENDI: {T.when(z).astimezone(T.B):%H:%M} toplamasi")


def kaydet(asama="yazim"):
    if not _gecerli(): raise SystemExit("KAYDEDILMEDI: icerik.json gecerli JSON degil, once duzelt.")
    d = N.oku("durum.json", {}); yaz_durum(d.get("hesap", "A"), asama); depo()
    print("KAYDEDILDI:" if gonder(f"Taslak: {dilim()} {asama}") else "KAYDEDILEMEDI:", asama, "|", _sure())


def _otomatik(P, uzak=False):
    """Sayfanin otomatik bolumleri: lab panosu ve islenmeyen mansetler"""
    for ad, f in (("lablar", "ai_lablar.json"), ("olaylar", "olaylar.json"), ("hn", "hn.json"), ("github", "github.json")):
        try: P[ad] = json.loads(goster("veri", f)) if uzak else N.oku(f, [])
        except ValueError: P[ad] = []
    try: P["ekran_son"] = json.loads(goster("taslak", "taslak/ekran_son.json"))
    except ValueError: pass
    return P


def _sonuc(I, K, bekle=8):
    """Dogrulama sonucu: ag varsa burada, yoksa GitHub'daki is acip bakar"""
    if T.ag(): return N.dogrula(I, K)
    im = N.imza(I, K); depo(); son = json.loads(goster("taslak", "taslak/dogrulama.json") or b"{}")
    if son.get("imza") != im:
        kaydet("denetim"); print(f"GitHub kaynaklari aciyor, en cok {bekle} dk bekleniyor...", flush=True)
        for _ in range(bekle * 3):
            time.sleep(20); depo(); son = json.loads(goster("taslak", "taslak/dogrulama.json") or b"{}")
            if son.get("imza") == im: break
        else: return None
    return son["sonuc"]


def denetle(sessiz=False):
    depo(); tazele(); I, P, K = N.oku("icerik.json"), _otomatik(N.oku("piyasa.json", {})), N.kanitlar()
    if not I: raise SystemExit("icerik.json yok")
    try: json_ok = [h["id"] and h["bolum"] and h["tr"] and h["de"] and h["en"] and h["kaynak"] is not None for h in I["haberler"]]
    except KeyError as e: raise SystemExit(f"HATA icerik.json alani eksik: {e}")
    E, oz = N.denetle(I, P, K, _sonuc(I, K), N.oku("olaylar.json"))
    sira = {"HATA": 0, "UYARI": 1, "BILGI": 2}; E.sort(key=lambda x: sira[x.split()[0]]); h = sum(x.startswith("HATA") for x in E)
    print("\n".join(E) or "TEMIZ"); print(f"\n{oz}\n{h} hata, {sum(x.startswith('UYARI') for x in E)} uyari | {_sure()}"); return h


def uret(saat=None):
    I, P = N.oku("icerik.json"), _otomatik(N.oku("piyasa.json", {})); saat = saat or simdi().strftime("%H:%M")
    ad = f"Briefing-{I['tarih']}-{saat.replace(':', '')}.html"; open(ad, "w", encoding="utf8").write(S.uret(I, P, saat)); print("URETILDI:", os.path.join(CAL, ad)); return ad, saat


def _bas(html, saat, ara=False, yeniden=False):
    """gh-pages'e yaz: index.html + arsiv (kisa sayi arsive girmez). Zorla yazma yok; dilim bu arada yayinlandiysa durur."""
    ad = f"Briefing-{simdi().date()}-{saat.replace(':', '')}.html"; ag = os.path.join(CAL, "agac-yayin")
    for deneme in range(4):
        depo(); y = yayinlandi(ara)
        if y and not yeniden: print("YAYIN VAR:", y, "- ikinci kez yayinlanmadi."); return None
        git("worktree", "remove", "--force", ag, sus=True); shutil.rmtree(ag, ignore_errors=True); git("worktree", "prune")
        git("worktree", "add", "-q", "--force", "--detach", ag, "origin/gh-pages"); os.makedirs(f"{ag}/archive", exist_ok=True)
        shutil.copy(html, f"{ag}/index.html"); ara or shutil.copy(html, f"{ag}/archive/{ad}"); open(f"{ag}/.nojekyll", "a").close()
        git("add", "-A", ".", cwd=ag); git("commit", "-q", "-m", f"Briefing: {ad[9:19]} {saat} Europe/Berlin{' (ara)' if ara else ''}", cwd=ag)
        r = subprocess.run(["git", "push", "-q", "origin", "HEAD:refs/heads/gh-pages"], cwd=ag, capture_output=True, text=True)
        if not r.returncode: return ad
        time.sleep(3)
    raise SystemExit("YAYINLANAMADI: " + r.stderr.strip()[:300])


def yayinla():
    if denetle(): raise SystemExit("YAYINLANMADI: once hatalari duzelt.")
    y = yayinlandi(); h = N.oku("durum.json", {}).get("hesap", "A")
    if y: print("YAYIN VAR:", y, "- ikinci kez yayinlanmadi."); sys.exit(10)
    if kalan() > 90:
        saat = f"{hedef():%H:%M}"; ad, _ = uret(saat); shutil.copy(ad, "hazir.html"); yaz_durum(h, "hazir", saat=saat)
        if gonder(f"Hazir: {dilim()} {saat}"): print(f"HAZIR: sayi sirada. GitHub {saat}'de yayina alacak. Bekleme, raporu yaz ve bitir." + (f"\nAMA {kalan() / 60:.0f} dk var: yukarida eksik gorunen bolum varsa simdi tamamla ve 'yayinla' komutunu yeniden calistir; siradaki sayinin yerine gecer." if kalan() > 480 else "")); return
        print("SIRAYA KONAMADI, hemen yayinlaniyor.")
    ad, saat = uret()
    if not _bas(ad, saat): sys.exit(10)
    yaz_durum(h, "bitti"); gonder(f"Taslak: {dilim()} bitti")
    print(f"YAYINLANDI: {ad}\nCanli sayfayi sayfa acma araciyla ac ve saatin {saat} oldugunu gor: https://akifulutas.github.io/the-daily-briefing/")


def guncelle():
    """Yayindaki sayiyi ayni saatle yeniden yazar: hata duzeltmek veya eksik bolum eklemek icin. Yeni sayi acmaz."""
    depo(); y = yayinlandi()
    if not y: raise SystemExit("Bu dilimde yayindaki tam sayi yok; 'yayinla' kullan.")
    if denetle(): raise SystemExit("GUNCELLENMEDI: once hatalari duzelt.")
    saat = re.search(r"\d\d:\d\d", y)[0]; ad, _ = uret(saat)
    if _bas(ad, saat, yeniden=True): yaz_durum(N.oku("durum.json", {}).get("hesap", "A"), "bitti", saat=saat); gonder(f"Taslak: {dilim()} guncellendi"); print(f"GUNCELLENDI: {ad}")


def canli(sayi):
    """Actions: Pages derlemesinden sonra canli sayfada yeni sayi gorunene kadar bakar"""
    import urllib.request
    u = "https://{}.github.io/{}/".format(*os.environ["GITHUB_REPOSITORY"].split("/"))
    for _ in range(60):
        try:
            if f'name="sayi" content="{sayi}"' in urllib.request.urlopen(f"{u}?s={time.time():.0f}", timeout=15).read(20000).decode("utf8", "ignore"): print(f"CANLI {simdi():%H:%M:%S}"); return
        except OSError as e: print(e)
        time.sleep(5)
    print("::error::Sayi gh-pages dalinda ama canli sayfada gorunmuyor: Settings > Pages"); sys.exit(1)


def _son_piyasa():
    """Yayindan dakikalar once yeni piyasa verisi. Gelmeyen veya bir anda cok oynayan satirda onceki deger kalir."""
    try: E = json.loads(goster("veri", "piyasa.json"))
    except ValueError: E = {}
    T.PJ.clear(); c = io.StringIO()
    try:
        with contextlib.redirect_stdout(c): T.piyasa(); T.makro()
    except Exception as e: print("piyasa tazelenemedi:", e)
    if not T.PJ: return E
    R = dict(E.get("satir", {})); n = 0
    for k, r in T.PJ.items():
        o = R.get(k)
        if o and o["deger"] and not r.get("aylik") and abs(r["deger"] / o["deger"] - 1) > .08: print("SUPHELI, onceki deger kaldi:", k, o["deger"], "->", r["deger"]); continue
        R[k] = r; n += 1
    print(f"piyasa: {n} satir {simdi():%H:%M}'de tazelendi"); return dict(alindi=simdi().isoformat()[:16], satir=R)


def _kisa_sayi(I, K, P):
    """Ajan yarida kaldiysa: her maddeyi tek tek sinar, yalniz kaynagi dogrulanan maddelerle kisa sayi kurar"""
    if not I or I.get("tarih") != str(simdi().date()): return None
    aday = []
    for h in I.get("haberler", []):          # yarim yazilmis madde sayfayi bozmasin: once tek tek yapi sinavi
        try:
            t = dict(tarih=I["tarih"], ozet=[], haberler=[h], dosya=I.get("dosya", [])); E, _ = N.denetle(t, P, N.defaultdict(list, {h["id"]: K[h["id"]]}), [])
            if not any(x.startswith(f"HATA {h['id']}:") for x in E): S.uret(t, P, "00:00"); aday.append(h)
        except Exception as e: print("atlandi:", h.get("id") if isinstance(h, dict) else h, str(e)[:80])
    ek = {a: [x for x in I.get(a, []) if isinstance(x, dict) and x.get("url") and S.aciklamali(x) and len(x["tr"].split()) >= N.EN_AZ] for a in ("lab", "hn", "manset")}
    D = N.dogrula(dict(haberler=aday, **ek), K); kotu = {n for n, _, x, _ in D if x in ("YOK", "OLU", "SAYI", "ILGISIZ")}; var = {n for n, _, x, _ in D if x == "VAR"}
    iyi = [h for h in aday if h["id"] in var - kotu]
    kim = {h["id"] for h in iyi}; print(f"kisa sayi: {len(iyi)}/{len(I['haberler'])} madde dogrulandi")
    if len(kim) < ARA_EN_AZ or not any(h["bolum"] == "kriz" for h in iyi): return None
    oz = [o for o in I.get("ozet", []) if isinstance(o, dict) and o.get("haber") in kim and len(o.get("metin", [])) == 3 and len(o.get("etiket", [])) == 3][:2]
    J0 = dict(haberler=iyi, dosya=I.get("dosya", [])); bas = S.ilk_haber(J0)["id"]
    for h in sorted(S.sirala(J0)[1], key=lambda h: h["bolum"] not in ("kriz", "hayat")):
        if len(oz) < 2 and h["id"] not in {bas, *(o["haber"] for o in oz)}: oz.append(dict(haber=h["id"], etiket=S.BOLUM.get(S.yeri(h), S.BOLUM["dunya"]), metin=[h[d][0] for d in S.DILLER]))
    J = dict(tarih=I["tarih"], ozet=oz, haberler=iyi, dosya=I.get("dosya", []))
    ek = {a: [x for x in L if N.ek_haber({a: [x]})[0]["id"] not in kotu] for a, L in ek.items()}
    for a, v in (("ai", I.get("ai")), ("lab", ek["lab"]), ("hn", ek["hn"]), ("manset", ek["manset"])):
        try: S.uret(dict(J, **{a: v}), P, "00:00"); J[a] = v
        except Exception: pass
    return J


def saatinde():
    """Actions: yayin saatini bekler. Son dakikalarda piyasayi tazeler, sayfayi yeniden kurar ve saatinde yazar.
    Sayi hazirsa tam sayi, ajan yarida kaldiysa dogrulanmis maddelerle kisa sayi cikar."""
    depo(); y = yayinlandi(); d = durum()
    if y or d.get("dilim") != dilim(): print("Yapilacak is yok:", y or d.get("dilim")); return
    if d.get("asama") != "hazir" and yayinlandi(ara=True): print("Kisa sayi yayinda; tam sayi bekleniyor."); return
    b = kalan()
    if b > 170 * 60: print("Saat cok uzak; sonraki kayit bu isi yeniden baslatir."); return
    if b > HAZIRLIK: print(f"{hedef():%H:%M} yayini icin {(b - HAZIRLIK) / 60:.0f} dk bekleniyor", flush=True); time.sleep(b - HAZIRLIK)
    P = None; onceki = None
    while True:
        depo(); d = durum(); tam = d.get("asama") == "hazir"; im = (tam, dal("taslak"))
        if im != onceki and (onceki is None or tam or kalan() > 150):
            onceki = im; P = P or _otomatik(_son_piyasa(), True); I = json.loads(goster("taslak", "taslak/icerik.json") or b"null"); html = None; saat = f"{hedef():%H:%M}" if kalan() > -300 else f"{simdi():%H:%M}"
            if not tam and I:
                open("kanit.tsv", "wb").write(goster("taslak", "taslak/kanit.tsv")); I = _kisa_sayi(I, N.kanitlar(), P)
            if I:
                try: html = S.uret(I, P, saat, ara=not tam)
                except Exception as e: print("yeniden kurulamadi:", e)
            if tam and not html: html = goster("taslak", "taslak/hazir.html").decode()
        if kalan() <= PAY + 5: break
        time.sleep(min(20, max(1, kalan() - PAY)))          # ajan son dakikada bitirirse tam sayi secilir
    if not html: print("Hazir sayi yok, kisa sayi icin de yeterli dogrulanmis madde yok. Onceki sayi yerinde kaliyor."); return
    open("son.html", "w", encoding="utf8").write(html); ad = _bas("son.html", saat, ara=not tam)
    if ad and os.environ.get("GITHUB_OUTPUT"): open(os.environ["GITHUB_OUTPUT"], "a").write(f"sayi={d['dilim'][:10]}T{saat}\n")
    print("YAYINLANDI:" if ad else "YAYINLANMADI", "tam sayi" if tam else "kisa sayi", saat)


def dogrula():
    """Actions: taslak dalindaki kanitlari kaynaklarda ara"""
    I, K = N.oku("icerik.json"), N.kanitlar()
    if not I: print("icerik.json yok, dogrulanacak bir sey yok"); return
    s = N.dogrula(I, K); json.dump(dict(imza=N.imza(I, K), zaman=simdi().isoformat()[:16], sonuc=s), open("dogrulama.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    say = {}
    for *_, d, _a in s: say[d] = say.get(d, 0) + 1
    print("DOGRULAMA", say)


def _ornekler(): return json.load(open(os.path.join(S.KOK, "sablon", "ornekler.json"), encoding="utf8"))


def ornek(*tip):
    """Gorsel turleri: adsiz cagrilirsa liste, adla cagrilirsa kopyalanacak JSON"""
    for o in _ornekler():
        if not tip: print(f"{o['tip']:12}{o['ne_zaman']}")
        elif o["tip"] in tip: print(f"# {o['ne_zaman']}\n{json.dumps(o['gorsel'], ensure_ascii=False)}")
    if not tip: print("\nJSON ornegi icin: brifing.py ornek zaman harita ... (sayilar uydurmadir, yalniz bicim icin)")


TUR = {"Action & Abenteuer": ("aksiyon", "Action", "action"), "Komödien": ("komedi", "Komödie", "comedy"), "Drama": ("dram", "Drama", "drama"), "Fantasy": ("fantastik", "Fantasy", "fantasy"), "Horror": ("korku", "Horror", "horror"),
       "Krimi": ("suç", "Krimi", "crime"), "Mystery & Thriller": ("gerilim", "Thriller", "thriller"), "Romantik": ("romantik", "Romantik", "romance"), "Science-Fiction": ("bilim kurgu", "Science-Fiction", "sci-fi"), "Animation": ("animasyon", "Animation", "animation"),
       "Dokumentationen": ("belgesel", "Doku", "documentary"), "Historisch": ("tarih", "Historie", "history"), "Kinder & Familie": ("aile", "Familie", "family"), "Kriegsfilme": ("savaş", "Krieg", "war"), "Western": ("western", "Western", "western"),
       "Musik & Musical": ("müzik", "Musik", "music"), "Sport": ("spor", "Sport", "sport"), "Reality TV": ("reality", "Reality", "reality"), "Made in Europe": ("Avrupa yapımı", "aus Europa", "European")}


def iskelet(bolum="", adet="0"):
    """Hazir kalip: olgular (ad, sayi, adres, kanit) dolu gelir, ajan yalniz uc dilde cumleyi yazar"""
    _, L = {}, []; n = int(adet); bos = ["YAZ"]; kim = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower().translate(str.maketrans("çğıöşüäß", "cgiosuas"))).strip("-")[:28]
    if bolum == "github":
        for x in N.oku("github.json", [])[:n or 12]: L.append((x["konu"], dict(id="gh-" + kim(x["repo"].split("/")[1]), bolum="github", mix="en", repo=x["repo"], dil=x["dil"] or "Metin", yildiz=x["yildiz"], bugun=x["bugun"], tr=bos * 2, de=bos * 2, en=bos * 2, kaynak=[["GitHub", x["url"]]]), " ".join(x["konu"].split()[:8]) or x["repo"]))
        print("# En az 6 depo sec. Ilk cumle ne yaptigini, ikincisi kimin isine nasil yaradigini soyler. 'jailbreak', kopya icerik ve sahte yildiz kokan depoyu alma.")
    elif bolum == "ekran":
        E = N.oku("ekran.json", {})
        for t in ("film", "dizi"):
            for x in E.get(t, [])[:n or 9]: L.append((x["konu"], dict(id=f"{t}-" + kim(x["ad"]), bolum="ekran", rozet=t, mix="tr", ad=x["ad"].replace(" - ", ": "), yil=x["yil"], yer=", ".join(x["yer"]), tur=[", ".join(TUR.get(y, (y,) * 3)[i] for y in x["tur"]) for i in range(3)], puan=x["puan"], tr=bos, de=bos, en=bos, kaynak=[["JustWatch", x["url"]]]), x["ad"]))
        print("# 5 film ve 5 dizi sec: yuksek puan, farkli tur, farkli platform. Ayni yapim onceki sayida olsa da onerilebilir. Cumle konuyu surprizi bozmadan anlatir, tanitimi kopyalama.")
    elif bolum == "kisa":
        I, P = N.oku("icerik.json", dict(haberler=[])), _otomatik({})
        print("# Asagidaki olaylari en az uc yayin yazdi ve sayida yok. Sayfayi ac, OLANI anlat (basligi cevirme), 'manset' alanina ekle. Magazin veya yerel asayisse 'disarida' yaz.")
        for _, R in S.mansetler(I, P):
            for o in R: print(f"\n# [{o['yayin']} yayin] {o['baslik'][:120]}\n{json.dumps(dict(url=o['adres'], yer='turkiye | almanya | avrupa | dunya', tr='YAZ', de='YAZ', en='YAZ'), ensure_ascii=False)}")
        return
    else: print("Kullanim: iskelet github | iskelet ekran | iskelet kisa"); return
    for konu, h, kn in L: print(f"\n# {konu[:260]}\n{json.dumps(h, ensure_ascii=False)}\nkanit.tsv: {h['id']}\t{h['kaynak'][0][1]}\t{kn}")
    if not L: print("Liste yok: sayfayi arama veya sayfa acma araciyla bul.")


def galeri():
    """Butun gorsel turlerini tek sayfada gosterir: docs/galeri.html"""
    L = [dict(id=f"g{i}", bolum="teknoloji", mix="tr", tr=[f"{o['tip']}:", o["ne_zaman"]], de=[f"{o['tip']}:", o["ne_zaman"]], en=[f"{o['tip']}:", o["ne_zaman"]], kaynak=[["Örnek 1", "https://example.com/1"], ["Örnek 2", "https://example.com/2"]], gorsel={k: v for k, v in o["gorsel"].items() if k != "kaynak"}) for i, o in enumerate(_ornekler())]
    I = dict(tarih=str(simdi().date()), haberler=L, ozet=[dict(haber=L[i]["id"], etiket=["Örnek"] * 3, metin=["Sayılar uydurmadır, yalnız biçimi gösterir."] * 3) for i in (1, 2)])
    ad = os.path.join(S.KOK, "docs", "galeri.html"); open(ad, "w", encoding="utf8").write(S.uret(I, {}, "00:00")); print("GALERI:", ad)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("basla", "sayfa", "kaydet", "denetle", "uret", "yayinla", "topla", "dogrula", "saatinde", "bekci", "ornek", "galeri", "iskelet", "guncelle", "canli"): print(__doc__); sys.exit(2)
    os.makedirs(CAL, exist_ok=True); os.chdir(CAL); k = a[0]
    if k == "sayfa": T.sayfa(a[1:])
    elif k == "topla": T.calistir()
    elif k == "denetle":
        with kilit(): sys.exit(1 if denetle() else 0)
    elif k in ("basla", "kaydet", "yayinla", "guncelle"):
        with kilit(): globals()[k](*a[1:3])
    else: globals()[k](*(a[1:] if k == "ornek" else a[1:3]))
