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

## Struktura
- `public/` — publikowana strona (start, services, approach, track-record, news, contact, 404)
- `archive/` — zdjęte podstrony (nie publikują się)
- `brand/` — pliki logo w pełnej rozdzielczości
