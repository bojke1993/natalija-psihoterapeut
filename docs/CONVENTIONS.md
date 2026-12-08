# KONVENCIJE

Obrasci koji se stvarno ponavljaju u kodu. Sve navedeno je provereno u
fajlovima; gde obrazac nije konzistentan, to je izričito rečeno.

---

## 1. Imenovanje fajlova

| Obrazac | Primer | Pravilo |
|---|---|---|
| Stranica (izlaz) | `tekst-granice.html` | kebab-case, bez dijakritike, `.html` ekstenzija u URL-u |
| Telo stranice | `tekst-granice.body.html` | ime izlaznog fajla + `.body` infiks; veza je mehanička: `p['slug'].replace('.html', '.body.html')` (`build.py:195`) |
| Članak | `tekst-<tema>.html` | prefiks `tekst-` označava blog članak |
| Arhiva starog sajta | `orig_<Ime>.html` | prefiks `orig_` u `_source/` |
| Folder sa ulazom | `_pages/`, `_source/` | donja crta = „nije deo izlaza" |

PDF fajlovi u `assets/files/` **ne poštuju jednu konvenciju**:
`sta_je_psihoterapija.pdf` (snake_case), `prirucnik_granice.pdf` (snake_case),
`Kako-danesagori.pdf` (veliko slovo + crtica + spojene reči). Isto važi za
slike: `natali_o_meni.jpeg`, `granice-blog.jpg`, `1-1160x773.jpg`,
`Dragana.jpg`, `kako-da-ne-sagoris-mockup-1160x929.jpg`.

Slike sa dimenzijama u imenu (`1-1160x773.jpg`) su zaostale iz starog Mobirise
sajta — sufiks je originalna veličina, ne nužno prikazana.

---

## 2. Struktura projekta

```
build.py              generator — jedini Python fajl u korenu
pokreni-sajt.bat      lokalni server za Windows (dvoklik)
_pages/               ULAZ: sadržaj
  pages.json          metapodaci svih stranica
  *.body.html         fragmenti <main> sadržaja
_source/              ARHIVA: stari Mobirise sajt + pomoćne skripte
  orig_*.html         12 originalnih stranica
  extract.py          HTML -> čist tekst
  check.py            provera linkova i slika u site/
  *.txt               ekstrahovan tekst
site/                 IZLAZ: ovo se deploy-uje
  *.html              12 generisanih stranica — NE EDITOVATI RUČNO
  assets/css/         style.css (1212 linija) — ručno se uređuje na mestu
  assets/js/          main.js (189 linija) — ručno se uređuje na mestu
  assets/images/      22 slike
  assets/files/       3 PDF-a
docs/                 ova dokumentacija
```

Asimetrija koju treba znati: `site/*.html` je **generisan** (prepisuje se pri
svakom build-u), a `site/assets/` je **izvorni kod** (`build.py` ga nikad ne
dira, samo hashuje). Oba žive u istom folderu.

---

## 3. Ugovor `pages.json`

Svaki unos je objekat; `build()` čita polja preko `p['...']` (obavezna) i
`p.get('...', default)` (opciona):

```json
{
  "slug": "tekst-granice.html",
  "title": "...",
  "desc": "...",
  "og": "assets/images/granice-blog.jpg",
  "ogtype": "article",
  "progress": "<div class=\"progress\" aria-hidden=\"true\"></div>",
  "jsonld": "<script type=\"application/ld+json\">{...}</script>"
}
```

Pravila:

- `slug`, `title`, `desc` su **obavezna** — bez njih `head()` baca `KeyError`.
- `jsonld`, `progress`, `extra`, `bodyclass` su **sirov HTML** koji se ubacuje
  bez escape-ovanja. Unutrašnji navodnici se escape-uju kao `\"`.
- `bodyclass` mora da počinje razmakom jer se spaja direktno na `<body>`:
  `" class=\"has-buybar\""` (`build.py:79`).
- Redosled unosa u `pages.json` ne utiče na navigaciju — nju kontroliše `NAV`
  u `build.py:20-27`. **Stranica može postojati u `pages.json` a ne biti u
  meniju** (tako je sa svih 6 članaka).
- Dodavanje stranice u `NAV` bez odgovarajućeg unosa u `pages.json` daje
  neispravan link u svim menijima.

---

## 4. CSS — token sistem

`site/assets/css/style.css` je organizovan u 24 sekcije sa
`/* ---------- Naziv ---------- */` banner komentarima. Hijerarhija je blago
nekonzistentna: podsekcije (`/* Mobile drawer */` na `:405`,
`/* Sticky buy bar */` na `:892`) koriste kratak komentar bez crtica.

### Tri nivoa

1. **Tokeni** — `:root` (`style.css:6-54`), ~40 custom properties
2. **Dark override** — `:root[data-theme="dark"]` (`style.css:56-85`),
   redefiniše 20 varijabli + `color-scheme`
3. **Komponente** — koriste isključivo tokene

### Grupe tokena

| Grupa | Linije | Primeri |
|---|---|---|
| Pozadine / površine | `:8-12` | `--bg: #FBF8F4`, `--bg-2`, `--bg-3`, `--surface`, `--surface-2` |
| Tekst | `:14-16` | `--ink: #241E1A`, `--ink-2`, `--ink-3` |
| Linije | `:18-19` | `--line: rgba(36,30,26,.10)`, `--line-2` |
| Brand | `:21-24` | `--brand: #A2563B`, `--brand-2`, `--brand-soft`, `--brand-tint` |
| Akcent | `:26-28` | `--accent: #3C5A50`, `--accent-soft`, `--gold: #C09353` |
| Senke | `:30-33` | `--shadow-sm` … `--shadow-xl`, svaka dvoslojna |
| Radius | `:35-40` | `--r-xs: 8px` … `--r-xl: 36px`, `--r-full: 999px` |
| Layout | `:42-45` | `--container: 1240px`, `--gutter: clamp(20px,5vw,48px)`, `--nav-h: 76px` |
| Easing | `:47-48` | `--ease`, `--ease-out` |
| Fontovi | `:50-51` | `--font-display` (Fraunces), `--font-body` (DM Sans) |

U dark override-u se **ne menjaju** radiusi, spacing, easing i fontovi — samo
boje i senke. To je namerno i treba ga poštovati.

**Nema spacing scale tokena** (`--space-1..8`). Rastojanja su `clamp()`
vrednosti upisane direktno u pravila. To je najveća praznina u sistemu.

### Lokalni token kao component API

`.btn` definiše `--btn-bg` / `--btn-fg` na sebi (`style.css:214-215`), a
varijante ih samo prepišu (`:251-252`, `:258`, `:262-263`). Lep obrazac —
koristiti ga za nove varijante dugmeta umesto novih selektora sa bojama.

### Dark-mode „guard" blokovi

Dve komponente koriste `var(--ink)` kao **pozadinu**, pa bi im u tamnoj temi
pozadina postala svetla a tekst nečitljiv. Rešeno hardkodovanim hex
vrednostima sa komentarom zašto:

- `.card-feature` — `style.css:622-629`, zaključan na `#2B211C`
- `.cta-band` — `style.css:980-986`, isti guard

Ako se paleta menja, **ove vrednosti se moraju menjati ručno** jer su izvan
token sistema.

### `!important`

Samo 6 pojava. Pet je u `prefers-reduced-motion` bloku
(`style.css:1193-1198`), gde je idiomatski i neophodan. Šesti je na
`style.css:986` (`.cta-band` tekst u dark temi) i **suvišan je** — selektor
`:root[data-theme="dark"] .cta-band .lead` ima specifičnost 0,3,1 i pobeđuje
`.lead` (0,1,0) i bez njega.

### Breakpoint-ovi

16 `@media` blokova, svi `max-width` (desktop-first), **12 različitih
vrednosti, nesortirani**:

| Grupa | Vrednosti | Šta kontroliše |
|---|---|---|
| Nav | 1180 (range sa min 1041), 1040 | Zbijanje nav linkova, prelaz na burger |
| Desktop → tablet | 940, 900 (3×), 800, 760 | Hero, grid kolapsi, bento, split, `.post.wide` |
| Tablet → mobil | 640, 620 (2×), 600, 560, 540 | Hero badge, grid na 1 kolonu, step, buybar, footer |
| A11y | `prefers-reduced-motion: reduce` | Gasi animacije (`style.css:1191-1199`) |

`max-width: 900px` se pojavljuje u tri odvojena bloka (`:195`, `:605`, `:679`),
`620px` u dva (`:198`, `:911`). Pri dodavanju pravila **proveriti da li
breakpoint već postoji** pre nego što se otvori novi blok.

### Dupliranje koje treba znati

`.card` (`:561`), `.post` (`:632`), `.tcard` (`:830`), `.contact-card`
(`:917`) i `.man` (`:1048`) dele skoro identičan blok od ~7 linija: `surface` +
`line` + `--r-lg` + `--shadow-sm` + isti transition + isti hover lift. **Pet
kopija istog koda.** Promena hover ponašanja kartica zahteva izmenu na pet
mesta.

### Klasa `.center` ima tri značenja

- `.center` globalno (`:206`) — `text-align: center`
- `.kicker.center` (`:171`) i `.btn-row.center` (`:275`) —
  `justify-content: center`
- `.section-head.center` (`:186`) — `margin-inline: auto` + `text-align`

Element koji ima i `.btn-row` i `.center` dobija oba pravila. Pri dodavanju
nove `.center` varijante proveriti šta već postoji.

### Z-index skala (nedokumentovana u kodu, ali koherentna)

```
-2  .hero-bg        1   .showcase img    90  .buybar
-1  .btn::after     3   .hero-badge      99  .drawer
-1  .img-deco      88   .totop          100  .site-header
                                        101  .progress
                                        200  .skip
```

Nema z-index tokena — vrednosti su raspršene. `.drawer` (99) je namerno ispod
`.site-header` (100) da burger ostane klikabilan.

---

## 5. CSS — naming komponenti

Ne BEM, nego kratki prefiksi + modifikatori:

| Obrazac | Primer |
|---|---|
| Blok | `.card`, `.post`, `.man`, `.tcard`, `.acc`, `.offer`, `.steps` |
| Dete | `.card-ico`, `.post-img`, `.post-body`, `.man-cover`, `.acc-q`, `.step-n` |
| Modifikator (odvojena klasa) | `.btn-ghost`, `.btn-sm`, `.post.wide`, `.checks.neg`, `.card-ico.gold` |
| Stanje | `.open`, `.in`, `.show`, `.active`, `.scrolled`, `.done`, `.no-scroll` |
| Utility | `.mt-s/.mt-m/.mt-l`, `.flex`, `.gap-s`, `.sr-only`, `.maxw-60`, `.tint` |
| Tipografija kao klasa | `.h1`, `.h2`, `.h3`, `.h4`, `.lead`, `.kicker`, `.small`, `.muted` |

Tipografija se **ne vezuje za tag** — `<h2 class="h1">` je uobičajeno, pa
semantika naslova i vizuelna veličina ostaju nezavisne.

---

## 6. JS — obrasci

Ceo `main.js` prati četiri pravila:

**1. Delegirani klik umesto po-elementu listenera.** Theme, akordeon, copy i
share su jedan `document.addEventListener('click', ...)` sa
`e.target.closest('...')` (`main.js:12`, `:113`, `:132`, `:184`). Zato novi
HTML ubačen posle load-a automatski radi.

**2. Jedan throttled scroll handler za sve.** `onScroll()` (`main.js:27-50`)
radi 4 nepovezana posla; throttle je `requestAnimationFrame` + `ticking` flag
(`main.js:51-57`), listener `{passive:true}`. **Novo scroll ponašanje ide u
`onScroll()`, ne u novi listener.**

**3. Null-guard pre svake upotrebe.** Svi `querySelector` rezultati se čuvaju
u varijablu i proveravaju: `if (header) ...`, `if (toTop) ...`
(`main.js:22-25`, `:29-30`). Isti fajl ide na svih 12 stranica, a većina
elemenata postoji samo na nekima.

**4. Graceful degradation, ne polyfill.** Svaka moderna API ima granu za
odsustvo:

| API | Fallback | Linija |
|---|---|---|
| `localStorage` | `try/catch`, tiho se ignoriše | `main.js:8`, `build.py:77` |
| `IntersectionObserver` | svi `[data-reveal]` odmah dobiju `.in` | `main.js:87`, `:97-99` |
| `navigator.clipboard` | `<textarea>` + `document.execCommand('copy')` | `main.js:144-149` |
| `navigator.share` | prebaci se na copy modul preko `data-copy` | `main.js:185-189` |
| `digest()` (build) | `except OSError` vrati `"0"` | `build.py:17-18` |

### Obrada grešaka i logovanje

**Nema logovanja — nigde.** Nema `console.log`, `console.error`, nema
`window.onerror`, nema error reporting servisa. Greške su tihe po dizajnu:
`try/catch` blokovi su prazni (`main.js:8`, `:138`, `:147`), `.catch(function(){})`
je prazan (`main.js:145`, `:186`).

U Python-u je isto minimalno: jedini `except` je `OSError` u `digest()`.
`build()` ne hvata ništa — nedostajuće polje u `pages.json` ili nepostojeći
`.body.html` fajl ruše build sa traceback-om, što je namerno (greška u
sadržaju treba da bude vidljiva).

### `data-*` kao jedini ugovor

JS ne sme da zna ništa o konkretnim stranicama. Nova interakcija se dodaje kao
novi `data-*` hook, ne kao selektor po stranici. Postojeći hook-ovi su
izlistani u `docs/ARCHITECTURE.md`.

---

## 7. Ponavljajući HTML obrasci

Osam obrazaca se kopira kroz `_pages/*.body.html`. Pri dodavanju sadržaja
treba kopirati postojeći primer, ne pisati novi.

### Kartica teksta `.post` — 24 pojave

```html
<a class="post" href="tekst-X.html" data-reveal>
  <div class="post-img">
    <img src="..." alt="..." loading="lazy" width="1160" height="773">
    <span class="post-tag">TAG</span>
  </div>
  <div class="post-body">
    <h3>Naslov</h3>
    <p>Izvod</p>
    <div class="post-meta">
      <span class="tlink">Pročitaj <span class="arw">&rarr;</span></span>
      <span class="rt">N min čitanja</span>
    </div>
  </div>
</a>
```

Ceo blok je `<a>` — cela kartica je klikabilna. Varijanta `.post.wide` sa
`grid-column:1/-1` (`tekstovi.body.html:20`). U „Nastavi da čitaš" blokovima
koristi se skraćena verzija bez `<p>` i bez `.rt`.

### CTA band — 3 pojave (`index:362`, `o-meni:162`, `tekstovi:100`)

`section.section.tight[.tint] > .container > .cta-band[data-reveal="zoom"]` sa
`.kicker.center`, `h2.h1.mt-s`, `p.lead.mt-s` i `.btn-row.center.mt-m` sa dva
dugmeta. Inline `style="color:rgba(255,255,255,.78)"` je ponovljen 3× —
kandidat za CSS klasu.

### Page-hero + crumbs — 10 pojava (sve sem `index` i `prirucnik-moram`)

```html
<section class="page-hero">
  <div class="hero-bg" aria-hidden="true"><span class="blob b1"></span><span class="blob b2"></span></div>
  <div class="container narrow">
    <div class="crumbs" data-reveal="fade"><a href="index.html">Početna</a> <span>/</span> ...</div>
    <span class="kicker mt-s" data-reveal="fade">...</span>
    <h1 class="h1" data-reveal style="--d:70ms">...</h1>
  </div>
</section>
```

### Testimonial `.tcard` — 6 pojava

`article.tcard > .stars[aria-label="5 od 5"]` (5 inline SVG zvezda) +
`blockquote` + `.tperson` (slika + ime + titula). **30 identičnih kopija SVG
path-a zvezde** u projektu.

### Akordeon `.acc` — 2 grupe, 14 pitanja

```html
<div class="acc" data-single data-reveal>
  <div class="acc-item open">
    <button class="acc-q" type="button" aria-expanded="true">Pitanje
      <span class="acc-ico" aria-hidden="true"><svg>...</svg></span>
    </button>
    <div class="acc-a"><div><div class="inner"><p>Odgovor</p></div></div></div>
  </div>
</div>
```

Tri ugnježdena `<div>` u `.acc-a` su neophodna za `grid-template-rows: 0fr → 1fr`
animaciju (`style.css:816-819`) — ne uprošćavati.

### Kartica besplatnog priručnika `.man` — 6 pojava

`article.man > .man-cover` (slika + `.free` badge) + `.man-body` (opcioni
`.pill.ghost`, naslov, opis, `a.btn[download]` na PDF). Razlika između
`index` i `prirucnici`: `h3.h4` vs `h2.h3`, `btn-ghost btn-sm` vs `btn`.

### Ostalo

- `.quote-block` sa `<span class="quote-mark" aria-hidden="true">„</span>` — 8 pojava
- `.note` (istaknuti CTA/disclaimer unutar teksta) — 13 pojava
- `ul.checks > li > span.ck > svg` + negativna varijanta `.checks.neg` — `prirucnik-moram`
- `.steps` / `.step` / `.step-n` — `prirucnik-moram:104` (4 koraka) i `:353` (3)
- `.article-meta` zaglavlje članka — 6 identičnih pojava (`tekst-*:7-13`)
- Split-header (naslov levo + `tlink` desno) sa istim 110-znakovnim inline
  stilom — 7 pojava

---

## 8. Inline stilovi

**Nema inline `<script>` ni `<style>` tagova** nigde u `_pages/*.body.html` —
nula pojava. Ali inline `style="..."` atributi se koriste intenzivno (~120
pojava). Prihvaćeni obrasci:

| Obrazac | Namena | Pojava |
|---|---|---|
| `style="--d:NNms"` | reveal delay za pojedinačni element | ~30 |
| `style="max-width:NNNpx"` | ograničenje širine hero teksta | 5 |
| `style="position:relative"` | na `.split-img` zbog `.img-deco` | 5 |
| `style="align-items:..."` | poravnanje split/grid sekcija | 8 |
| `style="color:var(--brand)"` | na `em.italic-serif` u naslovima | 4 |
| `style="align-self:flex-start"` | PDF dugmad u `.man-body` | 6 |
| `style="padding-top:clamp(...)"` | fino doterivanje sekcija | 9 |
| `style="position:sticky;top:calc(var(--nav-h) + 30px)"` | sticky FAQ kolona | `index:277` |

Inline stilovi koji referenciraju CSS varijable (`var(--nav-h)`, `var(--brand)`,
`var(--shadow-xl)`) su u redu — ne izlaze iz token sistema. Hardkodovane
vrednosti (`rgba(255,255,255,.78)` u CTA band-u) jesu odstupanje.

---

## 9. Pristupačnost — ustanovljena praksa

Obrasci koji se dosledno poštuju i treba ih nastaviti:

- `<a class="skip" href="#main">` kao prvi element u `<body>` (`build.py:80`)
- `aria-hidden="true"` na svakom dekorativnom SVG-u, `.blob`, `.quote-mark`,
  `.card-num`, `.acc-ico`, `.dot` — 40 pojava
- `aria-label` na svakom dugmetu/linku bez teksta (theme toggle, burger,
  `.totop`, social ikone)
- `aria-expanded` na `.burger` i svim `.acc-q`, JS ga toggluje
- `aria-current="page"` na aktivnoj nav stavci (`build.py:88`)
- `:focus-visible` globalno (`style.css:120-124`)
- `prefers-reduced-motion` blok koji i `[data-reveal]` vraća na `opacity: 1`
  (`style.css:1197`) — bez toga bi reveal elementi ostali nevidljivi
- `lang="sr-Latn-RS"` na `<html>` (`build.py:39`)
- `rel="noopener"` na svakom `target="_blank"` linku

Odstupanja koja postoje u kodu: 18 slika u „Nastavi da čitaš" karticama ima
`alt=""` iako su sadržajne (kartica je link), a `width`/`height` nedostaju na
~28 pojava `<img>`.

---

## 10. Jezik i tekst

- Sadržaj je **srpski, latinica, sa punom dijakritikom** (č, ć, ž, š, đ) —
  i u sadržaju i u `pages.json`.
- Svi fajlovi su **UTF-8**; `build.py` to eksplicitno zadaje pri čitanju i
  pisanju (`encoding='utf-8'`), a izlaz koristi `newline='\n'` (`build.py:199`)
  — LF i na Windowsu.
- Pomoćne skripte u `_source/` prepakuju `sys.stdout` u UTF-8
  (`check.py:2`, `extract.py:2`) jer Windows konzola podrazumevano nije UTF-8.
- **Imena fajlova i slug-ovi su bez dijakritike** (`prirucnik-moram.html`, ne
  `priručnik-moram.html`) — jedini izuzetak je zaostali
  `_source/orig_Priru%C4%8Dnik.html` sa URL-enkodovanim imenom.
- Tipografski znakovi se koriste doslovno u izvoru, ne kao entiteti: `„ "` za
  navodnike, `—` za pauzu. Izuzetak je `&rarr;` i `→` u `.arw` elementima.

---

## 11. Checklist za uobičajene izmene

**Nova stranica:**
1. Napraviti `_pages/<slug>.body.html` (fragment, bez `<html>`/`<head>`/`<main>`)
2. Dodati unos u `_pages/pages.json` (minimum `slug`, `title`, `desc`)
3. Ako ide u meni — dodati torku u `NAV` (`build.py:20-27`)
4. `python build.py`
5. `python _source/check.py`

**Novi članak:** kopirati postojeći `_pages/tekst-*.body.html` kao skelet,
dodati `ogtype: "article"`, `progress` i `jsonld` tipa `Article` u `pages.json`,
pa dodati karticu u `tekstovi.body.html` i u „Nastavi da čitaš" blokove drugih
članaka (povezivanje je ručno, nema automatske liste).

**Izmena stila:** uređivati `site/assets/css/style.css` direktno, pa pokrenuti
`python build.py` da se osveži `?v=` hash u svim stranicama.

**Izmena kontakt podatka:** telefon i e-mail su na više mesta — footer
(`build.py:150-155`), drawer (`build.py:110-113`), JSON-LD u `pages.json`, i
sadržaj stranica. Pretražiti ceo projekat, ne menjati samo jedno mesto.

---

## Otvorena pitanja

- **Zašto se `site/assets/` uređuje ručno a `site/*.html` generiše?** Nije
  jasno je li `site/assets/` namerno izvorni folder ili bi trebalo da pređe u
  `_assets/` sa kopiranjem u build-u.
- **Nema lintera ni formatera** (`.editorconfig`, Prettier, Stylelint, Black) —
  nije jasno kako se održava konzistentnost formatiranja.
- Nema dogovora o veličini slika: `sta_je_psihoterapija.pdf` je 21 MB, a
  `granice-blog.jpg` 717 KB — nije jasno postoji li gornja granica.
- Nije jasno zašto `prirucnik-moram.html` namerno nema `.crumbs` i link na
  početnu (izolovan landing) — to je odstupanje od obrasca svih drugih
  unutrašnjih stranica.
