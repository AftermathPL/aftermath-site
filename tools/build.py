#!/usr/bin/env python3
"""Buduje stronę aftermath.pl do folderu public/.

Treść stron jest w tym pliku (EN i PL obok siebie), artykuły COO Point of View w src/articles.json.
Uruchomienie:  python3 tools/build.py            -> public/ (wersja do publikacji)
               python3 tools/build.py --preview DIR -> kopia do podglądu (linki wprost do index.html)
"""
import html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = os.path.join(ROOT, 'public')
SITE = 'https://aftermath.pl'
V = '20261212'
PREVIEW = '--preview' in sys.argv
OUT = sys.argv[sys.argv.index('--preview') + 1] if PREVIEW else PUBLIC

MAIL = 'adam.bugaj@aftermath.pl'
PHONE = '+48 668 300 305'
TEL = '+48668300305'
LINKEDIN = 'https://www.linkedin.com/in/adambugaj'


def L(en, pl):
    """Tekst w dwóch językach; CSS pokazuje jeden z nich."""
    return f'<span class="i-en">{en}</span><span class="i-pl">{pl}</span>'


def N(s):
    """Liczba z separatorem tysięcy: 1,000 (EN) / 1 000 (PL)."""
    if not re.search(r'\d,\d{3}', s):
        return s
    return L(s, re.sub(r'(\d),(\d{3})', '\\1\u00a0\\2', s))


def esc(s):
    return html.escape(s, quote=True)


def para(text):
    """Prosty Markdown artykułu: akapity, nagłówki ## i listy numerowane."""
    out, items = [], []
    for block in text.strip().split('\n\n'):
        lines = block.strip().split('\n')
        for ln in lines:
            if ln.startswith('## '):
                out.append(f'<h2>{esc(ln[3:])}</h2>')
            elif re.match(r'^\d+\. ', ln):
                items.append(f'<li>{esc(re.sub(r"^\d+\. ", "", ln))}</li>')
            else:
                if items:
                    out.append('<ol>' + ''.join(items) + '</ol>'); items = []
                out.append(f'<p>{esc(ln)}</p>')
        if items:
            out.append('<ol>' + ''.join(items) + '</ol>'); items = []
    return '\n'.join(out)


# ---------------------------------------------------------------- shared parts

NAV = [('services', 'Offer', 'Oferta'), ('track-record', 'Experience', 'Doświadczenie'),
       ('coo-point-of-view', 'COO Point of View', 'COO Point of View')]

SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'

BOOT = ("<script>(function(){var d=document.documentElement;try{var l=localStorage.getItem('am-lang'),m=localStorage.getItem('am-mode');"
        "d.dataset.lang=(l==='pl'||l==='en')?l:((navigator.language||'').slice(0,2)==='pl'?'pl':'en');"
        "d.dataset.mode=(m==='dark'||m==='light')?m:(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');}"
        "catch(e){d.dataset.lang='en';d.dataset.mode='light';}d.lang=d.dataset.lang;})();</script>")


class Page:
    def __init__(self, path):
        self.path = path                      # '' or 'services/' or 'coo-point-of-view/slug/'
        self.base = '../' * path.count('/')

    def href(self, target):
        """target: '' (start) albo 'services/' itd."""
        h = self.base + target
        if PREVIEW:
            h += 'index.html'
        elif h == '':
            h = './'
        return h

    def asset(self, p):
        return self.base + p


def head(pg, title_en, title_pl, desc_en, desc_pl, og_type='website', extra=''):
    url = SITE + '/' + pg.path
    return f'''<!doctype html>
<html lang="en" data-lang="en" data-mode="light" data-title-en="{esc(title_en)}" data-title-pl="{esc(title_pl)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{BOOT}
<title>{esc(title_en)}</title>
<meta name="description" content="{esc(desc_en)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#EEF0F3">
<link rel="icon" href="{pg.asset('favicon-aftermath.png')}?v=3" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="{pg.asset('apple-touch-icon-light.png')}?v=3">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title_en)}">
<meta property="og:description" content="{esc(desc_en)}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{pg.asset('assets/site.css')}?v={V}">
{extra}</head>
<body>'''


def header(pg, active=None):
    orb = ''.join(f'<img src="{pg.asset("img/znak-granat-256.png")}" alt="" width="40" height="40">' for _ in range(4))
    links = ''.join(
        f'<a href="{pg.href(k + "/")}"{" class=\"on\" aria-current=\"page\"" if k == active else ""}>{L(en, pl)}</a>'
        for k, en, pl in NAV)
    links += f'<a class="m-only" href="{pg.href("contact/")}">{L("Contact", "Kontakt")}</a>'
    return f'''
<header class="nav">
  <div class="wrap">
    <a class="logo" href="{pg.href("")}" aria-label="AFTERMATH"><span class="orb" aria-hidden="true"><span class="orb-tilt"><span class="orb-in">{orb}</span></span></span>AFTERMATH</a>
    <nav class="links" aria-label="Main">{links}</nav>
    <div class="tools">
      <div class="seg" role="group" aria-label="Language"><button type="button" data-set-lang="en" aria-pressed="true">EN</button><button type="button" data-set-lang="pl" aria-pressed="false">PL</button></div>
      <div class="seg" role="group" aria-label="Theme"><button type="button" data-set-mode="light" aria-pressed="true" aria-label="Light">{SUN}</button><button type="button" data-set-mode="dark" aria-pressed="false" aria-label="Dark">{MOON}</button></div>
      <a class="btn solid sm cta" href="{pg.href("contact/")}">{L("Book an intro call", "Umów rozmowę")}</a>
      <button class="menu-btn" type="button" aria-expanded="false">Menu</button>
    </div>
  </div>
</header>
<main>'''


def footer(pg):
    nav = ''.join(f'<a href="{pg.href(k + "/")}">{L(en, pl)}</a>' for k, en, pl in NAV)
    return f'''</main>
<footer>
  <div class="wrap f-grid">
    <div class="f-brand"><span class="f-logo"><img src="{pg.asset("img/znak-granat-128.png")}" alt="" width="26" height="26">AFTERMATH</span>
      <p>{L("C-level interim management and Management as a Service for technology companies, corporations and scale-ups.",
            "C-level interim management i Management as a Service dla firm technologicznych, korporacji i scaleupów.")}</p></div>
    <nav class="f-col" aria-label="Footer"><b>{L("Company", "Firma")}</b>{nav}</nav>
    <div class="f-col"><b>{L("Contact", "Kontakt")}</b><a href="mailto:{MAIL}">{MAIL}</a><a href="tel:{TEL}">{PHONE}</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></div>
  </div>
  <div class="wrap f-bottom"><span>© <span id="yr">2026</span> AFTERMATH</span><span>aftermath.pl</span></div>
</footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="{pg.asset("assets/neuron.js")}?v={V}"></script>
<script src="{pg.asset("assets/site.js")}?v={V}"></script>
</body>
</html>
'''


def sec_head(num, eyebrow_en, eyebrow_pl, h_en, h_pl, lede_en=None, lede_pl=None, tag='h2'):
    lede = f'<p class="lede">{L(lede_en, lede_pl)}</p>' if lede_en else ''
    n = f'<span class="num">{num} — </span>' if num else ''
    return f'''<div class="sec-head">
  <p class="eyebrow">{n}{L(eyebrow_en, eyebrow_pl)}</p>
  <{tag}>{L(h_en, h_pl)}</{tag}>
  {lede}
</div>'''


def page_head(pg, crumb_en, crumb_pl, eyebrow_en, eyebrow_pl, h_en, h_pl, lede_en=None, lede_pl=None, extra_crumb=None):
    crumbs = f'<a href="{pg.href("")}">{L("Home", "Start")}</a><span>/</span>'
    if extra_crumb:
        crumbs += f'<a href="{extra_crumb[0]}">{L(extra_crumb[1], extra_crumb[2])}</a><span>/</span>'
    crumbs += f'<span>{L(crumb_en, crumb_pl)}</span>'
    lede = f'<p class="lede">{L(lede_en, lede_pl)}</p>' if lede_en else ''
    return f'''
<section class="page-head">
  <div class="wrap">
    <div class="sec-head">
      <p class="crumbs">{crumbs}</p>
      <p class="eyebrow">{L(eyebrow_en, eyebrow_pl)}</p>
      <h1>{L(h_en, h_pl)}</h1>
      {lede}
    </div>
  </div>
</section>'''


def contact_panel(pg, tag='h2'):
    return f'''
<section id="contact">
  <div class="wrap">
    <div class="contact panel">
      <div>
        <p class="eyebrow">{L("Contact", "Kontakt")}</p>
        <{tag} style="margin-top:14px">{L("Interested?<b>Let's talk.</b>", "Zainteresowany?<b>Porozmawiajmy.</b>")}</{tag}>
        <p class="lede">{L("Tell us where your organisation is today and where it needs to be. The first conversation is about your situation, not our offer.",
                            "Opowiedz, gdzie jest dziś Twoja organizacja i gdzie powinna być. Pierwsza rozmowa dotyczy Twojej sytuacji, nie naszej oferty.")}</p>
        <div class="cta-row"><a class="btn light" href="mailto:{MAIL}?subject=AFTERMATH%20%C2%B7%20intro%20call">{L("Write to book a call →", "Napisz i umów rozmowę →")}</a></div>
      </div>
      <div>
        <div class="c-item"><span class="l">{L("Email", "E-mail")}</span><span class="val" id="v-mail">{MAIL}</span><button class="copy" type="button" data-copy="v-mail">{L("Copy", "Kopiuj")}</button></div>
        <div class="c-item"><span class="l">{L("Phone", "Telefon")}</span><span class="val" id="v-tel">{PHONE}</span><button class="copy" type="button" data-copy="v-tel">{L("Copy", "Kopiuj")}</button></div>
        <div class="c-item c-qr"><span class="l">LinkedIn</span><a class="qr" href="{LINKEDIN}" target="_blank" rel="noopener" aria-label="LinkedIn"><img src="{pg.asset("img/qr-linkedin.svg")}" width="120" height="120" alt="QR code: linkedin.com/in/adambugaj"></a><span class="qr-cap">{L("Scan or tap to connect on LinkedIn", "Zeskanuj lub kliknij, aby przejść do profilu na LinkedIn")}</span></div>
      </div>
    </div>
  </div>
</section>'''


def next_link(pg, target, en, pl):
    return f'<div class="wrap"><div class="next"><span>{L("Next", "Dalej")}</span><a href="{pg.href(target)}">{L(en + " →", pl + " →")}</a></div></div>'


def fmt_date(d, lang):
    y, m, _ = d.split('-')
    en = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    pl = ['sty', 'lut', 'mar', 'kwi', 'maj', 'cze', 'lip', 'sie', 'wrz', 'paź', 'lis', 'gru']
    return f'{(en if lang == "en" else pl)[int(m) - 1]} {y}'


def post_cards(pg, articles):
    out = []
    for a in articles:
        out.append(f'''<a class="card post lift" href="{pg.href("coo-point-of-view/" + a["slug"] + "/")}">
  <span class="meta"><span class="badge">{L(esc(a["tag_en"]), esc(a["tag_pl"]))}</span>{L(fmt_date(a["date"], "en"), fmt_date(a["date"], "pl"))}</span>
  <h3>{L(esc(a["title_en"]), esc(a["title_pl"]))}</h3>
  <p>{L(esc(a["lead_en"]), esc(a["lead_pl"]))}</p>
  <span class="go">{L("Read →", "Czytaj →")}</span>
</a>''')
    return '\n'.join(out)


# ---------------------------------------------------------------- content blocks

LEDGER = [
    ('Ailleron · revenue', 'Ailleron · przychód', '<s>$0.5M</s> → <b>$100M</b>', 'Head of Delivery → co-CEO & COO', 'Od Head of Delivery do co-CEO i COO'),
    ('Ailleron · people', 'Ailleron · ludzie', '<s>20</s> → <b>1,500</b>', 'FinTech · banking on four continents', 'FinTech · bankowość na czterech kontynentach'),
    ('WEBCON · ARR in 12 months', 'WEBCON · ARR w 12 miesięcy', '<s>$10M</s> → <b>$20M</b>', 'From services to a product company · NRR 140%', 'Z firmy usługowej w produktową · NRR 140%'),
    ('European entity', 'Europejski oddział', '<s>0</s> → <b>1</b>', 'InfoGlobalTech · market position in 12 months', 'InfoGlobalTech · pozycja rynkowa w 12 miesięcy'),
]

STATS = [('20<sup>+</sup>', 'years of executive leadership', 'lat na stanowiskach zarządczych'),
         ('1,500', 'people in one organisation', 'osób w jednej organizacji'),
         ('12', 'M&amp;A transactions', 'transakcji M&amp;A'),
         ('100<sup>+</sup>', 'strategic projects for 50+ global companies', 'projektów strategicznych dla ponad 50 globalnych firm')]

PILLARS = [
    dict(tag=('Full-time mandate', 'Pełny mandat'), h=('C-Level Interim Management', 'C-Level Interim Management'),
         p=('An interim COO, CEO or Managing Director inside your management board, when the role cannot wait: a leadership gap, a turnaround, rapid growth or a transformation that needs one accountable owner.',
            'Tymczasowy COO, CEO lub Managing Director w Twoim zarządzie, gdy rola nie może czekać: luka w kierownictwie, restrukturyzacja, szybki wzrost albo transformacja, która potrzebuje jednego odpowiedzialnego właściciela.'),
         li=[('Takes over operational responsibility from day one', 'Przejmuje odpowiedzialność operacyjną od pierwszego dnia'),
             ('A one-page plan with owners and dates within 30 days', 'Jednostronicowy plan z właścicielami i terminami w 30 dni'),
             ('Hands the new way of working over to your leaders', 'Przekazuje nowy sposób pracy Twoim liderom')],
         small=('For the length of the mandate', 'Na czas mandatu'), dark=True),
    dict(tag=('Part-time executive', 'Menedżer na część etatu'), h=('Management as a Service', 'Management as a Service'),
         p=('C-level experience without a full-time hire. We sit at the management table part-time and build what lets the company run without depending on any one person.',
            'Doświadczenie C-level bez zatrudniania na pełny etat. Siadamy przy stole zarządu na część czasu i budujemy to, dzięki czemu firma działa bez uzależnienia od jednej osoby.'),
         li=[('Operating model, ownership and decision rules', 'Model operacyjny, odpowiedzialności i zasady decyzji'),
             ('KPI system and executive reporting', 'System KPI i raportowanie zarządcze'),
             ('Review rhythm: weekly, monthly, quarterly', 'Rytm przeglądów: tygodniowy, miesięczny, kwartalny')],
         small=('3–12 months · part-time', '3–12 miesięcy · część etatu'), dark=False),
]


def pillar_cards(pg, link=False):
    out = []
    for c in PILLARS:
        li = ''.join(f'<li>{L(a, b)}</li>' for a, b in c['li'])
        go = f'<a class="go" href="{pg.href("services/")}" style="text-decoration:none">{L("See how it works →", "Zobacz, jak to działa →")}</a>' if link else ''
        out.append(f'''<article class="card{" panel" if c["dark"] else ""}">
  <span class="tag">{L(*c["tag"])}</span>
  <h3>{L(*c["h"])}</h3>
  <p>{L(*c["p"])}</p>
  <ul>{li}</ul>
  <small>{L(*c["small"])}</small>{go}
</article>''')
    return '<div class="grid2">' + '\n'.join(out) + '</div>'


# ---------------------------------------------------------------- pages

def page_home(articles):
    pg = Page('')
    ledger = ''.join(f'<div class="row"><span class="k">{L(a, b)}</span><span class="v">{N(v)}</span><span class="src">{L(c, d)}</span></div>'
                     for a, b, v, c, d in LEDGER)
    stats = ''.join(f'<div class="stat"><strong>{N(n)}</strong><span>{L(a, b)}</span></div>' for n, a, b in STATS)
    worlds = [
        ('01', 'Corporations and large organisations', 'Korporacje i duże organizacje',
         'Hundreds or thousands of people, several business lines and a management board that needs predictable delivery and one version of the numbers.',
         'Setki lub tysiące osób, kilka linii biznesowych i zarząd, który potrzebuje przewidywalnego delivery i jednej wersji liczb.',
         [('Operating model and organisation design', 'Model operacyjny i projekt organizacji'),
          ('Portfolio, budget and P&amp;L governance', 'Ład portfelowy, budżetowy i P&amp;L'),
          ('Transformation and change management', 'Transformacja i zarządzanie zmianą')]),
        ('02', 'Scale-ups and product companies', 'Scaleupy i firmy produktowe',
         'Fast growth that outran the way the company is managed: from services to product, new markets, first serious investors.',
         'Szybki wzrost, który wyprzedził sposób zarządzania firmą: z usług do produktu, nowe rynki, pierwsi poważni inwestorzy.',
         [('From projects and services to recurring revenue', 'Od projektów i usług do przychodu powtarzalnego'),
          ('Revenue lifecycle: lead → renewal → expansion', 'Cykl przychodu: lead → odnowienie → rozszerzenie'),
          ('Teams built around products and outcomes', 'Zespoły zbudowane wokół produktów i wyników')]),
    ]
    wcards = ''.join(f'''<article class="card"><span class="num">{n}</span><h3>{L(a, b)}</h3><p>{L(c, d)}</p><ul>{''.join(f"<li>{L(x, y)}</li>" for x, y in li)}</ul></article>'''
                     for n, a, b, c, d, li in worlds)
    proofs = [('$0.5M → $100M', 'Ailleron revenue, from Head of Delivery to co-CEO', 'przychód Ailleron, od Head of Delivery do co-CEO'),
              ('$10M → $20M', 'WEBCON ARR in 12 months, NRR 140%', 'ARR WEBCON w 12 miesięcy, NRR 140%'),
              ('12', 'M&amp;A transactions at Ailleron and InfoGlobalTech', 'transakcji M&amp;A w Ailleron i InfoGlobalTech'),
              ('4', 'continents of banking platforms delivered', 'kontynenty wdrożeń platform bankowych')]
    plist = ''.join(f'<li><strong>{a}</strong><span>{L(b, c)}</span></li>' for a, b, c in proofs)
    latest = post_cards(pg, articles[:3])
    body = f'''
<section class="hero" id="top">
  <div class="wrap">
    <div class="hero-grid">
      <div>
        <p class="eyebrow">{L("C-level interim management · Management as a Service", "C-level interim management · Management as a Service")}</p>
        <h1>{L('Strategy is the plan.<b>The <span class="g">aftermath</span> is the result.</b>', 'Strategia to plan.<b><span class="g">Aftermath</span> to rezultat.</b>')}</h1>
        <p class="lede">{L("AFTERMATH puts an experienced operator on your management board: as an interim COO or CEO, or part-time through Management as a Service. We step in where strategy has to turn into results — operating model, accountability, delivery and the numbers that follow.",
                           "AFTERMATH wprowadza do Twojego zarządu doświadczonego operatora: jako tymczasowego COO lub CEO albo na część etatu w modelu Management as a Service. Wchodzimy tam, gdzie strategia ma się zamienić w wynik — model operacyjny, odpowiedzialność, delivery i liczby, które z tego wynikają.")}</p>
        <div class="cta-row">
          <a class="btn solid" href="{pg.href("contact/")}">{L("Book an intro call →", "Umów rozmowę →")}</a>
          <a class="btn ghost" href="{pg.href("services/")}">{L("See the offer", "Zobacz ofertę")}</a>
        </div>
      </div>
      <aside class="ledger panel" aria-label="Before and after">
        <div class="ledger-h"><span class="eyebrow">{L("Experience ledger", "Bilans doświadczeń")}</span><span>{L("before → after", "przed → po")}</span></div>
        {ledger}
      </aside>
    </div>
    <div class="stats">{stats}</div>
    <p class="note">{L("Figures from executive roles at Comarch, Software Mind, Ailleron, InfoGlobalTech and WEBCON: the experience behind every engagement.",
                       "Liczby z ról zarządczych w Comarch, Software Mind, Ailleron, InfoGlobalTech i WEBCON: doświadczenie, które stoi za każdym zleceniem.")}</p>
  </div>
</section>

<section id="worlds" class="band">
  <div class="wrap">
    {sec_head("01", "Who we work with", "Z kim pracujemy", "Two kinds of organisations. <b>One operating discipline.</b>", "Dwa rodzaje organizacji. <b>Jedna dyscyplina operacyjna.</b>")}
    <div class="grid2">{wcards}</div>
  </div>
</section>

<section id="offer">
  <div class="wrap">
    {sec_head("02", "What we offer", "Co oferujemy", "You choose the level of <b>responsibility we take.</b>", "Ty wybierasz poziom <b>odpowiedzialności, którą bierzemy.</b>",
              "Two ways to put an operator on your management board. Each engagement has a defined scope, a measurable result and one accountable person.",
              "Dwa sposoby, by wprowadzić operatora do zarządu. Każde zlecenie ma określony zakres, mierzalny rezultat i jedną odpowiedzialną osobę.")}
    {pillar_cards(pg, link=True)}
  </div>
</section>

<section id="lead" class="band">
  <div class="wrap">
    <div class="founder">
      <figure class="portrait"><div class="ph"><img src="{pg.asset("img/adam-bugaj-portrait.png")}" alt="Adam Bugaj" width="654" height="592" loading="lazy"></div>
        <figcaption><b>Adam Bugaj</b><span>COO · co-CEO · Board Member</span></figcaption></figure>
      <div class="founder-body">
        <p class="eyebrow"><span class="num">03 — </span>{L("Who leads every engagement", "Kto prowadzi każde zlecenie")}</p>
        <h2>{L("Not a presentation. <b>Experience from the front line.</b>", "Nie prezentacja. <b>Doświadczenie z pierwszej linii.</b>")}</h2>
        <p>{L("Every AFTERMATH engagement is led by Adam Bugaj, who has run technology organisations rather than advised them from the outside. At Ailleron he went from Head of Delivery to co-CEO and COO while the company grew from 20 people and $0.5M to 1,500 people and $100M in revenue. As COO and Board Member at WEBCON he led the move from a family-run services firm to a product company: ARR doubled to $20M in 12 months.",
              "Każde zlecenie AFTERMATH prowadzi Adam Bugaj, który kierował organizacjami technologicznymi, a nie tylko doradzał im z zewnątrz. W Ailleron przeszedł drogę od Head of Delivery do co-CEO i COO, gdy firma rosła z 20 osób i 0,5 mln USD do 1 500 osób i 100 mln USD przychodu. Jako COO i członek zarządu WEBCON poprowadził przejście z rodzinnej firmy usługowej do firmy produktowej: ARR podwoił się do 20 mln USD w 12 miesięcy.")}</p>
        <p>{L("Econometrics and IT by training, banking and an MBA on top: the model comes first. Organisations, though, are run on emotional intelligence and context — how people actually decide, and how the world around the business is shifting.",
              "Ekonometria i informatyka z wykształcenia, do tego bankowość i MBA: najpierw model. Organizacjami kieruje się jednak inteligencją emocjonalną i kontekstem — tym, jak ludzie naprawdę podejmują decyzje i jak zmienia się świat wokół biznesu.")}</p>
        <ul class="proofs">{plist}</ul>
        <div class="links-row">
          <a class="btn ghost" href="{pg.href("track-record/")}">{L("Full experience →", "Pełne doświadczenie →")}</a>
          <a class="btn ghost" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section id="pov">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow"><span class="num">04 — </span>COO Point of View</p>
      <h2>{L("Knowledge and advice <b>from inside the management board.</b>", "Wiedza i rady <b>z wnętrza zarządu.</b>")}</h2>
      <p class="lede">{L("Short, practical notes on running and scaling companies: operating models, KPIs, interim mandates and transformation.",
                         "Krótkie, praktyczne notatki o prowadzeniu i skalowaniu firm: modele operacyjne, KPI, mandaty interim i transformacja.")}</p>
    </div>
    <div class="posts">{latest}</div>
    <p style="margin-top:22px"><a class="btn ghost" href="{pg.href("coo-point-of-view/")}">{L("All articles →", "Wszystkie artykuły →")}</a></p>
  </div>
</section>
{contact_panel(pg)}'''
    return pg, head(pg, 'AFTERMATH · C-level interim management and Management as a Service',
                    'AFTERMATH · C-level interim management i Management as a Service',
                    'AFTERMATH provides C-level interim management and Management as a Service to technology companies, corporations and scale-ups.',
                    '') + header(pg) + body + footer(pg)


def page_services():
    pg = Page('services/')
    tiers = [
        ('2–4 weeks', '2–4 tygodnie', 'Diagnostic', 'Diagnoza',
         'A written assessment of how decisions, delivery and accountability work today, with a prioritised plan you can act on.',
         'Pisemna ocena, jak dziś działają decyzje, delivery i odpowiedzialność, z planem działań ułożonym według priorytetów.', False),
        ('Ongoing or per workshop', 'Stale lub warsztatowo', 'Advisory and board sparring', 'Doradztwo i sparing zarządu',
         'A seasoned operator to think with: board-level sparring, IT and contract negotiations, leadership training for your managers.',
         'Doświadczony operator do wspólnego myślenia: sparing na poziomie zarządu, negocjacje IT i kontraktowe, szkolenia przywódcze dla menedżerów.', False),
        ('3–12 months · part-time', '3–12 miesięcy · część etatu', 'Management as a Service', 'Management as a Service',
         'A part-time COO or CEO inside your leadership team until the new operating model holds without us.',
         'COO lub CEO na część etatu w Twoim zespole zarządzającym, aż nowy model operacyjny zacznie działać bez nas.', False),
        ('For the length of the mandate', 'Na czas mandatu', 'C-Level Interim Management', 'C-Level Interim Management',
         'A full-time interim COO, CEO or Managing Director with operational responsibility, reporting to the board.',
         'Tymczasowy COO, CEO lub Managing Director na pełny etat, z odpowiedzialnością operacyjną i raportowaniem do rady.', True),
    ]
    tcards = ''.join(f'''<article class="card{" panel" if dk else ""}"><span class="tag">{L(a, b)}</span><h3>{L(c, d)}</h3><p>{L(e, f)}</p><small>{L("Led at partner level", "Prowadzone na poziomie partnerskim")}</small></article>'''
                     for a, b, c, d, e, f, dk in tiers)
    steps = [('Diagnose', 'Diagnoza', 'Interviews, data and a hard look at how decisions are made today. You get a clear picture of where value leaks.',
              'Rozmowy, dane i rzetelne spojrzenie na to, jak dziś zapadają decyzje. Dostajesz jasny obraz miejsc, w których ucieka wartość.'),
             ('Design', 'Projekt', 'Operating model, ownership and KPIs agreed with the board. One plan, with named owners and dates.',
              'Model operacyjny, odpowiedzialności i KPI uzgodnione z zarządem. Jeden plan z właścicielami i terminami.'),
             ('Execute', 'Realizacja', 'We work inside the organisation, alongside your leaders, until the new way of working holds without us.',
              'Pracujemy wewnątrz organizacji, obok Twoich liderów, aż nowy sposób działania utrzyma się bez nas.'),
             ('Measure the aftermath', 'Pomiar efektu', 'Before-and-after on the metrics agreed in step two. That comparison is how we judge our own work.',
              'Porównanie przed i po na miarach uzgodnionych w kroku drugim. Tak oceniamy własną pracę.')]
    scards = ''.join(f'<div class="step"><span class="n">{i}</span><h3>{L(a, b)}</h3><p>{L(c, d)}</p></div>' for i, (a, b, c, d) in enumerate(steps, 1))
    tools = [('Formal Operating System', 'Formalny system zarządzania', 'Review cadence, owners, KPIs and decision rules.', 'Rytm przeglądów, właściciele, KPI i zasady decyzji.'),
             ('Revenue Lifecycle Management', 'Zarządzanie cyklem przychodu', 'Lead → contract → onboarding → renewal and expansion.', 'Lead → umowa → wdrożenie → odnowienie i rozszerzenie.'),
             ('Customer360', 'Customer360', 'Customer potential, ARPU and account growth paths.', 'Potencjał klienta, ARPU i ścieżki wzrostu konta.'),
             ('Development ROI', 'ROI rozwoju', 'Modules, metrics and return per feature.', 'Moduły, miary i zwrot z każdej funkcji.'),
             ('Product-based structure', 'Struktura produktowa', 'Teams built around products and outcomes, not projects.', 'Zespoły zbudowane wokół produktów i wyników, nie projektów.'),
             ('Partner First', 'Partner First', 'The partner ecosystem as the main route to market.', 'Ekosystem partnerów jako główna droga na rynek.')]
    tcards2 = ''.join(f'<article class="card"><h3>{L(a, b)}</h3><p>{L(c, d)}</p></article>' for a, b, c, d in tools)
    kpi = [('Revenue &amp; growth', 'Przychód i wzrost', 'ARR · MRR · Net New ARR · ACV · bookings · Rule of 40'),
           ('Retention', 'Utrzymanie', 'NRR · GRR · logo churn · expansion rate · cohorts'),
           ('Customer base', 'Baza klientów', 'new logos · concentration · land-and-expand'),
           ('Efficiency', 'Efektywność', 'CAC payback · LTV/CAC · burn multiple · ARR per FTE'),
           ('Sales funnel', 'Lejek sprzedaży', 'pipeline coverage · win rate · sales cycle · deal size'),
           ('Product &amp; usage', 'Produkt i użycie', 'activation · time to value · adoption · health score · NPS')]
    kpis = ''.join(f'<div><b>{L(a, b)}</b><span>{c}</span></div>' for a, b, c in kpi)
    within = [('IT and contract negotiations', 'Negocjacje IT i kontraktowe'), ('Vendor selection and governance', 'Wybór dostawców i ład vendorowy'),
              ('Go-to-market and market entry', 'Go-to-market i wejście na rynek'), ('Leadership training', 'Szkolenia przywódcze'),
              ('Compliance: ISO 27001 · DORA · NIS2 · EU AI Act', 'Zgodność: ISO 27001 · DORA · NIS2 · EU AI Act'), ('M&amp;A and integration', 'M&amp;A i integracja')]
    chips = ''.join(f'<span class="chip">{L(a, b)}</span>' for a, b in within)
    faq = [
        ('How is this different from a consulting firm?', 'Czym to się różni od firmy doradczej?',
         'We take operational responsibility inside your management team. You get decisions, owners and measurable results, not a report.',
         'Bierzemy odpowiedzialność operacyjną wewnątrz Twojego zespołu zarządzającego. Dostajesz decyzje, właścicieli i mierzalne wyniki, a nie raport.'),
        ('Interim or Management as a Service: which one do I need?', 'Interim czy Management as a Service: czego potrzebuję?',
         'Interim when a C-level role cannot wait and needs someone full-time: a leadership gap, a turnaround or rapid growth. Management as a Service when the company needs C-level experience but not full-time: building the operating model, KPIs and review rhythm with your team. The diagnostic helps decide.',
         'Interim, gdy rola C-level nie może czekać i potrzebuje kogoś na pełny etat: luka w kierownictwie, restrukturyzacja albo szybki wzrost. Management as a Service, gdy firma potrzebuje doświadczenia C-level, ale nie na pełny etat: budowy modelu operacyjnego, KPI i rytmu przeglądów razem z zespołem. Diagnoza pomaga zdecydować.'),
        ('Do you replace our CEO or our team?', 'Czy zastępujecie naszego CEO albo zespół?',
         'No. We work with the CEO and the board. Our job is to make the leadership team stronger and to leave the new way of working with them.',
         'Nie. Pracujemy z CEO i zarządem. Naszym zadaniem jest wzmocnić zespół zarządzający i zostawić mu nowy sposób pracy.'),
        ('What kind of companies do you work with?', 'Z jakimi firmami pracujecie?',
         'Technology and software companies, fintech and regulated industries: corporations with hundreds or thousands of people, and scale-ups moving from services to product or entering new markets.',
         'Z firmami technologicznymi i software\'owymi, fintechami i branżami regulowanymi: korporacjami zatrudniającymi setki lub tysiące osób oraz scaleupami, które przechodzą od usług do produktu albo wchodzą na nowe rynki.'),
        ('How long does an engagement last?', 'Jak długo trwa współpraca?',
         'A diagnostic takes 2–4 weeks, Management as a Service 3–12 months, and an interim mandate as long as the mandate requires.',
         'Diagnoza trwa 2–4 tygodnie, Management as a Service 3–12 miesięcy, a mandat interim tyle, ile wymaga mandat.'),
        ('How much does it cost?', 'Ile to kosztuje?',
         'Each engagement is priced individually after the first conversation, based on the scope and the time commitment.',
         'Każde zlecenie wyceniamy indywidualnie po pierwszej rozmowie, na podstawie zakresu i zaangażowania czasowego.'),
        ('Do you work internationally?', 'Czy pracujecie międzynarodowo?',
         'Yes, in Polish and English, with experience from Europe, the Gulf, Asia-Pacific and the Americas.',
         'Tak, po polsku i po angielsku, z doświadczeniem z Europy, Zatoki Perskiej, Azji i Pacyfiku oraz obu Ameryk.'),
        ('What is the first step?', 'Jaki jest pierwszy krok?',
         'A short intro call about your situation. Write or call; the contact details are below.',
         'Krótka rozmowa o Twojej sytuacji. Napisz lub zadzwoń; dane kontaktowe są poniżej.'),
    ]
    faqs = ''.join(f'<details><summary>{L(a, b)}</summary><p>{L(c, d)}</p></details>' for a, b, c, d in faq)
    body = page_head(pg, 'Offer', 'Oferta', 'What we offer', 'Co oferujemy',
                     'Two ways to put an operator <b class="g">on your management board.</b>', 'Dwa sposoby, by wprowadzić operatora <b class="g">do Twojego zarządu.</b>',
                     'C-level interim management and Management as a Service for technology companies, corporations and scale-ups. Each engagement ends with a measurable change, not a slide deck.',
                     'C-level interim management i Management as a Service dla firm technologicznych, korporacji i scaleupów. Każde zlecenie kończy się mierzalną zmianą, a nie prezentacją.') + f'''
<section id="pillars">
  <div class="wrap">{pillar_cards(pg)}</div>
</section>
<section id="levels" class="band">
  <div class="wrap">
    {sec_head("01", "Ways to work with us", "Formy współpracy", "You choose the level of <b>responsibility.</b>", "Ty wybierasz poziom <b>odpowiedzialności.</b>",
              "From a two-week diagnostic to a seat at the management table.", "Od dwutygodniowej diagnozy po miejsce przy stole zarządu.")}
    <div class="grid4">{tcards}</div>
    <p class="note" style="margin-top:22px">{L("Within every engagement, as needed:", "W ramach każdej współpracy, w zależności od potrzeb:")}</p>
    <div class="chips">{chips}</div>
  </div>
</section>
<section id="approach">
  <div class="wrap">
    {sec_head("02", "How an engagement runs", "Jak wygląda współpraca", "From diagnosis <b>to a result you can measure.</b>", "Od diagnozy <b>do mierzalnego rezultatu.</b>")}
    <div class="steps">{scards}</div>
  </div>
</section>
<section id="toolkit" class="band">
  <div class="wrap">
    {sec_head("03", "What we bring into the organisation", "Co wnosimy do organizacji", "A management system <b>that scales without heroes.</b>", "System zarządzania, <b>który skaluje się bez bohaterów.</b>",
              "Tested at 50 people and at 1,500: how decisions, priorities, money and people flow.", "Sprawdzony przy 50 i przy 1 500 osobach: jak płyną decyzje, priorytety, pieniądze i ludzie.")}
    <div class="grid3">{tcards2}</div>
    <h3 style="font-size:22px;font-weight:500;margin:48px 0 20px">{L("The KPI framework: 6 areas, 50+ metrics, one page for the board", "System KPI: 6 obszarów, ponad 50 miar, jedna strona dla zarządu")}</h3>
    <div class="kpi">{kpis}</div>
  </div>
</section>
<section id="faq">
  <div class="wrap">
    {sec_head("04", "Questions", "Pytania", "What boards and founders <b>ask first.</b>", "O co zarządy i założyciele <b>pytają najpierw.</b>")}
    <div class="faq">{faqs}</div>
  </div>
</section>
''' + next_link(pg, 'track-record/', 'Experience', 'Doświadczenie')
    return pg, head(pg, 'Offer · AFTERMATH', 'Oferta · AFTERMATH',
                    'C-level interim management and Management as a Service: diagnostic, advisory, part-time and full-time C-level mandates.', '') + header(pg, 'services') + body + footer(pg)


def page_record():
    pg = Page('track-record/')
    results = [('REVENUE', 'PRZYCHÓD', '$0.5M → $100M', 'Ailleron revenue while going from Head of Delivery to co-CEO and COO', 'Przychód Ailleron na drodze od Head of Delivery do co-CEO i COO'),
               ('SCALE', 'SKALA', '20 → 1,500', 'People at Ailleron: recruited, developed and retained', 'Osób w Ailleron: zrekrutowanych, rozwijanych i utrzymanych'),
               ('SCALE-UP', 'SCALEUP', '$10M → $20M', 'WEBCON ARR in 12 months, moving from revenue to ARR', 'ARR WEBCON w 12 miesięcy, przejście z przychodu na ARR'),
               ('RETENTION', 'UTRZYMANIE', 'NRR 140%', 'WEBCON: existing customers +40% year on year', 'WEBCON: obecni klienci +40% rok do roku'),
               ('M&amp;A', 'M&amp;A', '12', 'Transactions at Ailleron and InfoGlobalTech', 'Transakcji w Ailleron i InfoGlobalTech'),
               ('0 → 1', '0 → 1', '12 mo', 'New European entity built from scratch and positioned in its market', 'Nowy europejski oddział zbudowany od zera i osadzony na rynku')]
    rcards = ''.join(f'<article class="card"><span class="num">{L(a, b)}</span><span class="big-n">{N(c)}</span><p>{L(d, e)}</p></article>' for a, b, c, d, e in results)
    tl = [('2025 — now', '2025 — obecnie', 'WEBCON S.A.', '200+', 'From a services firm to a product company', 'Z firmy usługowej w firmę produktową', 'COO &amp; Board Member', 'COO i członek zarządu',
           'Business orchestration and automation software. From a family-run project and services firm to a product company: cultural transformation and an integrated operating model across product, technology, delivery, customer success and operations.',
           'Oprogramowanie do orkiestracji i automatyzacji procesów biznesowych. Z rodzinnej firmy projektowo-usługowej w firmę produktową: transformacja kulturowa i zintegrowany model operacyjny produktu, technologii, delivery, customer success i operacji.',
           ['$10M → $20M ARR', 'NRR 140%']),
          ('2023 — 2025', '2023 — 2025', 'InfoGlobalTech Inc.', '500+', 'Launching an American company on the European market', 'Wprowadzenie amerykańskiej firmy na rynek europejski', 'Board Member &amp; COO, European Zone · Global Board Advisor', 'Członek zarządu i COO, strefa europejska · Global Board Advisor',
           'European branch built from scratch with a market position in 12 months; remote teams of 250+ people across Europe, India and the US.',
           'Europejski oddział zbudowany od zera z pozycją rynkową w 12 miesięcy; zdalne zespoły ponad 250 osób w Europie, Indiach i USA.',
           ['0 → 1 · 12 mo', '+40% engineering', 'M&amp;A']),
          ('2014 — 2023', '2014 — 2023', 'Ailleron S.A.', '1,500', 'A corporate growth story: from 20 to 1,500 people', 'Historia wzrostu korporacji: od 20 do 1 500 osób', 'Board Member · co-CEO · COO · EVP &amp; Managing Director', 'Członek zarządu · co-CEO · COO · EVP i Managing Director',
           'From Head of Delivery to co-CEO. LiveBank and AI Banking deployed worldwide, full P&amp;L accountability, worldwide sales and product strategy.',
           'Od Head of Delivery do co-CEO. LiveBank i AI Banking wdrażane na świecie, pełna odpowiedzialność za P&amp;L, globalna strategia sprzedaży i produktu.',
           ['$0.5M → $100M', '20 → 1,500', 'M&amp;A', 'APAC · Gulf · US']),
          ('2012 — 2014', '2012 — 2014', 'Software Mind S.A.', '500+', 'Banking products for global banks', 'Produkty bankowe dla globalnych banków', 'Head of Delivery &amp; Head of Engineering, FinTech (USA)', 'Head of Delivery i Head of Engineering, FinTech (USA)',
           'Banking products implemented at Citibank, Standard Chartered, Commerzbank and Emirates NBD; ISO 27001 certification programme.',
           'Produkty bankowe wdrożone w Citibanku, Standard Chartered, Commerzbanku i Emirates NBD; program certyfikacji ISO 27001.',
           ['ISO 27001']),
          ('2006 — 2012', '2006 — 2012', 'Comarch S.A.', '10,000+', 'Part of the transformation of Polish IT', 'Współtworzenie transformacji polskiego IT', 'Head of Delivery · Program Manager · PMO', 'Head of Delivery · Program Manager · PMO',
           'Early internet and mobile banking in Poland and Central and Eastern Europe: ING, BNP Paribas, Raiffeisen.',
           'Pierwsza bankowość internetowa i mobilna w Polsce oraz Europie Środkowo-Wschodniej: ING, BNP Paribas, Raiffeisen.',
           [])]
    items = []
    for y1, y2, co, size, s1, s2, r1, r2, d1, d2, ch in tl:
        chips = ''.join(f'<span class="chip">{N(c)}</span>' for c in ch)
        items.append(f'''<li class="tl"><span class="y">{L(y1, y2)}</span><div><p class="co">{co}</p><h3>{L(s1, s2)}</h3><p class="role">{L(r1, r2)}</p><p>{L(d1, d2)}</p>{f'<div class="chips">{chips}</div>' if chips else ''}</div><span class="size">{L(size + " people", size.replace(",", "\u00a0") + " osób")}</span></li>''')
    ventures = [('Self-Learning Solution', '$0.5M → $4M ARR', 'Built from the ground up: AI, process automation and team know-how.', 'Zbudowane od podstaw: AI, automatyzacja procesów i wiedza zespołu.'),
                ('Inevitable Zone', 'Founder', 'Developing leaders through positive psychology.', 'Rozwój liderów przez psychologię pozytywną.'),
                ('creWise', 'Co-founder', 'Launching a technology startup: a software lab for cloud, big data, AI/ML and RPA in fintech, e-commerce and medtech.', 'Uruchomienie startupu technologicznego: software lab od chmury, big data, AI/ML i RPA dla fintechu, e-commerce i medtechu.')]
    vcards = ''.join(f'<article class="card"><span class="tag">{b}</span><h3>{a}</h3><p>{L(c, d)}</p></article>' for a, b, c, d in ventures)
    names = ['Citibank', 'Standard Chartered', 'Commerzbank', 'ING', 'Santander', 'Emirates NBD', 'Piraeus Bank', 'BNP Paribas', 'mBank', 'Bank Pekao',
             'PKO Bank Polski', 'Crédit Agricole', 'Raiffeisen', 'CoreLogic', 'Cytiva', 'Skanska', 'Richter Gedeon', 'Sagicor Life']
    nm = ''.join(f'<span>{n}</span>' for n in names) + f'<span class="more">{L("+20 more", "+20 kolejnych")}</span>'
    regions = [('Europe &amp; CEE', 'Europa i CEE', 'Poland, Germany, Greece, Ukraine, Nordics', 'Polska, Niemcy, Grecja, Ukraina, Skandynawia'),
               ('Gulf &amp; Middle East', 'Zatoka Perska i Bliski Wschód', 'UAE (Dubai) and regional rollouts', 'ZEA (Dubaj) i wdrożenia regionalne'),
               ('APAC', 'APAC', 'Singapore, Thailand, Indonesia, Sri Lanka', 'Singapur, Tajlandia, Indonezja, Sri Lanka'),
               ('Americas', 'Ameryki', 'USA, Mexico, Caribbean', 'USA, Meksyk, Karaiby')]
    rg = ''.join(f'<div><b>{L(a, b)}</b><span>{L(c, d)}</span></div>' for a, b, c, d in regions)
    comp = ''.join(f'<span class="chip">{c}</span>' for c in ['ISO 27001', 'DORA', 'NIS2', 'EU AI Act', 'GDPR', 'AML'])
    body = page_head(pg, 'Experience', 'Doświadczenie', 'Experience we bring', 'Doświadczenie, które wnosimy',
                     'Built in banking. <b class="g">Proven in corporations and scale-ups.</b>', 'Zbudowane w bankowości. <b class="g">Sprawdzone w korporacjach i scaleupach.</b>',
                     'The figures on this page come from executive roles at Comarch, Software Mind, Ailleron, InfoGlobalTech and WEBCON. They show the scale of problems AFTERMATH takes on.',
                     'Liczby na tej stronie pochodzą z ról zarządczych w Comarch, Software Mind, Ailleron, InfoGlobalTech i WEBCON. Pokazują skalę problemów, z którymi mierzy się AFTERMATH.') + f'''
<section id="results">
  <div class="wrap"><div class="grid3">{rcards}</div></div>
</section>
<section id="career" class="band">
  <div class="wrap">
    {sec_head("01", "Career", "Kariera", "From delivery <b>to the management board.</b>", "Od delivery <b>do zarządu.</b>")}
    <ol class="timeline">{''.join(items)}</ol>
  </div>
</section>
<section id="ventures">
  <div class="wrap">
    {sec_head("02", "Founder &amp; business angel", "Założyciel i anioł biznesu", "Built from the ground up, <b>not only managed.</b>", "Zbudowane od podstaw, <b>nie tylko zarządzane.</b>")}
    <div class="grid3">{vcards}</div>
    <p class="note" style="margin-top:28px">{L("Compliance programmes run end to end:", "Programy zgodności prowadzone od początku do końca:")}</p>
    <div class="chips">{comp}</div>
    <div class="clients">
      <div><h3>{L("Organisations served in earlier executive roles", "Organizacje obsługiwane we wcześniejszych rolach zarządczych")}</h3>
        <p>{L("Listed for context only. These were clients of the companies we led, not clients of AFTERMATH.", "Lista ma charakter poglądowy. To klienci firm, którymi kierowaliśmy, a nie klienci AFTERMATH.")}</p></div>
      <div class="names">{nm}</div>
    </div>
    <div class="regions">{rg}</div>
  </div>
</section>
''' + next_link(pg, 'coo-point-of-view/', 'COO Point of View', 'COO Point of View')
    return pg, head(pg, 'Experience · AFTERMATH', 'Doświadczenie · AFTERMATH',
                    'Executive experience behind AFTERMATH: Comarch, Software Mind, Ailleron, InfoGlobalTech and WEBCON.', '') + header(pg, 'track-record') + body + footer(pg)


def page_pov(articles):
    pg = Page('coo-point-of-view/')
    body = page_head(pg, 'COO Point of View', 'COO Point of View', 'COO Point of View', 'COO Point of View',
                     'Knowledge and advice <b class="g">from inside the management board.</b>', 'Wiedza i rady <b class="g">z wnętrza zarządu.</b>',
                     'Practical notes on the COO role and on running and scaling companies: operating models, KPIs, interim mandates, transformation.',
                     'Praktyczne notatki o roli COO oraz o prowadzeniu i skalowaniu firm: modele operacyjne, KPI, mandaty interim, transformacja.') + f'''
<section id="articles">
  <div class="wrap"><div class="posts">{post_cards(pg, articles)}</div></div>
</section>
''' + next_link(pg, 'contact/', 'Contact', 'Kontakt')
    return pg, head(pg, 'COO Point of View · AFTERMATH', 'COO Point of View · AFTERMATH',
                    'Knowledge and advice from inside the management board: the COO role, operating models, KPIs and interim management.', '') + header(pg, 'coo-point-of-view') + body + footer(pg)


def page_article(a):
    pg = Page('coo-point-of-view/' + a['slug'] + '/')
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": a['title_en'], "datePublished": a['date'],
                     "author": {"@type": "Person", "name": a.get('author', 'Adam Bugaj'), "sameAs": LINKEDIN},
                     "publisher": {"@type": "Organization", "name": "AFTERMATH", "url": SITE + '/'}}, ensure_ascii=False)
    body = f'''
<section class="article-sec">
  <div class="wrap">
    <article class="article">
      <p class="crumbs"><a href="{pg.href("")}">{L("Home", "Start")}</a><span>/</span><a href="{pg.href("coo-point-of-view/")}">COO Point of View</a></p>
      <p class="meta"><span class="badge">{L(esc(a["tag_en"]), esc(a["tag_pl"]))}</span>{L(fmt_date(a["date"], "en"), fmt_date(a["date"], "pl"))}</p>
      <h1>{L(esc(a["title_en"]), esc(a["title_pl"]))}</h1>
      <p class="lead">{L(esc(a["lead_en"]), esc(a["lead_pl"]))}</p>
      <div class="body i-en">{para(a["body_en"])}</div>
      <div class="body i-pl">{para(a["body_pl"])}</div>
      <div class="byline"><img src="{pg.asset("img/adam-bugaj-headshot.jpg")}" alt="" width="56" height="56"><div><b>{esc(a.get("author", "Adam Bugaj"))}</b><span>{L("COO · co-CEO · Board Member · AFTERMATH", "COO · co-CEO · członek zarządu · AFTERMATH")}</span></div></div>
    </article>
  </div>
</section>
<div class="wrap"><div class="next"><span>COO Point of View</span><a href="{pg.href("coo-point-of-view/")}">{L("All articles →", "Wszystkie artykuły →")}</a></div></div>'''
    return pg, head(pg, a['title_en'] + ' · AFTERMATH', a['title_pl'] + ' · AFTERMATH', a['lead_en'], a['lead_pl'], 'article',
                    f'<script type="application/ld+json">{ld}</script>\n') + header(pg, 'coo-point-of-view') + body + footer(pg)


def page_contact():
    pg = Page('contact/')
    body = page_head(pg, 'Contact', 'Kontakt', 'Contact', 'Kontakt', 'Start <b class="g">a conversation.</b>', 'Zacznijmy <b class="g">rozmowę.</b>') + contact_panel(pg)
    return pg, head(pg, 'Contact · AFTERMATH', 'Kontakt · AFTERMATH', 'Contact AFTERMATH: email, phone and LinkedIn.', '') + header(pg) + body + footer(pg)


def page_404():
    pg = Page('')
    pg.base = '/'  # 404 is served from any address, so links must be absolute
    body = page_head(pg, '404', '404', '404', '404', 'This page <b class="g">does not exist.</b>', 'Ta strona <b class="g">nie istnieje.</b>',
                     'The address may have changed. Start from the home page or pick a section above.',
                     'Adres mógł się zmienić. Zacznij od strony głównej albo wybierz sekcję u góry.')
    return pg, head(pg, 'Page not found · AFTERMATH', 'Nie znaleziono strony · AFTERMATH', 'Page not found.', '') + header(pg) + body + footer(pg)


def redirect(path, target):
    pg = Page(path)
    to = pg.href(target)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>AFTERMATH</title>
<link rel="canonical" href="{SITE}/{target}"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={to}"></head>
<body><p><a href="{to}">AFTERMATH →</a></p></body></html>
'''


# ---------------------------------------------------------------- build

def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    with open(os.path.join(ROOT, 'src', 'articles.json'), encoding='utf-8') as f:
        articles = [a for a in json.load(f) if a.get('slug')]
    articles.sort(key=lambda a: (a['date'], a['slug']), reverse=True)

    if PREVIEW:
        if os.path.exists(OUT):
            shutil.rmtree(OUT)
        shutil.copytree(PUBLIC, OUT, ignore=shutil.ignore_patterns('*.html', 'news', 'approach'))

    pages = [page_home(articles), page_services(), page_record(), page_pov(articles), page_contact()]
    pages += [page_article(a) for a in articles]
    for pg, txt in pages:
        write(pg.path + 'index.html', txt)
    _, t404 = page_404()
    write('404.html', t404)
    write('approach/index.html', redirect('approach/', 'services/'))
    write('news/index.html', redirect('news/', 'coo-point-of-view/'))

    urls = [''] + ['services/', 'track-record/', 'coo-point-of-view/', 'contact/'] + ['coo-point-of-view/' + a['slug'] + '/' for a in articles]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += ''.join(f'  <url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    write('sitemap.xml', sm)
    print(f'{len(pages) + 3} stron → {OUT}')


if __name__ == '__main__':
    main()
