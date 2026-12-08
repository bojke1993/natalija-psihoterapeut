# SETUP — podešavanje i pokretanje

Projekat je statični sajt koji se generiše Python skriptom. Nema baze, nema
backend servisa, nema `npm install`. Sve što treba je Python 3.

---

## 1. Preduslovi

| Alat | Verzija | Napomena |
|---|---|---|
| Python | 3.x | U ovom okruženju potvrđeno 3.12.10 (`python --version`) |
| Pregledač | bilo koji moderan | Vidi "Podrška pregledača" niže |

`build.py` uvozi isključivo standardnu biblioteku (`os`, `io`, `re`, `json`,
`sys`, `hashlib` — `build.py:3`). **Nema `requirements.txt` ni virtualnog
okruženja** jer nema eksternih zavisnosti.

Jedina zavisnost u runtime-u je Google Fonts (Fraunces + DM Sans), koji se
učitava sa `fonts.googleapis.com` (`build.py:75`). Bez interneta sajt radi, ali
pada na fallback fontove (Georgia / Segoe UI).

---

## 2. Build

Iz korena projekta:

```sh
python build.py
```

Skripta pročita `_pages/pages.json`, za svaki unos spoji šablon sa
`_pages/<slug>.body.html` i upiše rezultat u `site/<slug>`. Na kraju ispiše
`built 12 pages`.

Build je **idempotentan i determinističan** — isti ulaz daje bajt-identičan
izlaz. Jedini izvor promene bez promene sadržaja je `digest()`
(`build.py:12-18`), koji računa SHA1 hash CSS-a i JS-a za cache-busting; ako se
`style.css` promeni, menja se `?v=` parametar u svim 12 stranica.

> `build.py` ne briše `site/`. Stranica uklonjena iz `pages.json` ostaje kao
> zaostali fajl u `site/` — treba je obrisati ručno.

---

## 3. Lokalno pokretanje

### Najlakše — `.bat` fajl

Dvoklik na `pokreni-sajt.bat`. Skripta uđe u `site/`, proveri da postoji
`index.html`, otvori pregledač na `http://localhost:8080` i pokrene server.
Server radi dok je prozor otvoren; `Ctrl+C` ili zatvaranje prozora ga gasi.

### Ručno

```sh
cd site
python -m http.server 8080 --bind 127.0.0.1
```

Pa otvoriti `http://localhost:8080`.

Server **mora** da se pokrene iz `site/`, ne iz korena — sve putanje u HTML-u
su relativne prema `site/` (`assets/css/style.css`, `index.html`, ...).

> Otvaranje `site/index.html` direktno preko `file://` uglavnom radi, ali
> `localStorage` (pamćenje teme) i `navigator.clipboard` se u nekim
> pregledačima ponašaju drugačije na `file://` protokolu. Za realan test
> koristiti HTTP server.

---

## 4. Provera integriteta

```sh
python _source/check.py
```

Skripta radi dve stvari (`_source/check.py`):

1. Prođe kroz svih `site/*.html`, izvuče svaki `href`/`src` koji nije
   `http`, `mailto:`, `tel:`, `viber:`, `data:` ili `//`, i proveri da taj fajl
   postoji na disku. Ispiše `BROKEN <fajl> -> <putanja>` za svaki promašaj.
2. Uporedi slike u `site/assets/images/` sa onima koje se stvarno pojavljuju u
   HTML-u, i izlista neiskorišćene.

Očekivani izlaz na trenutnom stanju:

```
OK: all internal links + assets resolve

images used: 19 / 22
unused: 1jelena-crop-400x389.jpg, 2anita-crop-208x208.jpg, 4aleksandra-600x600.jpg
```

**Ovo je jedini test u projektu.** Nema unit testova, nema test runner-a, nema
lintera.

Mora se pokrenuti iz korena projekta — putanja `OUT = 'site'`
(`_source/check.py:3`) je relativna prema radnom direktorijumu.

---

## 5. Konfiguracioni parametri

Nema `.env` fajla, nema config fajla. Sve je u kodu:

### U `build.py`

| Parametar | Linija | Vrednost | Čemu služi |
|---|---|---|---|
| `BASE` | `build.py:6` | folder `build.py` | Koren projekta |
| `PAGES` | `build.py:7` | `_pages` | Ulazni folder |
| `OUT` | `build.py:8` | `site` | Izlazni folder |
| `SITE` | `build.py:10` | `https://drnatalijadjuric.com` | Produkcijski domen — ulazi u `<link rel="canonical">`, `og:url` i `og:image`. **Menja se samo ovde.** |
| `NAV` | `build.py:20-27` | 6 torki `(slug, naslov, broj)` | Glavna navigacija; isti spisak hrani i desktop meni i mobilni drawer |
| `ICON` | `build.py:29-35` | dict inline SVG | Ikonice: `fb`, `ig`, `in`, `mail`, `phone` |

### U `_pages/pages.json`

Po stranici se podešava (vidi `docs/ROUTES.md` za vrednosti i
`docs/CONVENTIONS.md` za kontrakt polja): `slug`, `title`, `desc`, `og`,
`ogtype`, `jsonld`, `bodyclass`, `progress`, `extra`.

### Hardkodovani kontakt podaci

Telefon, e-mail, Viber i WhatsApp su upisani direktno u footer
(`build.py:150-155`), u drawer (`build.py:110-113`) i u JSON-LD u
`pages.json`. Promena telefona ili e-maila zahteva izmenu **na više mesta** —
nije centralizovano.

### Boje za `theme-color`

`#FBF8F4` (svetla) je u `<meta name="theme-color">` (`build.py:49`), a par
`#131110` / `#FBF8F4` se postavlja iz JS-a pri promeni teme
(`site/assets/js/main.js:11`). Ako se paleta menja, ove vrednosti se menjaju
odvojeno od CSS tokena.

---

## 6. Podrška pregledača

Projekat se oslanja na nekoliko relativno novih CSS funkcija bez fallback-a.
Praktične granice:

| Funkcija | Gde | Minimum |
|---|---|---|
| `color-mix()` | 17 mesta, uključujući pozadinu `.site-header` (`style.css:316`) i `.buybar` (`style.css:895`) | Chrome 111, Safari 16.2, Firefox 113 |
| `grid-template-rows: 0fr → 1fr` tranzicija | akordeon (`style.css:816-819`) | Chrome 117, Safari 17.2, Firefox 120 |
| `text-wrap: balance/pretty` | `style.css:133, 146, 991` | bezbedno degradira |

Ispod tih verzija `color-mix` deklaracije se odbacuju, pa `header` i `buybar`
ostaju bez pozadine. Vidi `docs/CONVENTIONS.md`.

JavaScript je pisan u ES5 stilu (`var`, IIFE), ali koristi
`Element.closest()`, `IntersectionObserver`, `navigator.clipboard`,
`navigator.share` i `NodeList.forEach` — svi imaju proveru ili `try/catch`
osim `closest()` i `NodeList.forEach`.

---

## 7. Deploy

**Nije dokumentovano u kodu.** U repozitorijumu nema CI konfiguracije, nema
`CNAME`, `.nojekyll`, `netlify.toml`, `vercel.json` ni deploy skripte. Jedini
trag produkcije je konstanta `SITE` u `build.py:10`.

Mehanički, deploy znači prebaciti sadržaj foldera `site/` na statični hosting.
Vidi "Otvorena pitanja".

---

## Otvorena pitanja

- **Kako se sajt deploy-uje na `drnatalijadjuric.com`?** Nema nikakve deploy
  konfiguracije ni skripte u repozitorijumu.
- **Ne postoji `site/robots.txt` ni `site/sitemap.xml`**, a sve stranice imaju
  `canonical` i OG metapodatke — da li se generišu negde drugde ili ih nema?
- **Ne postoji `site/404.html`.** Ponašanje na nepostojećem URL-u zavisi
  isključivo od hostinga.
- **Nema verzionisanja** — projekat nije git repozitorijum, pa nema načina da
  se iz koda utvrdi istorija ni tekuća verzija.
- Zašto je `_source/check.py` u `_source/` (folder sa arhivom starog sajta) a ne
  u korenu pored `build.py`?
