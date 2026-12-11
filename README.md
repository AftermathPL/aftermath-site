# aftermath.pl

Strona AFTERMATH. Wszystko, co jest w folderze `public/`, trafia na stronę aftermath.pl.

## Jak to działa
1. Claude przygotowuje zmianę na osobnej gałęzi i otwiera prośbę o scalenie (pull request).
2. Adam przegląda zmianę na GitHubie i klika **Merge**.
3. GitHub Actions (zakładka **Actions**, plik `.github/workflows/deploy.yml`) publikuje folder `public/` na GitHub Pages.
4. Po około minucie zmiana jest widoczna na https://aftermath.pl

## Hosting
- GitHub Pages (od 2026.10.25): Settings → Pages → Source = GitHub Actions, Custom domain = aftermath.pl, Enforce HTTPS.
- DNS w panelu cyber_Folks: 4 rekordy A `@` → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153; CNAME `www` → aftermathpl.github.io.
- Nie ruszać rekordów poczty Microsoft 365 (MX, autodiscover, TXT) ani NS i SOA.

## Budowanie strony
Strony HTML w `public/` są generowane: `python3 tools/build.py`.
- Treść stron (EN i PL) jest w `tools/build.py`.
- Artykuły COO Point of View są w `src/articles.json` (pola: slug, date, tag_en/tag_pl, title_en/title_pl, lead_en/lead_pl, body_en/body_pl, author). Nowy artykuł = nowy wpis w tym pliku i ponowne uruchomienie skryptu.
- Style i skrypty (`public/assets/`) oraz obrazy (`public/img/`) edytuje się bezpośrednio.

## Struktura
- `public/` — publikowana strona: start, services (oferta), track-record (doświadczenie), coo-point-of-view (artykuły), contact, 404; `approach/` i `news/` przekierowują na nowe adresy
- `archive/` — zdjęte podstrony (nie publikują się)
- `brand/` — pliki logo w pełnej rozdzielczości
