"""Build both languages of the Dori CAF guide library with the Python standard library."""
from pathlib import Path
from html import escape as e
from html.parser import HTMLParser
import json, re, shutil
from math import ceil
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'dist'
DOMAIN = 'https://blog.doricaf.com'
CAF = 'https://doricaf.com'
LANGS = ['it','ro']
HOME = {'it':'/','ro':'/ro/'}
LOCALE = {'it':'it_IT','ro':'ro_RO'}
FEATURE = 2
ORDER = [2,5,9,3,6,10,4,7,1,8]
CATS = {'it':['Tutte le guide','Successioni','Cittadinanza','Fisco e CAF'],
        'ro':['Toate ghidurile','Succesiuni','Cetățenie','Taxe și CAF']}
CAT_KEYS = ['all','successioni','cittadinanza','caf']
PICTURES = {
    1:('archivio','Documenti raccolti in un archivio','Documente organizate într-o arhivă'),
    2:('casa','Chiavi di casa e planimetria','Cheile casei și planul locuinței'),
    3:('immobili','Facciate e balconi di un palazzo italiano','Fațadele și balcoanele unui imobil din Italia'),
    4:('catasto','Planimetria di un appartamento','Planul unui apartament'),
    5:('bandiera','Bandiera italiana','Drapelul Italiei'),
    6:('fedi','Due fedi nuziali','Două verighete'),
    7:('torino','Panorama di Torino con la Mole Antonelliana','Panorama orașului Torino cu Mole Antonelliana'),
    8:('portale','Consultazione di una pratica online','Verificarea unui dosar online'),
    9:('famiglia','Madre e figlia al tavolo di casa','Mamă și fiică la masă, acasă'),
    10:('calcolo','Calcolatrice e documenti fiscali','Calculator și documente fiscale')
}
articles = {}
for src in sorted((ROOT/'content').glob('*.json')):
    a = json.loads(src.read_text(encoding='utf-8'))
    if a['id'] in articles: raise ValueError(f'Duplicate id {src}')
    articles[a['id']] = a
if set(articles)!=set(ORDER) or len(ORDER)!=len(articles):
    raise ValueError('Check the article IDs in ORDER and content/')
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(ROOT/'assets', OUT/'assets')
def save(path, content):
    f=OUT/path.lstrip('/')
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(content,encoding='utf-8')

def tr(it, ro):
    return it if lang=='it' else ro
def route(n,l):
    return HOME[l]+(articles[n][l]['slug']+'/' if n else '')
def category(n):
    return articles[n]['category']
def image_path(n):
    return '/assets/'+PICTURES[n][0]+'.webp'
def alt(n):
    return tr(*PICTURES[n][1:])
def icon(name):
    paths={
      'search':'<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
      'arrow':'<path d="M4 12h16m-7-7 7 7-7 7"/>',
      'back':'<path d="M20 12H4m7-7-7 7 7 7"/>',
      'globe':'<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.5" ry="9.5"/><path d="M3 12h18"/>',
      'whatsapp':'<path d="M21.6 11.8a9.6 9.6 0 0 1-14.3 8.4L2 21.7l1.4-5.2A9.6 9.6 0 1 1 21.6 11.8Z"/><path d="M8.8 7.1 10 10l-1 1.2q1 2.4 3.9 3.6l1.3-1.4 2.9 1.3q-.2 2.5-2.7 2.5-7.2-1.4-7.8-8.1.2-2.1 2.2-2Z" fill="currentColor" stroke="none"/>',
      'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 6.5V12l3 2"/>',
      'print':'<path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6Z"/>',
      'out':'<path d="M5 19 19 5M5 5h14v14"/>',
      'down':'<path d="m6 9 6 6 6-6"/>',
      'copy':'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 7V3H3v13h4"/>',
      'pin':'<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
      'menu':'<path d="M3 6h18M3 12h18M3 18h18"/>'
    }
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[name]}</svg>'
def brand():
    return f'<a class="brand" href="{home}"><img src="/assets/mark.svg" width="38" height="38" alt="">Dori CAF</a>'
def whatsapp():
    msg=tr('Buongiorno Dorina, vorrei fissare un appuntamento a Moncalieri. Quando sarebbe disponibile?', 'Bună ziua, Dorina! Aș dori o programare la Moncalieri. Când aveți un loc liber?')
    return f'<a class="btn wa" href="https://wa.me/393715300579?text={quote(msg)}" aria-label="{tr("Prenota su WhatsApp","Programare pe WhatsApp")}">{icon("whatsapp")}{tr("Prenota","Programare")}</a>'
def header(n):
    switch=route(n,other)
    return f"""<a class="skip" href="#main">{tr("Vai al contenuto","Sari la conținut")}</a>
<header class="top"><div class="container bar">{brand()}
<nav aria-label="{tr("Menu principale","Meniu principal")}" id="nav">
<a href="{home}" class="selected" {'aria-current="page"' if not n else ''}>{tr('Guide','Ghiduri')}</a>
<a href="{main}#servizi">{tr("Servizi CAF","Servicii CAF")}</a>
<a href="{main}#studio">{tr("Lo studio","Biroul nostru")}</a>
<a href="{main}#contatti">{tr("Contatti","Contact")}</a>
</nav>
<div class="tools"><a class="language" href="{switch}" lang="{other}" hreflang="{other}">{icon('globe')}<span>{tr('Română','Italiano')}</span></a>
{whatsapp()}
<button class="menu" type="button" aria-controls="nav" aria-expanded="false" aria-label="{tr('Menu principale','Meniu principal')}">{icon('menu')}</button></div>
</div></header>"""
def footer():
    return f"""<footer><div class="container">
<div class="bottom">{brand()}<a href="https://maps.app.goo.gl/BxZqTiBrL67SQ3TS9">{icon("pin")} Via Sestriere 14, Moncalieri</a>
<a href="tel:+390114143096">011 414 3096</a>
<a href="{main}#contatti">{tr("Orari e contatti","Program și contact")}{icon("out")}</a></div>
<div class="legal"><span>CAF Centro Assistenza Fiscale - Multiservizi di Cristache Dorina</span><span>{tr('Immagini illustrative generate con IA','Imagini ilustrative generate cu IA')}</span></div>
</div></footer>"""
def head(n,title,desc,schema):
    path=route(n,lang)
    img=image_path(n or FEATURE)
    canonical=DOMAIN+path
    data=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="it" href="{DOMAIN}{route(n,'it')}">
<link rel="alternate" hreflang="ro" href="{DOMAIN}{route(n,'ro')}">
<link rel="alternate" hreflang="x-default" href="{DOMAIN}{route(n,'it')}">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml">
<meta name="theme-color" content="#fffcf6">
<meta property="og:site_name" content="Dori CAF"><meta property="og:type" content="{'article' if n else 'website'}">
<meta property="og:locale" content="{LOCALE[lang]}"><meta property="og:locale:alternate" content="{LOCALE[other]}">
<meta property="og:url" content="{canonical}"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{DOMAIN}{img}"><meta property="og:image:alt" content="{e(alt(n or FEATURE))}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{data}</script>
<link rel="preload" href="/assets/lora-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/blog.css">
<script src="/assets/blog.js" defer></script></head>
<body>{header(n)}"""
def photo(n,high=False):
    priority='fetchpriority="high"' if high else 'loading="lazy"'
    dims='width="1280" height="853"' if n==2 else 'width="502" height="330"'
    return f'<div class="photo"><img {dims} src="{image_path(n)}" alt="{e(alt(n))}" {priority}></div>'
def metadata(n):
    a=articles[n][lang]
    s=' '.join([a['lead'],a['tip']]+[part for sec in a['sections'] for part in [sec['title']]+sec['paragraphs']+sec.get('items',[])])
    duration=ceil(len(s.split())/190)
    return f'<div class="meta cat{category(n)}"><span>{cats[category(n)]}</span><small>{icon("clock")}{duration} min</small></div>'
def card(n,featured=False):
    a=articles[n][lang]
    summary=e(a['description'])
    words=' '.join([a['lead']]+[k['title'] for k in a['sections']]+[a['description']])
    read=tr('Leggi la guida','Citește ghidul')
    label=f'<span class="read">{read} {icon("arrow")}</span>'
    return f"""<article class="{'feature' if featured else 'card'}" data-cat="{CAT_KEYS[category(n)]}" data-search="{e(words)}">
{photo(n,featured)}<div class="copy">{metadata(n)}
<h2><a href="{route(n,lang)}">{e(a['title'])}</a></h2>
<p>{summary}</p>{label if featured else ''}</div></article>"""
def landing():
    name=tr('Le guide di Dori','Ghidurile Dori')
    desc=tr('Guide in italiano e romeno per preparare successioni, cittadinanza italiana, ISEE e modello 730. Con gli elenchi dei documenti e le fonti ufficiali.', 'Ghiduri în română și italiană pentru succesiuni, cetățenie italiană, ISEE și formularul 730. Liste de acte și surse oficiale.')
    schema={'@context':'https://schema.org','@type':'CollectionPage','name':name,'url':DOMAIN+home,'inLanguage':lang,'description':desc,'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i,'url':DOMAIN+route(n,lang),'name':articles[n][lang]['title']} for i,n in enumerate(ORDER,1)]}}
    search=tr('Cerca nelle guide','Caută în ghiduri')
    buttons=''.join(f'<button type="button" data-filter="{key}" aria-pressed="{str(i==0).lower()}">{cats[i]}</button>' for i,key in enumerate(CAT_KEYS))
    return head(0,name+' | Dori CAF Moncalieri',desc,schema)+f"""
<main id="main" class="container listing">
<div class="intro"><h1>{name}</h1>
<label class="finder">{icon('search')}<input type="search" enterkeyhint="search" autocomplete="off" placeholder="{search}…" aria-label="{search}"></label></div>
<div id="spot">{card(FEATURE,True)}</div>
<div class="filters" role="group" aria-label="{tr('Filtra per argomento','Filtrează după subiect')}">{buttons}</div>
<div class="feedback" role="status" aria-live="polite"></div>
<div class="grid">{''.join(card(n) for n in ORDER[1:])}</div>
<div class="empty" hidden><h2>{tr("Nessuna guida trovata","Nu am găsit niciun ghid")}</h2>
<p>{tr('Prova un altro termine o cambia argomento.','Încearcă alt termen sau schimbă subiectul.')}</p>
<button type="button" class="btn reset">{cats[0]}</button></div>
</main>{footer()}</body></html>"""
def guide(n):
    a=articles[n][lang]
    title=a['title']
    description=a['description']
    date=articles[n]['updated']
    url=DOMAIN+route(n,lang)
    author={'@type':'Organization','name':'Dori CAF','url':CAF+'/'}
    schema={'@context':'https://schema.org','@graph':[
        {'@type':'BlogPosting','headline':title,'image':[DOMAIN+image_path(n)],'inLanguage':lang,'articleSection':cats[category(n)],'mainEntityOfPage':url,'description':description,'datePublished':articles[n]['published'],'dateModified':date,'author':author,'publisher':author,'citation':[x['url'] for x in articles[n]['sources']]},
        {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':cats[0],'item':DOMAIN+home},{'@type':'ListItem','position':2,'name':title,'item':url}]}]}
    sections=[]
    toc=[]
    for i,b in enumerate(a['sections'],1):
        section=e(b['title'])
        pars=''.join(f'<p>{e(j)}</p>' for j in b['paragraphs'])
        lis=''.join(f'<li>{e(j)}</li>' for j in b.get('items',[]))
        toc.append(f'<a href="#s{i}">{section}</a>')
        sections.append(f'<section><h2 id="s{i}">{section}</h2>{pars}'+(f'<ul>{lis}</ul>' if lis else '')+'</section>')
    sources=''.join(f'<li><a href="{e(x["url"])}">{e(x[lang])} {icon("out")}</a></li>' for x in articles[n]['sources'])
    checklist=tr('Documenti per il primo incontro','Acte pentru prima întâlnire')
    service={1:tr('successioni-moncalieri-nichelino-torino/#documenti','succesiuni/#documenti'),2:tr('cittadinanza-italiana/#documenti','cetatenie-italiana/#documenti'),3:'#servizi'}[category(n)]
    if category(n)==3:checklist=tr('Tutti i servizi del CAF','Toate serviciile CAF')
    related=[k for k in ORDER if k!=n and category(k)==category(n)]
    pretty='.'.join(reversed(date.split('-')))
    return head(n,title+' | Dori CAF',description,schema)+f"""
<main id="main" class="container guide">
<a class="back" href="{home}">{icon('back')}{cats[0]}</a>
<article>
<div class="guidehead"><div>{metadata(n)}<h1>{e(title)}</h1>
<div class="by">Dori CAF · <time datetime="{date}">{pretty}</time></div></div>{photo(n,True)}</div>
<div class="reading">
<aside><div class="sidebar"><nav aria-label="{tr('Indice','Cuprins')}"><strong>{tr('In questa guida','În acest ghid')}</strong>{''.join(toc)}</nav>
<div class="share"><button type="button" id="print">{icon('print')}{tr('Stampa','Tipărește')}</button><button type="button" id="copy">{icon('copy')}{tr('Copia link','Copiază linkul')}</button></div><span id="copied" role="status"></span></div></aside>
<div class="bodytext">
<p class="lead">{e(a['lead'])}</p>{''.join(sections)}
<div class="tip"><h2>{tr("Prima di venire al CAF","Înainte de vizita la CAF")}</h2><p>{e(a['tip'])}</p><a class="deep" href="{main}{service}">{checklist} {icon('arrow')}</a></div>
<div class="sources"><h2>{tr('Fonti ufficiali','Surse oficiale')}</h2><ul>{sources}</ul>
<p>{tr('Questa guida offre informazioni generali. Per la tua situazione verifica le indicazioni aggiornate dell’ente competente.','Ghidul oferă informații generale. Pentru situația ta, verifică instrucțiunile actualizate ale instituției competente.')}</p></div>
<div class="meet"><h2>{tr('Parliamone in studio','Hai să discutăm la birou')}</h2>
<p>{tr('Per un appuntamento in Via Sestriere 14 a Moncalieri, scrivici su WhatsApp o chiama lo studio. Porta i documenti di persona.','Pentru o programare la Via Sestriere 14, Moncalieri, scrie-ne pe WhatsApp sau sună la birou. Adu actele personal.')}</p>
<div>{whatsapp()}<a href="tel:+390114143096">011 414 3096</a></div></div>
</div></div></article>
<section class="related"><h2>{tr('Altre guide','Alte ghiduri')}</h2><div class="grid">{''.join(card(i) for i in related)}</div></section>
</main>{footer()}</body></html>"""

def not_found():
    label=tr('Pagina non trovata','Pagina nu a fost găsită')
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>{label} | Dori CAF</title><link rel="stylesheet" href="/assets/blog.css"></head>
<body><main id="main" class="container missing">{brand()}<h1>{label}</h1>
<a class="btn" href="{home}">{icon('back')}{cats[0]}</a></main></body></html>"""

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1=0
        self.ids=set()
        self.links=[]
        self.canonical=[]
        self.hreflang={}
    def handle_starttag(self, tag, attributes):
        attrs=dict(attributes)
        if tag=='h1': self.h1+=1
        if 'id' in attrs:
            if attrs['id'] in self.ids: raise ValueError('Duplicate id')
            self.ids.add(attrs['id'])
        if tag in ['a','img','script','link']:
            for attr in ['src','href']:
                url=attrs.get(attr)
                if url:
                    self.links.append(url)
        if attrs.get('rel')=='canonical': self.canonical.append(attrs['href'])
        if attrs.get('rel')=='alternate': self.hreflang[attrs['hreflang']]=attrs['href']

urls={}
for lang in LANGS:
    other='ro' if lang=='it' else 'it'
    home=HOME[lang]
    main=CAF+home
    cats=CATS[lang]
    for n in [0]+ORDER:
        path=route(n,lang)
        if path in urls or not re.fullmatch(r'/(?:[a-z0-9-]+/)*',path): raise ValueError(path)
        markup=guide(n) if n else landing()
        test=Check()
        test.feed(markup)
        expect={l:DOMAIN+route(n,l) for l in LANGS}
        expect['x-default']=expect['it']
        if test.h1!=1 or test.canonical!=[DOMAIN+path] or test.hreflang!=expect:
            raise ValueError(f'Heading or SEO metadata on {path}')
        if n and (not articles[n]['sources'] or len(articles[n][lang]['sections'])<3):
            raise ValueError('Missing sources or sections on '+path)
        urls[path]=test
        save(path+'index.html',markup)
    save(home+'404.html',not_found())
for path,test in urls.items():
    for href in test.links:
        u=urlsplit(href)
        if u.scheme in ['https','tel']:continue
        if u.scheme or u.netloc: raise ValueError(href)
        dst=u.path or path
        if dst.startswith('/assets/'):
            if not (OUT/dst[1:]).is_file():raise ValueError(dst)
        elif dst not in urls or (u.fragment and u.fragment not in urls[dst].ids):
            raise ValueError(f'Broken link {path} -> {href}')
sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
for path in urls:
    ET.SubElement(ET.SubElement(sm,'url'),'loc').text=DOMAIN+path
ET.indent(sm)
ET.ElementTree(sm).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
save('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
save('_headers',"""https://blog-doricaf.pages.dev/*
  X-Robots-Tag: noindex

/*
  Content-Security-Policy: default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self'; form-action 'self'
  Referrer-Policy: strict-origin-when-cross-origin
  X-Content-Type-Options: nosniff
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/assets/*
  Cache-Control: public, max-age=3600, must-revalidate
""")
print(f'Generated and checked {len(urls)} bilingual pages.')
