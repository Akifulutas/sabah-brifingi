"""Toplama: haber akislari, piyasa verisi, son 7/35 gunun ufku, sayfa metni saklama.
Komutlar brifing.py uzerinden calisir. Yalniz Python standart kitapligi kullanir.
"""
import re,html,json,gzip,sys,os,time,math,hashlib,calendar,subprocess,urllib.request as U,urllib.parse as Q
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor as T
from datetime import datetime as D,timedelta as H,timezone as Z,date
from email.utils import parsedate_to_datetime as P
from zoneinfo import ZoneInfo
REPO=os.environ.get("BRIFING_REPO","https://github.com/Akifulutas/the-daily-briefing")
OZ=0 if os.environ.get("OZETSIZ") else 160   # herkese acik veri dalina ozet yazilmaz
B=ZoneInfo("Europe/Berlin");NOW=D.now(Z.utc)
# masa  saat  tur  sahip  ad  adres
# tur: H haber, D devlet/kamu medyasi, U uzman yayin, K kurumun kendisi, I ilgi sinyali
# sahip: ayni yayin grubu tek kaynak sayilir (WDR + tagesschau = ARD)
F="""DE 24 D ARD Tagesschau https://www.tagesschau.de/index~rss2.xml
DE 24 D DLF DLF https://www.deutschlandfunk.de/nachrichten-100.rss
DE 24 D ZDF ZDFheute https://www.zdfheute.de/rss/zdf/nachrichten
DE 24 H Spiegel Spiegel https://www.spiegel.de/schlagzeilen/index.rss
DE 24 H Zeit Zeit https://newsfeed.zeit.de/index
DE 24 H FAZ FAZ https://www.faz.net/rss/aktuell/
DE 24 H SZ SZ https://rss.sueddeutsche.de/rss/Topthemen
DE 24 H taz taz https://taz.de/!p4608;rss/
DE 24 H Springer Welt https://www.welt.de/feeds/latest.rss
DE 24 H ntv ntv https://www.n-tv.de/rss
DE 48 U LTO LTO https://www.lto.de/rss/feed.xml
DE 48 U Netzpolitik Netzpolitik https://netzpolitik.org/feed/
DE 72 U Volksverpetzer Volksverpetzer https://www.volksverpetzer.de/feed/
DE 72 K Bundestag Bundestag-hib https://www.bundestag.de/static/appdata/includes/rss/hib.rss
DE 72 K Bundesrat Bundesrat https://www.bundesrat.de/SiteGlobals/Functions/RSSFeed/RSSGenerator_Announcement.xml
DE 72 K Bundesregierung Bundesregierung https://www.bundesregierung.de/service/rss/breg-de/1151244/feed.xml
DE 72 K BMAS BMAS https://www.bmas.de/SiteGlobals/Functions/RSSFeed/DE/RSSNewsfeed/RSSNewsfeed.xml
DE 48 K BGBl BGBl https://www.recht.bund.de/rss/feeds/rss_bgbl-1.xml
HAK 72 K Lebensmittelwarnung Lebensmittelwarnung https://www.lebensmittelwarnung.de/___LMW-Redaktion/RSSNewsfeed/Functions/RssFeeds/rssnewsfeed_Alle_DE.xml?nn=314268
HAK 72 U Test Stiftung-Warentest https://www.test.de/rss/alles/
HAK 72 K vzbv vzbv https://www.vzbv.de/rss.xml
HAK 72 U Produktwarnung Produktwarnung https://www.produktwarnung.eu/feed
HAK 24 U Caschy Caschys-Blog https://stadt-bremerhaven.de/feed/
NRW 24 D ARD WDR https://www1.wdr.de/uebersicht-100.feed
NRW 24 D ARD WDR-Rheinland https://www1.wdr.de/nachrichten/rheinland/uebersicht-rheinland-100.feed
NRW 48 D ARD WDR-Landespolitik https://www1.wdr.de/nachrichten/landespolitik/uebersicht-landespolitik-100.feed
NRW 24 D ARD Tagesschau-NRW https://www.tagesschau.de/inland/regional/nordrheinwestfalen/index~rss2.xml
NRW 24 H Aachener-Zeitung Aachener-Zeitung https://www.aachener-zeitung.de/rss
NRW 24 H KSTA KSTA https://feed.ksta.de/feed/rss/region/index.rss
NRW 24 H RheinischePost RP https://rp-online.de/nrw/feed.rss
NRW 24 H GA General-Anzeiger https://ga.de/feed.rss
DUNYA 24 D BBC BBC https://feeds.bbci.co.uk/news/world/rss.xml
DUNYA 24 H Guardian Guardian https://www.theguardian.com/world/rss
DUNYA 24 H NYT NYT https://rss.nytimes.com/services/xml/rss/nyt/World.xml
DUNYA 24 D NPR NPR https://feeds.npr.org/1004/rss.xml
DUNYA 24 D AlJazeera AlJazeera https://www.aljazeera.com/xml/rss/all.xml
DUNYA 24 D France24 France24 https://www.france24.com/en/rss
DUNYA 24 D DW DW https://rss.dw.com/rdf/rss-en-all
DUNYA 24 H SCMP SCMP https://www.scmp.com/rss/91/feed
DUNYA 24 H JapanTimes JapanTimes https://www.japantimes.co.jp/feed/
DUNYA 24 H KyivIndependent KyivIndependent https://kyivindependent.com/news-archive/rss/
DUNYA 48 H Euractiv Euractiv https://www.euractiv.com/feed/
DUNYA 48 H EUobserver EUobserver https://euobserver.com/feed
DUNYA 48 H Politico PoliticoEU https://www.politico.eu/feed/
DUNYA 72 K EU EU-Komisyon https://ec.europa.eu/commission/presscorner/api/rss?language=en
DUNYA 72 K UN UN-News https://news.un.org/feed/subscribe/en/news/all/rss.xml
DUNYA 48 K GDACS GDACS https://www.gdacs.org/xml/rss.xml
TR 24 D AA AA https://www.aa.com.tr/tr/rss/default?cat=guncel
TR 24 D AA AA-Ekonomi https://www.aa.com.tr/tr/rss/default?cat=ekonomi
TR 24 D AA AA-Dunya https://www.aa.com.tr/tr/rss/default?cat=dunya
TR 24 D TRT TRT-Haber https://www.trthaber.com/sondakika.rss
TR 24 H NTV NTV https://www.ntv.com.tr/gundem.rss
TR 24 H Haberturk Haberturk https://www.haberturk.com/rss
TR 24 H Cumhuriyet Cumhuriyet https://www.cumhuriyet.com.tr/rss/son_dakika.xml
TR 24 H Sozcu Sozcu https://www.sozcu.com.tr/feeds-rss-category-sozcu
TR 24 H Evrensel Evrensel https://www.evrensel.net/rss/haber.xml
TR 24 H Diken Diken https://www.diken.com.tr/feed/
TR 24 H Medyascope Medyascope https://medyascope.tv/feed/
TR 24 D DW DW-TR https://rss.dw.com/xml/rss-tur-all
TR 24 D BBC BBC-TR https://feeds.bbci.co.uk/turkce/rss.xml
TR 24 H Euronews Euronews-TR https://tr.euronews.com/rss
TR 24 H BloombergHT BloombergHT https://www.bloomberght.com/rss
TR 24 H Ekonomim Ekonomim https://www.ekonomim.com/rss
TR 24 H Dunya Dunya-Gzt https://www.dunya.com/rss
TR 72 U Teyit Teyit https://teyit.org/feed
TR 36 K ResmiGazete ResmiGazete @rg https://www.resmigazete.gov.tr/
EKO 24 D ARD Tagesschau-Wirtschaft https://www.tagesschau.de/wirtschaft/index~rss2.xml
EKO 24 H Handelsblatt Handelsblatt https://www.handelsblatt.com/contentexport/feed/top-themen
EKO 24 H Handelsblatt WiWo https://www.wiwo.de/contentexport/feed/rss/schlagzeilen
EKO 24 H Bloomberg Bloomberg https://feeds.bloomberg.com/markets/news.rss
EKO 24 H FT FT https://www.ft.com/rss/home
EKO 72 K ECB ECB https://www.ecb.europa.eu/rss/press.html
EKO 72 K Fed Fed https://www.federalreserve.gov/feeds/press_all.xml
EKO 72 K SEC SEC https://www.sec.gov/news/pressreleases.rss
EKO 72 K Bundesbank Bundesbank https://www.bundesbank.de/service/rss/de/633286/feed.rss
EKO 72 K BaFin BaFin https://www.bafin.de/DE/service/rss/_function/RSS_Presse.xml?nn=150166
EKO 72 K TCMB TCMB-Duyuru https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Bottom+Menu/Diger/RSS/Basin+Duyurulari
EKO 72 K Destatis Destatis https://www.destatis.de/SiteGlobals/Functions/RSSFeed/DE/RSSNewsfeed/Aktuell.xml
EKO 72 K ifo ifo https://www.ifo.de/rss.xml
TEK 24 U Techmeme Techmeme https://www.techmeme.com/feed.xml
TEK 24 U heise heise https://www.heise.de/rss/heise-atom.xml
TEK 24 U Golem Golem https://rss.golem.de/rss.php?feed=RSS2.0
TEK 24 U CondeNast Ars https://feeds.arstechnica.com/arstechnica/index
TEK 24 U Verge TheVerge https://www.theverge.com/rss/index.xml
TEK 24 U CondeNast Wired https://www.wired.com/feed/rss
TEK 24 U ZiffDavis CNET https://www.cnet.com/rss/news/
TEK 24 U ZiffDavis ZDNET https://www.zdnet.com/news/rss.xml
TEK 24 U Engadget Engadget https://www.engadget.com/rss.xml
TEK 48 U MITTR MIT-TechReview https://www.technologyreview.com/feed/
TEK 24 U Future TomsHardware https://www.tomshardware.com/feeds/all
TEK 48 U BleepingComputer BleepingComputer https://www.bleepingcomputer.com/feed/
TEK 48 U Phoronix Phoronix https://www.phoronix.com/rss.php
TEK 48 U TNW TheNextWeb https://thenextweb.com/feed
TEK 168 U selfhst Selfhst https://selfh.st/rss/
TEK 24 U TechCrunch TechCrunch https://techcrunch.com/feed/
TEK 48 U Register TheRegister https://www.theregister.com/headlines.atom
TEK 48 U 404media 404media https://www.404media.co/rss/
TEK 24 U 9to5 9to5Mac https://9to5mac.com/feed/
TEK 24 U MacRumors MacRumors https://feeds.macrumors.com/MacRumors-All
TEK 72 K Apple AppleNewsroom https://www.apple.com/newsroom/rss-feed.rss
TEK 72 K Apple AppleSurum https://developer.apple.com/news/releases/rss/releases.rss
TEK 72 K Apple AppleDeveloper https://developer.apple.com/news/rss/news.rss
TEK 48 K GitHub GitHubChangelog https://github.blog/changelog/feed/
TEK 24 U Electrek Electrek https://electrek.co/feed/
TEK 72 U SpaceNews SpaceNews https://spacenews.com/feed/
TEK 48 U Webrazzi Webrazzi https://webrazzi.com/feed/
AI 72 K OpenAI OpenAI https://openai.com/news/rss.xml
AI 72 K Anthropic Anthropic @sitemap https://www.anthropic.com/sitemap.xml
AI 72 K Google GoogleAI https://blog.google/technology/ai/rss/
AI 72 K Google DeepMind https://deepmind.google/blog/rss.xml
AI 72 K Mistral Mistral https://mistral.ai/rss.xml
AI 72 K HuggingFace HuggingFace https://huggingface.co/blog/feed.xml
AI 72 K Anthropic ClaudeCode-Surum https://github.com/anthropics/claude-code/releases.atom
AI 72 K OpenAI Codex-Surum https://github.com/openai/codex/releases.atom
AI 72 K Google GeminiCLI-Surum https://github.com/google-gemini/gemini-cli/releases.atom
AI 48 U Decoder TheDecoder https://the-decoder.com/feed/
AI 72 U Willison SimonWillison https://simonwillison.net/atom/everything/
AI 96 U HFpapers HF-Makaleler @hfpaper https://huggingface.co/api/daily_papers
MUH 48 U Hackaday Hackaday https://hackaday.com/blog/feed/
MUH 72 U CNX CNX-Software https://www.cnx-software.com/feed/
MUH 72 U EETimes EETimes https://www.eetimes.com/feed/
MUH 72 U SemiEng SemiEngineering https://semiengineering.com/feed/
MUH 48 U pvmag pv-magazine https://www.pv-magazine.de/feed/
MUH 168 K RISCV RISC-V https://riscv.org/feed/
MUH 336 K KiCad KiCad https://www.kicad.org/blog/index.xml
MIM 48 U ArchDaily ArchDaily https://www.archdaily.com/feed/rss
MIM 48 U Dezeen Dezeen https://www.dezeen.com/feed/
MIM 72 U Arkitera Arkitera https://www.arkitera.com/feed/
BILIM 72 U IEEE IEEE https://spectrum.ieee.org/feeds/feed.rss
BILIM 72 K ESA ESA https://www.esa.int/rssfeed/TopNews
BILIM 72 K NASA NASA https://www.nasa.gov/feed/
BILIM 72 K Nature Nature https://www.nature.com/nature.rss
BILIM 48 U PhysOrg PhysOrg https://phys.org/rss-feed/
BILIM 48 U Spektrum Spektrum https://www.spektrum.de/alias/rss/spektrum-de-rss-feed/996406
BILIM 72 K idw idw https://idw-online.de/de/pressreleasesrss
GUV 72 K BSI BSI https://www.bsi.bund.de/SiteGlobals/Functions/RSSFeed/RSSNewsfeed/RSSNewsfeed_CSW.xml
GUV 96 K CISA CISA-KEV @kev https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
GUV 48 U Bleeping BleepingComputer https://www.bleepingcomputer.com/feed/
GUV 48 U heise heise-Security https://www.heise.de/security/feed.xml
FILM 48 U Filmstarts Filmstarts https://www.filmstarts.de/rss/nachrichten.xml
FILM 96 U epdFilm epd-Film https://www.epd-film.de/rss.xml
GIT 48 I GitHub GitHub-Trending @trend https://github.com/trending?since=daily
GIT 48 I HuggingFace HF-Modeller @hfmodel https://huggingface.co/api/models?sort=trendingScore&limit=15
ILGI 36 I HN HackerNews https://hnrss.org/frontpage?points=150
ILGI 36 I Lobsters Lobsters https://lobste.rs/rss
ILGI 24 I Reuters Reuters-Basliklari https://news.google.com/rss/search?q=site:reuters.com+when:1d&hl=en-US&gl=US&ceid=US:en
ILGI 24 I Trends TrendsDE https://trends.google.com/trending/rss?geo=DE
ILGI 24 I Trends TrendsTR https://trends.google.com/trending/rss?geo=TR
ILGI 24 I Trends TrendsUS https://trends.google.com/trending/rss?geo=US
ILGI 24 I GoogleNews GNews-DE https://news.google.com/rss?hl=de&gl=DE&ceid=DE:de
ILGI 24 I GoogleNews GNews-TR https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr
ILGI 24 I GoogleNews GNews-US https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"""
UA={"User-Agent":"Mozilla/5.0 (kisisel RSS okuyucu)"}
def get(u,t=20,d=None,h={}):
    u=Q.quote(u,safe=":/?&=%#+,;@!()*'~$[]|");r=U.urlopen(U.Request(u,data=d,headers={**UA,**h}),timeout=t);b=r.read();b=gzip.decompress(b) if b[:2]==b"\x1f\x8b" else b
    m=re.search(rb"(?:encoding|charset)=[\"']?([\w-]+)",b[:3000]);k=(m[1].decode() if m else None) or r.headers.get_content_charset() or "utf8"
    for c in (k,"utf8","cp1254"):
        try:return b.decode(c)
        except (LookupError,UnicodeDecodeError):pass
    return b.decode("utf8","replace")
def duz(s):return " ".join(html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",s,flags=re.S)).split())
def tag(b,*n):
    for x in n:
        m=re.search(rf"<{x}(?:\s[^>]*)?>(.*?)</{x}>",b,re.S)
        if m:
            t=duz(html.unescape(re.sub(r"<!\[CDATA\[|\]\]>","",m[1])))
            if t:return t
    return ""
AY=dict(zip("Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara".split(),"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()))
def when(s):
    for a,b in AY.items():s=s.replace(f" {a} ",f" {b} ")
    for f in (P,lambda x:D.fromisoformat(x.strip().replace("Z","+00:00"))):
        try:
            d=f(s);return d if d.tzinfo else d.replace(tzinfo=B)
        except Exception:pass
def temiz(k):return re.sub(r"[?&](utm_|at_|wt_|xtor|maca|cmp|traffic_source|ref=)[^#]*","",html.unescape(k).split("#")[0]).strip()
# RSS olmayan kaynaklar -> (tarih, baslik, url, ozet)
def rg(b):
    d=D.now(B).replace(hour=0,minute=0,second=0,microsecond=0);m=re.search(r"(\d{1,2}) (\w+) (\d{4}) Tarihli ve (\d+) Sayılı",duz(b))
    if m and int(m[1])!=d.day:d-=H(1)
    for u,t in re.findall(r'<a[^>]+href="([^"]*eskiler[^"]*)"[^>]*>(.*?)</a>',b,re.S):
        t=duz(t).strip("–— ")
        if len(t)>25 and "İlân" not in t[:40]:yield d,t[:300],Q.urljoin("https://www.resmigazete.gov.tr/",u),"Sayı "+(m[4] if m else "?")
def sitemap(b):
    for u,t in re.findall(r"<loc>([^<]*/(?:news|engineering|research)/[^<]+)</loc>\s*<lastmod>([^<]*)",b):
        yield when(t),u.rsplit("/",1)[1].replace("-"," ")+" (tarih = son degisiklik, sayfadan dogrula)",u,""
def kev(b):
    for v in json.loads(b)["vulnerabilities"]:
        yield when(v["dateAdded"]),f"{v['cveID']} {v['vendorProject']} {v['product']}: aktif istismar","https://nvd.nist.gov/vuln/detail/"+v["cveID"],v["shortDescription"]
def hfpaper(b):
    for x in json.loads(b):
        p=x["paper"]
        if p.get("upvotes",0)>=20:yield when(x["publishedAt"]),f"[{p['upvotes']} oy] {p['title']}","https://huggingface.co/papers/"+p["id"],p.get("summary","")
def hfmodel(b):
    for x in json.loads(b):yield NOW,f"{x['id']} ({x.get('likes',0)} begeni)","https://huggingface.co/"+x["id"],x.get("pipeline_tag") or ""
def trend(b):
    for a in re.findall(r"<article.*?</article>",b,re.S):
        m=re.search(r'<h2.*?href="/([^"/]+/[^"/]+)"',a,re.S);s=re.search(r"([\d,]+) stars today",a);p=re.search(r"<p[^>]*>(.*?)</p>",a,re.S);l=re.search(r'programmingLanguage">([^<]+)',a)
        if m:yield NOW,f"{m[1]} [{l[1] if l else '-'}] +{s[1] if s else '?'} yildiz bugun","https://github.com/"+m[1],duz(p[1]) if p else ""
def rss(b):
    for x in re.findall(r"<(?:item|entry)[ >].*?</(?:item|entry)>",b,re.S):
        k=tag(x,"link") or (re.search(r'<link[^>]*rel="alternate"[^>]*href="([^"]+)|<link[^>]*href="([^"]+)',x) or [0,"",""])
        if not isinstance(k,str):k=k[1] or k[2]
        t=tag(x,"title");s=tag(x,"description","summary");v=tag(x,"ht:approx_traffic")
        yield when(tag(x,"pubDate","published","updated","dc:date")),t+(f" [{v} arama]" if v else ""),k,"" if s==t else s
COP=re.compile(r"Wordle|NYT (?:Mini|Connections|Strands|Pips)|\bdeals?\b|promo code|coupon|discount code|Save (?:up to )?\$?\d+|\d+% off|lowest price|Gutschein|Tagesangebot|Best .{0,40}(?:Gifts|Phone Plans|Mattress)",re.I)   # alisveris ve bulmaca
def feed(l):
    p=l.split();desk,h,tur,sahip,n=p[:5];f=globals()[p[5][1:]] if p[5][0]=="@" else rss;u=p[-1]
    err="AKIS BOS";it=[]
    for i in (1,2):
        try:it=list(f(get(u)))
        except Exception as e:
            err="ERISILEMEDI "+str(e)[:45]
            if "HTTP Error 4" in str(e):break
            time.sleep(1)
        if it:break
    o=[(d,desk,n,sahip,tur,t,temiz(k),s[:OZ]) for d,t,k,s in it if d and t and NOW-H(hours=int(h))<=d<=NOW+H(hours=1) and not(tur=="U" and COP.search(t))]
    ds=[d for d,*_ in it if d]
    uzun=[(d,desk,n,sahip,tur,t,temiz(k),"") for d,t,k,s in it if d and t and tur=="K" and desk in("EKO","DE") and NOW-H(days=35)<=d<NOW-H(hours=int(h))]
    return dict(uzun=uzun,n=n,desk=desk,h=int(h),tur=tur,err="" if it else err,top=len(it),nd=len(it)-len(ds),yeni=max(ds,default=None),dolu=bool(ds) and len(o)==len(it) and f is rss,o=o)
# Ayni olayi farkli dil/yazimda gruplama
DUR=set("der die das und ist ein eine von mit den dem des fur auf nach bei uber wird sind nicht auch mehr als wie the and for with from that this after over says new will has have are was its into about bir ile icin olan oldu daha gibi kadar sonra yeni son dakika haber haberleri video live liveblog ticker news aralik dezember december".split())
def kok(t):
    t=t.lower().replace("ı","i").replace("ß","ss").translate(str.maketrans("äöüâîûçğşéèáóíñ","aouaiucgseeaoin")).replace("i̇","i")
    return {w[:6] for w in re.findall(r"[a-zа-я0-9]{3,}",t) if w not in DUR}
def grupla(R):
    K=[kok(r[5]) for r in R];n=len(R);df=Counter(w for k in K for w in k)
    W=lambda w:math.log(1+n/df[w]);N=[math.sqrt(sum(W(w)**2 for w in k)) or 1 for k in K]
    G=[];ix=defaultdict(set)
    for i in sorted(range(n),key=lambda i:R[i][0]):
        aday=Counter()
        for w in K[i]:
            if df[w]<80:
                for g in ix[w]:aday[g]+=1
        en,eg=0,None
        for g,c in aday.items():
            if c<2:continue
            b=[sum(W(w)**2 for w in K[i]&K[j])/(N[i]*N[j]) for j in G[g][:12]]
            s=.6*max(b)+.4*sum(b)/len(b)
            if s>en:en,eg=s,g
        if en<.34:eg=len(G);G.append([])
        G[eg].append(i)
        for w in K[i]:ix[w].add(eg)
    return G
def arsivle(R):
    # Onceki toplamalardan gelen kayitlar: haber 72 saat, kurum karari 35 gun; yalniz baslik + adres
    A=[]
    if os.path.exists("arsiv.tsv"):
        for l in open("arsiv.tsv",encoding="utf8"):
            p=l.rstrip("\n").split("\t")
            if len(p)==7 and when(p[0]) and when(p[0])>NOW-(H(days=35) if p[4]=="K" and p[1] in("EKO","DE") else H(hours=72)):A.append((when(p[0]),*p[1:],""))
    S={}
    for r in A+R:S[(r[6] or r[5]) if r[1]!="ILGI" else r[5]]=r
    with open("arsiv.tsv","w",encoding="utf8") as f:
        for r in sorted(S.values(),key=lambda r:r[0]):
            if r[1] not in("ILGI","GIT"):f.write("\t".join((r[0].isoformat(),*r[1:7]))+"\n")
    return list(S.values())
def topla():
    with T(16) as e:S=list(e.map(feed,F.splitlines()))
    R=arsivle([r for s in S for r in s["o"]+s["uzun"]]);KUR=[r for r in R if r[4]=="K" and r[1] in("EKO","DE")];sure={s["n"]:s["h"] for s in S}
    R=[r for r in R if r[0]>=NOW-H(hours=sure.get(r[2],24))]
    R.sort(key=lambda r:(r[1],r[2],-r[0].timestamp()));no={id(r):i for i,r in enumerate(R,1)}
    ts=lambda r:r[0].astimezone(B).strftime("%d.%m %H:%M").replace(" 00:00"," --:--")
    with open("adaylar.tsv","w",encoding="utf8") as f:
        for r in R:f.write("\t".join((str(no[id(r)]),r[1],r[2],r[3],r[4],ts(r),r[5],r[6],r[7]))+"\n")
    haber=[r for r in R if r[1] not in("GIT",) and not r[2].startswith("Trends")]
    G=[[haber[i] for i in g] for g in grupla(haber)]
    def yay(g):return {r[3] for r in g if r[4] in"HDU"}
    G=[(g,yay(g),{r[2] for r in g if r[4]=="I"},{r[3] for r in g if r[4]=="K"}) for g in G];G=[x for x in G if len(x[1])+len(x[3])>=2 or (x[2] and x[1])]
    G.sort(key=lambda x:(-len(x[1])-.5*len(x[2]),-max(r[0] for r in x[0]).timestamp()));icinde={id(r) for x in G for r in x[0]}
    with open("olaylar.txt","w",encoding="utf8") as f:
        f.write("# yayin = bagimsiz yayin grubu sayisi; ilgi = HN / Google News manseti; kurum = resmi kaynak\n")
        for g,y,i,k in G[:160]:
            bas=max(g,key=lambda r:(r[4] in"HD",r[0]))
            f.write(f"[{len(y)} yayin{', ilgi '+'+'.join(sorted(i)) if i else ''}{', kurum '+'+'.join(sorted(k)) if k else ''}] {ts(bas)} {bas[5][:150]}\n    {', '.join(f'{r[2]}:{no[id(r)]}' for r in sorted(g,key=lambda r:-r[0].timestamp())[:9])}\n")
    json.dump([dict(masa=Counter(r[1] for r in g if r[1]!="ILGI").most_common(1)[0][0] if any(r[1]!="ILGI" for r in g) else "",ad=max(g,key=lambda r:(r[4] in"HD",r[0]))[2],adres=max(g,key=lambda r:(r[4] in"HD",r[0]))[6],zaman=str(max(r[0] for r in g).astimezone(B))[:16],yayin=len(y),kurum=len(k),ilgi=len(i),baslik=max(g,key=lambda r:(r[4] in"HD",r[0]))[5][:180],basliklar=[r[5][:140] for r in g[:12]],url=[r[6] for r in g if r[1]!="ILGI"]) for g,y,i,k in G[:160]],open("olaylar.json","w",encoding="utf8"),ensure_ascii=False)
    gunluk(G);ufuk(KUR)
    with open("basliklar.txt","w",encoding="utf8") as f:
        f.write("# olaylar.txt icinde olmayan tekil basliklar; sinir asilirsa kalani adaylar.tsv dosyasinda\n");grp=defaultdict(list)
        for r in R:
            if id(r) not in icinde:grp[(r[1],r[2],r[4])].append(r)
        for (a,b,c),L in grp.items():
            s=40 if c in"KI" else 14 if a in("DE","TR","DUNYA","NRW") else 18;f.write(f"## {a} {b}\n")
            for r in L[:s]:f.write(f"{no[id(r)]} {ts(r)} {r[5][:130]}\n")
            if len(L)>s:f.write(f"... +{len(L)-s}\n")
    print("AKIS DURUMU (yalniz sorunlular)");eks=defaultdict(list);iyi=Counter()
    for s in S:
        eski=min((r[0] for r in R if r[2]==s["n"]),default=None);kap=(NOW-eski).total_seconds()/3600 if eski else 0;yas=(NOW-s["yeni"]).total_seconds()/3600 if s["yeni"] else None
        m=s["err"] or ("TARIH YOK" if s["nd"]==s["top"] else f"KESIK: yalniz son {kap:.0f} saat ({s['top']} kayit)" if s["dolu"] and kap<min(s["h"],24)*.8 else f"HABER YOK: son kayit {yas:.0f} sa once" if s["tur"] in"HD" and not s["o"] else "")
        if m:print("  ",s["desk"],s["n"],"|",m);eks[s["desk"]].append(s["n"])
        else:iyi[s["desk"]]+=1
    print("MASA | saglam akis | sorunlu | bagimsiz yayin grubu")
    for d in dict.fromkeys(s["desk"] for s in S):print("  ",d,"|",iyi[d],"|",len(eks[d]),"|",len({r[3] for r in R if r[1]==d}),"" if iyi[d] else "  << BU MASAYI ELLE TAMAMLA")
    print(f"TOPLAM {len(R)} aday, {len(G)} coklu olay -> once olaylar.txt, sonra basliklar.txt, sonra hafta_ay.txt; URL ve ozet adaylar.tsv icinde")
# AI lab panosu: her buyuk lab'in kendi sayfasindaki son duyurulari ve yeni model kayitlari
LABLAR="""OpenAI rss https://openai.com/news/rss.xml
Anthropic sitemap https://www.anthropic.com/sitemap.xml
Google rss https://deepmind.google/blog/rss.xml
Google rss https://blog.google/products/gemini/rss/
Google rss https://blog.google/technology/ai/rss/
Meta rss:AI|Llama|Muse|model https://about.fb.com/news/feed/
Meta sayfa https://ai.meta.com/blog/
xAI xai https://x.ai/news
xAI xaisurum https://docs.x.ai/release-notes
Mistral rss https://mistral.ai/rss.xml
DeepSeek deepseek https://api-docs.deepseek.com/updates
Microsoft rss:Copilot|MAI|Foundry|GPT|agent https://azure.microsoft.com/en-us/blog/feed/
Microsoft rss https://blogs.microsoft.com/feed/
Microsoft hf microsoft
NVIDIA rss https://nvidianews.nvidia.com/releases.xml
NVIDIA rss:Nemotron|Omniverse|Model|Agent|Open|AI https://blogs.nvidia.com/feed/
NVIDIA hf nvidia
Amazon rss:Nova|Bedrock|Kiro|Trainium|AgentCore https://aws.amazon.com/about-aws/whats-new/recent/feed/
Amazon rss https://www.amazon.science/index.rss
Apple rss https://machinelearning.apple.com/rss.xml
DeepSeek hf deepseek-ai
Qwen hf Qwen
Kimi hf moonshotai
Z.ai hf zai-org
MiniMax hf MiniMaxAI
Tencent hf tencent
ByteDance hf ByteDance-Seed
Mistral hf mistralai
Cohere hf CohereLabs"""
AYK3="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def lab_oku(l):
    ad,tur,u=l.split(" ",2);tur,_,suz=tur.partition(":");O=[]
    try:
        if tur=="hf":
            for x in json.loads(get(f"https://huggingface.co/api/models?author={u}&sort=createdAt&direction=-1&limit=20&full=true")):
                n=x["id"].split("/")[1]
                if x["id"].startswith(u+"/") and not re.search(r"GGUF|FP8|INT\d|BF16|NVFP4|AWQ|GPTQ|\dbit|-PE$|DSpine|dspark|vllm|MLX",n,re.I) and x.get("likes",0)>=100:O.append((when(x["createdAt"]),"Yeni model: "+n,"https://huggingface.co/"+x["id"],"model"))
        else:
            b=get(u,25)
            if tur=="sitemap":        # sitemap yalniz son degisikligi verir: gercek baslik ve yayin tarihi sayfadan okunur
                def ac(q):
                    try:
                        y=get(q[2],15);t=re.search(r"(?s)<h1[^>]*>(.*?)</h1>",y);g=re.search(r'article:published_time" content="([^"]+)',y);return (when(g[1]) or q[0],duz(t[1]) if t else q[1],q[2],"duyuru") if g else None
                    except Exception:return None
                with T(6) as e:O=[x for x in e.map(ac,sorted(((z,t.split(" (tarih =")[0],k) for z,t,k,_ in sitemap(b) if z),reverse=True)[:24]) if x]
            elif tur=="rss":O=[(z,t.split(" (tarih =")[0],k,"duyuru") for z,t,k,_ in rss(b) if z and (not suz or re.search(rf"\b(?:{suz})",t))]
            elif tur=="xai":          # sayfada tarih, basliktan ve baglantidan once gelir
                for m in re.finditer(r'(?s)href="(/news/[^"#?]+)"(.*?)</a>',b):
                    t=duz(m[2]).replace("Read post : ","").lstrip("> ");ic=re.match(r"(?:\w+ )?([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d) (.+)",t);t=ic[4] if ic else t
                    z=[ic.groups()[:3]] if ic else re.findall(r"\b([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d)",duz(b[max(0,m.start()-4000):m.start()]))
                    if t and z and z[-1][0] in AYK3:O.append((D(int(z[-1][2]),AYK3.index(z[-1][0])+1,int(z[-1][1]),12,tzinfo=Z.utc),t[:120],Q.urljoin(u,m[1]),"duyuru"))
            elif tur=="xaisurum":     # API surum notlari: "December 14" + baslik
                z=None;yil=NOW.year;son=12          # yeniden eskiye; ay buyurse bir onceki yildir
                for m in re.finditer(r'(?s)>((?:%s)[a-z]*) (\d{1,2})<|<h3 id="([^"]+)"[^>]*>(.*?)</h3>'%"|".join(AYK3),b):
                    if m[1]:a=AYK3.index(m[1][:3])+1;yil-=a>son;son=a;z=D(yil,a,int(m[2]),12,tzinfo=Z.utc)
                    elif z:O.append((z,"API: "+duz(m[4]),u+"#"+m[3],"duyuru"))
            elif tur=="deepseek":
                for m in re.finditer(r"Date: (20\d\d-\d\d-\d\d)[^A-Za-z]*(.{8,90}?)(?: \u200b| Change|$)",duz(b)):O.append((when(m[1]),m[2].strip(),u,"duyuru"))
            else:
                gor=set()
                for m in re.finditer(r'href="((?:https://ai\.meta\.com/blog|https://x\.ai/news|/news)/([^"/?#]+))[^"]*"',b):
                    if m[2] in gor or len(gor)>12:continue
                    gor.add(m[2]);y=duz(b[max(0,m.start()-1500):m.start()+2600]);z=[(abs(q.start()-y.find(m[2])),q) for q in re.finditer(r"\b([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d)",y)]
                    ic=[duz(q) for q in re.findall(rf'(?s)<a [^>]*{re.escape(m[2])}[^>]*>(.*?)</a>',b)];t=max((q for q in ic if q!="FEATURED"),key=len,default="");t=re.sub(r"^Read post : ","",t) or m[2].replace("-"," ")
                    if z and z[0][1][1] in AYK3:
                        q=z[0][1];O.append((D(int(q[3]),AYK3.index(q[1])+1,int(q[2]),12,tzinfo=Z.utc),t[:120],Q.urljoin(u,m[1]),"duyuru"))
        return ad,O,""
    except Exception as e:return ad,[],str(e)[:50]
def lablar():
    G={};X={}
    with T(8) as e:
        for ad,O,h in e.map(lab_oku,LABLAR.splitlines()):
            G.setdefault(ad,[]).extend(O)
            if h:X.setdefault(ad,[]).append(h)
    R=[]
    for ad,O in G.items():
        g=set();n=0
        for z,t,k,tur in sorted(O,key=lambda x:x[0],reverse=True):
            if k in g and tur!="duyuru" or t.lower() in g or n>=(8 if z>NOW-H7 else 3) or z<NOW-H(days=60) and n:continue
            g|={k,t.lower()};n+=1;R.append(dict(lab=ad,tarih=str(z.astimezone(B).date()),baslik=temiz_b(t),url=k,tur=tur,yeni=z>NOW-H(hours=26)))
    json.dump(R,open("ai_lablar.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    with open("ai_lablar.txt","w",encoding="utf8") as f:
        print("# Her lab'in kendi sayfasindaki son duyurular. YENI = son 26 saat: hepsi sayida yer almali veya 'disarida' yazilmali.",file=f)
        for ad in G:
            L=[r for r in R if r["lab"]==ad];print("##",ad,"" if L and L[0]["tarih"]>=str((NOW-H(days=10)).date()) else "<< 10 gundur resmi kayit yok: arama araciyla elle bak",*(f"[erisim: {h}]" for h in X.get(ad,[])),file=f)
            for r in L:print(r["tarih"],"YENI" if r["yeni"] else "    ",r["baslik"],"|",r["url"],file=f)
    print(f"AI LABLAR ai_lablar.txt: {len(G)} lab, {sum(r['yeni'] for r in R)} yeni duyuru",("| erisilemeyen: "+", ".join(X)) if X else "")
def hn():
    """Hacker News: son 36 saatin en cok oy alan 40 basligi, puan ve yorum sayisiyla -> hn.json, hn.txt"""
    try:
        u="https://hn.algolia.com/api/v1/search";z=int((NOW-H(hours=36)).timestamp());X={}
        for q in("?tags=front_page&hitsPerPage=60",f"?tags=story&hitsPerPage=60&numericFilters=points%3E100,created_at_i%3E{z}"):
            for h in json.loads(get(u+q,25))["hits"]:
                if h.get("title") and h["created_at_i"]>z-86400 and (h.get("points") or 0)>=60:X[h["objectID"]]=h
        R=[];g=[]
        for h in sorted(X.values(),key=lambda h:-(h["points"]+.5*(h.get("num_comments") or 0))):
            k=kok(h["title"]);n=next((r for r,x in zip(R,g) if len(k&x)>=max(2,.5*min(len(k),len(x)))),None)       # ayni olayin ikinci basligi: tek satir
            if n:n["benzer"].append(h.get("url") or "");continue
            t="https://news.ycombinator.com/item?id="+h["objectID"];g.append(k);R.append(dict(id=h["objectID"],baslik=temiz_b(h["title"]),url=h.get("url") or t,konusma=t,puan=h["points"],yorum=h.get("num_comments") or 0,tarih=str(D.fromtimestamp(h["created_at_i"],B))[:16],benzer=[]))
        R=R[:40];json.dump(R,open("hn.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
        with open("hn.txt","w",encoding="utf8") as f:
            print("# Hacker News, son 36 saat. Baslik HN kullanicisinindir; haber yazacaksan bagli sayfayi ac ve dogrula, konusma sayfasi kanit degildir.",file=f)
            for r in R:print(f"{r['puan']} puan {r['yorum']} yorum | {r['tarih'][5:]} | {r['baslik']} | {r['url']} | id {r['id']}",file=f)
        print(f"HACKER NEWS hn.txt: {len(R)} baslik, en cok {R[0]['puan']} puan" if R else "HACKER NEWS: kayit yok")
    except Exception as e:print("HACKER NEWS | VERI YOK |",str(e)[:60])
H7=H(days=7)
# GitHub Trending (Today): ajan sayfayi yeniden acmasin diye ad, aciklama, yildiz hazir gelir
def git_trend():
    try:b=get("https://github.com/trending?since=daily",25);b=b if isinstance(b,str) else b.decode("utf8","ignore")
    except Exception as e:print("GitHub Trending alinamadi, onceki liste kalir:",str(e)[:60]);return
    R=[];n=lambda s:int(re.sub(r"\D","",s) or 0)
    for a in re.findall(r"<article.*?</article>",b,re.S):
        m=re.search(r'<h2.*?href="/([^"/]+/[^"/]+)"',a,re.S);s=re.search(r"([\d,]+) stars today",a);p=re.search(r"<p[^>]*>(.*?)</p>",a,re.S);l=re.search(r'programmingLanguage">([^<]+)',a);y=re.search(r'href="/[^"]+/stargazers"[^>]*>(.*?)</a>',a,re.S)
        if m and s and y:R.append(dict(repo=m[1],dil=l[1] if l else "",yildiz=n(duz(y[1])),bugun=n(s[1]),konu=re.sub(r"^(?:Sponsor )?(?:Star )?\S+ / \S+ ","",duz(p[1])) if p else "",url="https://github.com/"+m[1]))
    if len(R)<5:print("GitHub Trending bicimi degismis olabilir:",len(R),"depo");return
    json.dump(R,open("github.json","w",encoding="utf8"),ensure_ascii=False,indent=0);print(f"GITHUB github.json: {len(R)} depo")
# JustWatch Almanya: en cok izlenen film ve diziler, IMDb puani ve nerede izlendigi
JWQ="""query P($f:TitleFilter){popularTitles(country:DE,first:70,filter:$f){edges{node{content(country:DE,language:"de"){title originalReleaseYear fullPath shortDescription genres{translation(language:"de")} scoring{imdbScore imdbVotes}} offers(country:DE,platform:WEB){monetizationType package{clearName}}}}}}"""
ONCE=("Kino","Netflix","Prime Video","Disney+","Apple TV","ARD","ZDF","HBO Max","Paramount+","WOW","RTL+","Joyn","Magenta","Crunchyroll","MUBI")
def vizyon():
    O={}
    for ad,t in (("film","MOVIE"),("dizi","SHOW")):
        try:d=json.loads(get("https://apis.justwatch.com/graphql",25,json.dumps(dict(query=JWQ,variables=dict(f=dict(objectTypes=[t])))).encode(),{"Content-Type":"application/json"}))
        except Exception as e:print("JustWatch alinamadi, onceki liste kalir:",str(e)[:60]);return
        L=[]
        for x in ((d.get("data") or {}).get("popularTitles") or {}).get("edges",[]):
            c=x["node"]["content"];s=c.get("scoring") or {};yer=[]
            for o in x["node"].get("offers") or []:
                if o["monetizationType"] in ("FLATRATE","FREE","ADS","CINEMA"):
                    y="Kino" if o["monetizationType"]=="CINEMA" else re.sub(r" (Standard )?with Ads| Free with Ads|(?: Apple TV| Amazon) [Cc]hannel","",o["package"]["clearName"]).replace("Disney Plus","Disney+").replace("Paramount Plus","Paramount+").replace("Amazon Prime Video","Prime Video")
                    y=y.strip()
                    if y not in yer:yer.append(y)
            if yer and (s.get("imdbScore") or 0)>=6.5 and (s.get("imdbVotes") or 0)>=8000 and c.get("shortDescription"):L.append(dict(ad=c["title"],yil=c["originalReleaseYear"],puan=s["imdbScore"],yer=sorted(yer,key=lambda y:next((i for i,z in enumerate(ONCE) if y.startswith(z)),99))[:3],tur=[g["translation"] for g in c.get("genres") or []][:2],konu=" ".join(c["shortDescription"].split()),url="https://www.justwatch.com"+c["fullPath"]))
        if len(L)<5:print(f"JustWatch {ad}: yalniz {len(L)} kayit, onceki liste kalir");return
        O[ad]=L[:16]
    json.dump(O,open("ekran.json","w",encoding="utf8"),ensure_ascii=False,indent=0);print(f"EKRAN ekran.json: {len(O['film'])} film, {len(O['dizi'])} dizi")
def temiz_b(t):return html.unescape(re.sub(r"\s+"," ",t)).strip()[:150]
# Son 7 ve 35 gunun ufku: her sayi kendi basina tam olsun, onceki sayiya bakmak gerekmesin
def gunluk(G):
    """olay_gunlugu.tsv: gun, yayin sayisi, baslik, adres. En az 4 bagimsiz yayinin yazdigi olaylar, 35 gun."""
    S=[]
    if os.path.exists("olay_gunlugu.tsv"):
        for l in open("olay_gunlugu.tsv",encoding="utf8"):
            p=l.rstrip("\n").split("\t")
            if len(p)==4 and p[0]>=str((NOW-H(days=35)).date()):S.append([p[0],int(p[1]),p[2],p[3]])
    gun=str(D.now(B).date())
    for g,y,i,k in G[:80]:
        if len(y)<4:continue
        b=max(g,key=lambda r:(r[4] in"HD",r[0]));t=kok(b[5]);es=next((s for s in S if s[0]==gun and len(kok(s[2])&t)>=.5*max(1,min(len(t),len(kok(s[2]))))),None)
        if es:es[1]=max(es[1],len(y))
        else:S.append([gun,len(y),b[5][:170].replace("\t"," "),b[6]])
    S.sort(key=lambda s:(s[0],-s[1]))
    open("olay_gunlugu.tsv","w",encoding="utf8").write("".join("\t".join(map(str,s))+"\n" for s in S))
AYLAR=dict(en="January February March April May June July August September October November December".split(),de="Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),tr="Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split())
def viki():
    """Vikipedi'nin gun gun olay listeleri. Yalniz KESIF icindir: kanit olarak kullanilmaz, birincil kaynak acilir."""
    bug=D.now(B).date();ilk=bug-H(days=35);ay=sorted({(d.year,d.month) for d in(ilk,ilk+H(days=17),bug)});O=[];hata=[]
    ic=lambda x:duz(re.sub(r"(?s)<sup.*?</sup>","",x))
    def ekle(gun,kay,kat,met):
        if ilk<=gun<=bug and len(met)>30:O.append((gun,kay,kat,met[:230]))
    for y,m in ay:
        try:
            b=get(f"https://en.wikipedia.org/wiki/Portal:Current_events/{AYLAR['en'][m-1]}_{y}",30)
            for x in re.split(r'(?=id="\d{4}_\w+_\d+" class="current-events-main)',b)[1:]:
                g=date(y,m,int(re.match(r'id="\d{4}_\w+?_(\d+)"',x)[1]));kat="";x=x.split('class="current-events-content',1)[-1]
                for q in re.finditer(r"<b>([^<]+)</b>|<li[^>]*>((?:(?!<li|</li>|<ul).)*?)(?=</li>)",x,re.S):
                    if q[1]:kat=q[1]
                    elif kat!="Sports":ekle(g,"VikiEN",kat[:22],ic(q[2]))
        except Exception as e:hata.append("VikiEN "+str(e)[:40])
        try:
            b=get(f"https://de.wikipedia.org/wiki/{AYLAR['de'][m-1]}_{y}",30)
            for x in re.split(r'(?=<h3[^>]*id="[^"]*?\d{1,2}\._)',b)[1:]:
                g=re.match(r'<h3[^>]*id="[^"]*?(\d{1,2})\._',x)
                for q in re.findall(r"(?s)<li[^>]*>(.*?)</li>",x.split("<h2",1)[0]):ekle(date(y,m,int(g[1])),"VikiDE","",ic(q))
        except Exception as e:hata.append("VikiDE "+str(e)[:40])
        for kay,u,dl in(("Turkiye",f"https://en.wikipedia.org/wiki/{y}_in_Turkey","en"),("Turkiye",f"https://tr.wikipedia.org/wiki/{y}'da_Türkiye","tr"),("Almanya",f"https://en.wikipedia.org/wiki/{y}_in_Germany","en")):
            try:
                b=get(u,30);i=b.find(f'id="{AYLAR[dl][m-1]}"')
                if i<0:continue
                bol=re.split(r"<h[23]",b[i:],maxsplit=1)[0]
                for q in re.findall(r"(?s)<li[^>]*>(.*?)</li>",bol):
                    t=ic(q);n=re.match(r"(\d{1,2})",t)
                    if n and int(n[1])<=31:
                        try:ekle(date(y,m,int(n[1])),kay,"",t)
                        except ValueError:pass
            except Exception as e:hata.append(kay+" "+str(e)[:40])
    return O,hata
def ufuk(KUR):
    O,hata=viki();bug=D.now(B).date();haf=bug-H(days=7);one=("business","international","politics","science","health")
    G=[l.rstrip("\n").split("\t") for l in open("olay_gunlugu.tsv",encoding="utf8")]
    ONEM=re.compile(r"decision|statement|monetary|Zins|Leitzins|Inflation|Verbraucherpreise|BIP|Bruttoinlands|Erwerbst|Arbeitslos|Gesetz|beschlie|billigt|stimmt|Projektion|projections|Geschäftsklima|FOMC|president|Präsident",re.I)
    with open("hafta_ay.txt","w",encoding="utf8") as f:
        w=lambda *a:print(*a,file=f)
        w("# KESIF LISTESI. Buradaki hicbir satir kanit degildir: sectigin olayin birincil kaynagini ac ve dogrula.")
        w(f"## 1. SON 7 GUN ({haf} - {bug})")
        for p in sorted((p for p in G if p[0]>=str(haf)),key=lambda p:(p[0],-int(p[1])),reverse=True)[:60]:w(p[0],f"[{p[1]} yayin]",p[2])
        for g,k,kat,t in sorted((o for o in O if o[0]>=haf),reverse=True,key=lambda o:(o[0],o[1])):w(g,k,(kat+" |") if kat else "|",t)
        w("## 2. SON 35 GUN (guvenlik ve kaza satirlari ayiklandi)")
        for p in sorted((p for p in G if p[0]<str(haf) and int(p[1])>=6),key=lambda p:p[0],reverse=True)[:50]:w(p[0],f"[{p[1]} yayin]",p[2])
        for g,k,kat,t in sorted((o for o in O if o[0]<haf and (not o[2] or o[2].lower().startswith(one))),reverse=True,key=lambda o:(o[0],o[1])):w(g,k,(kat+" |") if kat else "|",t[:190])
        w("## 3. KURUM KARARLARI, SON 35 GUN")
        for r in sorted((r for r in KUR if ONEM.search(r[5])),reverse=True)[:60]:w(r[0].astimezone(B).date(),r[2],"|",r[5][:150],"|",r[6])
    print(f"UFUK hafta_ay.txt: {len(O)} olay, {len(G)} gunluk kaydi",("| "+"; ".join(hata)) if hata else "")
# Piyasa
def chart(s,kiyas=None):
    for i in (1,2):
        try:r=json.loads(get(f"https://query{i}.finance.yahoo.com/v8/finance/chart/{Q.quote(s)}?range=3mo&interval=1d"))["chart"]["result"][0];break
        except Exception:
            if i==2:raise
            time.sleep(2)
    m=r["meta"];z=ZoneInfo(m["exchangeTimezoneName"]);c={D.fromtimestamp(t,z).date():x for t,x in zip(r["timestamp"],r["indicators"]["quote"][0]["close"]) if x}
    a=D.fromtimestamp(m["regularMarketTime"],z);c[a.date()]=m["regularMarketPrice"];k=sorted(c);at=[]
    # Fon serisinde endeksin dogrulamadigi tek gunluk sicrama veri hatasidir (or. XAIX 21.12.2026: +%10, ertesi gun -%8)
    if kiyas:
        e=lambda x,y:c[y]/c[x]-(ref(kiyas,y) or 1)/(ref(kiyas,x) or 1)
        at=[y for x,y,w in zip(k,k[1:],k[2:]) if abs(e(x,y))>.06 and abs(e(y,w))>.06 and e(x,y)*e(y,w)<0]
        for y in at:c.pop(y)
    return dict(b=m.get("currency") or "puan",c=c,s=a.astimezone(B).strftime("%d.%m %H:%M"),at=at)
def refs(c):
    L=max(c);m=L.month-1 or 12;y=L.year-(L.month==1);return L-H(1),L-H(7),date(y,m,min(L.day,calendar.monthrange(y,m)[1]))
def ref(c,d,g=4):
    k=[x for x in c if x<=d]
    return c[max(k)] if k and (d-max(k)).days<=g else None
def getiri(c,tak=None):
    L=max(c);o=[]
    for i,d in enumerate(refs(c)):
        r=ref(c,d);k=max([x for x in c if x<=d],default=None)
        if i==0 and tak and k and any(k<x<L for x in tak):r=None   # aradaki seans verisi eksik: gunluk degisim uydurma
        o.append(100*(c[L]/r-1) if r else None)
    return o
PJ={}
def yz(x):return "-" if x is None else f"{x:+.2f}%"
def yaz(n,cur,c,s,tak=None,ek=""):
    L=max(c);p=getiri(c,tak);k=sorted(c)[-24:];PJ[n]=dict(tarih=str(L),saat=s,deger=c[L],birim=cur,gun=p[0],hafta=p[1],ay=p[2],seri=[round(c[x],5) for x in k],seri_bas=str(k[0]));print(f"{n} | {L} | {s} | {c[L]:,.{4 if c[L]<100 else 2}f} {cur} | "+" | ".join(map(yz,p))+(f" | {ek}" if ek else ""));return p
def sepet_seri(C,A,tak,L):
    """AI sepetinin son 24 islem gunu: fonlarin bugunku buyukluk agirligiyla, son gun = 100"""
    G=[g for g in sorted(tak or C["XAIX"]["c"]) if g<=L][-24:];o=[]
    for g in G:
        v=[(A[n],max((x for x in C[n]["c"] if x<=g),default=None),n) for n in A]
        if all(x for _,x,_ in v):o.append(round(100*sum(a*C[n]["c"][x]/C[n]["c"][max(k for k in C[n]["c"] if k<=L)] for a,x,n in v)/sum(A.values()),3))
    return o
ING="January February March April May June July August September October November December".split()
def aylik(n,c,birim,kaynak):
    """Aylik gosterge: son deger, onceki ay, bir yil once, son 13 ay"""
    L=max(c);y,m=map(int,L.split("-"));on=f"{y-(m==1)}-{(m-2)%12+1:02d}";yil=f"{y-1}-{m:02d}"
    PJ[n]=dict(aylik=1,donem=L,deger=c[L],onceki=c.get(on),yil_once=c.get(yil),seri=[c[k] for k in sorted(c)[-13:]],birim=birim,kaynak=kaynak)
    print(f"{n} | {L} | {c[L]}{birim} | onceki ay {c.get(on)} | bir yil once {c.get(yil)} | {kaynak}")
def makro():
    try:   # Turkiye 5 yillik CDS: gunluk gecmis
        u="https://www.worldgovernmentbonds.com/cds-historical-data/turkey/5-years/";v=json.loads(re.search(r"jsGlobalVars\s*=\s*(\{.*?\})\s*;?\s*(?:</script>|\n)",get(u),re.S)[1])
        q=json.loads(get("https://www.worldgovernmentbonds.com/wp-json/common/v1/historical",25,json.dumps({"GLOBALVAR":v}).encode(),{"Content-Type":"application/json; charset=UTF-8","Referer":u,"Origin":"https://www.worldgovernmentbonds.com"}))["result"]["quote"]
        c={date.fromisoformat(x["DATA_VAL"]):float(x["CLOSE_VAL"]) for x in list(q.values())[-60:]};yaz("CDS_TR","bp",c,list(q.values())[-1]["TIME_VAL"][11:16])
    except Exception as e:print("CDS_TR | VERI YOK |",str(e)[:60])
    try:   # ifo: son basin aciklamasindaki 13 aylik tablo
        x=get("https://www.ifo.de/en/survey/ifo-business-climate-index-germany");u=max(re.findall(r'href="(/en/facts/20\d\d-\d\d-\d\d/ifo-business-climate-[^"]+)"',x))
        t=duz(get("https://www.ifo.de"+u));m=re.search(r"((?:\d\d/\d\d ){12}\d\d/\d\d) Climate ((?:\d+\.\d ){12}\d+\.\d)",t)
        c={f"20{a[3:]}-{a[:2]}":float(v) for a,v in zip(m[1].split(),m[2].split())}
        aylik("ifo_DE",c,"","ifo")
    except Exception as e:print("ifo_DE | VERI YOK |",str(e)[:60])
    try:   # Almanya TUFE: Bundesbank'taki Destatis endeksinden yillik degisim
        t=get(f"https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?startPeriod={NOW.year-3}-01&detail=dataonly",25,None,{"Accept":"application/vnd.sdmx.data+csv;version=1.0.0"})
        e={p[-2]:float(p[-1]) for p in (l.split(";") for l in t.split("\n")[1:]) if len(p)>5 and p[-1].strip()};c={}
        for k,v in e.items():
            o=f"{int(k[:4])-1}{k[4:]}"
            if o in e:c[k]=round(100*(v/e[o]-1)+1e-9,1)
        aylik("TUFE_DE",c,"%","Destatis, Bundesbank")
    except Exception as e:print("TUFE_DE | VERI YOK |",str(e)[:60])
    try:   # Turkiye: Eurostat uyumlu tuketici fiyatlari, yillik
        j=json.loads(get(f"https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_minr?format=JSON&coicop18=TOTAL&unit=RCH_A&geo=TR&sinceTimePeriod={NOW.year-2}-10",25));z=j["dimension"]["time"]["category"]["index"]
        aylik("TUFE_TR",{k:j["value"][str(i)] for k,i in z.items() if str(i) in j["value"]},"%","Eurostat")
    except Exception as e:print("TUFE_TR | VERI YOK |",str(e)[:60])
def piyasa():
    print("PIYASA | tarih | saat (Berlin) | son | gun | hafta | ay | uyari");C={}
    S=dict(MSCI_World="^990100-USD-STRD",Nasdaq100="^NDX",DAX40="^GDAXI",BIST100="XU100.IS",USDTRY="USDTRY=X",EURTRY="EURTRY=X",EURUSD="EURUSD=X",Altin_vadeli_oz="GC=F",XAIX="XAIX.DE",AIAI="AIAI.MI",GOAI="GOAI.DE",WTAI="WTI2.DE")
    fon=dict(XAIX="IE00BGV5VN51",AIAI="IE00BK5BCD43",GOAI="LU1861132840",WTAI="IE00BDVPNG13");tak=None
    for n,s in S.items():
        try:
            C[n]=x=chart(s,C["Nasdaq100"]["c"] if n in fon and "Nasdaq100" in C else None);tak=C["DAX40"]["c"] if n in fon and "DAX40" in C else None
            yaz(n,x["b"],x["c"],x["s"],tak,"hatali kapanis atildi: "+", ".join(map(str,x["at"])) if x["at"] else "")
        except Exception as e:print(n,"| VERI YOK |",str(e)[:60])
    for n,a,b,k,q in(("BIST100_USD","BIST100","USDTRY",1,"USD"),("Altin_vadeli_1g","Altin_vadeli_oz","EURUSD",31.1034768,"EUR")):
        try:x,y=C[a]["c"],C[b]["c"];yaz(n,q,{d:x[d]/y[d]/k for d in x if d in y},C[a]["s"])
        except Exception as e:print(n,"| VERI YOK |",str(e)[:60])
    try:
        A={}
        for n,i in fon.items():A[n]=int(re.search(r"Fondsgröße EUR ([\d.]+) Mio",duz(get("https://www.justetf.com/de/etf-profile.html?isin="+i)))[1].replace(".",""))
        L=min(max(C[n]["c"]) for n in fon);g={n:getiri({d:v for d,v in C[n]["c"].items() if d<=L},tak) for n in fon};t=sum(A.values())
        o=[sum(A[n]*g[n][i] for n in fon)/t if all(g[n][i] is not None for n in fon) else None for i in range(3)]
        PJ["AI_UCITS"]=dict(tarih=str(L),saat="",deger=t,birim="Mio EUR",gun=o[0],hafta=o[1],ay=o[2],seri=sepet_seri(C,A,tak,L),fon=A)
        print("AI_UCITS_sepet_EUR |",L,"| kapanis | AuM",f"{t:,} Mio EUR |"," | ".join(map(yz,o)),"| AuM (justETF, Mio EUR):",A)
    except Exception as e:print("AI_UCITS_sepet_EUR | VERI YOK |",str(e)[:60])
    try:
        j=json.loads(get(f"https://api.frankfurter.dev/v1/{(NOW-H(45)).date()}..?base=EUR&symbols=TRY,USD"))["rates"]
        for q in("TRY","USD"):
            c={date.fromisoformat(d):v[q] for d,v in j.items()};yaz("ECB_referans_EUR"+q,q,c,"16:00 fixing");y=C.get("EUR"+q)
            if y and max(c) in y["c"] and abs(y["c"][max(c)]/c[max(c)]-1)>.007:print("   UYARI: ayni gun piyasa kuru ile ECB referansi arasinda %0,7'den fazla fark")
    except Exception as e:print("ECB | VERI YOK |",str(e)[:60])
    try:
        x=duz(get("https://www.goldpreis.de/"));m=re.search(r"Aktueller Goldpreis ([\d.]+) \| ([\d:]+) Uhr ([\d.,]+) EUR ([+-][\d.,]+) EUR ([+-][\d.,]+) %.*?1 Gramm Gold [\d.,]+ USD ([\d.,]+) EUR",x)
        PJ["Altin_spot"]=dict(tarih=m[1],saat=m[2],deger=float(m[6].replace(".","").replace(",",".")),birim="EUR",gun=float(m[5].replace(",",".")),hafta=None,ay=None,seri=[])
        print(f"Altin_spot_1g (goldpreis.de) | {m[1]} | {m[2]} | {m[6]} EUR | gun {m[5]}% | - | -")
    except Exception as e:print("goldpreis | VERI YOK |",str(e)[:60])
    try:
        g=json.loads(get("https://api.gold-api.com/price/XAU/EUR"));print("Altin_spot_1g (gold-api) |",g["updatedAt"],"|",round(g["price"]/31.1034768,2),"EUR")
    except Exception as e:print("gold-api | VERI YOK |",str(e)[:60])
    try:
        x=duz(get("https://www.finanzen.net/index/nasdaq_100"));print("IKINCI KAYNAK (finanzen.net):",end=" ")
        for n,a in(("DAX40",r"DAX ([\d.]+) [+-]"),("MSCI_World",r"MSCI World ([\d.]+) [+-]")):
            v=float(re.search(a,x)[1].replace(".",""));f=100*(C[n]["c"][max(C[n]["c"])]/v-1);print(n,v,f"fark {f:+.2f}%",end="  " if abs(f)<.5 else "  << ARASTIR  ")
        print("\n   DIKKAT: finanzen.net seridindeki 'Nas' Nasdaq Composite'tir, Nasdaq-100 degildir")
    except Exception as e:print("VERI YOK",str(e)[:60])
def ag():
    def d(u):
        try:get(u,8);return 1
        except Exception:return 0
    with T(4) as e:return sum(e.map(d,("https://www.tagesschau.de/index~rss2.xml","https://feeds.bbci.co.uk/news/world/rss.xml","https://www.ecb.europa.eu/rss/press.html","https://feeds.arstechnica.com/arstechnica/index")))
DOSYA=("olaylar.txt","olaylar.json","basliklar.txt","hafta_ay.txt","adaylar.tsv","arsiv.tsv","olay_gunlugu.tsv","piyasa.json","ai_lablar.json","ai_lablar.txt","hn.json","hn.txt","github.json","ekran.json","topla_out.txt","zaman.txt")
def calistir():
    """Ag olan yerde (GitHub Actions veya kendi bilgisayarin) topla ve piyasayi hesapla."""
    try:E=json.load(open("piyasa.json",encoding="utf8"))["satir"]
    except Exception:E={}
    topla();lablar();hn();git_trend();vizyon();piyasa();makro()
    for k,r in E.items():      # kaynak bir kosuda yanit vermezse kendi tarihiyle onceki deger kalir
        if k not in PJ and (r.get("aylik") or str(r.get("tarih",""))[:10]>=str((NOW-H(days=5)).date())):PJ[k]=r
    json.dump(dict(alindi=D.now(B).isoformat()[:16],satir=PJ),open("piyasa.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
    open("zaman.txt","w").write(D.now(Z.utc).isoformat()[:19]+"+00:00\n")
# Makale metnini kanit olarak sakla
def sf(u):return "sayfalar/"+hashlib.sha1(u.encode()).hexdigest()[:12]+".txt"
def sayfa(L):
    os.makedirs("sayfalar",exist_ok=True)
    def bir(u):
        try:b=get(u,25)
        except Exception as e:return f"ACILAMADI {u} | {str(e)[:60]}"
        g=lambda p:(re.search(p,b) or [0,"-"])[1];a=g(r'"datePublished"\s*:\s*"([^"]+)');a=a if a!="-" else g(r'article:published_time"[^>]*content="([^"]+)');m=g(r'"dateModified"\s*:\s*"([^"]+)')
        t=duz(g(r"(?s)<title[^>]*>(.*?)</title>"));w=re.sub(r"(?s)<(script|style|nav|header|footer|aside|form|svg)\b.*?</\1>"," ",b)
        gov=max(re.findall(r"(?s)<article\b.*?</article>|<main\b.*?</main>",w),key=len,default="");v=duz(gov)
        if len(v)<600:v=duz(" ".join(x for x in re.findall(r"(?s)<(?:h1|h2|h3|p|li|td|th|dd|time)\b.*?</(?:h1|h2|h3|p|li|td|th|dd|time)>",w) if len(duz(x))>25 or re.match(r"<t|<h1|<dd",x)))
        v+="\n--- sayfanin tamami ---\n"+duz(w)
        open(sf(u),"w",encoding="utf8").write(f"{u}\n{t}\nyayin {a} | degisiklik {m} | alindi {NOW.isoformat()[:16]}\n{v}\n");return f"{sf(u)} | {a[:16]} | {len(v)} karakter | {t[:90]} | {u}"
    with T(8) as e:print("\n".join(e.map(bir,L)))
