# dr Natalija Đurić — sajt

Statični prezentacioni sajt psihoterapeuta: 6 glavnih stranica, 6 autorskih
tekstova, jedan plaćeni PDF priručnik i tri besplatna.

Produkcijski domen: `https://drnatalijadjuric.com` (`build.py:10`)

## Tehnologije

- **Build:** Python 3 (`build.py`), samo standardna biblioteka
- **Frontend:** ručno pisan HTML/CSS/JS — bez framework-a, bez bundlera, bez
  `npm`
- **CSS:** 1212 linija, token-driven dizajn sistem sa svetlom i tamnom temom
- **JS:** 189 linija vanilla ES5, jedan fajl

Nema baze, backend-a, API-ja ni autentifikacije.

## Brzi start

```sh
python build.py               # generiše site/ iz _pages/
pokreni-sajt.bat              # pokreće http://localhost:8080 (Windows, dvoklik)
```

Ručno, bez `.bat` fajla:

```sh
cd site && python -m http.server 8080 --bind 127.0.0.1
```

Provera da svi interni linkovi i resursi postoje:

```sh
python _source/check.py
```

## Struktura

```
build.py          generator stranica
_pages/           ULAZ: pages.json (metapodaci) + *.body.html (sadržaj)
_source/          arhiva starog Mobirise sajta + pomoćne skripte
site/             IZLAZ: ovo se deploy-uje — ne editovati *.html ručno
docs/             dokumentacija
```

## Kako dodati stranicu

1. Napraviti `_pages/<slug>.body.html` (fragment, bez `<html>` i `<head>`)
2. Dodati unos u `_pages/pages.json` — minimum `slug`, `title`, `desc`
3. Za pojavu u meniju: dodati torku u `NAV` (`build.py:20-27`)
4. `python build.py` pa `python _source/check.py`

## Dokumentacija

| Fajl | Sadržaj |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Kratak pregled, komande, konvencije, zamke |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Slojevi, build pipeline, JS moduli, tok posete |
| [`docs/SETUP.md`](docs/SETUP.md) | Preduslovi, build, pokretanje, konfiguracija, podrška pregledača |
| [`docs/ROUTES.md`](docs/ROUTES.md) | Sve stranice, anchor-i, PDF-ovi, eksterni linkovi, mapa linkova |
| [`docs/CONVENTIONS.md`](docs/CONVENTIONS.md) | Imenovanje, CSS tokeni, JS obrasci, HTML komponente |

## Deploy

Nije definisan u repozitorijumu — nema CI konfiguracije ni deploy skripte.
Mehanički: prebaciti sadržaj foldera `site/` na statični hosting.
