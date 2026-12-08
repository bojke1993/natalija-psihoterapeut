# ARHITEKTURA

## Šta ovaj projekat jeste (i nije)

Ovo je **statični prezentacioni sajt** koji se generiše Python skriptom i
servira kao obični HTML fajlovi. Nema servera koji izvršava kod u trenutku
posete.

Posledica: **ne postoji „tok zahteva od URL-a do baze"** u klasičnom smislu.
Nema kontrolera, ruta, servisa, modela, ORM-a, baze, sesija ni
autentifikacije. Potvrđeno pretragom celog repozitorijuma:

| Čega nema | Kako je provereno |
|---|---|
| Baza / ORM | Nema SQL-a, nema modela, nema konekcionog stringa |
| Backend / API | Nema servera osim `python -m http.server` za lokalni pregled |
| Autentifikacija / autorizacija | Nema login-a, nema sesija, nema zaštićenih ruta — svih 12 stranica je javno |
| `<form>` elementi | 0 pogodaka u svih 12 `_pages/*.body.html` i u `site/*.html` |
| Analitika / tracking | Nema `gtag`, GTM, Meta Pixel, Hotjar ni Clarity |
| Build toolchain | Nema `package.json`, `node_modules`, bundlera, lintera |

Zato se arhitektura deli na **dva potpuno odvojena sloja**: build-time
(Python, radi na mašini autora) i run-time (HTML/CSS/JS, radi u pregledaču
posetioca).

---

## Sloj 1 — Build-time

### Tok podataka

```
_pages/pages.json            metapodaci (12 unosa: slug, title, desc, og, jsonld, ...)
_pages/<slug>.body.html      telo stranice (samo sadržaj unutar <main>)
                 |
                 v
          build.py  --  head(p) + header(slug) + body + footer(extra)
                 |
                 v
          site/<slug>.html    kompletna samostalna stranica
```

`build.py` je jedini generator. Ima 5 funkcija i 2 modula podataka:

| Element | Linije | Odgovornost |
|---|---|---|
| `digest(rel)` | `build.py:12-18` | SHA1 hash fajla iz `site/`, prvih 8 znakova — za cache-busting |
| `NAV` | `build.py:20-27` | Lista `(slug, naslov, redni_broj)` — jedini izvor istine za navigaciju |
| `ICON` | `build.py:29-35` | Dict inline SVG markup-a: `fb`, `ig`, `in`, `mail`, `phone` |
| `head(p)` | `build.py:38-83` | Od `<!DOCTYPE>` do otvorenog `<body>`: meta, OG, canonical, favicon, fontovi, CSS link, anti-FOUC skript za temu, JSON-LD |
| `header(slug)` | `build.py:86-131` | Fiksni header sa navigacijom, theme toggle, burger + mobilni drawer; otvara `<main>` |
| `footer(extra)` | `build.py:134-187` | Zatvara `<main>`; footer sa 4 kolone, social linkovi, kontakt; `.totop` dugme; `<script>` za `main.js`; `extra` HTML (buybar) ulazi pre `.totop` |
| `build()` | `build.py:190-201` | Pročita `pages.json`, iterira, upiše fajlove, ispiše broj |

### Kako se šabloni spajaju

Ovo nije template engine — koriste se Python f-stringovi. Slaganje je
konkatenacija u `build()` (`build.py:198`):

```python
html = head(p) + header(p['slug']) + body + footer(p.get('extra', ''))
```

Zato `_pages/*.body.html` fajlovi **nisu validan samostalan HTML** — to su
fragmenti koji počinju odmah posle `<main id="main">` i završavaju pre
`</main>`.

### Aktivna navigaciona stavka

`header(slug)` prima slug trenutne stranice i poredi ga sa svakim unosom u
`NAV` (`build.py:87-93`). Na poklapanje dodaje `class="active"
aria-current="page"` u desktop meniju i `class="d-link active"` u draweru.
Nema JS logike za ovo — razrešava se u build-u.

### Cache-busting

`digest()` čita **već postojeći** fajl iz `site/` i vraća hash. Vrednost ulazi
u `?v=` parametar (`build.py:76` za CSS, `build.py:135` za JS). Ako fajl ne
postoji, `except OSError` vrati `"0"` (`build.py:17-18`) — build ne pada.

> Zamka: `digest()` čita iz `OUT`, ne iz nekog izvornog foldera. U trenutnoj
> postavci CSS i JS žive direktno u `site/assets/`, pa je redosled ispravan —
> ali to znači da `site/assets/` nije generisan sadržaj kao ostatak foldera.

### Metapodaci po stranici

`pages.json` je ugovor između sadržaja i šablona. Polja i upotreba u `head()`:

| Polje | Obavezno | Gde ulazi |
|---|---|---|
| `slug` | da | ime izlaznog fajla, canonical URL, `NAV` poklapanje |
| `title` | da | `<title>`, `og:title` |
| `desc` | da | `<meta description>`, `og:description` |
| `og` | ne (default `assets/images/natali_o_meni.jpeg`) | `og:image` |
| `ogtype` | ne (default `website`) | `og:type` — u upotrebi `article`, `product`, `profile` |
| `jsonld` | ne | ceo `<script type="application/ld+json">` blok, ubacuje se sirov |
| `bodyclass` | ne | atribut na `<body>` — koristi samo `prirucnik-moram` (`has-buybar`) |
| `progress` | ne | `<div class="progress">` odmah posle skip-linka — članci i `tekstovi` |
| `extra` | ne | HTML pre `.totop` — koristi samo `prirucnik-moram` (sticky buybar) |

Strukturirani podaci (Schema.org) pišu se ručno u `pages.json`, po tipu:
`ProfessionalService` (index), `Product` (prirucnik-moram), `Person`
(o-meni), `Article` (6 tekstova). `tekstovi` i `prirucnici` ih ne imaju.

### Provera posle build-a

`_source/check.py` je jedini automatizovani test. Prolazi kroz `site/*.html`,
razrešava svaki lokalni `href`/`src` prema disku i javlja promašaje, pa uporedi
slike na disku sa onima u HTML-u. Vidi `docs/SETUP.md`.

### `_source/` — arhiva, ne deo build-a

`_source/` sadrži 12 HTML fajlova originalnog sajta (`orig_*.html`),
napravljenog u **Mobirise Website Builder v5.7.4**
(`_source/orig_index.html:4` i `:7`), plus `extract.py` (strip HTML tagova u
čist tekst) i dva `.txt` fajla sa ekstrahovanim tekstom. Folder je **izvor
sadržaja za ručnu migraciju** i ne učestvuje u `build.py`.

---

## Sloj 2 — Run-time (pregledač)

Posetilac dobije statičan HTML. Sva interaktivnost je u jednom fajlu:
`site/assets/js/main.js` — 189 linija, vanilla ES5, jedan IIFE, `'use strict'`,
bez zavisnosti, učitan sa `defer`.

### Moduli u `main.js`

| Modul | Linije | Šta radi |
|---|---|---|
| Theme | `main.js:5-18` | `applyTheme()` postavi `data-theme` na `<html>`, upiše u `localStorage` pod ključem `nd-theme` i uskladi `<meta name="theme-color">`. Toggle preko delegiranog klika na `.theme-btn` |
| Header scroll | `main.js:21-55` | Jedan `onScroll()` radi 4 stvari: `.scrolled` na header posle 24px, `.show` na `.totop` posle 600px, širina `.progress` bara, `.show` na `.buybar`. Throttle preko `requestAnimationFrame` + `ticking` flag; listener je `{passive:true}` |
| Mobile drawer | `main.js:58-83` | `.burger` toggluje `.drawer.open` + `body.no-scroll` + `aria-expanded`; stavkama postavi `animationDelay` za stagger; zatvara se na klik na link i na `Escape` |
| Reveal on scroll | `main.js:86-99` | `IntersectionObserver` dodaje `.in` na `[data-reveal]` i prestane da posmatra element. Bez IO podrške svi dobiju `.in` odmah |
| Stagger | `main.js:102-109` | Za svaki `[data-stagger="N"]` postavi `--d: i*N ms` na decu koja imaju `data-reveal` |
| Accordion | `main.js:112-128` | Delegirani klik na `.acc-q`; ako grupa ima `data-single`, zatvori ostale; toggluje `.open` i `aria-expanded` |
| Copy to clipboard | `main.js:131-149` | `[data-copy]` preko `navigator.clipboard`, sa `<textarea>` + `execCommand` fallback-om; `.copy-label` privremeno postane „Kopirano!" na 1800ms |
| Count-up | `main.js:152-175` | `[data-count]` animira od 0 do cilja kroz `requestAnimationFrame`, cubic ease-out, 1300ms; opcioni `data-suffix` |
| Year | `main.js:178-180` | `[data-year]` dobije tekuću godinu — footer copyright |
| Share | `main.js:183-189` | `[data-share]` koristi `navigator.share`; bez podrške postavi `data-copy` na trenutni URL i pozove `click()`, pa posao preuzme copy modul |

### Protokol HTML ↔ JS

Veza je isključivo preko `data-*` atributa i klasa. JS ne zna ništa o
konkretnim stranicama. Hook-ovi u build-u, sa brojem pojava:

| Hook | Pojava | Čita ga |
|---|---|---|
| `data-reveal` | 170 | Reveal modul (vrednosti: bez, `fade`, `left`, `right`, `zoom`) |
| `data-theme` | 24 | Theme modul (atribut na `<html>`) |
| `data-stagger` | 19 | Stagger modul |
| `data-year` | 12 | Year modul |
| `data-share` | 6 | Share modul |
| `data-count` | 4 | Count-up modul |
| `data-suffix` | 2 | Count-up modul |
| `data-single` | 2 | Accordion modul |
| `data-copy` | 2 | Copy modul |
| `data-buybar-after` | 1 | Scroll modul (`prirucnik-moram`) |

### Anti-FOUC za temu

Tema se mora primeniti **pre** prvog paint-a, zato u `<head>` postoji mali
blocking skript (`build.py:77`) koji pročita `localStorage['nd-theme']` i
odmah postavi atribut. Ostatak JS-a ide sa `defer`.

Važno: **nema `@media (prefers-color-scheme: dark)` nigde u CSS-u**. Tamna
tema zavisi isključivo od `data-theme` atributa, tj. od JavaScripta. Korisnik
sa sistemskom tamnom preferencom koji nije ručno kliknuo toggle dobija svetlu
temu.

### CSS sloj

`site/assets/css/style.css` (1212 linija) je ručno pisan dizajn-sistem u 24
sekcije sa banner komentarima. Arhitektura u tri nivoa:

1. **Tokeni** (`style.css:6-54`) — ~40 CSS custom properties na `:root`: boje
   (bg / ink / line / brand / accent), 4 shadowa, 6 radiusa, `--container`,
   `--gutter`, `--nav-h`, 2 easing funkcije, 2 font stack-a.
2. **Dark override** (`style.css:56-85`) — redefiniše 20 varijabli +
   `color-scheme`. Radiusi, spacing i fontovi se ne menjaju.
3. **Komponente** — svaka koristi samo tokene.

Detalji tokena, komponenti i breakpoint-ova: `docs/CONVENTIONS.md`.

---

## Tok jedne posete (end-to-end)

```
1. Pregledač traži  GET /tekst-granice.html
2. Hosting vrati statični fajl iz site/ — nema izvršavanja koda
3. <head> parsira:
     - blocking skript pročita localStorage['nd-theme'] -> data-theme
     - preconnect + Google Fonts (Fraunces, DM Sans)
     - style.css?v=<sha1>
     - JSON-LD (Article)
4. <body> renderuje: skip-link, .progress bar, fiksni header, <main>, footer
5. main.js (defer) se izvrši:
     - IntersectionObserver poveže [data-reveal] -> .in pri skrolu
     - [data-year] dobije tekuću godinu
     - scroll listener aktivira .scrolled / .totop / .progress
6. Interakcije ostaju lokalne: tema u localStorage, akordeon u DOM klasama,
   copy u clipboard. Nijedna ne šalje zahtev nazad.
```

**Jedina izlazna putanja podataka sa sajta** je korisnikov klik na eksterni
link: Google Form za poručivanje priručnika
(`_pages/prirucnik-moram.body.html:367`), `mailto:`, `tel:`, `viber://`,
`wa.me` ili društvene mreže. Vidi `docs/ROUTES.md`.

---

## Dijagram slojeva

```
+- BUILD-TIME (Python 3, lokalno) ---------------------------+
|                                                            |
|  _pages/pages.json  --+                                    |
|  _pages/*.body.html --+--> build.py --> site/*.html        |
|  site/assets/*  ------+      (digest za ?v=)               |
|                                                            |
|  _source/*  --> extract.py --> *.txt   (ručna migracija,   |
|                                         van build-a)       |
|  site/*.html --> _source/check.py --> report linkova       |
+------------------------------------------------------------+
                      | kopiranje na hosting (nije u kodu)
                      v
+- RUN-TIME (pregledač) -------------------------------------+
|                                                            |
|  site/<slug>.html                                          |
|      +-- style.css        tokeni -> dark override -> komp. |
|      +-- main.js          10 modula, data-* hook-ovi       |
|      +-- assets/images/   19 slika u upotrebi (od 22)      |
|      +-- assets/files/    3 PDF-a (direktan download)      |
|                                                            |
|  localStorage['nd-theme']  <- jedino trajno stanje         |
|                                                            |
|  izlaz:  Google Form - mailto - tel - viber - wa.me        |
+------------------------------------------------------------+
```

---

## Otvorena pitanja

- **Deploy nije opisan u kodu** — nema CI-ja, deploy skripte ni hosting
  konfiguracije. Jedini trag produkcije je `SITE` u `build.py:10`.
- **`digest()` čita iz `site/`, ne iz izvora CSS-a/JS-a.** Trenutno nema
  razlike jer su CSS i JS već u `site/assets/`, ali nije jasno je li to namera
  ili prelazno stanje — `site/` je u svemu ostalom generisan folder.
- **`build.py` ne čisti `site/`.** Nije jasno kako se uklanja stranica —
  verovatno ručnim brisanjem.
- **Zašto je `check.py` u `_source/`** (folderu sa arhivom starog sajta), a ne
  pored `build.py`?
- **Da li `_source/` treba da ostane u repozitorijumu?** Sadrži kompletan
  stari Mobirise sajt, koji više ne učestvuje ni u build-u ni u deploy-u.
- `--brand-2`, `--surface-2` i `--r-xs` definisani su u tokenima, ali se nigde
  u `style.css` ne koriste — nije jasno jesu li zaostali ili rezervisani.
