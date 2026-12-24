"""Yayin oncesi denetim. Iki parca:
  dogrula  Kaynaklari acar; kanit ifadesi ve sayilar sayfada var mi bakar. Ag gerekir (GitHub Actions veya kendi bilgisayarin).
  denetle  Agsiz calisir: yapi, kaynak dengesi, kapsama, tazelik, gorsel kurallari + dogrulama sonuclari.
"""
import hashlib, json, os, re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from urllib.parse import unquote, urlsplit

import topla as T
import uret as S

LISTE = r"^/?$|/(newsticker|newsroom|nachrichten|news|haberler|blog|releases|barrierefrei|presseschauen-100\.html|nachrichten-100\.html|100100|trending|streaming-charts)/?$"
ORTAM = r"via shell|DNS engel|ortamdan (a|e)|kabuk ortam|not accessible|erişilemedi|açılamadı|nicht abrufbar|doğrulanamadı|could not be verified"
duz = lambda x: re.sub(r"\s+", " ", x.replace("\u00ad", "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("„", '"').lower())


def dil_bul(t):
    """Kaba dil tahmini: yalniz cok belirgin karisikligi yakalar"""
    w = re.findall(r"\w+", t.lower()); s = {"tr": "ve bir bu için ile da de olarak göre daha ya", "de": "der die das und mit von für den im ist zu auf ein eine", "en": "the and of to in for with on is at by from as"}
    p = {k: sum(x in v.split() for x in w) for k, v in s.items()}; k = max(p, key=p.get); return k if p[k] >= 2 and p[k] >= 2 * sorted(p.values())[-2] else "?"


def oku(ad, varsayilan=None):
    try: return json.load(open(ad, encoding="utf8"))
    except FileNotFoundError: return varsayilan


def kanitlar(ad="kanit.tsv"):
    """Satir: haber kimligi <TAB> adres <TAB> sayfadan birebir kisa ifade"""
    K = defaultdict(list)
    if os.path.exists(ad):
        for l in open(ad, encoding="utf8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 3 and not l.startswith("#"): K[p[0]].append((p[1].strip(), p[2].strip()))
    return K


def imza(I, K): return hashlib.sha1(json.dumps([[h["id"], h["tr"], h["kaynak"], h.get("gorsel")] for h in I["haberler"]] + sorted((k, v) for k, v in K.items()), ensure_ascii=False).encode()).hexdigest()[:16]


def sayilar(x):
    """Metindeki sayilar, ayraclar atilmis: 1.234,5 -> 12345"""
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d+(?:[.,:]\d+)*", x)} - {""}


def turkce_sayi(x):
    """36 bin 521 lira 10 kurus -> 36521,10 ; 2 bin 270 -> 2270 ; 53 bin -> 53000"""
    x = re.sub(r"(?<!\d )\bbin (\d{3})\b", r"1\1", x)                                   # "bin 500" -> 1500
    x = re.sub(r"\b(\d+) milyar (\d)00 milyon", r"\1,\2 milyar", x)
    x = re.sub(r"\b(\d{1,3}) bin (\d{1,3})\b(?! bin)", lambda m: m[1] + m[2].zfill(3), x); x = re.sub(r"\b(\d{1,3}) bin\b", r"\g<1>000", x)
    return x + " " + " ".join(f"{a},{b.zfill(2)}" for a, b in re.findall(r"(\d+) lira (\d{1,2}) kuruş", x))


def gorsel_metin(g):
    if not g: return ""
    if g["tip"] == "harita": return ""          # koordinat haber degildir
    if g["tip"] == "cizgi":                      # uzun seride uc ve son degerler denetlenir
        return " ".join(str(f(v)) for x in g["seri"] for v in [[y for y in x["deger"] if y is not None]] for f in (max, min, lambda q: q[-1]))
    def yur(x):
        if isinstance(x, dict): return " ".join(yur(v) for k, v in x.items() if k not in ("tarih", "bitis", "renk", "hane", "tip", "kaynak", "vurgu"))
        if isinstance(x, (list, tuple)): return " ".join(map(yur, x))
        return re.sub(r"\.0$", "", str(x)) if isinstance(x, (int, float)) and not isinstance(x, bool) else str(x) if isinstance(x, str) else ""
    return yur(g)


# ------------------------------------------------------------ dogrula (ag gerekir)
def dogrula(I, K):
    """Her adresi bir kez acar. Donen satirlar: (kimlik, adres, durum, ayrinti)"""
    adres = {u for h in I["haberler"] for _, u in h["kaynak"]} | {u for v in K.values() for u, _ in v}
    def ac(u):
        try: b = T.get(u, 25)
        except Exception as e: return u, None, str(e)[:60], None
        d = re.search(r'"datePublished"\s*:\s*"([^"]+)', b); m = re.search(r'"dateModified"\s*:\s*"([^"]+)', b); t = re.search(r"(?s)<title[^>]*>(.*?)</title>", b)
        return u, T.duz(b), T.duz(t[1]) if t else "", T.when((m or d)[1]) if (m or d) else None
    with ThreadPoolExecutor(10) as e: P = {u: x for u, *x in e.map(ac, sorted(adres))}
    # ajanin veya senin 'sayfa' komutuyla kaydettigi metin, site otomatik acilmiyorsa yedektir
    for u in adres:
        if P[u][0] is None and os.path.exists(T.sf(u)):
            s = open(T.sf(u), encoding="utf8").read().split("\n", 3); P[u] = [s[3], s[1], None]
    O = []
    for h in I["haberler"]:
        n = h["id"]; tum = ""; eksik = False
        for u in dict.fromkeys([u for _, u in h["kaynak"]] + [u for u, _ in K[n]]):
            m, t, d = P[u]
            if m is None:
                eksik = True; O.append((n, u, "OLU" if re.search(r"HTTP Error (404|410)", t) else "ACILAMADI", t)); continue
            tum += " " + m; met = " ".join(sum((h[x] for x in S.DILLER), []))
            if t and not any(a == u and duz(i) in duz(m) for a, i in K[n]) and len(T.kok(t + " " + unquote(u).replace("-", " ")) & T.kok(met)) < 2 and len(T.kok(m) & T.kok(met)) < 8: O.append((n, u, "ILGISIZ", t[:80]))
            if d and h["bolum"] not in ("ay", "ekran", "github", "takvim", "radar") and d < T.NOW - timedelta(days=9 if h["bolum"] == "hafta" else 4): O.append((n, u, "ESKI", str(d.date())))
        for u, i in K[n]:
            m = P[u][0]
            if m is not None: O.append((n, u, "VAR" if duz(i) in duz(m) else "YOK", i))
        if not eksik:
            ks = re.sub(r"(?<=\d)[.,:\s](?=\d)", "", tum + " " + turkce_sayi(tum)); hep = " ".join(h["tr"]) + " " + gorsel_metin(h.get("gorsel"))
            for x in sorted(sayilar(hep)):
                if len(x) > 1 and x not in ks and x.lstrip("0") not in ks and x.rstrip("0") not in ks: O.append((n, "", "SAYI", x))
    return O


# ------------------------------------------------------------ denetle (agsiz)
def denetle(I, P, K, D=None, olaylar=None):
    """D: dogrulama satirlari veya None. Donen: ileti listesi; HATA yayini durdurur."""
    E = []; e = E.append; L = I["haberler"]; gun = date.fromisoformat(I["tarih"]); uc = lambda x: isinstance(x, str) or (isinstance(x, (list, tuple)) and len(x) == 3 and all(x))
    if I["tarih"] != str(datetime.now(T.B).date()): e(f"HATA tarih bugun degil: {I['tarih']}")
    kim = [h["id"] for h in L]
    for x in {x for x in kim if kim.count(x) > 1}: e(f"HATA kimlik iki kez kullanilmis: {x}")
    for o in I["ozet"]:
        if o["haber"] not in kim: e(f"HATA ozet hedefi yok: {o['haber']}")
        if not (uc(o["etiket"]) and uc(o["metin"])): e(f"HATA ozet dil eksik: {o['haber']}")
    if len(I["ozet"]) != 2: e("HATA ozet tam iki satir olmali")
    adres = defaultdict(set); alan = defaultdict(set); K = defaultdict(list, K)
    for h in L:
        n = h["id"]; b = h["bolum"]; src = h["kaynak"]; hepsi = " ".join(sum((h.get(d, []) for d in S.DILLER), []))
        if b not in S.BOLUM: e(f"HATA {n}: bolum taninmiyor: {b}"); continue
        if h.get("rozet") and h["rozet"] not in S.ROZET: e(f"HATA {n}: rozet taninmiyor: {h['rozet']}")
        if len({len(h.get(d, [])) for d in S.DILLER}) > 1 or not all(h.get(d) and all(h[d]) for d in S.DILLER): e(f"HATA {n}: uc dilden biri eksik"); continue
        if h.get("mix", "tr") not in S.DILLER: e(f"HATA {n}: mix dili gecersiz")
        for d in S.DILLER:
            g = dil_bul(" ".join(h[d]))
            if g not in ("?", d): e(f"HATA {n}: {d} metni {g} gibi gorunuyor")
        k = len(" ".join(h["tr"]).split())
        if b in ("kriz", "hayat", "dunya", "hafta", "ay", "ai", "teknoloji", "radar") and not 20 <= k <= 60: e(f"UYARI {n}: Turkce metin {k} sozcuk (hedef 25-55)")
        if b == "kisa" and (len(h["tr"]) != 1 or k > 26): e(f"UYARI {n}: kisa madde tek cumle ve en cok 26 sozcuk olmali ({k})")
        if re.search(ORTAM, hepsi, re.I): e(f"HATA {n}: calisma ortami notu okura yazilmis")
        # kaynak
        if not src: e(f"HATA {n}: kaynaksiz"); continue
        for ad, u in src:
            q = urlsplit(u); adres[u].add(n); alan[q.netloc.removeprefix("www.")].add(n)
            if q.scheme not in ("http", "https"): e(f"HATA {n}: adres gecersiz: {u}")
            elif re.search(LISTE, q.path) and not q.query: e(f"HATA {n}: liste veya ana sayfa kaynak olamaz: {u}")
            elif "wikipedia.org" in q.netloc or "news.google." in q.netloc: e(f"HATA {n}: kesif sayfasi kaynak olamaz, birincil kaynagi ac: {u}")
            if re.search(r"\S\s*[/+]\s*\S", ad): e(f"HATA {n}: tek baglantida birden cok kaynak adi: {ad}")
        if b == "kriz" and len({urlsplit(u).netloc for _, u in src}) < 2: e(f"HATA {n}: belirleyici gelisme tek kaynakli")
        # kanit
        ku = {u for u, _ in K[n]}
        if not ku: e(f"HATA {n}: kanit satiri yok")
        elif b != "ekran":
            for _, u in src:
                if u not in ku: e(f"HATA {n}: baglantinin kaniti yok, sayfayi ac veya baglantiyi cikar: {u}")
        for u, i in K[n]:
            w = i.split()
            if len(w) > 14: e(f"UYARI {n}: kanit ifadesi 14 sozcukten uzun, kisalt")
            if any(duz(" ".join(w[x:x + 9])) in duz(hepsi) for x in range(len(w) - 8)): e(f"HATA {n}: metin kaynakla 9+ sozcuk ayni (kopya veya geriye donuk kanit)")
        # tarihli bolumler
        if b in ("takvim", "hafta", "ay"):
            t = date.fromisoformat(h["tarih"]); son = date.fromisoformat(h.get("bitis", h["tarih"]))
            if b == "takvim" and not (son >= gun and t <= gun + timedelta(days=8)): e(f"HATA {n}: takvim tarihi pencere disinda: {t}")
            if b == "hafta" and not gun - timedelta(days=8) <= t <= gun: e(f"HATA {n}: son 7 gun disinda: {t}")
            if b == "ay" and not gun - timedelta(days=36) <= t <= gun: e(f"HATA {n}: son 35 gun disinda: {t}")
        # gorsel
        g = h.get("gorsel")
        if g:
            if g.get("tip") not in S.GORSEL: e(f"HATA {n}: gorsel tipi taninmiyor: {g.get('tip')}"); continue
            if not uc(g.get("baslik")): e(f"HATA {n}: gorsel basligi uc dilde olmali")
            say = {"cubuk": ("satir", 2, 10), "sutun": ("satir", 3, 12), "degisim": ("satir", 1, 5), "pay": ("parca", 2, 6), "zaman": ("olay", 3, 8), "taraflar": ("taraf", 2, 3), "adimlar": ("adim", 3, 7), "karsilastir": ("satir", 2, 7), "harita": ("nokta", 1, 9), "cizgi": ("x", 5, 400)}[g["tip"]]
            m = len(g.get(say[0], []))
            if not say[1] <= m <= say[2]: e(f"HATA {n}: {g['tip']} icin {say[1]}-{say[2]} deger gerekir, {m} var")
            if g["tip"] == "sutun" and any(r["deger"] < 0 for r in g["satir"]): e(f"HATA {n}: eksi deger icin 'cubuk' kullan")
            if g["tip"] == "cizgi" and (len(g["seri"]) > 3 or any(len(x["deger"]) != m for x in g["seri"])): e(f"HATA {n}: cizgi en cok 3 seri ve esit uzunlukta olmali")
    # denge
    say = defaultdict(int)
    for h in L: say[h["bolum"]] += 1
    for b, az in (("kriz", 3), ("hayat", 3), ("dunya", 4), ("kisa", 6), ("hafta", 3), ("ay", 3), ("takvim", 2)):
        if say[b] < az: e(f"UYARI '{b}' bolumunde {say[b]} madde var, hedef en az {az}")
    for k, n in alan.items():
        if len(n) > 5 and k not in ("github.com", "justwatch.com"): e(f"UYARI {k} {len(n)} haberde kullanilmis, cesitlendir")
    if len(alan) < 30: e(f"UYARI yalniz {len(alan)} kaynak alani var, hedef 30+")
    for u, n in adres.items():
        if len(n) > 1: e(f"HATA ayni adres {len(n)} haberde: {sorted(n)} {u}")
    gs = [h["gorsel"]["tip"] for h in L if h.get("gorsel") and h["gorsel"].get("tip")]
    if len(gs) < 4: e(f"BILGI {len(gs)} gorsel var; veriyi, sureci veya yeri anlatan haberlerde bir gorsel dusun")
    # piyasa
    if not P or not P.get("satir"): e("HATA piyasa.json yok: 'basla' komutunu calistir")
    else:
        yas = (datetime.now(T.B) - datetime.fromisoformat(P["alindi"]).replace(tzinfo=T.B)).total_seconds() / 3600
        if yas > 4: e(f"UYARI piyasa verisi {yas:.1f} saat onceye ait")
        for k, ad, *_ in S.PIYASA:
            if k not in P["satir"]: e(f"UYARI piyasa satiri bos: {ad[0]}")
    # kapsama: cok yayinin yazdigi olay ya sayida olmali ya da gerekceyle disarida birakilmali
    if olaylar:
        kume = [(h["id"], T.kok(" ".join(sum((h[d] for d in S.DILLER), [])) + " " + gorsel_metin(h.get("gorsel"))), {u for _, u in h["kaynak"]}) for h in L]; dis = " ".join(x["olay"] for x in I.get("disarida", [])); dk = T.kok(dis)
        for o in olaylar:
            if o["yayin"] < 4: continue
            ok = any(set(o["url"]) & u for _, _, u in kume); bk = [T.kok(b) for b in o["basliklar"]]
            sik = Counter(w for b in bk for w in b); oz = {w for w, c in sik.items() if c >= max(2, .4 * len(bk))}   # olayin degismeyen cekirdegi
            uy = lambda k, e: any(len(b & k) >= max(2, e * len(b)) for b in bk) or len(oz) > 1 and len(oz & k) >= max(2, .5 * len(oz))
            ok = ok or any(uy(k, .42) for _, k, _ in kume) or uy(dk, .4)
            if not ok: e(f"{'HATA' if o['yayin'] >= 6 else 'UYARI'} KAPSAMA [{o['yayin']} yayin] sayida yok: {o['baslik'][:110]}")
    # dogrulama sonuclari
    if D is None: e("UYARI kaynak dogrulamasi yok: 'kaydet' yapip GitHub sonucunu bekle")
    else:
        for n, u, d, a in D:
            if d == "YOK": e(f"HATA {n}: kanit ifadesi sayfada yok: “{a[:80]}” {u}")
            elif d == "OLU": e(f"HATA {n}: olu baglanti: {u}")
            elif d == "SAYI": e(f"HATA {n}: sayi hicbir kaynakta yok: {a} (yuvarlama veya saat cevirisiyse 'hesap' alanina yaz)" if a not in sayilar(" ".join(map(str, next((h.get("hesap", []) for h in L if h["id"] == n), [])))) else f"BILGI {n}: hesaplanan sayi: {a}")
            elif d == "ILGISIZ": e(f"HATA {n}: sayfa haberle ilgisiz gorunuyor: {a} | {u}")
            elif d == "ESKI": e(f"UYARI {n}: kaynak {a} tarihli, guncel mi? {u}")
            elif d == "ACILAMADI": e(f"BILGI {n}: otomatik acilamadi ({a}); sayfayi kendin ac ve ifadeyi gor: {u}")
    return E, f"{len(L)} madde, {len(adres)} adres, {len(alan)} kaynak alani, {len(gs)} gorsel, {sum(len(v) for v in K.values())} kanit satiri"
