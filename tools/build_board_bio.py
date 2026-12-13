#!/usr/bin/env python3
"""Builds board-bio.html: a one-page board biography for board, NED and advisory roles.

Reuses the CV's styles, contact line and analytics tag from build_cv.py, so the two never drift apart.
Every fact here is taken from the verified CV text in build_cv.py; change a fact there first.
Build:  python3 tools/build_board_bio.py      -> board-bio.html (run from the repo root)
PDF:    same as the CV (A4, margins 12 mm top/bottom and 15 mm sides, print media);
        the PDF must stay at exactly 1 page.
"""
from build_cv import CSS, SKINS, SKIN, OUT_PREFIX, CONTACT, LANGUAGES, BEACON, VARIANTS, job

PDF = 'YanNgouen_Board_Bio.pdf'

# same positioning line as the master CV, site and LinkedIn (decision 13.12.2026)
HEADLINE = VARIANTS['cv.html']['headline']

BIO = ('Yan Ngouen is Chief Operating Officer of Rem House, a Dubai design-and-build company. '
       'He has held CEO and COO mandates in healthcare, education and real estate, in the UAE and internationally, '
       'and brings to a board the view of an executive who has built the controls boards rely on: '
       'management accounts, cash forecasting, unit economics, KPI scorecards and board packs. '
       'He has led four clinic M&amp;A transactions end to end, taken an AED 240M+ healthcare and education portfolio '
       'to board go/no-go decisions and structured an AED 204.8M project-finance facility for a cultural institution. '
       'Clinician by training; LSE Executive MSc in Health Economics, Policy and Management; MBA with Distinction, '
       'Frankfurt School; TRIUM Global Executive MBA (NYU Stern, LSE, HEC Paris) in progress.')

BOARD = '\n'.join([
    job('UMED, medical university (postgraduate &amp; digital health)', '',
        'Strategic Advisor to the Board', '2024 – Present', None,
        ['Advises the executive team on growth strategy and digital-health education; designed and launched seven '
         'postgraduate programmes; built the financial model and M&amp;A roadmap for a five-year expansion plan.']),
    job('Heritage museum', 'Dubai, UAE',
        'Investment case &amp; capital raise', '2025 – Present', None,
        ['Leading the investment case and capital raise for a museum anchored by a ~AED 1.0B collection: '
         'AED 204.8M project-finance facility structured; equity and governance structure; ~70-page business plan '
         'with 5-year IRR / NPV, scenario and Monte Carlo analysis.']),
])


def role(org, title, dates, text):
    return f'      <li><b>{org}</b> — <i>{title}</i>, {dates}. {text}</li>'


EXECUTIVE = '\n'.join([
    '    <ul class="roles">',
    role('Rem House (Top Rem House Contracting LLC), Dubai', 'Chief Operating Officer', 'Sep 2026 – Present',
         'Premium residential design &amp; build (~AED 30M revenue, 24 live projects, ~200 staff), full operating authority: '
         'management accounts, a 13-week cash forecast, per-project unit economics and a board pack built within three months.'),
    role('QUBE Development (LSR Group subsidiary), Dubai', 'Director of Special Projects', 'Apr 2025 – May 2026',
         'Real estate developer; reported to the CEO and Board. Investment cases (IRR / NPV, Monte Carlo) behind board '
         'go/no-go decisions on an AED 240M+ healthcare and education portfolio; JV governance framework (Haim Global) for '
         'board approval; later adviser to the founder on a cross-border M&amp;A transaction.'),
    role('International rehabilitation group', 'Chief Executive Officer — Transformation (fixed-term mandate)', 'Nov 2024 – May 2025',
         'Multi-country network (5,000+ patients a year, 100+ staff): P&amp;L, cash-flow forecasting and clinical protocols '
         'rebuilt; market entry in Kazakhstan, the UAE, Russia and Ukraine.'),
    role('Synergy University, Moscow', 'Chief Commercial Officer / COO', 'Jun 2023 – Nov 2024',
         '~RUB 1B revenue, six business units, 150+ staff: ~40% revenue CAGR; four medical-clinic M&amp;A transactions '
         'led end to end.'),
    role('Premium DHA-regulated dental clinic, Dubai', 'Chief Executive Officer, transformation mandate', '2026',
         'Operating model rebuilt in seven weeks: a 31-KPI Balanced Scorecard, 14 SOPs aligned to DHA / JCI / ISO 13485, '
         'a CAPA quality methodology and the JCI accreditation pathway.'),
    '    </ul>',
    '    <p class="earlier"><b>Earlier:</b> clinical and commercial leadership in rehabilitation, 2018 – 2023 '
    '(SportKlinika Plus, VC Zenit, RockTape).</p>',
])

EXPERTISE = '\n'.join(f'    <div class="comp"><b>{k}:</b>&nbsp; {t}</div>' for k, t in [
    ('Finance &amp; audit', 'Management accounts and close · 13-week cash forecasting · budget approval · IFRS 15'),
    ('Strategy, M&amp;A &amp; capital', 'M&amp;A and JV · due diligence and valuation · IRR / NPV / Monte Carlo · project finance'),
    ('Performance &amp; reporting', 'Balanced Scorecard · KPI systems · board packs and dashboards'),
    ('Healthcare &amp; quality', 'DHA / JCI / ISO 13485 · SOPs and CAPA · clinical governance · HTA (LSE thesis on the GCC)'),
    ('ESG &amp; impact', 'SDG-aligned portfolios · governance and KPI systems that let ESG and SDG claims survive diligence'),
])

EDUCATION = '\n'.join([
    '    <ul class="edu-list">',
    '      <li><b>TRIUM Global Executive MBA</b> (NYU Stern, LSE, HEC Paris) — 2026 – 2028, in progress; merit scholarship</li>',
    '      <li><b>Executive MSc Health Economics, Policy and Management</b> — LSE, 2024 – 2026</li>',
    '      <li><b>MBA, International Healthcare Management (Distinction)</b> — Frankfurt School, 2021 – 2023</li>',
    '      <li><b>MSc &amp; BSc, Rehabilitation Medicine (Valedictorian)</b> — Vincent Pol University, 2013 – 2021</li>',
    '    </ul>',
])

EXTRA = """
  ul.roles li b,ul.edu-list li b{color:var(--ink);font-weight:600}
  ul.roles li i{font-style:italic}
  ul.edu-list li{text-align:left}
  @media print{ul.roles li b,ul.edu-list li b{color:#000;font-weight:700}ul.edu-list li{text-align:left}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Yan Ngouen — Board biography</title>
<meta name="robots" content="noindex, nofollow">
<meta name="googlebot" content="noindex, nofollow">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="stylesheet" href="assets/fonts.css">
<style>{css}{skin}{extra}</style>
</head>
<body>
  <header class="bar">
    <div class="bar-in">
      <a class="back" href="index.html">&larr; Portfolio</a>
      <a class="btn pri" href="{pdf}" download>&#8595; Download PDF</a>
    </div>
  </header>

  <main class="doc">
    <h1 class="name">Yan Ngouen</h1>
    <div class="headline">{headline}</div>
    <div class="contact">{contact}</div>

    <h2 class="sec" id="biography">Board biography</h2>
    <p class="lead">{bio}</p>

    <h2 class="sec" id="board">Board &amp; advisory roles</h2>
{board}

    <h2 class="sec" id="executive">Executive leadership</h2>
{executive}

    <h2 class="sec" id="expertise">Board-level expertise</h2>
{expertise}

    <h2 class="sec" id="education">Education</h2>
{education}
    <div class="comp ai"><b>Languages:</b><span>{languages}</span></div>
  </main>
{beacon}
</body>
</html>
"""


def build():
    doc = TEMPLATE.format(css=CSS, skin=SKINS[SKIN], extra=EXTRA, pdf=PDF, headline=HEADLINE, contact=CONTACT,
                          bio=BIO, board=BOARD, executive=EXECUTIVE, expertise=EXPERTISE, education=EDUCATION,
                          languages=LANGUAGES, beacon=BEACON)
    out = OUT_PREFIX + 'board-bio.html'
    with open(out, 'w', encoding='utf-8') as f:
        f.write(doc)
    print(out, len(doc), 'bytes', '| skin:', SKIN)


if __name__ == '__main__':
    build()
