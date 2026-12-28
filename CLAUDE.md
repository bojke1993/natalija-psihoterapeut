# CLAUDE.md

## Projekat

Statični prezentacioni sajt za **dr Nataliju Đurić** (psihoterapija, online
seanse). 15 stranica na srpskom (latinica): 7 u meniju, 2 podstranice (`psihoterapija-za-lekare`, `prirucnik-moram`) + 6 autorskih tekstova.
Prodaje jedan plaćeni PDF priručnik i deli 3 besplatna.

Generiše se Python skriptom bez eksternih zavisnosti. **Nema baze, backend-a,
API-ja, autentifikacije ni analitike.** Jedina forma je zakazivanje na `/kontakt`:
šalje se na Web3Forms (spoljni servis → e-mail), ključ je `WEB3FORMS_KEY` u `build.py`.

**Hosting:** produkcija `drnatalijadjuric.com` je na Beotel Windows hostingu (IIS + Plesk,
FTP). `build.py` za nju pravi `site/web.config` (adrese bez `.html`, 301 sa starih
Mobirise adresa). Stage je Netlify (`SITE_NOINDEX=1`, bez `web.config`).

## Komande

```sh
python build.py              # _pages/ -> site/ (ispisuje "built 15 pages")
python _source/check.py       # provera internih linkova i neiskorišćenih slika
pokreni-sajt.bat              # lokalni server na http://localhost:8080 (dvoklik)

# ručno pokretanje servera (adrese i bez .html, kao Netlify: /tekstovi):
python serve.py               # ili: python serve.py 9000
```

Preduslov je samo Python 3 (potvrđeno 3.12.10). Nema `package.json`, nema
`npm install`, nema test runner-a — `check.py` je jedini test. Sve skripte
(i `serve.py`) se pokreću **iz korena projekta**.

## Mapa foldera

```
build.py           generator (5 funkcija, samo stdlib)
pokreni-sajt.bat   lokalni server za Windows (pokreće serve.py)
serve.py           lokalni server za site/, /stranica -> stranica.html
_pages/            ULAZ — pages.json (metapodaci) + *.body.html (fragmenti <main>)
_source/           ARHIVA starog Mobirise sajta + check.py i extract.py
site/              IZLAZ — ovo se deploy-uje
  *.html           generisano, NE EDITOVATI RUČNO
  assets/css/js    izvorni kod, uređuje se na mestu
  assets/images    22 slike (19 u upotrebi)
  assets/files     3 PDF-a
docs/              detaljna dokumentacija
```

## Kako build radi

`build.py` spoji metapodatke i sadržaj u gotovu stranicu (`build.py:198`):

```python
html = head(p) + header(p['slug']) + body + footer(p.get('extra', ''))
```

Šabloni su Python f-stringovi, ne template engine. `_pages/*.body.html` su
**fragmenti** — počinju posle `<main id="main">`, nisu validan samostalan HTML.

## Ključne konvencije

- **Ne izmišljati tekst.** Na sajt ide isključivo tekst koji je klijentkinja
  dostavila (npr. `STRANICA-*.md`). Bez izmišljenih oznaka iznad naslova,
  podnaslova, natpisa ili opisa — ako tekst nedostaje, izostaviti element ili pitati.
- **Nikad ne editovati `site/*.html`** — prepisuje se pri svakom build-u.
  Sadržaj se menja u `_pages/`, šablon u `build.py`.
- **Ali `site/assets/` JESTE izvorni kod** — `style.css` i `main.js` se
  uređuju direktno tamo; `build.py` ih samo hashuje za cache-busting.
- Navigacija dolazi iz `NAV` (`build.py`), ne iz `pages.json`. Stranica
  može postojati a ne biti u meniju; `NAV_PARENT` + `nav_active()` određuju
  koja stavka menija je aktivna za podstranice i `tekst-*` članke.
- Podaci koji još nisu poznati (mesto, trajanje, cena, mediji) su označeni
  sa `<mark class="todo">` — `grep -rn 'class="todo"' _pages build.py`.
- **Interni linkovi su bez `.html`**: `href="/tekstovi"`, `href="/"` za početnu,
  `href="/psihoterapija#prakticno"`. U `build.py` adresa se pravi sa `url(slug)`.
  `check.py` javlja BROKEN za svaki link koji završava na `.html`.
- Veza sadržaj → fajl je mehanička: `slug.replace('.html', '.body.html')`
  (`build.py:195`).
- CSS je token-driven: `:root` (`style.css:6-54`) → dark override
  (`:56-85`) → komponente. Komponente koriste samo tokene.
- JS ne zna ništa o stranicama — sve ide preko `data-*` hook-ova
  (`data-reveal`, `data-stagger`, `data-count`, `data-copy`, `data-share`,
  `data-single`, `data-year`, `data-buybar-after`, `data-filter-scope`/`data-filter`/
  `data-tags`, `data-async-form`/`data-form-success`/`data-form-error`).
- Tipografija je klasa, ne tag: `<h2 class="h1">` je normalno.
- Sve je UTF-8 sa punom dijakritikom u sadržaju, ali **slug-ovi i imena fajlova
  su bez dijakritike**.
- Izlaz koristi LF (`newline='\n'`, `build.py:199`) i na Windowsu.

## Na šta paziti

- **`digest()` čita iz `site/`, ne iz izvora** (`build.py:12-18`). Posle
  izmene CSS-a ili JS-a **mora se pokrenuti `python build.py`** da se osveži
  `?v=` hash u svim 12 stranica, inače posetioci dobijaju keširanu staru
  verziju.
- **`build.py` ne čisti `site/`.** Stranica uklonjena iz `pages.json` ostaje
  kao zaostali fajl — briše se ručno.
- **Tamna tema zavisi isključivo od JavaScripta.** Nema
  `@media (prefers-color-scheme: dark)` nigde u CSS-u; radi samo preko
  `data-theme` atributa koji postavlja anti-FOUC skript (`build.py:77`).
- **`color-mix()` se koristi na 17 mesta bez `@supports` fallback-a**, među
  njima pozadina `.site-header` (`style.css:316`) i `.buybar` (`:895`). U
  Chrome <111 / Safari <16.2 / Firefox <113 te deklaracije otpadaju i header
  ostaje providan.
- **Dark-mode guard blokovi** (`style.css:622-629` i `:980-986`) imaju
  hardkodovane hex vrednosti izvan token sistema, jer `.card-feature` i
  `.cta-band` koriste `var(--ink)` kao pozadinu. Promena palete zahteva i
  njihovu izmenu.
- **`.card`/`.post`/`.tcard`/`.contact-card`/`.man` dele 5 kopija istog
  boilerplate-a** (`style.css:561`, `:632`, `:830`, `:917`, `:1048`). Promena
  hover ponašanja kartica ide na pet mesta.
- **Breakpoint-ovi se ponavljaju** — `max-width: 900px` postoji u tri odvojena
  bloka. Proveriti postojeći pre otvaranja novog.
- **Klasa `.center` ima tri različita značenja** u zavisnosti od konteksta
  (`style.css:171`, `:186`, `:206`, `:275`).
- **Kontakt podaci su na više mesta** — footer (`build.py:150-155`), drawer
  (`build.py:110-113`), JSON-LD u `pages.json`, i sadržaj stranica. Promena
  telefona ili e-maila zahteva pretragu celog projekta.
- **Nema logovanja ni error reporting-a** — `try/catch` blokovi su namerno
  prazni. `build()` ne hvata greške: nedostajuće polje u `pages.json` ruši
  build sa traceback-om, što je namera.
- **SEO fajlovi se generišu u `build.py`**: `sitemap.xml`, `robots.txt`, a uz
  `SITE_NOINDEX=1` (stage workflow) i `noindex` meta + `site/_headers`.
  JSON-LD članaka (`ogtype: article`) dopunjuje `article_jsonld()`.
- Nove `<img>` treba da imaju `alt` i `width`/`height` (prave dimenzije fajla).

## Poznati otvoreni problemi u kodu

- `_pages/index.body.html:19` ima **dva `style` atributa na istom elementu**;
  HTML parser ignoriše drugi, pa `--d:320ms` reveal delay ne radi.
- 30 identičnih inline SVG zvezda + 14 identičnih `+` ikona — kandidat za
  SVG sprite.
- `--surface-2` i `--r-xs` su definisani ali neiskorišćeni.
- 3 slike u `site/assets/images/` se ne koriste (`check.py` ih javlja).

## Detalji

| Tema | Fajl |
|---|---|
| Slojevi, moduli, tok posete, dijagrami | `docs/ARCHITECTURE.md` |
| Preduslovi, build, pokretanje, konfiguracija | `docs/SETUP.md` |
| Sve stranice, anchor-i, PDF-ovi, eksterni linkovi | `docs/ROUTES.md` |
| Imenovanje, CSS tokeni, JS obrasci, HTML komponente | `docs/CONVENTIONS.md` |

`docs/DATABASE.md` ne postoji — projekat nema bazu.
