#!/usr/bin/env python3
"""Gunluk brifing komutlari. Depo kokunden calistir:

  python3 araclar/brifing.py basla HESAP      sirayi al, veriyi getir (HESAP: A veya B)
  python3 araclar/brifing.py sayfa URL ...    makale metnini kaydet (ag varsa)
  python3 araclar/brifing.py kaydet ASAMA     taslagi GitHub'a yaz: yedek + devir + kaynak dogrulamasi
  python3 araclar/brifing.py denetle          yapi, kapsama, kanit ve gorsel denetimi
  python3 araclar/brifing.py uret             HTML'yi yerelde uret (yayinlamaz)
  python3 araclar/brifing.py yayinla          denetle + uret + gh-pages'e yaz

GitHub Actions icin: topla, dogrula. Butun calisma dosyalari calisma/ altindadir ve git'e girmez.
"""
import glob, json, os, re, shutil, subprocess, sys, time
from datetime import datetime

ARAC = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(ARAC); sys.path.insert(0, ARAC)
import topla as T
import uret as S
import denetim as N

CAL = os.environ.get("BRIFING_CALISMA", os.path.join(KOK, "calisma"))
DEPO = os.path.join(CAL, "depo")
TASLAK = ("icerik.json", "kanit.tsv", "durum.json")
SURE = 40            # dakika: bu kadar kayit gelmezse diger hesap devralir


def git(*a, cwd=None, sus=False):
    r = subprocess.run(["git", *a], cwd=cwd or DEPO, capture_output=True, text=True)
    if r.returncode and not sus: raise SystemExit(f"GIT HATASI: git {' '.join(a[:3])}\n{(r.stderr or r.stdout).strip()[:500]}")
    return r.stdout.strip() if not r.returncode else None


def simdi(): return datetime.now(T.B)
def dilim(t=None): t = t or simdi(); return f"{t.date()}-{'sabah' if t.hour < 14 else 'aksam'}"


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


def yayinlandi():
    """Bu dilimde gh-pages'e giden sayi. Commit basligi: Briefing: YYYY-AA-GG SS:DD Europe/Berlin"""
    for s in (git("log", "origin/gh-pages", "-40", "--format=%s", sus=True) or "").splitlines():
        m = re.search(r"(\d{4}-\d\d-\d\d)[ _-](\d\d):?(\d\d)", s)
        if m and dilim(datetime.fromisoformat(f"{m[1]}T{m[2]}:{m[3]}")) == dilim(): return s


def durum():
    try: return json.loads(goster("taslak", "taslak/durum.json"))
    except Exception: return {}


def yaz_durum(hesap, asama): json.dump(dict(dilim=dilim(), hesap=hesap, asama=asama, zaman=simdi().isoformat()[:16]), open("durum.json", "w", encoding="utf8"), ensure_ascii=False)


def gonder(ileti):
    """Taslagi taslak dalina yaz. Zorla yazma yok: iki hesap ayni anda baslarsa yalniz biri kazanir."""
    ag = os.path.join(CAL, "agac-taslak"); ben = json.load(open("durum.json", encoding="utf8"))
    for deneme in range(3):
        git("fetch", "-q", "--depth", "30", "origin", "+refs/heads/*:refs/remotes/origin/*")
        d = durum()
        if d.get("dilim") == ben["dilim"] and d.get("hesap") != ben["hesap"] and d.get("asama") != "bitti" and _yas(d) < SURE:
            print(f"DUR: hesap {d['hesap']} bu dilimi yaziyor ({d['asama']}, {_yas(d):.0f} dk once)."); sys.exit(11)
        git("worktree", "remove", "--force", ag, sus=True); shutil.rmtree(ag, ignore_errors=True); git("worktree", "prune")
        git("worktree", "add", "-q", "--force", "--detach", ag, "origin/taslak" if dal("taslak") else "origin/main")
        os.makedirs(f"{ag}/taslak", exist_ok=True)
        for f in TASLAK:
            if os.path.exists(f): shutil.copy(f, f"{ag}/taslak/{f}")
            elif os.path.exists(f"{ag}/taslak/{f}"): os.remove(f"{ag}/taslak/{f}")
        git("add", "-A", "taslak", cwd=ag); git("commit", "-q", "--allow-empty", "-m", ileti, cwd=ag)
        r = subprocess.run(["git", "push", "-q", "origin", "HEAD:refs/heads/taslak"], cwd=ag, capture_output=True, text=True)
        if not r.returncode: return True
        time.sleep(2)
    print("TASLAK YAZILAMADI:", r.stderr.strip()[:300]); return False


def _yas(d):
    try: return (simdi() - datetime.fromisoformat(d["zaman"]).replace(tzinfo=T.B)).total_seconds() / 60
    except Exception: return 1e9


# ---------------------------------------------------------------- komutlar
def basla(hesap="A"):
    depo(); y = yayinlandi()
    if y: print(f"YAYIN VAR: {y}\nBu dilim tamam. Hicbir sey yapma, dur."); sys.exit(10)
    d = durum(); ayni = d.get("dilim") == dilim()
    if ayni and d.get("asama") != "bitti" and d.get("hesap") != hesap and _yas(d) < SURE:
        print(f"CALISIYOR: hesap {d['hesap']}, asama '{d['asama']}', son kayit {_yas(d):.0f} dk once. {SURE} dk kayit gelmezse devralirsin. Simdi dur."); sys.exit(11)
    # her sayi bagimsiz: onceki dilimin dosyalari silinir
    if not os.path.exists("dilim.txt") or open("dilim.txt").read() != dilim():
        for f in glob.glob("*"):
            if f != "depo": shutil.rmtree(f) if os.path.isdir(f) else os.remove(f)
        open("dilim.txt", "w").write(dilim())
    devam = ayni and d.get("asama") not in (None, "basladi")
    if devam:
        for f in ("icerik.json", "kanit.tsv"):
            b = goster("taslak", "taslak/" + f)
            if b: open(f, "wb").write(b)
    yaz_durum(hesap, d["asama"] if devam else "basladi")
    if not gonder(f"Taslak: {dilim()} hesap {hesap} {'devraldi' if devam else 'basladi'}"): print("UYARI: kilit yazilamadi; yazma izni var mi? Devir ve kaynak dogrulamasi calismaz.")
    if T.ag(): print("AG ACIK: akislar burada toplaniyor.\n"); _yerel()
    elif dal("veri"):
        for f in T.DOSYA:
            b = goster("veri", f)
            if b: open(f, "wb").write(b)
        z = open("zaman.txt").read().strip(); s = (T.NOW - T.when(z)).total_seconds() / 3600
        print(f"VERI DALI: {s:.1f} saat once toplandi" + (" << ESKI: Actions sekmesine bak; son saatleri arama araciyla tamamla" if s > 3 else "") + "\n"); print(open("topla_out.txt", encoding="utf8").read())
    else: print("VERI YOK: veri dali henuz olusmamis. GitHub > Actions > 'Haber verisi topla' bir kez calistirilmali. Akislari sayfa acma araciyla tara."); sys.exit(3)
    print(("DEVAM: diger hesabin taslagi geldi (asama: %s). icerik.json ve kanit.tsv hazir; eksik kalan yerden surdur." % d["asama"]) if devam else "BASLA: yeni sayi. calisma/ icinde icerik.json ve kanit.tsv yaz.")


def _yerel():
    import io, contextlib
    if dal("veri"):
        for f in ("arsiv.tsv", "olay_gunlugu.tsv"):
            b = goster("veri", f)
            if b: open(f, "wb").write(b)
    s = io.StringIO()
    with contextlib.redirect_stdout(s): T.calistir()
    open("topla_out.txt", "w", encoding="utf8").write(s.getvalue()); print(s.getvalue())


def kaydet(asama="yazim"):
    d = N.oku("durum.json", {}); yaz_durum(d.get("hesap", "A"), asama); depo()
    print("KAYDEDILDI:" if gonder(f"Taslak: {dilim()} {asama}") else "KAYDEDILEMEDI:", asama)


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
    I, P, K = N.oku("icerik.json"), N.oku("piyasa.json"), N.kanitlar()
    if not I: raise SystemExit("icerik.json yok")
    try: json_ok = [h["id"] and h["bolum"] and h["tr"] and h["de"] and h["en"] and h["kaynak"] is not None for h in I["haberler"]]
    except KeyError as e: raise SystemExit(f"HATA icerik.json alani eksik: {e}")
    E, oz = N.denetle(I, P, K, _sonuc(I, K), N.oku("olaylar.json"))
    sira = {"HATA": 0, "UYARI": 1, "BILGI": 2}; E.sort(key=lambda x: sira[x.split()[0]]); h = sum(x.startswith("HATA") for x in E)
    print("\n".join(E) or "TEMIZ"); print(f"\n{oz}\n{h} hata, {sum(x.startswith('UYARI') for x in E)} uyari"); return h


def uret(saat=None):
    I, P = N.oku("icerik.json"), N.oku("piyasa.json", {}); saat = saat or simdi().strftime("%H:%M")
    ad = f"Briefing-{I['tarih']}-{saat.replace(':', '')}.html"; open(ad, "w", encoding="utf8").write(S.uret(I, P, saat)); print("URETILDI:", os.path.join(CAL, ad)); return ad, saat


def yayinla():
    if denetle(): raise SystemExit("YAYINLANMADI: once hatalari duzelt.")
    depo(); y = yayinlandi()
    if y: print("YAYIN VAR:", y, "- ikinci kez yayinlanmadi."); sys.exit(10)
    ad, saat = uret(); ag = os.path.join(CAL, "agac-yayin")
    for deneme in range(3):
        git("worktree", "remove", "--force", ag, sus=True); shutil.rmtree(ag, ignore_errors=True); git("worktree", "prune")
        git("worktree", "add", "-q", "--force", "--detach", ag, "origin/gh-pages"); os.makedirs(f"{ag}/archive", exist_ok=True)
        shutil.copy(ad, f"{ag}/index.html"); shutil.copy(ad, f"{ag}/archive/{ad}"); open(f"{ag}/.nojekyll", "a").close()
        git("add", "index.html", f"archive/{ad}", ".nojekyll", cwd=ag); git("commit", "-q", "-m", f"Briefing: {ad[9:19]} {saat} Europe/Berlin", cwd=ag)
        r = subprocess.run(["git", "push", "-q", "origin", "HEAD:refs/heads/gh-pages"], cwd=ag, capture_output=True, text=True)
        if not r.returncode: break
        depo()
        if yayinlandi(): print("YAYIN VAR: diger hesap once bitirdi."); sys.exit(10)
    else: raise SystemExit("YAYINLANAMADI: " + r.stderr.strip()[:300])
    d = N.oku("durum.json", {}); yaz_durum(d.get("hesap", "A"), "bitti"); gonder(f"Taslak: {dilim()} bitti")
    print(f"YAYINLANDI: {ad}\nCanli sayfayi sayfa acma araciyla ac ve saatin {saat} oldugunu gor: https://akifulutas.github.io/the-daily-briefing/")


def dogrula():
    """Actions: taslak dalindaki kanitlari kaynaklarda ara"""
    I, K = N.oku("icerik.json"), N.kanitlar()
    if not I: print("icerik.json yok, dogrulanacak bir sey yok"); return
    s = N.dogrula(I, K); json.dump(dict(imza=N.imza(I, K), zaman=simdi().isoformat()[:16], sonuc=s), open("dogrulama.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    say = {}
    for *_, d, _a in s: say[d] = say.get(d, 0) + 1
    print("DOGRULAMA", say)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("basla", "sayfa", "kaydet", "denetle", "uret", "yayinla", "topla", "dogrula"): print(__doc__); sys.exit(2)
    os.makedirs(CAL, exist_ok=True); os.chdir(CAL); k = a[0]
    if k == "sayfa": T.sayfa(a[1:])
    elif k == "topla": T.calistir()
    elif k == "denetle": sys.exit(1 if denetle() else 0)
    else: globals()[k](*a[1:2])
