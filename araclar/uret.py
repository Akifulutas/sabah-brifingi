"""icerik.json + piyasa.json + sablon.html -> yayina hazir tek HTML.

Ajan tasarimla ugrasmaz: metni ve sayiyi yazar, gorunusu bu dosya ve sablon belirler.
Numara, tarih, para birimi, yuzde, ucdilli etiket ve grafikler burada uretilir.
"""
import html, json, math, os, re, sys
from datetime import date, datetime, timedelta
from decimal import Decimal
from urllib.parse import urlsplit

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DILLER = ("tr", "de", "en")

# anahtar: (Turkce, Almanca, Ingilizce); sayfadaki sira bu siradir
BOLUM = {
    "kriz": ("Günün belirleyici gelişmeleri", "Die wichtigsten Entwicklungen", "Defining developments"),
    "hayat": ("Hayatımı etkileyenler", "Was mein Leben betrifft", "What affects my life"),
    "dunya": ("Almanya, Türkiye ve dünya", "Deutschland, Türkei und die Welt", "Germany, Türkiye and the world"),
    "kisa": ("Kısa kısa", "Kurz gemeldet", "In short"),
    "hafta": ("Bu hafta", "Diese Woche", "This week"),
    "ay": ("Bu ay", "Dieser Monat", "This month"),
    "ai": ("AI: ölçümler ve resmî duyurular", "KI: Benchmarks und offizielle Neuigkeiten", "AI: benchmarks and official updates"),
    "teknoloji": ("Apple, teknoloji, mühendislik ve bilim", "Apple, Technik, Ingenieurwesen und Wissenschaft", "Apple, technology, engineering and science"),
    "radar": ("Radarımın dışında", "Außerhalb meines Radars", "Off my radar"),
    "takvim": ("Önümüzdeki 7 gün", "Die nächsten 7 Tage", "The next 7 days"),
    "github": ("GitHub ve araçlar", "GitHub und Tools", "GitHub and tools"),
    "ekran": ("Film ve dizi", "Filme und Serien", "Films and series"),
}
# anahtar: (renk, Turkce, Almanca, Ingilizce)
ROZET = {
    "dogrulandi": ("sage", "Doğrulandı", "Bestätigt", "Confirmed"), "gelisiyor": ("peach", "Gelişiyor", "In Entwicklung", "Developing"),
    "uyari": ("rose", "Uyarı", "Warnung", "Warning"), "sontarih": ("rose", "Son tarih", "Frist", "Deadline"),
    "guvenlik": ("rose", "Güvenlik", "Sicherheit", "Security"), "afet": ("rose", "Afet", "Katastrophe", "Disaster"),
    "bilgi": ("sand", "Bilgi", "Info", "Info"), "iddia": ("sand", "Yaygın iddia", "Verbreitete Behauptung", "Common claim"),
    "tasarruf": ("sage", "Tasarruf", "Sparen", "Save"), "odeme": ("sage", "Ödeme", "Bezahlen", "Payments"), "saglik": ("sage", "Sağlık", "Gesundheit", "Health"),
    "ekonomi": ("mist", "Ekonomi", "Wirtschaft", "Economy"), "mimarlik": ("mist", "Mimarlık", "Architektur", "Architecture"),
    "otomotiv": ("mist", "Otomotiv", "Auto", "Automotive"), "uzay": ("mist", "Uzay", "Raumfahrt", "Space"), "bilim": ("mist", "Bilim", "Wissenschaft", "Science"),
    "siyaset": ("lavender", "Siyaset", "Politik", "Politics"), "hukuk": ("lavender", "Hukuk", "Recht", "Law"),
    "aipolitika": ("lavender", "AI politikası", "KI-Politik", "AI policy"), "aiguvenlik": ("lavender", "AI güvenliği", "KI-Sicherheit", "AI safety"),
    "aiolcum": ("eucalyptus", "AI ölçümü", "KI-Benchmark", "AI benchmark"), "platform": ("eucalyptus", "Platform", "Plattform", "Platform"),
    "apple": ("eucalyptus", "Apple", "Apple", "Apple"), "gomulu": ("eucalyptus", "Gömülü sistem", "Embedded", "Embedded"),
    "acikkaynak": ("eucalyptus", "Açık kaynak", "Open Source", "Open source"), "enerji": ("peach", "Enerji", "Energie", "Energy"),
    "yerel": ("sand", "Yerel", "Regional", "Local"), "kultur": ("clay", "Kültür", "Kultur", "Culture"),
    "film": ("clay", "Film", "Film", "Film"), "dizi": ("mauve", "Dizi", "Serie", "Series"),
}
AY = {"tr": "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split(),
      "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),
      "en": "January February March April May June July August September October November December".split()}
AYK = {"tr": "Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara".split(), "de": "Jan. Feb. März Apr. Mai Juni Juli Aug. Sep. Okt. Nov. Dez.".split(),
       "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()}
GUN = {"tr": "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split(), "de": "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag".split(),
       "en": "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()}
# piyasa.json anahtari, ad, ondalik, tabloda gorunen birim
PIYASA = [("Altin_spot", ("1 g altın", "1 g Gold", "1 g gold"), 2, "EUR"), ("Altin_vadeli_1g", ("Altın vadeli", "Gold-Future", "Gold futures"), 2, "EUR"),
          ("ECB_referans_EURUSD", ("EUR/USD",) * 3, 4, "USD"), ("EURTRY", ("EUR/TRY",) * 3, 4, "TRY"), ("USDTRY", ("USD/TRY",) * 3, 4, "TRY"),
          ("MSCI_World", ("MSCI World",) * 3, 2, "USD"), ("Nasdaq100", ("Nasdaq-100",) * 3, 2, ""), ("DAX40", ("DAX 40",) * 3, 2, ""),
          ("BIST100", ("BIST 100",) * 3, 2, ""), ("BIST100_USD", ("BIST 100 USD",) * 3, 2, "USD"),
          ("AI_UCITS", ("AI UCITS sepeti", "AI-UCITS-Korb", "AI UCITS basket"), 0, "Mio EUR")]
GORSEL = ("cubuk", "sutun", "cizgi", "degisim", "pay", "zaman", "taraflar", "adimlar", "karsilastir", "harita")


# ---------------------------------------------------------------- yazim
def esc(x): return html.escape(str(x), quote=False)
def nit(x): return html.escape(str(x), quote=True)
def uc(x): return tuple(x) if isinstance(x, (list, tuple)) else (x,) * 3


def ondalik(v):
    d = Decimal(str(v)).normalize().as_tuple().exponent
    return min(max(-d, 0), 4) if isinstance(d, int) else 0


def sayi(v, dil, hane=None):
    s = f"{v:,.{ondalik(v) if hane is None else hane}f}"
    s = s if dil == "en" else s.translate(str.maketrans(",.", ".,"))
    return s.replace("-", "−")


def birimli(v, birim, dil, hane=None, arti=False):
    """%, € ve $ her dilde kendi yerinde durur: %2,5 / 2,5 % / 2.5%"""
    s = sayi(v, dil, hane); isr = ""
    if s.startswith("−"): isr, s = "−", s[1:]
    elif arti and v > 0: isr = "+"
    b = uc(birim or "")[DILLER.index(dil)]
    if b == "%": return isr + {"tr": f"%{s}", "de": f"{s} %", "en": f"{s}%"}[dil]
    if b in ("€", "$") and dil == "en": return isr + b + s
    return f"{isr}{s} {b}".rstrip()


def degisim(v, dil, puan=False):
    """Piyasa tablosu: iki dilde de isaret basta, yuzde sonda"""
    if v is None: return "–"
    s = sayi(abs(v), dil, 1 if puan else 2)
    return ("+" if v > 0 else "−" if v < 0 else "") + s + ("" if puan else "%")


def gunler(t): return date.fromisoformat(t[:10])


def tarih(t, dil, kisa=False, yil=False):
    d = gunler(t); a = (AYK if kisa else AY)[dil][d.month - 1]
    s = f"{d.day}. {a}" if dil == "de" else f"{d.day} {a}"
    return s + (f" {d.year}" if yil else "")


def aralik(t, son, dil):
    if not son or son[:10] == t[:10]: return tarih(t, dil, True)
    a, b = gunler(t), gunler(son); n = "." if dil == "de" else ""
    return f"{a.day}{n}–{tarih(son, dil, True)}" if a.month == b.month else f"{tarih(t, dil, True)} – {tarih(son, dil, True)}"


class Metin:
    """Ucdilli metin deposu. Madde anahtarlari 'no-ad' bicimindedir; MIX dili maddeye gore secilir."""
    def __init__(s): s.t = {d: {} for d in DILLER}; s.mix = {}

    def ekle(s, k, uclu):
        for d, v in zip(DILLER, uc(uclu)): s.t[d][k] = str(v)
        return k

    def ver(s, k):
        m = re.match(r"(\d+)-", k); return s.t[s.mix.get(m[1], "tr") if m else "tr"][k]

    def ic(s, k, uclu, et="span", sinif="", ek=""):
        """Uc dilde ayniysa duz yazi, degilse dil dugmesiyle degisen eleman"""
        u = uc(uclu); c = f' class="{sinif}"' if sinif else ""
        if len(set(map(str, u))) == 1: return f"<{et}{c}{ek}>{esc(u[0])}</{et}>"
        s.ekle(k, u); return f'<{et}{c}{ek} data-t="{k}">{esc(s.ver(k))}</{et}>'


# ---------------------------------------------------------------- grafikler
def _sayac():
    n = 0
    while True: yield n; n += 1


def g_cubuk(g, M, a):
    """Yatay cubuk: siralama ve karsilastirma. Eksi deger varsa ortak sifir cizgisi."""
    R = g["satir"]; v = [r["deger"] for r in R]; es = g.get("esik"); u = v + ([es["deger"]] if es else [])
    lo, hi = min(0, *u), max(0, *u); w = (hi - lo) or 1; vur = any(r.get("vurgu") for r in R); o = []
    st = f"--s:{-lo / w:.4f}" + (f";--e:{(es['deger'] - lo) / w:.4f}" if es else "")
    for r in R:
        x = r["deger"]; bas = (min(x, 0) - lo) / w; en = abs(x) / w
        deg = M.ic(a(), [birimli(x, g.get("birim"), d, g.get("hane"), g.get("isaretli")) for d in DILLER], "b")
        o.append(f'<li>{M.ic(a(), r["ad"], "span", "ad2")}<span class="cu{" es" if es else ""}{" sf" if lo < 0 else ""}">'
                 f'<i class="{"" if r.get("vurgu") or not vur else "sonuk"}{" eksi" if x < 0 else ""}" style="--b:{bas:.4f};--p:{en:.4f}"></i>{deg}</span></li>')
    return f'<ul class="cubuk" style="{st}">{"".join(o)}</ul>' + _esik(g, M, a)


def _esik(g, M, a):
    e = g.get("esik")
    if not e: return ""
    ad = uc(e["ad"]); return M.ic(a(), [f"{ad[i]}: {birimli(e['deger'], g.get('birim'), d)}" for i, d in enumerate(DILLER)], "p", "esik")


def g_sutun(g, M, a):
    """Dikey sutun: zaman sirali az sayida deger (en cok 12)"""
    R = g["satir"]; es = g.get("esik"); u = [r["deger"] for r in R] + ([es["deger"]] if es else [])
    hi = max(u) or 1; vur = any(r.get("vurgu") for r in R); o = []
    for r in R:
        deg = M.ic(a(), [birimli(r["deger"], g.get("birim"), d, g.get("hane")) for d in DILLER], "b")
        o.append(f'<li style="--p:{r["deger"] / hi:.4f}">{deg}<i class="{"" if r.get("vurgu") or not vur else "sonuk"}"></i>{M.ic(a(), r["ad"], "span")}</li>')
    st = f' style="--e:{es["deger"] / hi:.4f}"' if es else ""
    return f'<ul class="sutun{" es" if es else ""}{" cok" if len(R) > 7 else ""}"{st}>{"".join(o)}</ul>' + _esik(g, M, a)


def g_degisim(g, M, a):
    """Once ve simdi: her satirda iki cubuk ve script'in hesapladigi fark"""
    R = g["satir"]; ort = max(max(r["once"], r["simdi"]) for r in R if not r.get("birim")) if any(not r.get("birim") for r in R) else 1
    b1, b2 = g.get("sutun", [("Önce", "Vorher", "Before"), ("Şimdi", "Jetzt", "Now")]); o = []
    for r in R:
        hi = max(r["once"], r["simdi"]) if r.get("birim") else ort; bi = r.get("birim") or g.get("birim"); f = 100 * (r["simdi"] / r["once"] - 1)
        fark = M.ic(a(), [birimli(f, "%", d, 1, True) for d in DILLER], "span", "fark")
        sat = "".join(f'<span class="cu"><em>{M.ic(a(), lb)}</em><i class="{c}" style="--b:0;--p:{x / hi:.4f}"></i>{M.ic(a(), [birimli(x, bi, d) for d in DILLER], "b")}</span>'
                      for lb, x, c in ((b1, r["once"], "sonuk"), (b2, r["simdi"], "")))
        o.append(f'<li><span class="ad2">{M.ic(a(), r["ad"]) if r.get("ad") else ""} {fark}</span>{sat}</li>')
    return f'<ul class="cubuk iki2">{"".join(o)}</ul>'


def g_pay(g, M, a):
    """Butunun parcalari: tek serit + adli liste. Ucten sonrasi gri."""
    P = g["parca"]; t = sum(p["deger"] for p in P); s = []; l = []
    for i, p in enumerate(P):
        c = p.get("renk") or (f"s{i + 1}" if i < 3 else "s0")
        s.append(f'<i class="{c}" style="flex-grow:{p["deger"]}"></i>')
        l.append(f'<li><i class="{c}"></i>{M.ic(a(), p["ad"])} {M.ic(a(), [birimli(p["deger"], g.get("birim"), d) for d in DILLER], "b")}</li>')
    es = f'<u style="left:{100 * g["esik"]["deger"] / t:.2f}%"></u>' if g.get("esik") else ""
    return f'<div class="pay">{"".join(s)}{es}</div><ul class="acik">{"".join(l)}</ul>' + _esik(g, M, a)


def _guzel(lo, hi):
    ham = (hi - lo) / 3 or abs(hi) / 3 or 1; u = 10 ** math.floor(math.log10(ham)); ad = next(k * u for k in (1, 2, 2.5, 5, 10) if k * u >= ham)
    b = math.floor(lo / ad) * ad; o = [b]
    while o[-1] < hi - ad * 1e-9: o.append(round(o[-1] + ad, 10))
    return o


def g_cizgi(g, M, a):
    """Zaman serisi, en cok 3 cizgi. Uc deger yazilir; ayrinti dokununca ve sayi tablosunda."""
    X = g["x"]; S = g["seri"]; u = [v for s in S for v in s["deger"] if v is not None]; es = g.get("esik")
    if es: u = u + [es["deger"]]
    E = _guzel(0 if g.get("sifirdan") else min(u), max(u)); lo, hi = E[0], E[-1]; n = len(X)
    y = lambda v: 100 - 100 * (v - lo) / (hi - lo); x = lambda i: 100 * i / (n - 1)
    bic = lambda t: [tarih(t, d, True) if re.fullmatch(r"\d{4}-\d\d-\d\d", str(t)) else uc(t)[i] for i, d in enumerate(DILLER)]
    yol, nok, uc_ = [], [], []
    for j, s in enumerate(S):
        p = [(x(i), y(v)) for i, v in enumerate(s["deger"]) if v is not None]
        yol.append(f'<path class="s{j + 1}" d="M{" L".join(f"{q:.2f} {r:.2f}" for q, r in p)}"/>')
        nok.append(f'<i class="s{j + 1}" style="left:{p[-1][0]:.2f}%;top:{p[-1][1]:.2f}%"></i>')
        son = [v for v in s["deger"] if v is not None][-1]
        uc_.append(f'<li><i class="s{j + 1}"></i>{M.ic(a(), s["ad"])} {M.ic(a(), [birimli(son, g.get("birim"), d, g.get("hane")) for d in DILLER], "b")}</li>')
    iz = "".join(f'<span style="top:{y(e):.2f}%">{M.ic(a(), [birimli(e, g.get("birim"), d) for d in DILLER])}</span>' for e in E)
    if es: yol.append(f'<path class="esikc" d="M0 {y(es["deger"]):.2f} L100 {y(es["deger"]):.2f}"/>')
    alt = "".join(M.ic(a(), bic(X[i])) for i in sorted({0, (n - 1) // 2, n - 1}))
    bas = "".join(f'<th>{M.ic(a(), s["ad"])}</th>' for s in S)
    sat = "".join(f'<tr><td>{M.ic(a(), bic(t))}</td>' + "".join(f'<td>{M.ic(a(), ["–" if s["deger"][i] is None else birimli(s["deger"][i], g.get("birim"), d, g.get("hane")) for d in DILLER])}</td>' for s in S) + "</tr>" for i, t in enumerate(X))
    return (f'<ul class="acik">{"".join(uc_)}</ul><div class="cizgi" data-n="{n}"><div class="iz">{iz}</div><div class="alan"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{"".join(yol)}</svg>'
            f'{"".join(nok)}<div class="imlec" hidden></div></div><div class="xek">{alt}</div></div>' + _esik(g, M, a) +
            f'<details class="veri">{M.ic("sayilar", ("Bütün sayılar", "Alle Werte", "All values"), "summary")}<table><thead><tr><td></td>{bas}</tr></thead><tbody>{sat}</tbody></table></details>')


def g_zaman(g, M, a, bugun):
    """Dikey zaman cizgisi: gecmis dolu, gelecek bos nokta"""
    o = []
    for e in g["olay"]:
        ge = "gel" if e["tarih"][:10] > bugun else ""; yil = gunler(e["tarih"]).year != gunler(bugun).year
        gun = [aralik(e["tarih"], e.get("bitis"), d) + (f" {gunler(e['tarih']).year}" if yil else "") for d in DILLER]
        o.append(f'<li class="{ge}">{M.ic(a(), gun, "b")}{M.ic(a(), e["metin"])}</li>')
    return f'<ol class="zaman">{"".join(o)}</ol>'


def g_taraflar(g, M, a, kay):
    """Kim ne diyor: celisen iddialari yan yana, kaynagiyla koyar"""
    o = []
    for t in g["taraf"]:
        k = kay[t["kaynak"]] if isinstance(t.get("kaynak"), int) else None
        o.append(f'<li>{M.ic(a(), t["ad"], "b")}{M.ic(a(), t["metin"])}' + (f'<a href="{nit(k[1])}" target="_blank" rel="noopener noreferrer">{esc(k[0])}</a>' if k else "") + "</li>")
    return f'<ul class="taraflar n{min(len(o), 3)}">{"".join(o)}</ul>'


def g_adimlar(g, M, a): return f'<ol class="adimlar">{"".join(M.ic(a(), x, "li") for x in g["adim"])}</ol>'


def g_karsilastir(g, M, a):
    bas = "<td></td>" + "".join(M.ic(a(), s, "th") for s in g["sutun"])
    sat = "".join(f'<tr>{M.ic(a(), r["ad"], "th")}' + "".join(M.ic(a(), [birimli(v, r.get("birim"), d) for d in DILLER] if isinstance(v, (int, float)) else v, "td") for v in r["deger"]) + "</tr>" for r in g["satir"])
    return f'<div class="kar"><table><thead><tr>{bas}</tr></thead><tbody>{sat}</tbody></table></div>'


# --- harita: Natural Earth 1:50m (world-atlas), yalniz gereken bolge sayfaya girer
_D = None
def _dunya():
    global _D
    if _D is None:
        j = json.load(open(os.path.join(KOK, "sablon", "dunya.json"), encoding="utf8")); sx, sy = j["transform"]["scale"]; tx, ty = j["transform"]["translate"]; A = []
        for arc in j["arcs"]:
            X = Y = 0; p = []
            for dx, dy in arc: X += dx; Y += dy; p.append((X * sx + tx, Y * sy + ty))
            A.append(p)
        def halka(r):
            o = []
            for i in r: q = A[i] if i >= 0 else A[~i][::-1]; o += q[1:] if o else q
            return o
        _D = []
        for c in j["objects"]["countries"]["geometries"]:
            for pol in ([c["arcs"]] if c["type"] == "Polygon" else c.get("arcs", [])): _D.append([halka(r) for r in pol])
    return _D


def _kirp(p, x0, y0, x1, y1):
    for ek, sn, bk in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        o = []
        for i, b in enumerate(p):
            c = p[i - 1]; ib, ic = (b[ek] - sn) * bk >= 0, (c[ek] - sn) * bk >= 0
            if ib != ic:
                t = (sn - c[ek]) / (b[ek] - c[ek]); o.append((c[0] + t * (b[0] - c[0]), c[1] + t * (b[1] - c[1])))
            if ib: o.append(b)
        p = o
        if not p: break
    return p


def g_harita(g, M, a):
    """Yer haritasi: noktalar vurgulu, 'yazi' olanlar yalniz soluk yer adi"""
    N = g["nokta"]; la = [n["enlem"] for n in N]; lo = [n["boylam"] for n in N]; cy, cx = (min(la) + max(la)) / 2, (min(lo) + max(lo)) / 2
    k = max(math.cos(math.radians(cy)), .2); en = max((max(lo) - min(lo)) * k * 1.5, (max(la) - min(la)) * 1.5 * 16 / 9, g.get("derece", 12)); boy = en * 9 / 16
    x0, x1, y0, y1 = cx - en / 2 / k, cx + en / 2 / k, cy - boy / 2, cy + boy / 2; W, H = 640, 360; o = []
    fx = lambda q: W * (q - x0) / (x1 - x0); fy = lambda q: H * (y1 - q) / (y1 - y0)
    for pol in _dunya():
        d = ""
        for r in pol:
            if max(p[0] for p in r) < x0 or min(p[0] for p in r) > x1 or max(p[1] for p in r) < y0 or min(p[1] for p in r) > y1: continue
            q = _kirp(r, x0 - 1, y0 - 1, x1 + 1, y1 + 1); son = None; pts = []
            for p in q:
                u = (round(fx(p[0]), 1), round(fy(p[1]), 1))
                if son is None or abs(u[0] - son[0]) + abs(u[1] - son[1]) > 1.1: pts.append(u); son = u
            if len(pts) > 2: d += "M" + "L".join(f"{u[0]:g} {u[1]:g}" for u in pts) + "z"
        if d: o.append(f'<path d="{d}"/>')
    et = ""
    for n in N:
        X, Y = 100 * fx(n["boylam"]) / W, 100 * fy(n["enlem"]) / H; yaz = n.get("yazi")
        et += f'<span class="{"yazi" if yaz else "nokta"}{" sol" if X > 62 and not yaz else ""}" style="left:{X:.1f}%;top:{Y:.1f}%">{M.ic(a(), n["ad"])}</span>'
    return f'<div class="harita"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(o)}</svg>{et}</div>'


def gorsel(g, n, M, kay, bugun):
    c = _sayac(); a = lambda: f"{n}-{next(c)}"
    f = globals()["g_" + g["tip"]]; ek = {"zaman": (bugun,), "taraflar": (kay,)}.get(g["tip"], ())
    ic = f(g, M, a, *ek); bas = M.ic(f"{n}-gb", g["baslik"], "figcaption")
    alt = []
    if g.get("not"): alt.append(M.ic(f"{n}-gn", g["not"]))
    if g["tip"] == "harita": alt.append(M.ic("harita-not", ("Harita: Natural Earth; sınırlar hukuki görüş bildirmez.", "Karte: Natural Earth; Grenzen ohne rechtliche Wertung.", "Map: Natural Earth; borders imply no legal position.")))
    if g.get("kaynak"): alt.append(f'<a href="{nit(g["kaynak"][1])}" target="_blank" rel="noopener noreferrer">{esc(g["kaynak"][0])}</a>')
    return f'<figure class="gorsel {g["tip"]}g">{bas}{ic}{"<p class=gk>" + " ".join(alt) + "</p>" if alt else ""}</figure>'


def egri(s):
    if len(s) < 5: return ""
    lo, hi = min(s), max(s); w = (hi - lo) or 1; p = [(2 + 68 * i / (len(s) - 1), 20 - 16 * (v - lo) / w) for i, v in enumerate(s)]
    return f'<svg class="egri" width="76" height="24" viewBox="0 0 76 24" aria-hidden="true"><path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in p)}"/><circle cx="{p[-1][0]:.1f}" cy="{p[-1][1]:.1f}" r="2.5"/></svg>'


# ---------------------------------------------------------------- sayfa
def sirala(I):
    """Bolum sirasina gore dizer ve numara verir; ajan numara yazmaz"""
    # hafta ve ay yeniden eskiye, takvim eskiden yeniye; digerlerinde ajanin onem sirasi korunur
    S = list(BOLUM); g = lambda h: date.fromisoformat(h["tarih"]).toordinal() * (1 if h["bolum"] == "takvim" else -1) if h["bolum"] in ("hafta", "ay", "takvim") else 0
    L = sorted(I["haberler"], key=lambda h: (S.index(h["bolum"]), g(h)))
    return {h["id"]: i for i, h in enumerate(L, 1)}, L


def piyasa_notu(P):
    s = P.get("satir", {}); g = lambda k: s.get(k) or {}
    def z(k, d):
        x = g(k)
        if not x: return "–"
        t = x["tarih"]; t = "-".join(reversed(t.split("."))) if "." in t else t
        return tarih(t, d, True) + (f" {x['saat'][-5:]}" if re.search(r"\d\d:\d\d$", x.get("saat") or "") else "")
    fon = g("AI_UCITS").get("fon", {})
    f = lambda d: ", ".join(f"{k} {sayi(v, d)}" for k, v in fon.items())
    return tuple(x.replace("..", ".") for x in (f"Kaynak ve saatler (Berlin): 1 g altın goldpreis.de spot, {z('Altin_spot','tr')}. Altın vadeli, COMEX vadelisinin gram başına euro karşılığı, {z('Altin_vadeli_1g','tr')}. EUR/USD, ECB referans kuru, {z('ECB_referans_EURUSD','tr')}. EUR/TRY ve USD/TRY piyasa kuru, {z('EURTRY','tr')}. MSCI World {z('MSCI_World','tr')}, Nasdaq-100 {z('Nasdaq100','tr')}, DAX {z('DAX40','tr')}, BIST 100 {z('BIST100','tr')}. AI UCITS sepetinin değeri fonların toplam büyüklüğü ({f('tr')} Mio EUR, justETF); getirisi büyüklük ağırlıklı ve yaklaşık, {z('AI_UCITS','tr')} kapanışı. Eğri son 24 işlem gününü gösterir.",
            f"Quellen und Zeiten (Berlin): 1 g Gold Spot goldpreis.de, {z('Altin_spot','de')}. Gold-Future: COMEX-Kontrakt in Euro je Gramm, {z('Altin_vadeli_1g','de')}. EUR/USD: EZB-Referenzkurs, {z('ECB_referans_EURUSD','de')}. EUR/TRY und USD/TRY: Marktkurse, {z('EURTRY','de')}. MSCI World {z('MSCI_World','de')}, Nasdaq-100 {z('Nasdaq100','de')}, DAX {z('DAX40','de')}, BIST 100 {z('BIST100','de')}. Der Wert des AI-UCITS-Korbs ist das Gesamtvolumen der Fonds ({f('de')} Mio. EUR, justETF); Rendite volumengewichtet und näherungsweise, Schluss {z('AI_UCITS','de')}. Die Kurve zeigt die letzten 24 Handelstage.",
            f"Sources and times (Berlin): 1 g gold is goldpreis.de spot, {z('Altin_spot','en')}. Gold futures: COMEX contract in euros per gram, {z('Altin_vadeli_1g','en')}. EUR/USD: ECB reference rate, {z('ECB_referans_EURUSD','en')}. EUR/TRY and USD/TRY: market rates, {z('EURTRY','en')}. MSCI World {z('MSCI_World','en')}, Nasdaq-100 {z('Nasdaq100','en')}, DAX {z('DAX40','en')}, BIST 100 {z('BIST100','en')}. The AI UCITS basket value is the funds' combined size ({f('en')} EUR million, justETF); its return is size-weighted and approximate, {z('AI_UCITS','en')} close. The curve shows the last 24 trading days."))


def alanlar(L): return {urlsplit(u).netloc.removeprefix("www.") for h in L for _, u in h["kaynak"]}


def uret(I, P, saat=None, sablon=None):
    no, L = sirala(I); M = Metin(); M.mix = {str(no[h["id"]]): h.get("mix", "tr") for h in L}; gun = I["tarih"]; saat = saat or I["saat"]; h_ = []; w = h_.append
    X, Y = len(alanlar(L)), len(L) + sum(1 for k, *_ in PIYASA if k in P.get("satir", {})) + len(I.get("piyasa_ek", [])) + len(I.get("ai", []))
    M.ekle("baslik", [f"The Daily Briefing · {tarih(gun, d, yil=True)}" for d in DILLER])
    hg = lambda d: f"{GUN[d][gunler(gun).weekday()]}{',' if d != 'tr' else ''} {tarih(gun, d)}"
    w('<div class="sayfa">\n<div class="serit">' + M.ic("gun", (f"{tarih(gun, 'tr')} {GUN['tr'][gunler(gun).weekday()]}", hg("de"), hg("en"))) + '<div class="sag"><span class="saat"><i aria-hidden="true">●</i> ' +
      M.ic("saat", (f"Yayın {saat}", f"Stand {saat} Uhr", f"Published {saat}")) + '</span><div class="kontroller"><div class="diller" role="group" aria-label="Dil">' +
      "".join(f'<button type="button" data-dil="{d}" aria-pressed="{"true" if d == "mix" else "false"}">{d.upper()}</button>' for d in ("mix", *DILLER)) +
      '</div><button type="button" class="bilgi-btn" id="bilgi-ac" aria-haspopup="dialog" aria-controls="hakkinda" aria-label="Bu site neden var?" title="Bu site neden var?">' +
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><line x1="12" y1="11" x2="12" y2="16.5"/><circle cx="12" cy="7.5" r="0.6" fill="currentColor" stroke="none"/></svg></button></div></div></div>\n')
    M.ekle("hk-baslik", ("Neden “Dünya yansa haberin olur, korkma”?", "Warum „Selbst wenn die Welt brennt, erfährst du es – keine Sorge“?", "Why “Even if the world burns, you’ll know. Don’t worry.”?"))
    M.ekle("hk-1", ("Haber sitelerini tek tek gezmeyi ve gündemi yakalamak için YouTube izlemeyi bıraktığında ilk başta şu his gelebiliyor: “Ya dünyada gerçekten önemli bir şey olursa ve ben kaçırırsam?”",
                    "Wenn man aufhört, Nachrichtenportale einzeln abzuklappern oder YouTube für das Tagesgeschehen zu schauen, schleicht sich leicht ein Gedanke ein: „Was, wenn etwas wirklich Wichtiges passiert und ich es verpasse?“",
                    "When you stop checking news sites one by one or watching YouTube just to keep up, a quiet worry can creep in: “What if something truly important happens and I miss it?”"))
    M.ekle("hk-2", ("Bu site tam olarak o endişeyi ortadan kaldırmak için var. Sürekli akış kovalaman, bildirimlere bakman veya hiçbir şeyi takip etmiyorsun diye eksik kalacağını düşünmen gerekmiyor. Önemli olan her şey günde iki kez, doğrulanmış ve sade bir şekilde burada toplanıyor.",
                    "Genau diese Sorge will diese Seite nehmen. Du musst keinem endlosen Feed folgen und nicht befürchten, etwas zu verpassen, nur weil du nicht ständig zuschaust. Alles Wichtige wird hier zweimal täglich, geprüft und ruhig zusammengefasst.",
                    "This site exists to take that worry away. You don’t need to chase an endless feed or feel like you’re falling behind by stepping back. Everything that genuinely matters is gathered here twice a day—verified, calm, and easy to read."))
    M.ekle("hk-3", ("Yayın saatleri: Her gün 08:00 ve 20:00 (Europe/Berlin).", "Ausgaben: Täglich um 08:00 und 20:00 Uhr (Europe/Berlin).", "Editions: Daily at 08:00 and 20:00 (Europe/Berlin)."))
    w('<header class="kunye">' + M.ic("slogan", ("Dünya yansa haberin olur, korkma.", "Selbst wenn die Welt brennt, erfährst du es – keine Sorge.", "Even if the world burns, you’ll know. Don’t worry."), "h1") +
      '<p class="sonraki" id="sonraki"><i aria-hidden="true"></i><span id="sonraki-yazi"></span></p></header>\n<main>\n')
    # manset: ilk haber + iki yonlendirme; Turkce arayuz dilinde
    b = L[0]; w(f'<section class="manset"><div class="ana"><h2><a href="#haber-1" data-t="m0">{esc(b["tr"][0])}</a></h2>'); M.ekle("m0", [b[d][0] for d in DILLER])
    w(M.ic("m1", [b[d][1] for d in DILLER], "p") + '</div><div class="iki">')
    for i, o in enumerate(I["ozet"], 1): w(f'<a href="#haber-{no[o["haber"]]}">{M.ic(f"oe{i}", o["etiket"], "b")}{M.ic(f"om{i}", o["metin"])}</a>')
    w("</div></section>\n")
    # piyasa
    w('<section class="bolum">' + M.ic("s-piyasa", ("Piyasalar ve makro", "Märkte und Makro", "Markets and macro"), "h2") + '<div class="yuzey"><table class="piyasa"><thead><tr>')
    TH = (("Gösterge", "Indikator", "Indicator"), ("Son bir ay", "Letzter Monat", "Past month"), ("Değer", "Wert", "Value"), ("Gün", "Tag", "Day"), ("Hafta", "Woche", "Week"), ("Ay", "Monat", "Month"))
    for i, x in enumerate(TH): w(M.ic(f"th{i}", x, "th"))
    w("</tr></thead><tbody>\n"); sat = []
    for k, ad, hane, bi in PIYASA:
        r = P.get("satir", {}).get(k)
        sat.append((ad, egri(r["seri"]) if r else "", [sayi(r["deger"], d, hane) + (" " + bi if bi else "") for d in DILLER] if r else ("Veri yok", "Keine Daten", "No data"), [r[x] if r else None for x in ("gun", "hafta", "ay")], False))
    for r in I.get("piyasa_ek", []):
        sat.append((uc(r["ad"]), egri(r.get("seri", [])), [birimli(r["deger"], r.get("birim"), d, r.get("hane")) for d in DILLER], r.get("degisim", [None] * 3), r.get("puan", False)))
    for i, (ad, eg, dg, ch, pu) in enumerate(sat):
        w(f"<tr>{M.ic(f'pa{i}', ad, 'td')}<td>{eg}</td>{M.ic(f'pd{i}', dg, 'td')}")
        for j, v in enumerate(ch):
            c = "bos" if v is None else "artis" if v > 0 else "dusus" if v < 0 else ""
            w(M.ic(f"pc{i}{j}", [degisim(v, d, pu) for d in DILLER], "td", c, f' data-ad="{TH[3 + j][0]}" data-k="th{3 + j}"'))
        w("</tr>\n")
    w("</tbody></table>")
    if I.get("yorum"): w('<dl class="yorum">' + "".join(M.ic(f"yb{i}", y["ad"], "dt") + M.ic(f"ym{i}", y["metin"], "dd") for i, y in enumerate(I["yorum"])) + "</dl>")
    w(M.ic("pn", [a + (" " + b if b else "") for a, b in zip(piyasa_notu(P), uc(I.get("piyasa_not", "")))], "p", "dipnot") + "</div></section>\n")
    # AI secimleri
    if I.get("ai"):
        en = max(x["puan"] for x in I["ai"]); w('<section class="bolum">' + M.ic("s-secim", ("AI Top Picks",) * 3, "h2") + '<div class="yuzey">')
        for i, x in enumerate(I["ai"]):
            w(f'<div class="ai">{M.ic(f"ar{i}", x["rol"], "span", "rol")}<span class="model">{esc(x["model"])}</span><span class="olcek"><i style="--p:{x["puan"] / en:.3f}"></i><b>{x["puan"]}</b></span>{M.ic(f"am{i}", x["metin"], "span", "olcum")}</div>')
        w("</div></section>\n")
    # haberler
    son = None
    for h in L:
        n = no[h["id"]]; bo = h["bolum"]; tk = f'{n}-h'; K = h["kaynak"]
        if bo != son:
            if son: w("</div></section>\n")
            w(f'<section class="bolum b-{bo}">' + M.ic("s-" + bo, BOLUM[bo], "h2") + f'<div class="yuzey{" filmler" if bo == "ekran" else ""}">\n'); son = bo
        dil = M.mix[str(n)]; rz = ROZET[h["rozet"]] if h.get("rozet") else None
        M.ekle(tk, [h[d][0] for d in DILLER]); gov = len(h["tr"]) > 1 and h["tr"][1]
        if gov: M.ekle(f"{n}-p", [h[d][1] for d in DILLER])
        kay = "" if not K else '<div class="kaynak">' + "".join(f'<a href="{nit(u)}" target="_blank" rel="noopener noreferrer">{esc(t)}</a>' for t, u in K) + "</div>"
        ust = f'<div class="ust"><span class="no">{n}</span>' + (M.ic("r-" + h["rozet"], rz[1:], "span", "rozet", f' data-cat="{rz[0]}"') if rz else "") + "</div>"
        bas = f'<strong data-t="{tk}">{esc(h[dil][0])}</strong>'; par = f' <span data-t="{n}-p">{esc(h[dil][1])}</span>' if gov else ""
        gor = gorsel(h["gorsel"], n, M, K, gun) if h.get("gorsel") else ""
        w(f'<article class="haber" id="haber-{n}" lang="{dil}">')
        if bo == "kisa":
            w(f'<div class="tek"><span class="no">{n}</span><p>{bas} ' + " ".join(f'<a href="{nit(u)}" target="_blank" rel="noopener noreferrer">{esc(t)}</a>' for t, u in K) + "</p></div>")
        elif bo in ("takvim", "hafta", "ay"):
            t = h["tarih"]; hf = [GUN[d][gunler(t).weekday()] for d in DILLER] if not h.get("bitis") else ("", "", "")
            w(f'<div class="takvim"><div class="gun">{M.ic(f"g{n}", [aralik(t, h.get("bitis"), d) for d in DILLER])}{M.ic(f"gh{n}", hf, "small") if hf[0] else ""}</div><div>{ust}<p>{bas}{par}</p>{gor}{kay}</div></div>')
        elif bo == "github":
            bil = "".join(f"<span>{x}</span>" for x in (esc(h.get("dil", "")), M.ic(f"y{n}", [f"★ {sayi(h['yildiz'], d)}" for d in DILLER]), M.ic(f"b{n}", [f"{s} +{sayi(h['bugun'], d)}" for s, d in zip(("bugün", "heute", "today"), DILLER)])))
            w(f'{ust}<h3 class="ad"><a href="{nit(K[0][1])}" target="_blank" rel="noopener noreferrer">{esc(h["repo"])}</a></h3><div class="bilgi">{bil}</div><p>{bas}{par}</p>{gor}')
        elif bo == "ekran":
            w(f'{ust}<div class="bas"><div><h3 class="ad"><a href="{nit(K[0][1])}" target="_blank" rel="noopener noreferrer">{esc(h["ad"])}</a></h3><div class="bilgi"><span>{h["yil"]}</span><span>{M.ic(f"yr{n}", h["yer"])}</span><span>{M.ic(f"tu{n}", h["tur"])}</span></div></div>'
              f'<div class="puan">{M.ic(f"pu{n}", [sayi(h["puan"], d, 1) for d in DILLER])}<small>IMDb</small></div></div><p>{bas}</p>')
        else:
            w(f"{ust}<p>{bas}{par}</p>{gor}{kay}")
        w("</article>\n")
    w('</div></section>\n</main>\n<footer class="altbilgi">' +
      M.ic("imza", (f"Mehmet Akif Ulutaş · {X} kaynaktan {Y} veriyle hazırlanmıştır.", f"Mehmet Akif Ulutaş · erstellt aus {X} Quellen und {Y} Datenpunkten.", f"Mehmet Akif Ulutaş · prepared from {X} sources and {Y} data points."), "p") +
      '</footer>\n</div>\n<dialog class="hakkinda" id="hakkinda" aria-labelledby="hakkinda-baslik"><div class="hk-ust"><h2 id="hakkinda-baslik" data-t="hk-baslik">' +
      esc(M.t["tr"]["hk-baslik"]) + '</h2><button type="button" class="hk-kapat" id="bilgi-kapat" aria-label="Kapat">×</button></div>' +
      '<p data-t="hk-1">' + esc(M.t["tr"]["hk-1"]) + '</p><p data-t="hk-2">' + esc(M.t["tr"]["hk-2"]) + '</p><p class="hk-not" data-t="hk-3">' + esc(M.t["tr"]["hk-3"]) + '</p></dialog>')
    s = open(sablon or os.path.join(KOK, "sablon", "sablon.html"), encoding="utf8").read()
    veri = json.dumps(dict(t=M.t, mix=M.mix), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    for a, c in (("{{BASLIK}}", esc(M.t["tr"]["baslik"])), ("{{ICERIK}}", "".join(h_)), ("{{VERI}}", veri)): s = s.replace(a, c)
    return s


if __name__ == "__main__":
    I = json.load(open(sys.argv[1], encoding="utf8")); P = json.load(open(sys.argv[2], encoding="utf8")) if len(sys.argv) > 2 else {}
    print(uret(I, P))
