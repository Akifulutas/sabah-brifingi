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
    "teknoloji": ("Teknoloji ve AI", "Technik und KI", "Technology and AI"),       # en iyi modeller, AI haberleri, teknoloji ve bilim
    "github": ("GitHub'da yükselenler", "Im Trend auf GitHub", "Trending on GitHub"),
    "kriz": ("Günün gündemi", "Das Wichtigste heute", "Top stories today"),
    "hayat": ("Günlük hayat", "Alltag", "Daily life"),
    "almanya": ("Almanya", "Deutschland", "Germany"),
    "turkiye": ("Türkiye", "Türkei", "Türkiye"),
    "avrupa": ("Avrupa", "Europa", "Europe"),
    "dunya": ("Dünya", "Welt", "World"),
    "kisa": ("Kısa kısa", "Kurz gemeldet", "In brief"),
    "hafta": ("Bu hafta", "Die Woche im Überblick", "The week in review"),
    "ay": ("Bu ay", "Wendepunkte des Monats", "Turning points this month"),
    "ai": ("AI: benchmarks ve resmî duyurular", "KI: Benchmarks und offizielle Neuigkeiten", "AI: benchmarks and official updates"),
    "radar": ("Gözden kaçanlar", "Leicht zu übersehen", "Easy to miss"),
    "takvim": ("Önümüzdeki 7 gün", "Die nächsten 7 Tage", "The next 7 days"),
    "ekran": ("Ne izlesem?", "Was schauen?", "What to watch"),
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
    "aiolcum": ("eucalyptus", "AI benchmark", "KI-Benchmark", "AI benchmark"), "platform": ("eucalyptus", "Platform", "Plattform", "Platform"),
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
PIYASA = [("Altin_vadeli_1g", ("1 g altın", "1 g Gold", "1 g gold"), 2, "EUR"),
          ("EURUSD", ("EUR/USD",) * 3, 4, "USD"), ("EURTRY", ("EUR/TRY",) * 3, 4, "TRY"), ("USDTRY", ("USD/TRY",) * 3, 4, "TRY"),
          ("MSCI_World", ("MSCI World",) * 3, 2, "USD"), ("Nasdaq100", ("Nasdaq-100",) * 3, 2, ""), ("DAX40", ("DAX 40",) * 3, 2, ""),
          ("BIST100_USD", ("BIST 100 USD",) * 3, 2, "USD"),
          ("AI_UCITS", ("AI UCITS sepeti", "AI-UCITS-Korb", "AI UCITS basket"), 0, "Mio EUR"),
          ("CDS_TR", ("Türkiye 5Y CDS", "Türkei 5J CDS", "Türkiye 5Y CDS"), 2, "bp")]
MAKRO = [("ifo_DE", ("Almanya ifo endeksi", "ifo-Geschäftsklima", "Germany ifo index")), ("TUFE_DE", ("Almanya enflasyonu", "Inflation Deutschland", "Germany inflation")),
         ("TUFE_TR", ("Türkiye enflasyonu", "Inflation Türkei", "Türkiye inflation"))]
GORSEL = ("cubuk", "sutun", "yigin", "cizgi", "dagilim", "aralik", "degisim", "ilerleme", "pay", "sandalye", "rakamlar", "zaman", "akis", "taraflar", "sorular", "adimlar", "karsilastir", "olcek", "harita", "ulkeler")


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
    return f"{a.day}{n}–{tarih(son, dil, True)}" if a.month == b.month else f"{tarih(t, dil, True)}–{tarih(son, dil, True)}"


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
    uz = max(len(birimli(x, g.get("birim"), d_, g.get("hane"), g.get("isaretli"))) for x in v for d_ in DILLER)
    st = f"--s:{-lo / w:.4f};--g:{max(5.6, .6 * uz + 1.2):.1f}em" + (f";--e:{(es['deger'] - lo) / w:.4f}" if es else "")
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
    b1, b2 = g.get("sutun", [("Önce", "Vorher", "Before"), ("Şimdi", "Jetzt", "Now")]); o = []; uz = 0
    for r in R:
        hi = max(r["once"], r["simdi"]) if r.get("birim") else ort; bi = r.get("birim") or g.get("birim"); f = 100 * (r["simdi"] / r["once"] - 1)
        fark = M.ic(a(), [birimli(f, "%", d, 1, True) for d in DILLER], "span", "fark")
        sat = "".join(f'<span class="cu"><em>{M.ic(a(), lb)}</em><i class="{c}" style="--b:0;--p:{x / hi:.4f}"></i>{M.ic(a(), [birimli(x, bi, d) for d in DILLER], "b")}</span>'
                      for lb, x, c in ((b1, r["once"], "sonuk"), (b2, r["simdi"], "")))
        uz = max(uz, *(len(birimli(x, bi, d)) for x in (r["once"], r["simdi"]) for d in DILLER))
        o.append(f'<li><span class="ad2">{M.ic(a(), r["ad"]) if r.get("ad") else ""} {fark}</span>{sat}</li>')
    return f'<ul class="cubuk iki2" style="--g:{max(5.6, .6 * uz + 1.2):.1f}em">{"".join(o)}</ul>'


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


def _pay100(v, lo, hi): return 100 * (v - lo) / ((hi - lo) or 1)


def g_yigin(g, M, a):
    """Yigilmis sutun: toplamin zaman icinde kimlerden olustugu; en cok 4 parca"""
    S = g["seri"]; X = g["x"]; T_ = [sum(s["deger"][i] for s in S) for i in range(len(X))]; hi = max(T_) or 1; o = []
    for i, x in enumerate(X):
        par = "".join(f'<i class="s{j + 1 if j < 3 else 0}" style="flex-grow:{s["deger"][i]}"></i>' for j, s in enumerate(S) if s["deger"][i])
        o.append(f'<li style="--p:{T_[i] / hi:.4f}"><span class="yg">{M.ic(a(), [birimli(T_[i], g.get("birim"), d, g.get("hane")) for d in DILLER], "b")}<em>{par}</em></span>{M.ic(a(), x, "span")}</li>')
    ac = "".join(f'<li><i class="s{j + 1 if j < 3 else 0}"></i>{M.ic(a(), s["ad"])} {M.ic(a(), [birimli(s["deger"][-1], g.get("birim"), d, g.get("hane")) for d in DILLER], "b")}</li>' for j, s in enumerate(S))
    bas = "".join(f'<th>{M.ic(a(), s["ad"])}</th>' for s in S)
    sat = "".join(f'<tr><td>{M.ic(a(), x)}</td>' + "".join(f'<td>{M.ic(a(), [birimli(s["deger"][i], g.get("birim"), d, g.get("hane")) for d in DILLER])}</td>' for s in S) + "</tr>" for i, x in enumerate(X))
    return f'<ul class="acik">{ac}</ul><ul class="yigin{" cok" if len(X) > 7 else ""}">{"".join(o)}</ul><details class="veri">{M.ic("sayilar", ("Bütün sayılar", "Alle Werte", "All values"), "summary")}<table><thead><tr><td></td>{bas}</tr></thead><tbody>{sat}</tbody></table></details>'


def g_dagilim(g, M, a):
    """Iki olcunun iliskisi (kalite ve fiyat gibi): adli noktalar"""
    N = g["nokta"]; X = _guzel(min(n["x"] for n in N), max(n["x"] for n in N)); Y = _guzel(min(n["y"] for n in N), max(n["y"] for n in N)); o = []; yer = []
    for n in sorted(N, key=lambda n: -n["y"]):
        x, y = _pay100(n["x"], X[0], X[-1]), 100 - _pay100(n["y"], Y[0], Y[-1]); s = "sol" if x > 50 else "sag"
        kay = next((k for k in (0, 9, -9, 18, -18) if all(abs(y + k - q) >= 8.5 or z != s for z, q in yer)), 0); yer.append((s, y + kay))      # yakin noktalarin adlari ust uste binmesin
        o.append(f'<span class="{"vur" if n.get("vurgu") else ""}{" sol" if x > 50 else ""}" style="left:{x:.1f}%;top:{y:.1f}%">{M.ic(a(), n["ad"], "span", "", f' style="display:inline-block;transform:translateY({kay * 2.1:.0f}px)"') if kay else M.ic(a(), n["ad"])}</span>')
    ey = "".join(f'<u style="top:{100 - _pay100(v, Y[0], Y[-1]):.1f}%">{M.ic(a(), [birimli(v, g.get("birim_y"), d) for d in DILLER])}</u>' for v in Y)
    ex = "".join(M.ic(a(), [birimli(v, g.get("birim_x"), d) for d in DILLER]) for v in (X[0], X[len(X) // 2], X[-1]))
    tb = "".join(f'<tr><td>{M.ic(a(), n["ad"])}</td><td>{M.ic(a(), [birimli(n["x"], g.get("birim_x"), d) for d in DILLER])}</td><td>{M.ic(a(), [birimli(n["y"], g.get("birim_y"), d) for d in DILLER])}</td></tr>' for n in N)
    return (f'<p class="eks">{M.ic(a(), g["y"])}</p><div class="dagilim"><div class="dal">{ey}{"".join(o)}</div><div class="xek">{ex}</div></div><p class="eks sag">{M.ic(a(), g["x"])}</p>'
            f'<details class="veri">{M.ic("sayilar", ("Bütün sayılar", "Alle Werte", "All values"), "summary")}<table><thead><tr><td></td><th>{M.ic(a(), g["x"])}</th><th>{M.ic(a(), g["y"])}</th></tr></thead><tbody>{tb}</tbody></table></details>')


def g_aralik(g, M, a):
    """Alt ve ust sinir: tahminler, fiyat araligi, farkli kaynaklarin sayilari"""
    R = g["satir"]; es = g.get("esik"); u = [r["alt"] for r in R] + [r["ust"] for r in R] + ([es["deger"]] if es else []); lo, hi = (0 if g.get("sifirdan") else min(u)), max(u); o = []
    for r in R:
        b, e = _pay100(r["alt"], lo, hi), _pay100(r["ust"], lo, hi); or_ = f'<u style="left:{_pay100(r["deger"], lo, hi):.1f}%"></u>' if r.get("deger") is not None else ""
        yz = [f"{birimli(r['alt'], None, d)}–{birimli(r['ust'], g.get('birim'), d)}" for d in DILLER] if r["alt"] != r["ust"] else [birimli(r["ust"], g.get("birim"), d) for d in DILLER]
        ek = f'<s style="left:{_pay100(es["deger"], lo, hi):.1f}%"></s>' if es else ""
        o.append(f'<li><span>{M.ic(a(), r["ad"])}{M.ic(a(), yz, "b")}</span><em>{ek}<i style="left:{b:.1f}%;width:{max(e - b, .8):.1f}%"></i>{or_}</em></li>')
    return f'<ul class="aralik">{"".join(o)}</ul>' + _esik(g, M, a)


def g_ilerleme(g, M, a):
    """Hedefe veya sinira ne kadar kaldi"""
    o = []
    for r in g["satir"]:
        p = r["deger"] / r["hedef"]; bi = r.get("birim") or g.get("birim")
        yz = [f"{birimli(r['deger'], None, d)} / {birimli(r['hedef'], bi, d)}" for d in DILLER]
        o.append(f'<li><span>{M.ic(a(), r["ad"])}{M.ic(a(), yz, "b")}</span><em><i style="width:{min(100, 100 * p):.1f}%"></i></em>{M.ic(a(), [birimli(100 * p, "%", d, 0) for d in DILLER], "small")}</li>')
    return f'<ul class="ilerleme">{"".join(o)}</ul>'


def g_sandalye(g, M, a):
    """Meclis dagilimi: yarim daire, cogunluk cizgisi ve adli liste. Partiler soldan saga yazilir."""
    P_ = g["parti"]; t = sum(p["deger"] for p in P_); n = min(t, 240); k = t / n; sira = 4 if n < 90 else 6 if n < 170 else 8
    R = [46 + 50 * i / (sira - 1) for i in range(sira)]; tp = sum(R); K = [round(n * r / tp) for r in R]; K[-1] += n - sum(K)
    N = sorted(((180 - 180 * j / max(1, c - 1), r) for r, c in zip(R, K) for j in range(c)), key=lambda q: (-q[0], q[1])); sin = []; top = 0
    for i, p in enumerate(P_): top += p["deger"]; sin.append(round(top / k))
    ci = "".join(f'<circle class="p{next((i for i, x in enumerate(sin) if q < x), len(P_) - 1) + 1}" cx="{100 + r * math.cos(math.radians(w)):.1f}" cy="{100 - r * math.sin(math.radians(w)):.1f}" r="{min(3.6, 150 / sira / 9):.1f}"/>' for q, (w, r) in enumerate(N))
    co = g.get("cogunluk", t // 2 + 1); l = "".join(f'<li><i class="p{i + 1}"></i>{M.ic(a(), p["ad"])} <b>{p["deger"]}</b></li>' for i, p in enumerate(P_))
    return (f'<div class="sandalye"><svg viewBox="0 0 200 104" aria-hidden="true">{ci}</svg><p><b>{t}</b>{M.ic(a(), ("sandalye", "Sitze", "seats"))}</p></div><ul class="acik orta">{l}</ul>'
            + M.ic(a(), (f"Çoğunluk için {co} sandalye gerekiyor.", f"Für die Mehrheit sind {co} Sitze nötig.", f"{co} seats are needed for a majority."), "p", "gk"))


def g_rakamlar(g, M, a):
    """Iki-dort ana sayi: haberin boyutunu bir bakista verir"""
    o = "".join(f'<li>{M.ic(a(), [birimli(r["deger"], r.get("birim"), d, r.get("hane"), r.get("isaretli")) if not isinstance(r["deger"], str) else r["deger"] for d in DILLER], "b")}{M.ic(a(), r["ad"])}</li>' for r in g["satir"])
    return f'<ul class="rakamlar">{o}</ul>'


def g_akis(g, M, a):
    """Neden, olay, sonuc zinciri"""
    return '<ol class="akis">' + "".join(f'<li>{M.ic(a(), x["ad"], "b") if x.get("ad") else ""}{M.ic(a(), x["metin"])}</li>' for x in g["adim"]) + "</ol>"


def g_sorular(g, M, a):
    return '<dl class="sorular">' + "".join(M.ic(a(), x["soru"], "dt") + M.ic(a(), x["cevap"], "dd") for x in g["soru"]) + "</dl>"


def g_olcek(g, M, a):
    """Kademeli uyari veya siddet: hangi basamakta oldugumuz"""
    K = g["kademe"]; n = g["secili"]
    return f'<ol class="olcek2">' + "".join(f'<li class="{"sec" if i == n else "alt" if i < n else ""}">{M.ic(a(), x)}</li>' for i, x in enumerate(K)) + "</ol>"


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
            k = 0; c = [o[0]]          # 180. boylami asan kara parcasi (Rusya, Fiji) haritayi bastan basa cizmesin
            for p, q in zip(o, o[1:]): k += 360 * ((p[0] - q[0] > 180) - (q[0] - p[0] > 180)); c.append((q[0] + k, q[1]))
            return c
        _D = []
        for c in j["objects"]["countries"]["geometries"]:
            for pol in ([c["arcs"]] if c["type"] == "Polygon" else c.get("arcs", [])): _D.append((c["properties"]["name"], [halka(r) for r in pol]))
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


TAKMA = {"Türkiye": "Turkey", "Turkiye": "Turkey", "USA": "United States of America", "United States": "United States of America", "UK": "United Kingdom", "UAE": "United Arab Emirates", "Czech Republic": "Czechia",
         "Bosnia and Herzegovina": "Bosnia and Herz.", "DR Congo": "Dem. Rep. Congo", "South Sudan": "S. Sudan", "Dominican Republic": "Dominican Rep.", "Ivory Coast": "Côte d'Ivoire", "North Macedonia": "Macedonia"}
def ulke_adi(x): return TAKMA.get(x, x)
def ulke_adlari(): return {a for a, _ in _dunya()}


def _harita(x0, x1, y0, y1, boya, W=640, H=360):
    """Gereken pencereyi cizer; boya: ulke adi -> sinif"""
    o = []; fx = lambda q: W * (q - x0) / (x1 - x0); fy = lambda q: H * (y1 - q) / (y1 - y0)
    for ad, pol in _dunya():
        d = ""
        for r in pol:
            if max(p[0] for p in r) < x0 or min(p[0] for p in r) > x1 or max(p[1] for p in r) < y0 or min(p[1] for p in r) > y1: continue
            q = _kirp(r, x0 - 1, y0 - 1, x1 + 1, y1 + 1); son = None; pts = []
            for p in q:
                u = (round(fx(p[0]), 1), round(fy(p[1]), 1))
                if son is None or abs(u[0] - son[0]) + abs(u[1] - son[1]) > 1.1: pts.append(u); son = u
            if len(pts) > 2: d += "M" + "L".join(f"{u[0]:g} {u[1]:g}" for u in pts) + "z"
        if d: o.append(f'<path{f" class={boya[ad]}" if ad in boya else ""} d="{d}"/>')
    return "".join(o), fx, fy


def _pencere(la, lo, derece, pay=1.5):
    cy, cx = (min(la) + max(la)) / 2, (min(lo) + max(lo)) / 2; k = max(math.cos(math.radians(cy)), .2)
    en = min(max((max(lo) - min(lo)) * k * pay, (max(la) - min(la)) * pay * 16 / 9, derece), 360 * k); boy = en * 9 / 16
    return cx - en / 2 / k, cx + en / 2 / k, cy - boy / 2, cy + boy / 2


def g_harita(g, M, a):
    """Olayin yeri: kirmizi noktalar. 'yazi' soluk yer adi, 'deger' daire buyuklugu, 'rota' noktalari sirayla baglar, 'ulke' ulkeyi boyar."""
    N = g["nokta"]; W, H = 640, 360; x0, x1, y0, y1 = _pencere([n["enlem"] for n in N], [n["boylam"] for n in N], g.get("derece", 12))
    yol, fx, fy = _harita(x0, x1, y0, y1, {ulke_adi(u): "boya" for u in g.get("ulke", [])}); A = [n for n in N if not n.get("yazi")]; et = ""
    if g.get("rota"): yol += '<path class="rota" d="M' + "L".join(f"{fx(n['boylam']):.1f} {fy(n['enlem']):.1f}" for n in A) + '"/>'
    mx = max([n["deger"] for n in A if n.get("deger")] or [1])
    for n in N:
        X, Y = 100 * fx(n["boylam"]) / W, 100 * fy(n["enlem"]) / H; yaz = n.get("yazi"); st = f"left:{X:.1f}%;top:{Y:.1f}%"
        if n.get("deger"): b = 14 + 40 * math.sqrt(n["deger"] / mx); et += f'<i class="balon" style="{st};width:{b:.0f}px;height:{b:.0f}px"></i>'; st += f";--b:{b / 2 - 5:.0f}px"
        dg = " " + M.ic(a(), [birimli(n["deger"], g.get("birim"), d, g.get("hane")) for d in DILLER], "b") if n.get("deger") else ""
        uz = 2.3 * (max(map(len, uc(n["ad"]))) + (len(birimli(n["deger"], g.get("birim"), "de", g.get("hane"))) + 1 if n.get("deger") else 0)) + (12 if n.get("deger") else 5)       # telefonda etiketin kapladigi yuzde
        sol = X + uz > 99 and X > 100 - X or X > 82
        et += f'<span class="{"yazi" if yaz else "nokta"}{" sol" if sol and not yaz else ""}{" say" if n.get("deger") else ""}" style="{st}">{M.ic(a(), n["ad"])}{dg}</span>'
    return f'<div class="harita"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{yol}</svg>{et}</div>'


BOLGE = {"dunya": (-168, 190, -56, 84), "avrupa": (-12, 42, 35.5, 66), "ortadogu": (24, 66, 11, 43), "asya": (50, 150, -11, 55), "afrika": (-26, 60, -36, 38), "amerika": (-130, -30, -56, 60)}
def g_ulkeler(g, M, a):
    """Hangi ulkeler: uye, imzaci, tarife, yasak... 'grup' en cok uc renk; ulke adi Ingilizce yazilir"""
    U_ = g["ulke"]; boya = {ulke_adi(u["kod"]): f"u{u.get('grup', 0) + 1}" for u in U_}; W, H = 640, 360
    if g.get("bolge"): x0, x1, y0, y1 = BOLGE[g["bolge"]]; cy = (y0 + y1) / 2; k = max(math.cos(math.radians(cy)), .5); en = max((x1 - x0) * k, (y1 - y0) * 16 / 9); cx = (x0 + x1) / 2; x0, x1, y0, y1 = cx - en / 2 / k, cx + en / 2 / k, cy - en * 9 / 32, cy + en * 9 / 32
    else:
        # ana kara parcasi: uzak adalar pencereyi buyutmesin
        B = {}
        for ad, pol in _dunya():
            if ad in boya:
                r = pol[0]; al = abs(sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))))
                if al > B.get(ad, (0,))[0]: B[ad] = (al, r)
        p = [q for _, r in B.values() for q in r]; x0, x1, y0, y1 = _pencere([q[1] for q in p], [q[0] for q in p], g.get("derece", 14), 1.12)
    yol, fx, fy = _harita(x0, x1, y0, y1, boya); et = ""
    for u in U_:
        if not u.get("ad"): continue
        ps = [r[0] for ad, r in _dunya() if ad == ulke_adi(u["kod"])]
        if not ps: continue
        r = _kirp(max(ps, key=len), x0, y0, x1, y1)
        if not r: continue
        X, Y = 100 * fx((min(q[0] for q in r) + max(q[0] for q in r)) / 2) / W, 100 * fy((min(q[1] for q in r) + max(q[1] for q in r)) / 2) / H
        et += f'<span class="uad" style="left:{X:.1f}%;top:{Y:.1f}%">{M.ic(a(), u["ad"])}</span>'
    ac = "".join(f'<li><i class="u{i + 1}"></i>{M.ic(a(), x)}</li>' for i, x in enumerate(g.get("grup", [])))
    return f'<div class="harita"><svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{yol}</svg>{et}</div>' + (f'<ul class="acik">{ac}</ul>' if ac else "")


def gorseller(h): g = h.get("gorsel"); return [] if not g else g if isinstance(g, list) else [g]


def gorsel(g, n, M, kay, bugun, j=0):
    c = _sayac(); a = lambda: f"{n}-{j}x{next(c)}"
    f = globals()["g_" + g["tip"]]; ek = {"zaman": (bugun,), "taraflar": (kay,)}.get(g["tip"], ())
    ic = f(g, M, a, *ek); bas = M.ic(f"{n}-gb{j}", g["baslik"], "figcaption") if g["tip"] != "harita" else ""      # harita kendini anlatir
    alt = []
    if g.get("not"): alt.append(M.ic(f"{n}-gn{j}", g["not"]))
    if g.get("kaynak"): alt.append(f'<a href="{nit(g["kaynak"][1])}" target="_blank" rel="noopener noreferrer">{esc(g["kaynak"][0])}</a>')
    return f'<figure class="gorsel {g["tip"]}g">{bas}{ic}{"<p class=gk>" + " ".join(alt) + "</p>" if alt else ""}</figure>'


def egri(s):
    if len(s) < 5: return ""
    lo, hi = min(s), max(s); w = (hi - lo) or 1; p = [(2 + 68 * i / (len(s) - 1), 20 - 16 * (v - lo) / w) for i, v in enumerate(s)]
    return f'<svg class="egri" width="76" height="24" viewBox="0 0 76 24" aria-hidden="true"><path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in p)}"/><circle cx="{p[-1][0]:.1f}" cy="{p[-1][1]:.1f}" r="2.5"/></svg>'


# ---------------------------------------------------------------- sayfa
SIRA_ULKE = ("turkiye", "almanya", "avrupa", "dunya")
def yeri(h):
    """Haberin sayfada durdugu bolum. 'kriz', 'hayat', 'radar' ve 'kisa' yalniz yazim turudur, sayfada ayri kategori degildir: haber 'yer' alanindaki ulkeye gider."""
    if h["bolum"] == "kisa": return bolge(h)
    if h["bolum"] not in ("kriz", "hayat", "radar"): return h["bolum"]
    y = h.get("yer"); return y if y in (*SIRA_ULKE, "ai", "teknoloji") else bolge(h)


def bolge(h): y = h.get("yer"); return y if y in SIRA_ULKE else {"tr": "turkiye", "de": "almanya"}.get(h.get("mix"), "dunya")
def ilk_haber(I): return next((h for h in I["haberler"] if h["bolum"] == "kriz"), None) or sirala(I)[1][0]      # ustteki buyuk haber


def bolumler(I):
    """O gunun bolumleri. Bos bolum gorunmez; I['dosya'] = [{id, ad, sonra}] donemsel bolum acar (secim, deprem, fuar);
    Avrupa'da ucten az haber varsa Dunya ile birlesir. Donen: ad sozlugu (sirali) ve tasima haritasi."""
    B = dict(BOLUM); tasi = {"ai": "teknoloji"}; say = lambda b: sum(yeri(h) == b for h in I["haberler"])
    if 0 < say("avrupa") < 3 and say("dunya"): tasi["avrupa"] = "dunya"; B["dunya"] = ("Avrupa ve dünya", "Europa und Welt", "Europe and the world")
    for x in I.get("dosya", [])[:2]:
        o = []; yer = x.get("sonra", "kriz")
        for k, v in B.items():
            o.append((k, v))
            if k == yer: o.append((x["id"], uc(x["ad"])))
        B = dict(o)
    return B, tasi


def yayin_say(L, P):
    """Her haberi kac yayinin yazdigi: once adresinden, yoksa olaylar.json basliklariyla kelime eslesmesinden. Ajan icin ek is yoktur."""
    import denetim
    O = P.get("olaylar", []); U = {}
    for o in O:
        for u in (o.get("adres"), *o["url"]): U[u] = max(U.get(u, 0), o["yayin"])
    R = {}
    for h in L:
        n = max((U.get(u, 0) for _, u in h["kaynak"]), default=0)
        if not n and O and h["bolum"] not in ("github", "ekran", "takvim", "hafta", "ay") and not h.get("etiket"):
            ok = denetim.kapsama([h]); n = max((o["yayin"] for o in O if ok(o)), default=0)
        R[h["id"]] = n
    return R


def onem(h, n, I):
    """Onem puani. Ajanin 'onem': 1 isareti ve ustteki uc haber en onde; sonra kriz, sonra haberi yazan yayin sayisi. Esitlikte ajanin yazdigi sira kalir."""
    b = h["bolum"]; ust = {o["haber"] for o in I.get("ozet", [])} | {x["id"] for x in I["haberler"] if x["bolum"] == "kriz"} & {next((x["id"] for x in I["haberler"] if x["bolum"] == "kriz"), "")}
    p = 1e6 if h["id"] in ust else 5e5 if h.get("onem") == 1 else 0
    if b == "github": return p + h.get("bugun", 0)
    if b == "ekran": return p + h.get("puan", 0)
    return p + n + (100 if b == "kriz" else 2 if b == "hayat" else 0) - (1 if h.get("etiket") else 0)      # hayat: okuru dogrudan etkiler


def sirala(I):
    """Bolum sirasina, bolum icinde onem puanina gore dizer ve numara verir; ajan numara yazmaz. Kisa haberler ulkenin sonunda,
    'teknoloji' icinde once AI, 'takvim' tarih sirasinda."""
    B, tasi = bolumler(I); S = list(B)
    def yer_(h):
        b = yeri(h); s = tasi.get(b, b)
        if h["bolum"] == "takvim": return S.index(s), 0, False, date.fromisoformat(h["tarih"]).toordinal()
        return S.index(s), int(s == "teknoloji" and b != "ai"), h["bolum"] == "kisa", -h.get("_onem", onem(h, 0, I))
    L = sorted(I["haberler"], key=yer_)
    return {h["id"]: i for i, h in enumerate(L, 1)}, L


BASIC, BASIC_PIYASA = 3, ("Altin_vadeli_1g", "EURUSD", "EURTRY", "USDTRY")       # Basic gorunum: bolum basina uc haber, bir film ve bir dizi
def basic(I, L):
    """Basic gorunumde kalan haberler: her bolumun (teknolojide AI ve teknoloji ayri ayri) en onemli ucu"""
    _, tasi = bolumler(I); G = {}
    for h in L: b = yeri(h); G.setdefault((tasi.get(b, b), b == "ai", h.get("rozet") if b == "ekran" else ""), []).append(h)
    return {h["id"] for (s, _, _), X in G.items() for h in (sorted(X, key=lambda h: -h.get("_onem", 0)) if s == "takvim" else X)[:1 if s == "ekran" else BASIC]}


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


def kapanis(k, r, alindi):
    """Piyasa kapaliysa degerin altina hangi gune ait oldugu yazilir; islem suruyorsa bir sey yazilmaz"""
    t = r["tarih"]; t = "-".join(reversed(t.split("."))) if "." in t else t; m = re.search(r"(\d\d):(\d\d)$", r.get("saat") or "")
    if m and alindi:
        fark = (datetime.fromisoformat(alindi[:16]) - datetime.fromisoformat(f"{t[:10]}T{m[1]}:{m[2]}")).total_seconds() / 60
        if fark < 75: return None
    g = [tarih(t, d, True) for d in DILLER]
    return tuple(g) if k == "CDS_TR" else (f"{g[0]} kapanışı", f"Schluss {g[1]}", f"{g[2]} close")


def cizgisiz(t):
    """Disaridan gelen baslikta cumle cizgisi (uzun cizgi, araligi olan tire) yerine iki nokta veya virgul"""
    m = re.match(r"^(.{2,45}?)\s+[-–—]\s+(.+)$", t)
    if m and ":" not in m[1] and len(m[1].split()) <= 5: t = f"{m[1]}: {m[2]}"
    t = re.sub(r"\s+[-–—]\s+", ", ", t); return re.sub(r"(?<=[^\W\d_])[–—](?=[^\W\d_])", ", ", t)


# --- otomatik bolumler: toplayicinin buldugu, ajanin kota harcamadigi satirlar ---
BES = ("OpenAI", "Anthropic", "Google", "Meta", "xAI")
def aciklamali(x): return all(isinstance(x.get(d), str) and x[d].strip() for d in DILLER)


def lab_satirlari(I, P):
    """Lab duyurulari: I['lab'] = [{url, tr, de, en}], her biri bir iki cumlelik haber. Aciklamasi yazilmayan baslik sayfaya girmez."""
    var = {x["url"]: x for x in P.get("lablar", [])}; dolu = {u for h in I["haberler"] for _, u in h["kaynak"]}; G = {}
    for x in I.get("lab", []):
        o = {**var.get(x.get("url"), {}), **x}
        if aciklamali(x) and o.get("lab") and o.get("tarih") and x["url"] not in dolu: G.setdefault(o["lab"], []).append((o["tarih"], [x[d] for d in DILLER], x["url"]))
    sira = [*BES, "DeepSeek", "Mistral", "Microsoft", "NVIDIA", "Amazon", "Apple", "Qwen", "Kimi", "Z.ai", "MiniMax", "Tencent", "ByteDance", "Cohere"]
    return [(l, sorted(G[l], key=lambda q: q[0], reverse=True)) for l in sorted(G, key=lambda l: sira.index(l) if l in sira else 99)]


YAYIN = {"TRT-Haber": "TRT Haber", "zdfheute.de": "ZDFheute", "deutschlandfunk.de": "Deutschlandfunk", "tagesschau.de": "tagesschau", "welt.de": "Welt", "ntv.com.tr": "NTV", "haberturk.com": "Habertürk", "aa.com.tr": "AA", "evrensel.net": "Evrensel", "Haberturk": "Habertürk", "Sozcu": "Sözcü", "DLF": "Deutschlandfunk", "AlJazeera": "Al Jazeera"}
def hn_satirlari(I, P):
    """Hacker News'te konusulanlar: I['hn'] = [{id, url, tr, de, en}], her biri bir iki cumlelik haber. Aciklamasi yazilmayan baslik sayfaya girmez."""
    var = {x["id"]: x for x in P.get("hn", [])}; dolu = {u for h in I["haberler"] for _, u in h["kaynak"]}
    R = [(var[str(x["id"])], [x[d] for d in DILLER]) for x in I.get("hn", []) if str(x.get("id")) in var and aciklamali(x)]
    return sorted((r for r in R if not dolu & {r[0]["url"], *r[0]["benzer"]}), key=lambda r: -r[0]["puan"])


ATLA = re.compile(r"yaralı|yaralan|cinayet|öldürdü|ölü bulun|kaza(sı|da)?\b|göçük|cenaze|tutuklan|gözaltı|burç|Horoskop|horoscope|altın fiyat|Goldpreis|gram altın|TOTO|Lotto|çekiliş|Unfall|Messer|tödlich verletzt|transfer|Trabzonspor|Galatasaray|Fenerbahçe|Beşiktaş|Bundesliga|Premier League|NFL|NBA|boşanma|magazin|Promi|Royals|Borsa İstanbul güne|güne (yükseliş|düşüş)|hava durumu|Wetter:|stocks (open|close)|Dax (startet|schließt)|benzine zam|kaç TL|kaç lira|ne kadar oldu|son dakika|canlı|Darts|Aktuelles zum|çöktü mü|cansız beden|göçmen operasyon|yakalandı|Leiche|aus dem? \w+ Stock|LIVE|Newsblog|Liveblog", re.I)
MASA = {"DUNYA": 0, "EKO": 0, "DE": 1, "NRW": 1, "TR": 2, "AI": 3, "TEK": 3, "TEKNO": 3, "BILIM": 3, "MUH": 3, "HAK": 1}
def mansetler(I, P):
    """En az uc yayinin verdigi ama sayida islenmeyen olaylar: yalniz denetim ve iskelet icin. Ajan sayfayi acip cumlesini yazmadikca hicbiri sayfaya girmez."""
    import topla as T, denetim as N
    ok = N.kapsama(I["haberler"], " ".join(x["olay"] for x in I.get("disarida", []) if isinstance(x, dict) and x.get("olay"))); G = {}; gor = []; yz = {x.get("url"): x for x in I.get("manset", []) if isinstance(x, dict) and aciklamali(x)}
    for o in P.get("olaylar", []):
        if o["yayin"] < 3 or not o.get("adres") or ATLA.search(o["baslik"]) or ok(o): continue
        hep = set().union(*(T.kok(b) for b in o["basliklar"][:8]))
        if any(len(hep & x) >= 3 for x in gor): continue        # ayni olayin baska dildeki kumesi
        L = G.setdefault(MASA.get(o.get("masa"), 0), [])
        if len(L) < 9 and not any(u in yz for u in [o["adres"], *o["url"]]): gor.append(hep); L.append(o)
    return [(k, G[k]) for k in sorted(G)]


def manset_haber(I, P):
    """I['manset'] cumleleri 'kisa' bolumunun siradan maddeleridir: ayni gorunum, ayri baslik ve yayin sayisi yok."""
    O = {u: o for o in P.get("olaylar", []) for u in [o.get("adres"), *o["url"]]}; dolu = {u for h in I["haberler"] for _, u in h["kaynak"]}; R = []
    for i, x in enumerate(I.get("manset") or []):
        if not (isinstance(x, dict) and x.get("url") and aciklamali(x)) or x["url"] in dolu: continue
        dolu.add(x["url"]); o = O.get(x["url"], {}); al = urlsplit(x["url"]).netloc.removeprefix("www."); ad = o.get("ad") if o.get("adres") == x["url"] else None
        ad = x.get("ad") or (YAYIN.get(ad, ad.replace("-TR", " Türkçe")) if ad else YAYIN.get(al, al)); g = MASA.get(o.get("masa"), 1 if al.endswith(".de") else 2 if al.endswith(".tr") else 0)
        R.append(dict(id=f"manset-{i}", bolum="kisa", mix={1: "de", 2: "tr"}.get(g, "en"), yer=x.get("yer") or {1: "almanya", 2: "turkiye"}.get(g, "dunya"), tr=[x["tr"]], de=[x["de"]], en=[x["en"]], kaynak=[[ad, x["url"]]]))
    return R


def _iki(x):
    """Kisa metni ilk cumle ve devami olarak ayirir; obur haberlerle ayni gorunur"""
    p = re.split(r"(?<=[a-zçğıöşüäß0-9)”\"][.!?])\s+(?=[A-ZÇĞİÖŞÜÄ0-9“\"])", x.strip(), maxsplit=1); return p if len(p) == 2 else p + [""]


def lab_hn_haber(I, P):
    """Lab duyurulari 'ai', Hacker News konulari 'teknoloji' bolumunun siradan maddeleridir. Ic baslik yoktur; etikette sirketin adi veya Hacker News yazar."""
    R = []
    for i, (lab, S_) in enumerate(lab_satirlari(I, P)):
        for j, (_, b, u) in enumerate(S_): m = [_iki(x) for x in b]; R.append(dict(id=f"lab-{i}-{j}", bolum="ai", mix="en", etiket=(lab, "lavender" if lab in BES else "mist"), tr=m[0], de=m[1], en=m[2], kaynak=[["Hugging Face" if "huggingface.co" in u else lab, u]]))
    for i, (x, b) in enumerate(hn_satirlari(I, P)):
        m = [_iki(y) for y in b]; al = urlsplit(x["url"]).netloc.removeprefix("www."); R.append(dict(id=f"hn-{i}", bolum="teknoloji", mix="en", etiket=("Hacker News", "peach"), tr=m[0], de=m[1], en=m[2], kaynak=([[YAYIN.get(al, al), x["url"]]] if x["url"] != x["konusma"] else []) + [["Hacker News", x["konusma"]]]))
    return R


def tamamla(I, P):
    """Sayfaya giden son liste: manset cumleleri 'kisa'ya karisir. Film veya dizi listesi eksikse son yayinlanan liste gosterilir; bu bolum hic bos kalmaz."""
    L = I["haberler"] + manset_haber(I, P) + lab_hn_haber(I, P); E = [h for h in L if h["bolum"] == "ekran"]; son = (P.get("ekran_son") or {}).get("haberler", [])
    if son and min(sum(h.get("rozet") == r for h in E) for r in ("film", "dizi")) < 3: L = [h for h in L if h["bolum"] != "ekran"] + son
    Y = yayin_say(L, P); return dict(I, haberler=[dict(h, _onem=onem(h, Y[h["id"]], I)) for h in L])


def alanlar(L): return {urlsplit(u).netloc.removeprefix("www.") for h in L for _, u in h["kaynak"]}


def uret(I, P, saat=None, sablon=None, ara=False):
    I = tamamla(I, P); no, L = sirala(I); TEMEL = basic(I, L); M = Metin(); M.mix = {str(no[h["id"]]): h.get("mix", "tr") for h in L}; gun = I["tarih"]; saat = saat or I["saat"]; h_ = []; w = h_.append
    X, Y = len(alanlar(L)), len(L) + sum(1 for k, *_ in PIYASA if k in P.get("satir", {})) + len(I.get("piyasa_ek", [])) + len(I.get("ai", []))
    M.ekle("baslik", [f"The Daily Briefing · {tarih(gun, d, yil=True)}" for d in DILLER])
    hg = lambda d: f"{GUN[d][gunler(gun).weekday()]}{',' if d != 'tr' else ''} {tarih(gun, d)}"
    w(f'<div class="sayfa"{" data-kisa" if ara else ""}>\n<div class="serit"><div class="sol">' + M.ic("gun", (f"{tarih(gun, 'tr')} {GUN['tr'][gunler(gun).weekday()]}", hg("de"), hg("en"))) + '<span class="saat"><i aria-hidden="true">●</i> ' +
      M.ic("saat", (f"Yayın {saat}" + ara * " · kısa sayı", f"Stand {saat} Uhr" + ara * " · Kurzausgabe", f"Published {saat}" + ara * " · short edition")) + '</span></div><div class="sag"><span class="kalan" id="sonraki-yazi"></span><div class="kontroller"><div class="mod" role="group" aria-label="Görünüm">' +
      '<button type="button" data-mod="basic" aria-pressed="true">Basic</button><button type="button" data-mod="pro" aria-pressed="false">Pro</button></div>' +
      '<div class="dilkap"><button type="button" class="bilgi-btn" id="dil-ac" aria-haspopup="true" aria-expanded="false" aria-controls="diller" aria-label="Dil" title="Dil">' +
      '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.7 2.6 4 5.8 4 9.5s-1.3 6.900-4 9.500c-2.700-2.600-4-5.800-4-9.500s1.300-6.900 4-9.500z"/></svg></button>' +
      '<div class="diller" id="diller" role="group" aria-label="Dil" hidden>' +
      "".join(f'<button type="button" data-dil="{d}" aria-pressed="{"true" if d == "mix" else "false"}">{a}</button>' for d, a in (("mix", "Mix"), ("tr", "Türkçe"), ("de", "Deutsch"), ("en", "English"))) +
      '</div></div><button type="button" class="bilgi-btn" id="bilgi-ac" aria-haspopup="dialog" aria-controls="hakkinda" aria-label="Bu site neden var?" title="Bu site neden var?">' +
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><line x1="12" y1="11" x2="12" y2="16.5"/><circle cx="12" cy="7.5" r="0.6" fill="currentColor" stroke="none"/></svg></button></div></div></div>\n')
    M.ekle("hk-baslik", ("Neden “Dünya yansa haberin olur, korkma”?", "Warum „Selbst wenn die Welt brennt, erfährst du es. Keine Sorge.“?", "Why “Even if the world burns, you’ll know. Don’t worry.”?"))
    M.ekle("hk-1", ("Haber sitelerini tek tek gezmeyi ve gündemi yakalamak için YouTube izlemeyi bıraktığında ilk başta şu his gelebiliyor: “Ya dünyada gerçekten önemli bir şey olursa ve ben kaçırırsam?”",
                    "Wenn man aufhört, Nachrichtenportale einzeln abzuklappern oder YouTube für das Tagesgeschehen zu schauen, schleicht sich leicht ein Gedanke ein: „Was, wenn etwas wirklich Wichtiges passiert und ich es verpasse?“",
                    "When you stop checking news sites one by one or watching YouTube just to keep up, a quiet worry can creep in: “What if something truly important happens and I miss it?”"))
    M.ekle("hk-2", ("Bu site tam olarak o endişeyi ortadan kaldırmak için var. Sürekli akış kovalaman, bildirimlere bakman veya hiçbir şeyi takip etmiyorsun diye eksik kalacağını düşünmen gerekmiyor. Önemli olan her şey günde iki kez, doğrulanmış ve sade bir şekilde burada toplanıyor.",
                    "Genau diese Sorge will diese Seite nehmen. Du musst keinem endlosen Feed folgen und nicht befürchten, etwas zu verpassen, nur weil du nicht ständig zuschaust. Alles Wichtige wird hier zweimal täglich, geprüft und ruhig zusammengefasst.",
                    "This site exists to take that worry away. You don’t need to chase an endless feed or feel like you’re falling behind by stepping back. Everything that genuinely matters is gathered here twice a day: verified, calm and easy to read."))
    M.ekle("hk-3", ("Yayın saatleri: Her gün 08:00 ve 20:00 (Europe/Berlin).", "Ausgaben: Täglich um 08:00 und 20:00 Uhr (Europe/Berlin).", "Editions: Daily at 08:00 and 20:00 (Europe/Berlin)."))
    w('<header class="kunye">' + M.ic("slogan", ("Dünya yansa haberin olur, korkma.", "Selbst wenn die Welt brennt, erfährst du es. Keine Sorge.", "Even if the world burns, you’ll know. Don’t worry."), "h1") + "</header>\n<main>\n")
    # manset: ilk haber + iki yonlendirme; Turkce arayuz dilinde
    b = ilk_haber(I); w(f'<section class="manset"><div class="ana"><h2><a href="#haber-{no[b["id"]]}" data-t="m0">{esc(b["tr"][0])}</a></h2>'); M.ekle("m0", [b[d][0] for d in DILLER])
    w(M.ic("m1", [b[d][1] if len(b[d]) > 1 else "" for d in DILLER], "p") + '</div><div class="iki">')
    for i, o in enumerate(I["ozet"], 1): w(f'<a href="#haber-{no[o["haber"]]}">{M.ic(f"oe{i}", o["etiket"], "b")}{M.ic(f"om{i}", o["metin"])}</a>')
    w("</div></section>\n")
    # piyasa
    w('<section class="bolum">' + M.ic("s-piyasa", ("Piyasalar ve ekonomi", "Märkte und Wirtschaft", "Markets and economy"), "h2") + '<div class="yuzey"><table class="piyasa"><thead><tr>')
    TH = (("Gösterge", "Indikator", "Indicator"), ("Son bir ay", "Letzter Monat", "Past month"), ("Değer", "Wert", "Value"), ("Gün", "Tag", "Day"), ("Hafta", "Woche", "Week"), ("Ay", "Monat", "Month"))
    for i, x in enumerate(TH): w(M.ic(f"th{i}", x, "th"))
    w("</tr></thead><tbody>\n"); sat = []
    for k, ad, hane, bi in PIYASA:
        r = P.get("satir", {}).get(k)
        sat.append((ad, egri(r["seri"]) if r else "", [sayi(r["deger"], d, hane) + (" " + bi if bi else "") for d in DILLER] if r else ("Veri yok", "Keine Daten", "No data"), [r[x] if r else None for x in ("gun", "hafta", "ay")], False, kapanis(k, r, P.get("alindi")) if r else None, k in BASIC_PIYASA))
    for r in I.get("piyasa_ek", []) if "CDS_TR" not in P.get("satir", {}) else []:
        sat.append((uc(r["ad"]), egri(r.get("seri", [])), [birimli(r["deger"], r.get("birim"), d, r.get("hane")) for d in DILLER], r.get("degisim", [None] * 3), r.get("puan", False), r.get("donem"), False))
    for i, (ad, eg, dg, ch, pu, dn, te) in enumerate(sat):
        w(f"<tr{'' if not te else ' class=\"sonb\"' if not any(x[-1] for x in sat[i + 1:]) else ''}>" if te else '<tr class="pro">'); w(f"{M.ic(f'pa{i}', ad, 'td')}<td>{eg}</td><td>{M.ic(f'pd{i}', dg)}{M.ic(f'ps{i}', dn, 'small') if dn else ''}</td>")
        for j, v in enumerate(ch):
            ters = -1 if "CDS" in ad[0] else 1          # CDS yukselirse risk artar: kirmizi
            if v is not None and not pu and abs(v) < .005: v = 0         # "+0,00%" yesil gorunmesin
            c = "bos" if v is None else "artis" if v * ters > 0 else "dusus" if v * ters < 0 else ""
            w(M.ic(f"pc{i}{j}", [degisim(v, d, pu) for d in DILLER], "td", c, f' data-ad="{TH[3 + j][0]}" data-k="th{3 + j}"'))
        w("</tr>\n")
    w("</tbody></table>")
    mk = [(k, ad, P["satir"][k]) for k, ad in MAKRO if k in P.get("satir", {})]
    if mk:          # aylik gostergelerin gun ve haftasi olmaz: kendi sutunlariyla ayri tablo
        TM = (("Aylık gösterge", "Monatswert", "Monthly indicator"), ("Son bir yıl", "Letztes Jahr", "Past year"), ("Değer", "Wert", "Value"), ("Önceki ay", "Vormonat", "Previous"), ("Fark", "Differenz", "Change"), ("Bir yıl önce", "Vorjahr", "Year ago"))
        w('<table class="piyasa makro pro"><thead><tr>' + "".join(M.ic(f"tm{i}", x, "th") for i, x in enumerate(TM)) + "</tr></thead><tbody>\n")
        for i, (k, ad, r) in enumerate(mk):
            y, m = map(int, r["donem"].split("-")); b = lambda v: ["–"] * 3 if v is None else [birimli(v, r["birim"], d, 1) for d in DILLER]
            f = ["–"] * 3 if r["onceki"] is None else [degisim(round(r["deger"] - r["onceki"], 2), d, True) if r["deger"] != r["onceki"] else "0" for d in DILLER]
            w(f"<tr>{M.ic(f'ma{i}', ad, 'td')}<td>{egri(r['seri'])}</td><td>{M.ic(f'md{i}', b(r['deger']))}{M.ic(f'mt{i}', [AY[d][m - 1] for d in DILLER], 'small')}</td>")
            for j, v in enumerate((b(r["onceki"]), f, b(r["yil_once"]))): w(M.ic(f"mc{i}{j}", v, "td", "", f' data-ad="{TM[3 + j][0]}" data-k="tm{3 + j}"'))
            w("</tr>\n")
        w("</tbody></table>")
    w("</div></section>\n")
    # haberler
    tasi_ = bolumler(I)[1]
    BOS = '<div class="haber bos pro" aria-hidden="true"></div>'; gor_ = {tasi_.get(yeri(h), yeri(h)): h["id"] for h in reversed(L) if h["id"] in TEMEL}      # bolumde Basic'in ilk maddesi

    def madde(h):
        n = no[h["id"]]; bo = h["bolum"]; tk = f'{n}-h'; K = h["kaynak"]
        dil = M.mix[str(n)]; rz = ROZET[h["rozet"]] if h.get("rozet") else None
        M.ekle(tk, [h[d][0] for d in DILLER]); gov = len(h["tr"]) > 1 and h["tr"][1]
        if gov: M.ekle(f"{n}-p", [h[d][1] for d in DILLER])
        kay = "" if not K else '<div class="kaynak">' + "".join(f'<a href="{nit(u)}" target="_blank" rel="noopener noreferrer">{esc(t)}</a>' for t, u in K) + "</div>"
        ust = '<div class="ust">' + M.ic("r-" + h["rozet"], rz[1:], "span", "rozet", f' data-cat="{rz[0]}"') + "</div>" if rz else ""
        if h.get("etiket"): ust = f'<div class="ust"><span class="rozet" data-cat="{h["etiket"][1]}">{esc(h["etiket"][0])}</span></div>'
        bas = f'<strong data-t="{tk}">{esc(h[dil][0])}</strong>'; par = f' <span data-t="{n}-p">{esc(h[dil][1])}</span>' if gov else ""
        gor = "".join(gorsel(g, n, M, K, gun, j) for j, g in enumerate(gorseller(h)))
        o_ = []; w = o_.append
        w(f'<article class="haber{" kucuk" if bo == "kisa" else ""}{"" if h["id"] in TEMEL else " pro"}{" ilkb" if h["id"] in gor_.values() else ""}" id="haber-{n}" lang="{dil}">')
        if bo == "kisa":
            w(f'<div class="tek"><p>{bas} ' + " ".join(f'<a href="{nit(u)}" target="_blank" rel="noopener noreferrer">{esc(t)}</a>' for t, u in K) + "</p></div>")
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
        w("</article>\n"); return "".join(o_)
    BL, tasi = bolumler(I)
    for bo in BL:
        LB = [h for h in L if tasi.get(yeri(h), yeri(h)) == bo]
        if not LB and not (bo == "teknoloji" and I.get("ai")): continue
        w(f'<section class="bolum b-{bo}">' + M.ic("s-" + bo, BL[bo], "h2") + f'<div class="yuzey{" filmler" if bo == "ekran" else ""}">\n')
        if bo == "ekran":           # solda hep film, sagda hep dizi; sayilar esit degilse karsi hucre bos kalir
            F, D_ = [h for h in LB if h.get("rozet") != "dizi"], [h for h in LB if h.get("rozet") == "dizi"]; O = []
            for i in range(max(len(F), len(D_))): O += [madde(X_[i]) if i < len(X_) else BOS for X_ in (F, D_)]
            w("".join(O))
        elif bo == "teknoloji":     # tek blok: en iyi uc model, AI haberleri, sonra teknoloji ve bilim
            en = max((x["puan"] for x in I.get("ai", [])), default=1)
            for i, x in enumerate(I.get("ai", [])):
                w(f'<div class="ai">{M.ic(f"ar{i}", x["rol"], "span", "rol")}<span class="model">{esc(x["model"])}</span><span class="olcek"><i style="--p:{x["puan"] / en:.3f}"></i><b>{x["puan"]}</b></span>{M.ic(f"am{i}", x["metin"], "span", "olcum")}</div>')
            w("".join(map(madde, LB)))
        else: w("".join(map(madde, LB)))
        w("</div></section>\n")
    w('</main>\n<footer class="altbilgi">' +
      M.ic("imza", (f"Mehmet Akif Ulutaş · {X} kaynaktan {Y} veriyle hazırlanmıştır.", f"Mehmet Akif Ulutaş · erstellt aus {X} Quellen und {Y} Datenpunkten.", f"Mehmet Akif Ulutaş · prepared from {X} sources and {Y} data points."), "p") +
      '</footer>\n</div>\n<dialog class="hakkinda" id="hakkinda" aria-labelledby="hakkinda-baslik"><div class="hk-ust"><h2 id="hakkinda-baslik" data-t="hk-baslik">' +
      esc(M.t["tr"]["hk-baslik"]) + '</h2><button type="button" class="hk-kapat" id="bilgi-kapat" aria-label="Kapat">×</button></div>' +
      '<p data-t="hk-1">' + esc(M.t["tr"]["hk-1"]) + '</p><p data-t="hk-2">' + esc(M.t["tr"]["hk-2"]) + '</p><p class="hk-not" data-t="hk-3">' + esc(M.t["tr"]["hk-3"]) + '</p></dialog>')
    s = open(sablon or os.path.join(KOK, "sablon", "sablon.html"), encoding="utf8").read()
    veri = json.dumps(dict(t=M.t, mix=M.mix), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    s = s.replace("<title>", f'<meta name="sayi" content="{gun}T{saat}">\n<title>', 1)
    for a, c in (("{{BASLIK}}", esc(M.t["tr"]["baslik"])), ("{{ICERIK}}", "".join(h_)), ("{{VERI}}", veri)): s = s.replace(a, c)
    return s


if __name__ == "__main__":
    I = json.load(open(sys.argv[1], encoding="utf8")); P = json.load(open(sys.argv[2], encoding="utf8")) if len(sys.argv) > 2 else {}
    print(uret(I, P))
