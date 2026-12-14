#!/usr/bin/env python3
"""Builds cv.html (master, operator-first) and cv-healthcare.html (healthcare & education variant)
from one template so the shared sections never drift apart.

Screen look is always the site look (Inter + Tinos headings, terra accent).
The print / PDF look is a "skin":  CV_SKIN=times (default) | site
  times — UK banking / executive template: Times New Roman (Liberation Serif in the PDF), centred name,
          bold employer + location, italic title + dates, justified bullets, ruled section headings, black on white
  site  — the screen look printed as-is
Build:  python3 tools/build_cv.py            -> cv.html, cv-healthcare.html (run from the repo root)
PDF:    Chromium / Playwright page.pdf, A4, margins 12 mm top/bottom and 15 mm sides, emulateMedia('print');
        Title/Author metadata set with pypdf. Both PDFs must stay at exactly 2 pages.
"""
import os

SKIN = os.environ.get('CV_SKIN', 'times')
OUT_PREFIX = os.environ.get('CV_OUT_PREFIX', '')

CSS = r"""
  :root{--ink:#0E1117;--ink2:#171C28;--paper:#FFFFFF;--bg:#F6F7F9;--text:#1B2230;--muted:#5B6472;--line:#E6E9EF;--accent:#B84A14;--accent2:#E0B341}
  *{box-sizing:border-box;margin:0;padding:0}
  html{scroll-behavior:smooth}
  body{font-family:'Inter',sans-serif;color:var(--text);background:var(--bg);line-height:1.55;font-weight:400;-webkit-font-smoothing:antialiased}
  h1,h2,h3,h4{font-family:'Tinos',Georgia,'Times New Roman',serif;letter-spacing:-.005em}
  a{color:var(--accent);text-decoration:none}

  .bar{position:sticky;top:0;z-index:20;background:rgba(14,17,23,.92);backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.08)}
  .bar-in{max-width:880px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
  .bar a.back{color:#C7CEDA;font-size:13px;margin-right:auto;padding:6px 0}
  .bar a.back:hover{color:#fff}
  .btn{display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:600;padding:9px 15px;border-radius:999px;transition:transform .15s,background .2s,border-color .2s}
  .btn.pri{background:var(--accent);color:#fff;box-shadow:0 8px 20px -8px rgba(184,74,20,.7)}
  .btn.pri:hover{transform:translateY(-1px);background:#9C3E10}

  .doc{max-width:880px;margin:26px auto 70px;background:var(--paper);border:1px solid var(--line);border-radius:16px;box-shadow:0 24px 60px -28px rgba(22,32,68,.25);padding:44px 52px}
  .name{font-size:38px;font-weight:700;color:var(--ink);line-height:1}
  .headline{font-size:16px;color:var(--accent);font-weight:600;margin-top:8px}
  .contact{font-size:13.5px;color:var(--muted);margin-top:12px}
  .contact a{text-decoration:underline;text-underline-offset:3px}
@media (pointer:coarse){main a:not([class]),.contact a{padding-top:14px;padding-bottom:14px;margin-top:-14px;margin-bottom:-14px}.toc a{padding-top:14px;padding-bottom:14px;margin-top:-10px;margin-bottom:-10px}.back{padding-top:14px;padding-bottom:14px;margin-top:-8px;margin-bottom:-8px}}
  .toc{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:16px;font-size:13px}
  .toc a{color:var(--muted);text-decoration:underline;text-underline-offset:3px;padding:4px 0}
  .toc a:hover{color:var(--accent)}

  .sec{font-family:'Inter',system-ui,sans-serif;font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:26px 0 14px;padding-bottom:7px;border-bottom:2px solid var(--line);scroll-margin-top:70px}
  p.lead{font-size:14.5px;color:var(--text);line-height:1.6}
  .comp{font-size:14px;margin:7px 0;color:var(--text)}
  .comp b{color:var(--ink);font-family:'Inter',system-ui,sans-serif;font-weight:600}
  .comp.ai{display:flex;gap:10px}.comp.ai b{flex:0 0 96px}

  ul{margin:0;padding-left:0;list-style:none;display:grid;gap:6px}
  li{position:relative;padding-left:18px;font-size:13.5px;color:var(--text);line-height:1.5}
  li::before{content:"";position:absolute;left:2px;top:9px;width:5px;height:5px;border-radius:50%;background:var(--accent)}
  ul.ach li{font-size:14px}
  ul.ach li b{color:var(--ink);font-weight:600}

  .job{margin:18px 0}
  .jh,.jh2{display:flex;justify-content:space-between;align-items:baseline;gap:14px;flex-wrap:wrap}
  .jh .co{font-size:16px;font-weight:600;color:var(--ink)}
  .jh .loc{font-size:13px;color:var(--muted);font-family:'Inter',system-ui,sans-serif;white-space:nowrap}
  .jh2 .ti{font-size:14.5px;font-weight:500;color:var(--ink2)}
  .jh2 .dt{font-size:13px;color:var(--muted);font-family:'Inter',system-ui,sans-serif;white-space:nowrap}
  .scope{font-size:13px;color:var(--muted);margin:2px 0 8px}
  .earlier{font-size:13.5px;color:var(--muted);margin:12px 0 0}
  .earlier b{color:var(--text);font-weight:600}
  .edu{margin:12px 0}
  .edu .jh .co{font-size:15px}
  .edu ul{margin-top:2px}

  @media(max-width:640px){.doc{padding:30px 22px;margin:16px;border-radius:12px}.name{font-size:30px}.jh .loc,.jh2 .dt{white-space:normal}}

  @media print{
    .bar,.toc{display:none}
    .doc{box-shadow:none;border:0;margin:0;max-width:100%;padding:0;border-radius:0}
    body{background:#fff;font-size:13.3px;line-height:1.32}
    .name{font-size:27px}
    .headline{font-size:14.5px;margin-top:5px}
    .contact{font-size:11.6px;margin-top:5px}
    .sec{font-size:10.5px;margin:11px 0 6px;padding-bottom:4px}
    p.lead{font-size:13.3px;line-height:1.36}
    .comp{font-size:12.8px;margin:3px 0}
    .job{margin:8px 0}
    .jh,.jh2,.scope{break-inside:avoid;break-after:avoid}
    .sec{break-after:avoid}
    li{break-inside:avoid}
    .job.keep{break-inside:avoid}
    .jh .co{font-size:14px}
    .jh .loc,.jh2 .ti,.jh2 .dt,.scope{font-size:12.2px}
    .jh2 .ti{font-size:13px}
    .scope{margin:0 0 4px}
    li{font-size:13.3px;line-height:1.32;padding-left:14px}
    li::before{top:7px;width:4px;height:4px}
    ul{gap:2px}
    ul.ach li{font-size:13.3px}
    .earlier{font-size:12.6px;margin:7px 0 0}
    .edu{margin:5px 0;break-inside:avoid}
    .edu .jh .co{font-size:13.3px}
    a{color:var(--text)}
  }
"""

SKINS = {
    # the screen look printed as-is
    'site': '',
    # UK banking / executive template: Times New Roman, centred name, ruled headings, justified bullets
    'times': """
  @media print{
    body,h1,h2,h3,h4,.sec,.name,.headline,.comp b,.jh .loc,.jh2 .dt,.earlier b{font-family:'Times New Roman',Times,'Liberation Serif',serif;letter-spacing:0}
    body{font-size:14px;line-height:1.22;color:#000}
    .name{text-align:center;font-size:22px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#000;line-height:1.1}
    .headline{text-align:center;font-size:13.6px;font-weight:700;color:#000;margin-top:4px;text-wrap:balance}
    .contact{text-align:center;font-size:13px;color:#000;margin-top:3px}
    .contact a{text-decoration:none;color:#000}
    .sec{font-size:13.4px;font-weight:700;letter-spacing:.03em;color:#000;border-bottom:1px solid #000;padding-bottom:1px;margin:9px 0 4px}
    p.lead{font-size:14px;line-height:1.22;color:#000;text-align:justify}
    .comp{font-size:14px;margin:1px 0;color:#000}.comp b{color:#000;font-weight:700}
    .job{margin:5px 0;break-inside:avoid}
    .jh,.jh2{gap:10px}
    .comp.ai{display:flex;gap:8px}.comp.ai b{flex:0 0 86px}
    .jh .co{font-size:14px;font-weight:700;color:#000}
    .jh .loc{font-size:14px;font-weight:700;color:#000}
    .jh2 .ti{font-size:14px;font-style:italic;font-weight:400;color:#000}
    .jh2 .dt{font-size:14px;font-style:italic;color:#000}
    .scope{font-size:13.4px;color:#000;margin:0 0 1px}
    ul{gap:0}
    li,ul.ach li{font-size:14px;line-height:1.22;padding-left:12px;color:#000;text-align:justify}
    li::before{content:"\\2022";background:none;width:auto;height:auto;left:1px;top:0;border-radius:0;color:#000}
    ul.ach li b{color:#000;font-weight:700}
    .earlier{font-size:14px;color:#000;margin:4px 0 0}.earlier b{color:#000}
    .edu{margin:4px 0}
    .edu .jh .co{font-size:14px}
    a{color:#000}
  }
""",
}

SEP = ' &nbsp;|&nbsp; ' if SKIN == 'times' else ' &nbsp;·&nbsp; '
CONTACT = SEP.join([
    'Dubai, UAE', '+971 58 872 3184',
    '<a href="mailto:yan@ngouen.com">yan@ngouen.com</a>',
    '<a href="https://www.linkedin.com/in/yan-ngouen/">linkedin.com/in/yan-ngouen</a>',
    '<a href="https://ngouen.com/">ngouen.com</a>',
])
LANGUAGES = 'English (fluent) · Russian (native)'
VISA = 'UAE residence via investor visa (self-sponsored); no employer sponsorship required'
# Cloudflare Web Analytics (cookie-free); the same tag goes on every site page
BEACON = ("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
          "data-cf-beacon='{\"token\": \"acad017b5aa04ba5839b642329e89313\"}'></script><!-- End Cloudflare Web Analytics -->")
AWARDS = 'MedLeads All-Russian Healthcare Management Competition (winner) · Best Rehabilitation Department, St Petersburg'


def job(company, location, title, dates, scope=None, bullets=(), keep=False, cls='job'):
    out = [f'    <div class="{cls} keep">' if keep else f'    <div class="{cls}">',
           f'      <div class="jh"><span class="co">{company}</span><span class="loc">{location}</span></div>',
           f'      <div class="jh2"><span class="ti">{title}</span><span class="dt">{dates}</span></div>']
    if scope:
        out.append(f'      <div class="scope">{scope}</div>')
    if bullets:
        out.append('      <ul>')
        out += [f'        <li>{b}</li>' for b in bullets]
        out.append('      </ul>')
    out.append('    </div>')
    return '\n'.join(out)


def edu(institution, location, degree, dates, detail=None):
    return job(institution, location, degree, dates, bullets=[detail] if detail else (), cls='job edu')


# ---------- shared blocks ----------
QUBE = job('QUBE Development LLC (LSR Group subsidiary), real estate developer', 'Dubai, UAE',
           'Director of Special Projects', 'Apr 2025 – May 2026',
           'Owner-side strategy and feasibility lead for an AED 240M+ portfolio · reported to the CEO and Board',
           ['Led feasibility and investment structuring for an AED 240M+ healthcare and education portfolio: multi-scenario investment cases (8-year IRR / NPV / payback, Monte Carlo) behind board go/no-go decisions, including a 620 sqm polyclinic and veterinary clinic (AED 9M CAPEX).',
            'Structured the Haim Global medical-aesthetics JV: due diligence, financial modelling and a governance framework for board approval.',
            'Commissioned a real-time investment analytics platform (scenario modelling, Monte Carlo) for CEO / CFO-level portfolio decisions; continued post-mandate as adviser to the founder on a cross-border M&amp;A transaction.'])

SYMMETRY = job('International rehabilitation group', 'Dubai &amp; international',
               'Chief Executive Officer, Transformation (fixed-term mandate)', 'Nov 2024 – May 2025',
               'Multi-country network · 5,000+ patients a year · 100+ clinical and administrative staff',
               keep=True, bullets=[
                'Led market entry in Kazakhstan, the UAE, Russia and Ukraine with scalable service and commercial models.',
                'Standardised care delivery with evidence-based protocols and HRM frameworks, reducing clinical variability.',
                'Rebuilt the P&amp;L, cash-flow forecasting and unit economics as the foundation for multi-country scale.'])

SYNERGY = job('Synergy University, large multi-faculty university (business, medicine, digital)', 'Moscow, Russia',
              'Chief Commercial Officer / COO', 'Jun 2023 – Nov 2024',
              '~RUB 1B revenue · six business units · 150+ staff · reported to the founder / CEO',
              ['Drove ~40% revenue CAGR via portfolio optimisation, KPI-driven management and medical-faculty repositioning.',
               'Led four medical-clinic M&amp;A transactions end to end: origination, due diligence, valuation and integration.',
               'Owned financial planning and budgeting across six units; built an enterprise analytics framework (NPS, CSAT, operational KPIs).'])

ZENITH = job('VC Zenit (Gazprom), professional volleyball club', 'St Petersburg, Russia',
             'Head of Rehabilitation / Medical Consultant', '2021 – 2023', None,
             ['Clinical lead for the club&rsquo;s rehabilitation and medical programme, alongside the Frankfurt School MBA.'])

SPORT = job('SportKlinika Plus, private rehabilitation clinic', 'St Petersburg, Russia',
            'Commercial Director / Head of Rehabilitation', '2018 – 2021', None,
            ['Built the rehabilitation department from inception into the top-rated unit in St Petersburg; 600%+ profit growth over the tenure.',
             'Combined clinical and commercial leadership (service lines, partnerships, patient acquisition) with data-driven quality management, improving outcomes and efficiency.'])

CLINIC = job('Premium DHA-regulated multidisciplinary dental clinic', 'Dubai, UAE',
             'Chief Executive Officer, transformation mandate', '2026', None,
             ['Rebuilt the operating model in seven weeks: a 31-KPI Balanced Scorecard across the Quintuple Aim, 14 SOPs aligned to DHA / JCI / ISO 13485 and a CAPA quality methodology, establishing the JCI accreditation pathway.',
              'Shipped a role-based operating platform with a financial and operational dashboard for ownership, plus a sales-enablement system (positioning, objection handling, treatment-coordinator playbooks).'])

MUSEUM = job('Heritage museum', 'Dubai, UAE',
             'Investment case &amp; capital raise', '2025 – Present', None,
             ['Leading the investment case and capital raise for a museum anchored by a ~AED 1.0B collection (AED 183.8M CAPEX; AED 204.8M project-finance facility structured): multi-year model with 5-year IRR / NPV, scenario, sensitivity and Monte Carlo analysis, a ~70-page business plan, equity and governance structure.'])

UMED = job('UMED, medical university (postgraduate &amp; digital health)', '',
           'Strategic Advisor to the Board', '2024 – Present', None,
           ['Advise the executive team on growth strategy and digital-health education; designed and launched seven postgraduate programmes; built the financial model and M&amp;A roadmap for a five-year expansion plan.'])
EARLIER = '    <p class="earlier"><b>Earlier:</b> Medical Education Director, RockTape (Europe &amp; Mediterranean), programmes in 30+ countries · 2018 – 2019</p>'

EDUCATION = '\n'.join([
    edu('TRIUM · NYU Stern / LSE / HEC Paris', 'New York · London · Paris',
        'Global Executive MBA (in progress)', '2026 – 2028', 'US$30,000 merit scholarship'),
    edu('London School of Economics and Political Science (LSE)', 'London, UK',
        'Executive MSc Health Economics, Policy and Management', '2024 – 2026',
        'Thesis: HTA readiness in the GCC, a framework for investment prioritisation'),
    edu('Frankfurt School of Finance &amp; Management', 'Frankfurt, Germany',
        'MBA, International Healthcare Management (Distinction)', '2021 – 2023'),
    edu('Vincent Pol University', 'Lublin, Poland',
        'MSc &amp; BSc, Rehabilitation Medicine (Valedictorian)', '2013 – 2021', 'BSc 2013–2016 · MSc 2016–2021'),
])

REM_SCOPE = 'Reports to the founder &amp; GM · full operating authority'
REM_COMPANY = 'Rem House (Top Rem House Contracting LLC), premium residential design &amp; build'

# ---------- variants ----------
VARIANTS = {
    'cv.html': dict(
        pdf='YanNgouen_CV.pdf',
        headline='Chief Operating Officer · COO / CEO-level operator · P&amp;L, governance &amp; transformation · healthcare, education, real estate',
        profile=('Chief Operating Officer of a founder-led Dubai design-and-build company, '
                 'after CEO and COO mandates in healthcare and education: a multi-country rehabilitation network and a ~RUB 1B, six-unit university group. '
                 'Builds the management machinery of project-based, people-intensive businesses: P&amp;L and cash control, unit economics, '
                 'budgets and KPI systems, board reporting. Clinician by training; Executive MSc (LSE), MBA (Frankfurt School, Distinction), TRIUM Global EMBA in progress.'),
        achievements=[
            '<b>Rem House, 2026:</b> management accounts, a 22-step close, a 13-week cash forecast and per-project unit economics built from zero within three months; contract margin guardrails approved by the founder.',
            '<b>Synergy University:</b> ~40% revenue CAGR on ~RUB 1B across six business units and 150+ staff; four medical-clinic M&amp;A transactions led end to end.',
            '<b>Multi-country rehabilitation network:</b> P&amp;L, cash-flow forecasting and clinical protocols rebuilt under a fixed-term CEO transformation mandate: 5,000+ patients a year, 100+ staff.',
            '<b>Capital:</b> AED 240M+ healthcare and education portfolio structured for board go/no-go decisions; AED 1.0B+ collection turned into an investable institution with an AED 204.8M project-finance facility.',
        ],
        competencies=[
            ('Operations &amp; P&amp;L', 'P&amp;L ownership · management accounts · unit economics · cash-flow forecasting · cost control'),
            ('Governance &amp; reporting', 'Board reporting · Balanced Scorecard · KPI systems · budget approval · IFRS 15'),
            ('Capital &amp; transactions', 'M&amp;A and JV · due diligence and valuation · IRR / NPV / Monte Carlo · project finance'),
            ('Healthcare &amp; regulated operations', 'DHA / JCI / ISO 13485 · SOPs and CAPA · multi-site clinical operations · quality'),
        ],
        rem_bullets=[
            'Built management accounts from zero: monthly P&amp;L by cost layer and product within five weeks; a 22-step close delivers the preliminary P&amp;L by day 10; project cost actuals weekly, not a month late.',
            'Introduced a 13-week direct-method cash-flow forecast (weekly refresh): first visibility of the weekly funding need; basis of the 2027 budget.',
            'Built per-project unit economics (margin after direct, labour and site costs); the findings set a minimum contract margin and a procurement ceiling, approved by the founder.',
            'Put budget and reporting discipline in place: approved budgets on live projects; 2027 budget with 14 owned KPIs; CRM and accounting reconciled into one source of truth; role-based dashboard and board pack.',
        ],
    ),
    'cv-healthcare.html': dict(
        pdf='YanNgouen_CV_Healthcare.pdf',
        headline='Healthcare &amp; education executive · COO / CEO-level operator · capital, governance &amp; operations',
        profile=('Healthcare and education executive, clinician by training: CEO and COO mandates across a multi-country rehabilitation network, '
                 'a ~RUB 1B six-unit university group and DHA-regulated clinics; four clinic M&amp;A transactions led end to end; governance built to DHA / JCI / ISO 13485. '
                 'Currently COO of a founder-led Dubai design-and-build company, applying the same operating system '
                 '(P&amp;L and cash control, unit economics, KPI governance) outside healthcare. Executive MSc (LSE), MBA (Frankfurt School, Distinction), TRIUM Global EMBA in progress.'),
        achievements=[
            '<b>Synergy University:</b> ~40% revenue CAGR on ~RUB 1B across six business units and 150+ staff; four medical-clinic M&amp;A transactions led end to end.',
            '<b>Multi-country rehabilitation network:</b> P&amp;L, cash-flow forecasting and clinical protocols rebuilt under a fixed-term CEO transformation mandate: 5,000+ patients a year, 100+ staff.',
            '<b>DHA-regulated dental clinic:</b> operating model rebuilt in seven weeks: a 31-KPI Balanced Scorecard, 14 SOPs to DHA / JCI / ISO 13485 and the JCI accreditation pathway.',
            '<b>Capital:</b> AED 240M+ healthcare and education portfolio structured for board go/no-go decisions; AED 1.0B+ collection turned into an investable institution with an AED 204.8M project-finance facility.',
        ],
        competencies=[
            ('Clinical governance', 'DHA / JCI / ISO 13485 · SOPs and CAPA · Quintuple Aim · multi-site clinical operations'),
            ('Operations &amp; P&amp;L', 'P&amp;L ownership · management accounts · unit economics · cash-flow forecasting · cost control'),
            ('Capital &amp; transactions', 'Clinic M&amp;A (due diligence, valuation, integration) · JV structuring · IRR / NPV / Monte Carlo'),
            ('Governance &amp; reporting', 'Board reporting · Balanced Scorecard and KPI systems · budget approval · NPS / CSAT'),
        ],
        rem_bullets=[
            'Built the management accounts from zero (monthly P&amp;L by cost layer and product; a 22-step close delivering the preliminary P&amp;L by day 10) and a 13-week cash-flow forecast: the first view of the weekly funding need.',
            'Introduced unit economics per project; the findings set a minimum contract margin and a procurement ceiling, approved by the founder.',
            'Put budget discipline in place (approved budgets on live projects), built the 2027 budget with 14 owned KPIs and reconciled CRM and accounting into one source of truth with a role-based dashboard.',
        ],
    ),
}

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Yan Ngouen · CV</title>
<meta name="robots" content="noindex, nofollow">
<meta name="googlebot" content="noindex, nofollow">
<link rel="icon" type="image/png" href="favicon.png">
<link rel="stylesheet" href="assets/fonts.css">
<style>{css}{skin}</style>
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
    <nav class="toc" aria-label="Sections"><a href="#profile">Profile</a><a href="#achievements">Key achievements</a><a href="#expertise">Expertise</a><a href="#experience">Experience</a><a href="#mandates">Mandates &amp; advisory</a><a href="#education">Education</a></nav>

    <h2 class="sec" id="profile">Profile</h2>
    <p class="lead">{profile}</p>

    <h2 class="sec" id="achievements">Key achievements</h2>
    <ul class="ach">
{achievements}
    </ul>

    <h2 class="sec" id="expertise">Areas of expertise</h2>
{competencies}

    <h2 class="sec" id="experience">Professional experience</h2>

{rem}

{qube}

{symmetry}

{synergy}

{zenith}

{sport}

    <h2 class="sec" id="mandates">Mandates, projects &amp; advisory</h2>
{clinic}
{museum}
{umed}
{earlier}

    <h2 class="sec" id="education">Education</h2>
{education}

    <h2 class="sec" id="additional">Additional information</h2>
    <div class="comp ai"><b>Awards:</b><span>{awards}</span></div>
    <div class="comp ai"><b>Languages:</b><span>{languages}</span></div>
    <div class="comp ai"><b>Visa status:</b><span>{visa}</span></div>
  </main>
{beacon}
</body>
</html>
"""

def build():
    for fname, v in VARIANTS.items():
        doc = TEMPLATE.format(
            css=CSS, skin=SKINS[SKIN],
            pdf=v['pdf'], headline=v['headline'], contact=CONTACT, profile=v['profile'],
            achievements='\n'.join(f'      <li>{a}</li>' for a in v['achievements']),
            competencies='\n'.join(f'    <div class="comp"><b>{k}:</b>&nbsp; {t}</div>' for k, t in v['competencies']),
            rem=job(REM_COMPANY, 'Dubai, UAE', 'Chief Operating Officer', 'Sep 2026 – Present', REM_SCOPE, v['rem_bullets']),
            qube=QUBE, symmetry=SYMMETRY, synergy=SYNERGY, zenith=ZENITH, sport=SPORT,
            clinic=CLINIC, museum=MUSEUM, umed=UMED, earlier=EARLIER, education=EDUCATION,
            awards=AWARDS, languages=LANGUAGES, visa=VISA, beacon=BEACON,
        )
        with open(OUT_PREFIX + fname, 'w', encoding='utf-8') as f:
            f.write(doc)
        print(OUT_PREFIX + fname, len(doc), 'bytes', '| skin:', SKIN)


if __name__ == '__main__':
    build()
