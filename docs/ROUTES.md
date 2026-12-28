# RUTE — stranice i odredišta

Sajt je statičan. „Ruta" je fajl u `site/`, servira se kao `GET`, i **nema
kontrolera, middleware-a ni provere pristupa**. Svih 12 stranica je javno
dostupno bez autentifikacije. Nema API endpoint-a, nema `POST` ruta, nema
redirekcija definisanih u kodu.

Izvor istine za spisak stranica je `_pages/pages.json`; navigacija koja se
prikazuje dolazi iz `NAV` u `build.py:20-27`.

---

## 1. Sve stranice

| URL | Naslov u navigaciji | `ogtype` | JSON-LD | Izvorni body | Pristup |
|---|---|---|---|---|---|
| `/index.html` | Početna (01) | `website` | `ProfessionalService` | `_pages/index.body.html` | javno |
| `/prirucnik-moram.html` | Priručnik „Moram!" (02) | `product` | `Product` | `_pages/prirucnik-moram.body.html` | javno |
| `/tekstovi.html` | Tekstovi (03) | `website` | — | `_pages/tekstovi.body.html` | javno |
| `/o-meni.html` | O meni (04) | `profile` | `Person` | `_pages/o-meni.body.html` | javno |
| `/prirucnici.html` | Priručnici (05) | `website` | — | `_pages/prirucnici.body.html` | javno |
| `/kontakt.html` | Kontakt (06) | `website` | — | `_pages/kontakt.body.html` | javno |
| `/tekst-burnout.html` | — (nije u meniju) | `article` | `Article` | `_pages/tekst-burnout.body.html` | javno |
| `/tekst-davanje.html` | — | `article` | `Article` | `_pages/tekst-davanje.body.html` | javno |
| `/tekst-odbacenost.html` | — | `article` | `Article` | `_pages/tekst-odbacenost.body.html` | javno |
| `/tekst-granice.html` | — | `article` | `Article` | `_pages/tekst-granice.body.html` | javno |
| `/tekst-praznici.html` | — | `article` | `Article` | `_pages/tekst-praznici.body.html` | javno |
| `/tekst-singl.html` | — | `article` | `Article` | `_pages/tekst-singl.body.html` | javno |

Šest `tekst-*.html` stranica **nije u glavnoj navigaciji** — dostupne su samo
preko `tekstovi.html`, „Nastavi da čitaš" blokova i tri kartice na početnoj.

Adrese su bez `.html`: `/tekstovi`, `/o-meni`, početna je `/`. Fajlovi su i dalje
`site/<slug>.html`; Netlify (i lokalni `serve.py`) ih služe na adresi bez nastavka.
Funkcija `url()` u `build.py` pravi adresu iz slug-a za meni, canonical, `og:url`,
sitemap i JSON-LD. Svaka stranica ima `<link rel="canonical">` na
`https://drnatalijadjuric.com/<adresa>`.

---

## 2. Namena i sadržaj po stranici

### `/index.html` — Početna (375 linija)
Landing: predstavljanje, usluge, upsell priručnika, dovod na kontakt.

| Linije | Sekcija |
|---|---|
| 2–47 | Hero: `.hero-bg` sa 3 `.blob`, h1, 2 CTA, pilovi Viber/WhatsApp, `.hero-badge` |
| 40–45 | Trust traka: 4 × `.trust-item` sa `data-count` brojačima |
| 50–78 | „Šta je psihoterapija" (`#psihoterapija`) — split tekst + slika |
| 81–133 | Usluge / bento kartice (`#kako-pomazem`) — 3 kartice + `.pill` lista oblasti rada |
| 136–164 | Highlight plaćenog priručnika — 4.000 RSD / 45 € |
| 167–225 | Tri kartice tekstova (burnout, davanje, odbacenost) |
| 228–271 | Tri besplatna priručnika — direktni PDF `download` linkovi |
| 274–357 | FAQ (`#faq`) — akordeon `.acc[data-single]`, 7 pitanja |
| 360–374 | CTA band |

### `/prirucnik-moram.html` — Prodajna strana plaćenog priručnika (374 linije)
Izolovan landing. **Jedina stranica sa `bodyclass="has-buybar"`, sticky
buybar-om (`extra` u `pages.json`) i bez `.crumbs`** — ne linkuje na
`index.html` iz sadržaja.

| Linije | Sekcija |
|---|---|
| 2–48 | Hero (`#vrh`): cena, CTA na `#poruci` i `#sadrzaj`, `data-buybar-after` (l. 23), 4 brojača (l. 41–46) |
| 51–64 | „Prepoznaješ li sebe" — `ul.checks.grid.g-2` |
| 67–89 | „Suština problema" — split + `.quote-block` |
| 92–135 | Sadržaj / 4 koraka (`#sadrzaj`) — `.steps` |
| 138–165 | „Dobijaš" vs. `ul.checks.neg` („ne dobijaš") |
| 168–230 | 3 testimonijala (`.tcard` sa `.stars`) |
| 233–253 | O meni — link na `o-meni.html` |
| 256–325 | FAQ — 7 pitanja |
| 328–373 | Poručivanje (`#poruci`) — `.offer`, cena, 3-step proces, **Google Form CTA (l. 367)** |

### `/tekstovi.html` — Blog indeks (110)
`page-hero` + crumbs; grid od 6 kartica (prva je `.post.wide` sa
`grid-column:1/-1`, l. 20); CTA band na kraju.

### `/o-meni.html` — Biografija (172)
`page-hero`; split slika + biografija sa `.quote-block` (l. 54–57) i `.note`
blokom sa `mailto`+`tel` (l. 70–74); CV sekcija (`#edukacije`, l. 82–158) sa 6
kartica numerisanih 01–06; CTA band.

### `/prirucnici.html` — Besplatni priručnici (151)
`page-hero`; 3 × `.man` kartice sa PDF download linkovima (l. 29, 42, 55); 3
testimonijala (l. 63–123); cross-sell plaćenog priručnika (l. 126–151).

### `/kontakt.html` — Kontakt (133)
**Nema formu.** Tri `.contact-card`: e-mail (`mailto` + copy dugme), telefon
(`tel` + copy dugme), online seanse (`viber://` + `wa.me`) — l. 16–66.
Društvene mreže + `.note` sa hitnim brojem 194 (l. 98). „Šta dalje" — 3
kartice na `prirucnici` / `tekstovi` / `prirucnik-moram`.

### `tekst-*.html` — 6 članaka
Svi dele isti skelet:

1. `section.page-hero` + `.crumbs` (Početna / Tekstovi / naslov) + `.kicker` +
   h1 + `.article-meta` sa autorom, vremenom čitanja i `button.copy-btn[data-share]`
2. `.article-hero-img > img` sa `fetchpriority="high"`
3. `article.article` — telo teksta
4. `section.section.tight.tint` — „Nastavi da čitaš" sa 3 `.post` kartice

| Stranica | Tema | Vreme čitanja | Linija |
|---|---|---|---|
| `tekst-burnout` | Sindrom izgaranja | 7 min | 134 |
| `tekst-davanje` | Obrasci / granice | 6 min | 120 |
| `tekst-granice` | Postavljanje granica | 7 min | 116 |
| `tekst-odbacenost` | Odnosi / odbačenost | 8 min | 134 |
| `tekst-praznici` | Praznici | 6 min | 118 |
| `tekst-singl` | Samopoštovanje | 6 min | 120 |

---

## 3. Anchor rute (`#`)

Sedam `id` atributa postoji u sadržaju, od kojih se tri koriste kao linkovi:

| Anchor | Definisan | Linkovan sa |
|---|---|---|
| `#kako-pomazem` | `index.body.html:81` | `index.body.html:17` (hero CTA) |
| `#poruci` | `prirucnik-moram.body.html:328` | `prirucnik-moram.body.html:24` + buybar u `pages.json` |
| `#sadrzaj` | `prirucnik-moram.body.html:92` | `prirucnik-moram.body.html:25` |
| `#psihoterapija` | `index.body.html:50` | nije linkovan |
| `#faq` | `index.body.html:274` | nije linkovan |
| `#edukacije` | `o-meni.body.html:82` | nije linkovan |
| `#vrh` | `prirucnik-moram.body.html:2` | nije linkovan |
| `#main` | `build.py:81` (`<main id="main">`) | skip-link (`build.py:80`) |

---

## 4. Statičke rute — PDF fajlovi

Sva tri su javni direktni download, bez e-mail gate-a, svi sa atributom
`download`:

| Ruta | Veličina | Linkovano sa |
|---|---|---|
| `/assets/files/sta_je_psihoterapija.pdf` | 21 MB | `index.body.html:244`, `prirucnici.body.html:29` |
| `/assets/files/prirucnik_granice.pdf` | 6,9 MB | `index.body.html:255`, `prirucnici.body.html:42` |
| `/assets/files/Kako-danesagori.pdf` | 4,7 MB | `index.body.html:266`, `prirucnici.body.html:55` |

Ostali statički resursi: `/assets/css/style.css`, `/assets/js/main.js`,
`/assets/images/*` (22 fajla, 19 u upotrebi).

---

## 5. Eksterna odredišta

Ovde korisnik napušta sajt. Ovo je jedini način da podaci izađu iz sajta —
nema `fetch`, nema `XHR`, nema forme.

### Google Forms — poručivanje priručnika

```
_pages/prirucnik-moram.body.html:367
https://docs.google.com/forms/d/e/1FAIpQLScXlgP8KSkSeLrcrfI_Agk7rZCj3BGkEWJyVttP0q3fl4Aj1g/viewform
```

- Običan `<a target="_blank" rel="noopener">`, **ne iframe** — korisnik odlazi
  sa sajta.
- Nema `?embedded=true`, nema `entry.*` prefill parametara.
- Polja forme su na Google strani i iz koda sajta se ne mogu videti ni
  validirati.
- Opisani tok (`prirucnik-moram.body.html:353-365`): popuni prijavu →
  podaci za uplatu stižu na e-mail → priručnik u roku od 12h. **Obrada uplate
  je ručna**, nema payment gateway-a.

### Plaćanje

Nema payment linkova, uplatnica, Stripe/PayPal dugmeta ni QR koda u HTML-u.
PayPal se samo tekstualno spominje (`prirucnik-moram.body.html:278` i `:344`),
a fallback za uplatu je `mailto:` (`prirucnik-moram.body.html:286`).

### Kontakt kanali

| Odredište | Pojava | Gde |
|---|---|---|
| `mailto:ichnatalijadjuric@gmail.com` | 11 u `_pages` + footer na svim stranicama | `index:293,370`, `kontakt:26,28`, `o-meni:72`, `prirucnik-moram:286`, i svih 6 `tekst-*` |
| `tel:+381652229740` | 9 u `_pages` + footer | `index:292`, `kontakt:42,44`, `o-meni:73`, `tekst-granice:88`, `tekst-odbacenost:106`, `tekst-praznici:90`, `tekst-singl:92` |
| `viber://chat?number=%2B381652229740` | `kontakt:60` + footer | sve stranice (footer) |
| `https://wa.me/381652229740` | `kontakt:61` + footer | sve stranice (footer) |
| `tel:194` | `kontakt:98` | disclaimer o hitnoj pomoći |

### Društvene mreže

| Domen | URL | Gde |
|---|---|---|
| `instagram.com` | `/dr_natalija_psihoterapeut` | `index:295`, `kontakt:82`, drawer (`build.py:111`), footer (`build.py:143`) |
| `facebook.com` | `/drnatalijadjuric` | `index:294`, `kontakt:86`, drawer (`build.py:112`), footer (`build.py:144`) |
| `www.linkedin.com` | `/in/natalija-djuric-68a393277/` | `index:296`, `kontakt:90`, footer (`build.py:145`) |

### Infrastruktura

| Domen | Namena |
|---|---|
| `fonts.googleapis.com`, `fonts.gstatic.com` | Google Fonts: Fraunces + DM Sans (`build.py:73-75`) |
| `schema.org` | samo kao `@context` u JSON-LD, ne učitava se |
| `drnatalijadjuric.com` | sopstveni domen u canonical / OG / JSON-LD |

**Nema** analitike, tracking piksela, CDN-ova, iframe embed-ova (YouTube,
Maps, Calendly) ni booking sistema.

---

## 6. Mapa internih linkova

```
index.html        -> kontakt (16, 281, 369), #kako-pomazem (17), o-meni (73),
                     prirucnik-moram (154), tekstovi (175),
                     tekst-burnout (179), tekst-davanje (194), tekst-odbacenost (209)
kontakt.html      -> index (4), prirucnici (113), tekstovi (119), prirucnik-moram (125)
o-meni.html       -> index (4), kontakt (30, 167), prirucnici (168)
prirucnici.html   -> index (4), prirucnik-moram (146)
prirucnik-moram   -> #poruci (24), #sadrzaj (25), o-meni (249)        [bez crumbs]
tekstovi.html     -> index (4), svih 6 tekst-* (20,35,47,59,71,83),
                     kontakt (105), prirucnici (106)
tekst-burnout     -> index (4), tekstovi (4,117), prirucnici (106),
                     tekst-davanje (120), tekst-granice (124), tekst-praznici (128)
tekst-davanje     -> index (4), tekstovi (4,103),
                     tekst-granice (106), tekst-burnout (110), tekst-odbacenost (114)
tekst-granice     -> index (4), tekstovi (4,99), prirucnici (84),
                     tekst-davanje (102), tekst-burnout (106), tekst-singl (110)
tekst-odbacenost  -> index (4), tekstovi (4,117),
                     tekst-singl (120), tekst-davanje (124), tekst-praznici (128)
tekst-praznici    -> index (4), tekstovi (4,101),
                     tekst-singl (104), tekst-granice (108), tekst-odbacenost (112)
tekst-singl       -> index (4), tekstovi (4,103),
                     tekst-odbacenost (106), tekst-praznici (110), tekst-granice (114)
```

Pored ovoga, **svaka** stranica linkuje na sve glavne stranice kroz header
(`build.py:86-131`) i footer (`build.py:134-187`).

Opažanja iz mape:
- `prirucnik-moram.html` je jedina bez `.crumbs` i bez linka na `index.html` iz
  sadržaja — namerno izolovan landing.
- Članci (`tekst-*`) ne linkuju na `kontakt.html` iz sadržaja — koriste samo
  `mailto:` i `tel:`.
- `tekst-singl` i `tekst-praznici` nisu linkovani sa početne — samo sa
  `tekstovi.html` i iz „Nastavi da čitaš" blokova.

Integritet svih internih linkova se proverava sa `python _source/check.py`;
trenutno stanje: `OK: all internal links + assets resolve`.

---

## Otvorena pitanja

- **Nema `site/404.html`** — ponašanje na nepostojećem URL-u zavisi isključivo
  od hostinga.
- **Nema `site/sitemap.xml` ni `site/robots.txt`**, iako sve stranice imaju
  canonical i OG metapodatke.
- **Nema `.htaccess`, redirekcija ni URL rewrite pravila.** URL-ovi sadrže
  `.html` ekstenziju; nije jasno da li hosting servira i verzije bez nje i
  da li postoje redirekcije sa starih Mobirise URL-ova (`page6.html`–`page11.html`
  iz `_source/`).
- **Google Form se ne može proveriti iz koda** — koja polja traži, gde idu
  odgovori i da li je još aktivna.
- `#psihoterapija`, `#faq`, `#edukacije` i `#vrh` su definisani ali nigde
  linkovani — nije jasno jesu li predviđeni za eksterno deljenje ili su
  zaostali.
