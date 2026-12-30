# Specifikacija sajta

## Pregled

Ovo je statički prezentacioni sajt za dr Nataliju Đurić, namenjen predstavljanju psihoterapijskog rada, edukativnih tekstova, besplatnih priručnika, testimonijala i kontakt kanala.

Sajt je izgrađen kao skup samostalnih HTML stranica, sa zajedničkim assetima u `assets/`. Struktura i klase ukazuju na Mobirise/Bootstrap 5.1 osnovu.

Primarni cilj sajta je da posetilac razume šta psihoterapija nudi, upozna terapeutkinju, pročita tekstove, preuzme priručnike i lako stupi u kontakt.

## Sajt Mapa

| Stranica | Uloga |
| --- | --- |
| `index.html` | Početna stranica. Uvod u psihoterapiju, glavne teme, izdvojeni tekstovi, FAQ, društvene mreže i footer. |
| `Tekstovi.html` | Lista edukativnih tekstova/blog članaka sa karticama i CTA dugmadima. |
| `page6.html` | Članak: `Goriš ili si izgorela?` Tema je stres i burnout. |
| `page7.html` | Članak: `DAJEŠ LI SE(BE) PREVIŠE?` Tema su prekomerno davanje, odnosi i granice. |
| `page8.html` | Članak: `Kako da prevaziđeš osećaj odbačenosti`. |
| `page9.html` | Članak: `Kad praznici bole: Zašto nam je teško u ovo doba godine?`. |
| `page10.html` | Članak o postavljanju granica, sa linkom ka PDF priručniku `prirucnik_granice.pdf`. Trenutni HTML title ne odgovara sadržaju. |
| `page11.html` | Članak: `Vrediš, iako si singl`. |
| `O meni.html` | Biografska stranica: dr Natalija Đurić, profesionalni pristup, edukacija i kontakt CTA. |
| `Priručnik.html` | Stranica sa besplatnim priručnicima, PDF download linkovima i kratkim testimonijalima. |
| `Testimonijali.html` | Detaljna stranica sa testimonijalima čitalaca/korisnika priručnika. |
| `Kontakt.html` | Kontakt stranica sa emailom, društvenim mrežama i Google mapom za Beograd. |

## Navigacija i Tokovi

Globalna navigacija je fiksni responsive navbar sa logom, nazivom `dr Natalija Đurić` i linkovima:

- `Početna` -> `index.html`
- `Tekstovi` -> `Tekstovi.html`
- `O meni` -> `O meni.html`
- `Priručnici` / `Priručnik` -> `Priručnik.html`
- `Kontakt` -> `Kontakt.html`

Glavni korisnički tokovi:

- Posetilac dolazi na početnu, čita uvod o psihoterapiji i prelazi na detaljnije sekcije ili tekstove.
- Posetilac otvara `Tekstovi.html`, bira članak i čita tematski tekst.
- Posetilac preuzima jedan od PDF priručnika sa `Priručnik.html`.
- Posetilac posle članka ili biografije zakazuje seansu preko emaila.
- Posetilac otvara Facebook, Instagram ili LinkedIn profile preko social blokova.

## Sadržaj i Asseti

Kontakt email:

- `ichnatalijadjuric@gmail.com`

Društvene mreže:

- Facebook: `https://facebook.com/drnatalijadjuric`
- Instagram: najčešće `https://instagram.com/dr_natalija_psihoterapeut`
- LinkedIn: `https://www.linkedin.com/in/natalija-djuric-68a393277/`

PDF priručnici:

- `assets/files/sta_je_psihoterapija.pdf`
- `assets/files/prirucnik_granice.pdf`
- `assets/files/Kako-danesagori.pdf`

Ključni vizuelni asseti:

- Logo: `assets/images/logo-png-beli300x-96x84.png`
- Hero i blog fotografije: `assets/images/`
- Testimonijal fotografije: `assets/images/Dragana.jpg`, `Milica.jpg`, `Jelena*.jpg`, `Milena.jpg`, `katarina2-816x889.jpeg`, i srodni fajlovi.

## Struktura Stranica

Tipičan obrazac stranice:

1. `head` sa faviconom, meta description, Bootstrap/Mobirise CSS-om i Jost fontom.
2. Fiksni navbar.
3. Hero sekcija sa velikim naslovom i dugmetom `Detaljnije`.
4. Sadržajne sekcije, kartice ili tekst članka.
5. Social/share sekcija.
6. Footer sa kontakt porukom i društvenim linkovima.
7. JavaScript asseti: Bootstrap bundle, smooth scroll, dropdown, theme script; po potrebi Jarallax ili Embla.

Članci koriste jednostavan obrazac: hero ili info sekcija, tekstualni blokovi sa podnaslovima, eventualni CTA ka emailu/PDF-u, social blok i footer.

## Trenutno Stanje i Poznati Problemi

- Nekoliko CTA linkova još vodi na stare Mobirise nazive stranica, npr. `page1.html#features16-33`, `page2.html#content5-10`, `page3.html#contacts1-16`, `page4.html#features17-1k`, `page5.html#team2-2r`.
- `page10.html` ima title `Kad praznici bole...`, ali sadržaj govori o granicama.
- Na nekim stranicama postoje Mobirise promotivni footer blokovi.
- Mnogi `alt` atributi su generički: `Mobirise Website Builder`.
- Label navigacije nije svuda dosledan: `Priručnik` naspram `Priručnici`.
- `Testimonijali.html` prikazuje naslov `Testiomonijali`, što izgleda kao slovna greška.
- Jedan Instagram link na `page7.html` koristi `dr_natalija_djuric`, dok ostatak sajta koristi `dr_natalija_psihoterapeut`.
- Meta description je uglavnom isti na svim stranicama; pojedinačne stranice nemaju posebne SEO opise.

## Pravila za Buduće Izmene

- Za nove tekstove koristiti postojeći članak obrazac: hero/info sekcija, jasni podnaslovi, završni CTA, social blok, footer.
- Za nove priručnike dodati PDF u `assets/files/`, naslovnu sliku u `assets/images/`, karticu na `Priručnik.html` i relevantan CTA iz tekstova.
- Sve nove linkove proveriti protiv stvarnih HTML naziva, ne protiv starih Mobirise `pageN.html` naziva.
- Alt tekstovi treba da opisuju stvarni sadržaj slike.
- Kontakt informacije i social linkovi treba da ostanu identični na svim stranicama.
