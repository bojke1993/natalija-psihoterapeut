# -*- coding: utf-8 -*-
"""Static site builder for drnatalijadjuric — assembles _pages/*.body.html into site/."""
import os, io, re, json, sys, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BASE, '_pages')
OUT = os.path.join(BASE, 'site')

SITE = "https://drnatalijadjuric.com"

# Razvojna (stage) verzija ne sme u Google: SITE_NOINDEX=1 pri build-u dodaje
# noindex u svaku stranicu i X-Robots-Tag u site/_headers; robots.txt bez sitemap-a.
NOINDEX = os.environ.get("SITE_NOINDEX") == "1"

# Web3Forms "Access Key" za formu na /kontakt (javni ključ, sme da stoji u HTML-u).
# Dobija se besplatno na https://web3forms.com unosom e-mail adrese na koju stižu upiti.
WEB3FORMS_KEY = os.environ.get("WEB3FORMS_KEY", "")


def digest(rel):
    """Short content hash for cache-busting static assets."""
    try:
        with open(os.path.join(OUT, rel), 'rb') as f:
            return hashlib.sha1(f.read()).hexdigest()[:8]
    except OSError:
        return "0"

NAV = [
    ("index.html",          "Početna",       "01"),
    ("psihoterapija.html",  "Psihoterapija", "02"),
    ("tekstovi.html",       "Tekstovi",      "03"),
    ("prirucnici.html",     "Priručnici",    "04"),
    ("mediji.html",         "Mediji",        "05"),
    ("o-meni.html",         "O meni",        "06"),
    ("kontakt.html",        "Kontakt",       "07"),
]

# Stranice koje nisu u meniju, ali pripadaju nekoj stavci menija (za "active" stanje).
NAV_PARENT = {
    "psihoterapija-za-lekare.html": "psihoterapija.html",
    "prirucnik-moram.html":         "prirucnici.html",
}

def url(slug):
    """Adresa stranice bez .html (Netlify i serve.py služe /tekstovi iz tekstovi.html)."""
    return "/" if slug == "index.html" else "/" + slug[:-len(".html")]


def nav_active(h, slug):
    if slug.startswith("tekst-"):
        slug = "tekstovi.html"
    return h == NAV_PARENT.get(slug, slug)

ICON = {
 'fb':'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12.06C22 6.5 17.52 2 12 2S2 6.5 2 12.06c0 5 3.66 9.15 8.44 9.94v-7.03H7.9v-2.9h2.54V9.85c0-2.52 1.5-3.91 3.77-3.91 1.09 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.78-1.63 1.57v1.89h2.78l-.45 2.9h-2.33V22c4.78-.79 8.44-4.94 8.44-9.94z"/></svg>',
 'ig':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.6" cy="6.4" r="1.2" fill="currentColor" stroke="none"/></svg>',
 'in':'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 11-.02 5 2.5 2.5 0 01.02-5zM3 9h4v12H3zM9.5 9h3.83v1.64h.05c.53-1 1.84-2.06 3.79-2.06 4.05 0 4.8 2.67 4.8 6.14V21h-4v-5.4c0-1.29-.02-2.95-1.8-2.95-1.8 0-2.07 1.4-2.07 2.85V21h-4z"/></svg>',
 'mail':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="M3 7l9 6 9-6"/></svg>',
 'phone':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014.1 2h3a2 2 0 012 1.7c.1 1 .4 1.9.7 2.8a2 2 0 01-.5 2.1L8.1 9.9a16 16 0 006 6l1.3-1.3a2 2 0 012.1-.4c.9.3 1.8.6 2.8.7a2 2 0 011.7 2z"/></svg>',
}

def head(p):
    CSSV = digest("assets/css/style.css")
    """p: dict with title, desc, slug, og image, extra"""
    canonical = SITE + url(p['slug'])
    og = p.get('og', 'assets/images/natali_o_meni.jpeg')
    jsonld = article_jsonld(p) if p.get('ogtype') == 'article' else p.get('jsonld', '')
    return f"""<!DOCTYPE html>
<html lang="sr-Latn-RS" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}">
<meta name="author" content="dr Natalija Bojović">
{'<meta name="robots" content="noindex, nofollow">' if NOINDEX else ''}
<meta name="theme-color" content="#FAFAFB">
<link rel="canonical" href="{canonical}">

<meta property="og:type" content="{p.get('ogtype','website')}">
<meta property="og:locale" content="sr_RS">
<meta property="og:site_name" content="dr Natalija Bojović — psihoterapija">
<meta property="og:title" content="{p['title']}">
<meta property="og:description" content="{p['desc']}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/{og}">
<meta name="twitter:card" content="summary_large_image">

<link rel="icon" href="assets/images/logo-png-beli300x-96x84.png">
<link rel="apple-touch-icon" href="assets/images/logo-png-beli300x-96x84.png">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300..700;1,9..40,400&family=Fraunces:ital,opsz,wght@0,9..144,400..700;1,9..144,400..600&display=swap&subset=latin,latin-ext" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css?v={CSSV}">
<script>(function(){{try{{var t=localStorage.getItem('nd-theme');if(t)document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
{jsonld}
</head>
<body{p.get('bodyclass','')}>
<a class="skip" href="#main">Preskoči na sadržaj</a>
{p.get('progress','')}"""


def header(slug):
    links = "".join(
        f'<a href="{url(h)}"{(" class=\"active\"" + (" aria-current=\"page\"" if h == slug else "")) if nav_active(h, slug) else ""}>{t}</a>'
        for h, t, n in NAV)
    dlinks = "".join(
        f'<a class="d-link{" active" if nav_active(h, slug) else ""}" href="{url(h)}">{t}<span>{n}</span></a>'
        for h, t, n in NAV)
    return f"""
<header class="site-header">
  <nav class="nav" aria-label="Glavna navigacija">
    <a class="brand" href="/" aria-label="dr Natalija Bojović — početna">
      <span class="brand-mark">N</span>
      <span class="brand-txt"><b>dr Natalija Bojović</b><span>psihoterapija</span></span>
    </a>
    <div class="nav-links">{links}</div>
    <div class="nav-actions">
      <button class="icon-btn theme-btn" type="button" aria-label="Promeni temu (svetla/tamna)">
        <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2M12 20v2M4.2 4.2l1.5 1.5M18.3 18.3l1.5 1.5M2 12h2M20 12h2M4.2 19.8l1.5-1.5M18.3 5.7l1.5-1.5"/></svg>
        <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 13.2A8.6 8.6 0 1110.8 3a6.9 6.9 0 1010.2 10.2z"/></svg>
      </button>
      <a class="btn btn-sm" href="/kontakt#zakazivanje">Zakažite prvu seansu</a>
      <button class="icon-btn burger" type="button" aria-label="Meni" aria-expanded="false" aria-controls="drawer">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M3.5 7h17M3.5 12h17M3.5 17h17"/></svg>
      </button>
    </div>
  </nav>
</header>

<div class="drawer" id="drawer">
  {dlinks}
  <div class="drawer-foot">
    <a class="btn btn-block btn-lg" href="/kontakt#zakazivanje">Zakažite prvu seansu <span class="arw">→</span></a>
    <div class="social-grid" style="margin-top:16px">
      <a class="soc" href="https://instagram.com/dr_natalija_psihoterapeut" target="_blank" rel="noopener">{ICON['ig']} Instagram</a>
    </div>
  </div>
</div>

<main id="main">"""


def footer(extra=""):
    JSV = digest("assets/js/main.js")
    cols = ""
    return f"""</main>

<footer class="site-footer">
  <div class="container">
    <div class="foot-grid">
      <div class="foot-about">
        <a class="brand" href="/">
          <span class="brand-mark">N</span>
          <span class="brand-txt"><b>dr Natalija Bojović</b><span>psihoterapija</span></span>
        </a>
        <p>Doktor medicine i psihoterapeut pod supervizijom</p>
        <div class="foot-soc">
          <a href="https://instagram.com/dr_natalija_psihoterapeut" target="_blank" rel="noopener" aria-label="Instagram">{ICON['ig']}</a>
          <a href="https://www.linkedin.com/in/natalija-djuric-68a393277/" target="_blank" rel="noopener" aria-label="LinkedIn">{ICON['in']}</a>
          <a href="mailto:ichnatalijadjuric@gmail.com" aria-label="E-mail">{ICON['mail']}</a>
        </div>
      </div>
      <div>
        <h4>Navigacija</h4>
        <div class="foot-links">
          <a href="/">Početna</a>
          <a href="/psihoterapija">Psihoterapija</a>
          <a href="/psihoterapija-za-lekare">Za zdravstvene radnike</a>
          <a href="/tekstovi">Tekstovi</a>
          <a href="/mediji">Mediji</a>
          <a href="/o-meni">O meni</a>
          <a href="/kontakt">Kontakt</a>
        </div>
      </div>
      <div>
        <h4>Priručnici</h4>
        <div class="foot-links">
          <a href="/prirucnik-moram">Zaglavljena u „Moram!“</a>
          <a href="/prirucnici">Kako da ne sagoriš</a>
          <a href="/prirucnici">Postavi granice bez griže savesti</a>
          <a href="/prirucnici">Da li je psihoterapija za tebe?</a>
        </div>
      </div>
      <div>
        <h4>Kontakt</h4>
        <div class="foot-links">
          <a href="tel:+381652229740">065 / 222-97-40</a>
          <a href="mailto:ichnatalijadjuric@gmail.com">ichnatalijadjuric@gmail.com</a>
        </div>
        <p class="small muted" style="margin-top:16px">Susreti uživo (Novi Beograd) i online.</p>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© <span data-year>2026</span> dr Natalija Bojović. Sva prava zadržana.</span>
      <span>Tekstovi su autorski i nisu zamena za savetovanje i psihoterapiju.</span>
    </div>
  </div>
</footer>

{extra}
<button class="totop" type="button" aria-label="Nazad na vrh">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>
</button>
<script src="assets/js/main.js?v={JSV}" defer></script>
</body>
</html>"""


def article_jsonld(p):
    """Dopunjuje JSON-LD članka podacima koji već postoje u pages.json."""
    raw = p.get('jsonld', '')
    m = re.search(r'<script type="application/ld\+json">(.*)</script>', raw, re.S)
    data = json.loads(m.group(1)) if m else {"@context": "https://schema.org", "@type": "Article"}
    page = SITE + url(p['slug'])
    data.setdefault("headline", p['title'].split(' | ')[0])
    data["description"] = p['desc']
    data["url"] = page
    data["mainEntityOfPage"] = {"@type": "WebPage", "@id": page}
    data.setdefault("image", SITE + "/" + p.get('og', 'assets/images/natali_o_meni.jpeg'))
    author = data.get("author") or {"@type": "Person", "name": "dr Natalija Bojović"}
    author["url"] = SITE + url("o-meni.html")
    data["author"] = author
    data["publisher"] = author
    data["inLanguage"] = "sr-Latn"
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '</script>'


# Produkcija je na Beotel Windows hostingu (IIS + Plesk). Zahteva IIS URL Rewrite modul.
#  1. stare adrese Mobirise sajta (O meni.html, page6.html, ...) -> 301 na nove;
#  2. /stranica.html -> 301 na /stranica (i /index.html -> /), da Google vidi jednu adresu;
#  3. /stranica -> interno služi stranica.html.
WEB_CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <rewrite>
      <rules>
        <rule name="index.html na /" stopProcessing="true">
          <match url="^index\\.html$" />
          <conditions><add input="{REQUEST_METHOD}" pattern="^GET$|^HEAD$" /></conditions>
          <action type="Redirect" url="/" redirectType="Permanent" />
        </rule>
        <!-- Adrese starog Mobirise sajta (_source/orig_*) -> nove adrese -->
        <rule name="stari sajt: Tekstovi" stopProcessing="true">
          <match url="^Tekstovi\\.html$" />
          <action type="Redirect" url="/tekstovi" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: O meni" stopProcessing="true">
          <match url="^O meni\\.html$" />
          <action type="Redirect" url="/o-meni" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: Kontakt" stopProcessing="true">
          <match url="^Kontakt\\.html$" />
          <action type="Redirect" url="/kontakt" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: Priručnik" stopProcessing="true">
          <match url="^Priručnik\\.html$" />
          <action type="Redirect" url="/prirucnici" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: Zaglavljena u Moram" stopProcessing="true">
          <match url="^Zaglavljena u Moram\\.html$" />
          <action type="Redirect" url="/prirucnik-moram" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: Testimonijali" stopProcessing="true">
          <match url="^Testimonijali\\.html$" />
          <action type="Redirect" url="/prirucnici" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page6" stopProcessing="true">
          <match url="^page6\\.html$" />
          <action type="Redirect" url="/tekst-burnout" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page7" stopProcessing="true">
          <match url="^page7\\.html$" />
          <action type="Redirect" url="/tekst-davanje" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page8" stopProcessing="true">
          <match url="^page8\\.html$" />
          <action type="Redirect" url="/tekst-odbacenost" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page9" stopProcessing="true">
          <match url="^page9\\.html$" />
          <action type="Redirect" url="/tekst-praznici" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page10" stopProcessing="true">
          <match url="^page10\\.html$" />
          <action type="Redirect" url="/tekst-granice" redirectType="Permanent" />
        </rule>
        <rule name="stari sajt: page11" stopProcessing="true">
          <match url="^page11\\.html$" />
          <action type="Redirect" url="/tekst-singl" redirectType="Permanent" />
        </rule>
        <rule name="ukloni .html" stopProcessing="true">
          <match url="^([^/]+)\\.html$" />
          <conditions><add input="{REQUEST_METHOD}" pattern="^GET$|^HEAD$" /></conditions>
          <action type="Redirect" url="/{R:1}" redirectType="Permanent" />
        </rule>
        <rule name="adresa bez .html" stopProcessing="true">
          <match url="^([^/.]+)/?$" />
          <conditions>
            <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
            <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
            <add input="{REQUEST_FILENAME}.html" matchType="IsFile" />
          </conditions>
          <action type="Rewrite" url="{R:1}.html" />
        </rule>
      </rules>
    </rewrite>
    <defaultDocument enabled="true">
      <files>
        <remove value="index.html" />
        <add value="index.html" />
      </files>
    </defaultDocument>
  </system.webServer>
</configuration>
"""


def write_seo_files(meta):
    """sitemap.xml, robots.txt i (samo za stage) _headers."""
    urls = "".join("  <url><loc>%s%s</loc></url>\n" % (SITE, url(p['slug'])) for p in meta)
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n'
    if NOINDEX:
        # Ne blokira se crawl, da bi Google video noindex i izbacio stranice iz indeksa.
        robots = "User-agent: *\nAllow: /\n"
    else:
        robots = "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE
    io.open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(sitemap)
    io.open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(robots)
    webconfig = os.path.join(OUT, 'web.config')
    if NOINDEX:
        if os.path.exists(webconfig):
            os.remove(webconfig)
    else:
        io.open(webconfig, 'w', encoding='utf-8', newline='\r\n').write(WEB_CONFIG)
    headers = os.path.join(OUT, '_headers')
    if NOINDEX:
        io.open(headers, 'w', encoding='utf-8', newline='\n').write("/*\n  X-Robots-Tag: noindex, nofollow\n")
    elif os.path.exists(headers):
        os.remove(headers)


def build():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    meta = json.load(io.open(os.path.join(PAGES, 'pages.json'), encoding='utf-8'))
    n = 0
    for p in meta:
        body_path = os.path.join(PAGES, p['slug'].replace('.html', '.body.html'))
        body = io.open(body_path, encoding='utf-8').read()
        if '__WEB3FORMS_KEY__' in body:
            body = body.replace('__WEB3FORMS_KEY__', WEB3FORMS_KEY)
            if not WEB3FORMS_KEY:
                sys.stdout.write("UPOZORENJE: WEB3FORMS_KEY nije podesen - forma na /%s nece slati upite.\n" % p['slug'][:-5])
        html = head(p) + header(p['slug']) + body + footer(p.get('extra', ''))
        io.open(os.path.join(OUT, p['slug']), 'w', encoding='utf-8', newline='\n').write(html)
        n += 1
    write_seo_files(meta)
    sys.stdout.write("built %d pages%s\n" % (n, " (noindex)" if NOINDEX else ""))


if __name__ == '__main__':
    build()
