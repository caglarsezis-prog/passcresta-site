"""PassCresta static website builder (no dependencies).

usage: python -I build.py [--cname]
  Reads data/site.json, data/apps.json and content/*.html, writes dist/.
  All links are relative, so dist/ works at a domain root and under a sub-path
  (e.g. a GitHub Pages preview at https://<user>.github.io/<repo>/).
  --cname also writes dist/CNAME (only once DNS for the domain points to the host).

Adding an app: add one entry to data/apps.json (slug, texts, image in static/img,
app_store_url when live) and its privacy text in content/privacy/<slug>.html.
The home cards, app page, privacy page and privacy index are generated from it.
"""
import html, json, os, shutil, sys

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, 'dist')
site = json.load(open(os.path.join(H, 'data', 'site.json'), encoding='utf-8'))
apps = json.load(open(os.path.join(H, 'data', 'apps.json'), encoding='utf-8'))
esc = html.escape
LASTMOD = site.get('lastmod', '2026-12-21')


def read(rel):
    return open(os.path.join(H, 'content', rel), encoding='utf-8').read()


def contact(root):
    if site.get('support_email'):
        e = esc(site['support_email'])
        return f'Email <a href="mailto:{e}">{e}</a>. You can also visit our <a href="{root}support/">Support page</a>.'
    return f'Contact details are on our <a href="{root}support/">Support page</a>.'


def contact_block():
    if site.get('support_email'):
        e = esc(site['support_email'])
        return f'For support or privacy questions, email <a href="mailto:{e}">{e}</a>.'
    return '<em>Our support email address will be published here before the apps are released.</em>'


def app_links(root):
    rows = []
    for a in apps:
        if a.get('app_store_url'):
            st = f'<a href="{esc(a["app_store_url"])}" rel="noopener">Download on the App Store</a>'
        else:
            st = 'Coming soon'
        rows.append(f'<li><a href="{root}{a["slug"]}/">{esc(a["name"])}</a>: {st} · <a href="{root}{a["slug"]}/privacy/">Privacy Policy</a></li>')
    return '<ul>' + ''.join(rows) + '</ul>'


def fill(text, root):
    op = site.get('operator_name')
    rep = {
        '{{ROOT}}': root,
        '{{CONTACT}}': contact(root),
        '{{CONTACT_BLOCK}}': contact_block(),
        '{{APPLE_EULA}}': esc(site['apple_eula_url']),
        '{{APPLE_REFUND}}': esc(site['apple_refund_url']),
        '{{OPERATOR_SENTENCE}}': (f'The apps and this website are operated by {esc(op)} (“we”, “us”).' if op else
                                  'In these terms, “we” and “us” mean the developer of the PassCresta apps.'),
        '{{STUDY_MATERIALS}}': read('study_materials.html'),
        '{{APP_LINKS}}': app_links(root),
    }
    for k, v in rep.items():
        text = text.replace(k, v)
    assert '{{' not in text, text[text.index('{{'):text.index('{{') + 40]
    return text


CSS = """
:root{--navy:#0B1C41;--bg:#F5F7FA;--red:#C8102E;--ink:#1B2333;--muted:#5A6478;--line:#E2E7EF;--radius:14px}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--navy)}a:hover{color:var(--red)}
img{max-width:100%;display:block}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;background:#fff;padding:8px 12px;z-index:9}
header.top{background:#fff;border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}
.logo img{height:34px;width:auto}
nav.main a{margin-left:22px;text-decoration:none;font-weight:600;color:var(--navy)}
nav.main a:hover,nav.main a[aria-current]{color:var(--red)}
.hero{background:var(--navy);color:#fff;padding:56px 0 64px}
.hero .eyebrow{display:inline-block;color:#fff;border-left:4px solid var(--red);padding-left:10px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;font-size:13px;margin-bottom:12px}
.hero h1{font-size:clamp(34px,5vw,52px);line-height:1.1;margin:0 0 14px}
.hero p{max-width:640px;margin:0;color:#D6DEEC;font-size:18px}
.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:24px;margin:-36px 0 56px}
.card{background:#fff;border-radius:var(--radius);box-shadow:0 1px 2px rgba(11,28,65,.06),0 8px 24px rgba(11,28,65,.08);overflow:hidden;display:flex;flex-direction:column;text-decoration:none;color:inherit;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 2px 4px rgba(11,28,65,.08),0 14px 32px rgba(11,28,65,.12);color:inherit}
.card .img{aspect-ratio:16/10;background:#E9EEF5}
.card .img img{width:100%;height:100%;object-fit:cover}
.card .body{padding:20px 22px 24px;display:flex;flex-direction:column;flex:1}
.card .label{font-size:13px;font-weight:700;color:var(--red);text-transform:uppercase;letter-spacing:.04em}
.card h2{font-size:21px;margin:6px 0 8px;color:var(--navy)}
.card .soon{display:inline-block;background:#FDECEF;color:var(--red);font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;padding:3px 8px;border-radius:6px;margin-left:8px;vertical-align:middle}
.card p{margin:0 0 16px;color:var(--muted)}
.card .more{margin-top:auto;font-weight:700;color:var(--navy)}
@media (max-width:900px){.cards{grid-template-columns:1fr;max-width:560px;margin-left:auto;margin-right:auto}}
main.page{padding:40px 0 64px}
.panel{background:#fff;border-radius:var(--radius);padding:32px clamp(20px,4vw,44px);box-shadow:0 1px 2px rgba(11,28,65,.06)}
.page h1{color:var(--navy);font-size:clamp(28px,4vw,38px);line-height:1.15;margin:0 0 8px}
.page h2{color:var(--navy);font-size:21px;margin:32px 0 8px}
.meta{color:var(--muted);font-size:14px;margin:0 0 20px}
.lead{font-size:18px}
.crumb{font-size:14px;margin:0 0 16px}.crumb a{text-decoration:none}
.apphead{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:32px;align-items:center;margin-bottom:8px}
.apphead .img{aspect-ratio:16/10;border-radius:var(--radius);overflow:hidden;background:#E9EEF5}
.apphead .img img{width:100%;height:100%;object-fit:cover}
@media (max-width:760px){.apphead{grid-template-columns:1fr}}
.status{display:inline-block;margin-top:14px;background:#EEF2F8;border-left:4px solid var(--red);padding:10px 14px;border-radius:8px;font-weight:600;color:var(--navy)}
.badge img{height:48px;width:auto;margin-top:14px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:8px}
.box{border:1px solid var(--line);border-radius:12px;padding:4px 20px 12px}
@media (max-width:760px){.grid2{grid-template-columns:1fr}}
ul.check{padding-left:0;list-style:none}ul.check li{padding-left:28px;position:relative;margin:8px 0}
.faq h3{color:var(--navy);font-size:17px;margin:20px 0 4px}.faq p{margin:0 0 8px}
ul.check li:before{content:"";position:absolute;left:4px;top:.55em;width:10px;height:10px;border-radius:50%;background:var(--red)}
.notice{border:2px solid var(--navy);border-radius:12px;padding:6px 24px 14px;margin:32px 0;background:#F8FAFD}
.notice h2{margin-top:18px}
.list a{font-weight:600}
footer.foot{background:var(--navy);color:#C9D2E3;padding:32px 0;font-size:15px}
footer.foot nav a{color:#fff;margin-right:22px;text-decoration:none;display:inline-block;margin-bottom:8px}
footer.foot nav a:hover{color:#fff;text-decoration:underline}
footer.foot p{margin:10px 0 0}
"""


def page(path, title, body, desc, current=None, hero=None, image=None, head=''):
    depth = path.strip('/').count('/') + 1 if path.strip('/') else 0
    root = '../' * depth
    if path.endswith('.html'):
        root = '/'  # 404.html is served at any URL, so it needs root-absolute links
    canon = site['base_url'].rstrip('/') + '/' + path.lstrip('/')
    nav_apps = f'<a href="{root}#apps"{" aria-current=page" if current == "apps" else ""}>Apps</a>'
    nav_sup = f'<a href="{root}support/"{" aria-current=page" if current == "support" else ""}>Support</a>'
    body = fill(body, root)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<link rel="icon" type="image/png" sizes="32x32" href="{root}img/favicon-32.png">
<link rel="apple-touch-icon" href="{root}img/apple-touch-icon.png">
<link rel="stylesheet" href="{root}css/site.css">
<meta name="robots" content="{'noindex' if path.endswith('.html') else 'index, follow'}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PassCresta">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{esc(site['base_url'].rstrip('/') + '/' + (image or 'img/passcresta-logo.png'))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B1C41">
{head}</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header class="top"><div class="wrap">
<a class="logo" href="{root}" aria-label="PassCresta home"><img src="{root}img/passcresta-logo.png" alt="PassCresta" width="146" height="34"></a>
<nav class="main" aria-label="Main">{nav_apps}{nav_sup}</nav>
</div></header>
{hero or ''}
<main id="content" class="{'page' if not hero else ''}">
{body}
</main>
<footer class="foot"><div class="wrap">
<nav aria-label="Legal and support">
<a href="{root}terms/">Terms of Use</a><a href="{root}user-agreement/">User Agreement</a><a href="{root}privacy/">Privacy Policy</a><a href="{root}support/">Support</a>
</nav>
<p>© 2026 PassCresta. Independent study tools. Not affiliated with any government agency.</p>
</div></footer>
</body>
</html>
"""
    out = os.path.join(OUT, path.strip('/'), 'index.html') if path.strip('/') else os.path.join(OUT, 'index.html')
    if path.endswith('.html'):
        out = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='\n').write(doc)
    return path


def doc_page(path, title, h1, content, desc, current=None, crumb=None, effective=None):
    c = f'<p class="crumb">{crumb}</p>' if crumb else ''
    body = f'<div class="wrap"><article class="panel">{c}<h1>{esc(h1)}</h1><p class="meta">Effective date: {esc(effective or site["effective_date"])}</p>{content}</article></div>'
    return page(path, title, body, desc, current)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'


def build(cname=False):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'css'))
    shutil.copytree(os.path.join(H, 'static', 'img'), os.path.join(OUT, 'img'))
    open(os.path.join(OUT, 'css', 'site.css'), 'w', encoding='utf-8', newline='\n').write(CSS.strip() + '\n')
    pages = []
    # Home
    cards = ''.join(f'''<a class="card" href="{{{{ROOT}}}}{a["slug"]}/">
<div class="img"><img src="{{{{ROOT}}}}{a["image"]}" alt="{esc(a["image_alt"])}" width="960" height="600"{' loading="lazy"' if i else ''}></div>
<div class="body"><span class="label">{esc(a["card_label"])}{'' if a.get('app_store_url') else '<span class="soon">Coming soon</span>'}</span><h2>{esc(a["name"])}</h2><p>{esc(a["card_text"])}</p><span class="more">Learn more →</span></div></a>''' for i, a in enumerate(apps))
    hero = '''<section class="hero"><div class="wrap"><span class="eyebrow">PassCresta</span><h1>U.S. Exam Prep for 2027</h1>
<p>Focused iPhone and iPad study apps for U.S. exams, with clear explanations and one-time pricing. No ads, no subscriptions.</p></div></section>'''
    base = site['base_url'].rstrip('/')
    org = {'@type': 'Organization', 'name': 'PassCresta', 'url': base + '/', 'logo': base + '/img/passcresta-logo.png'}
    home_ld = ld({'@context': 'https://schema.org', '@graph': [
        dict(org, **{'@id': base + '/#org'}),
        {'@type': 'WebSite', 'name': 'PassCresta', 'url': base + '/', 'publisher': {'@id': base + '/#org'}},
        {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f'{base}/{a["slug"]}/', 'name': a['name']} for i, a in enumerate(apps)]}]})
    live = [a['short_name'] for a in apps if a.get('app_store_url')]
    pages.append(page('/', 'PassCresta – 2027 Exam Prep: Part 107, CDL, Citizenship, EPA 608', f'<div class="wrap"><section id="apps" class="cards" aria-label="Apps">{cards}</section></div>',
                      'Prepare for U.S. exams in 2027: FAA Part 107, CDL, citizenship civics and EPA 608 certification. iPhone and iPad study apps. One-time purchase, no ads.', 'apps', hero, head=home_ld))
    # App pages + per-app privacy
    plist = ''
    for a in apps:
        s = a['slug']
        if a.get('app_store_url') and os.path.exists(os.path.join(H, 'static', site['app_store_badge'])):
            cta = f'<a class="badge" href="{esc(a["app_store_url"])}" rel="noopener"><img src="{{{{ROOT}}}}{site["app_store_badge"]}" alt="Download on the App Store"></a>'
        elif a.get('app_store_url'):
            raise SystemExit(f'{s}: app_store_url set but the official badge {site["app_store_badge"]} is missing in static/')
        else:
            cta = f'<p class="status">{esc(a["status_text"])}</p>'
        inside = ''.join(f'<li>{esc(x)}</li>' for x in a['inside'])
        faq = a.get('faq') or []
        faq_html = ('<section class="faq"><h2>Frequently asked questions</h2>' + ''.join(f'<h3>{esc(q)}</h3><p>{esc(t)}</p>' for q, t in faq) + '</section>') if faq else ''
        url = f'{base}/{s}/'
        graph = [
            {'@type': 'MobileApplication', 'name': a['name'], 'operatingSystem': 'iOS', 'applicationCategory': 'EducationalApplication',
             'description': a.get('seo_desc') or a['card_text'], 'image': base + '/' + a['image'], 'url': url,
             'publisher': org, 'inLanguage': 'en',
             **({'downloadUrl': a['app_store_url'], 'installUrl': a['app_store_url'],
                 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'availability': 'https://schema.org/InStock'}} if a.get('app_store_url') else {})},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Apps', 'item': base + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': a['short_name'], 'item': url}]}]
        if faq:
            graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in faq]})
        head = ld({'@context': 'https://schema.org', '@graph': graph})
        if a.get('app_store_url') and a.get('app_id'):
            head = f'<meta name="apple-itunes-app" content="app-id={esc(a["app_id"])}">\n' + head
        bottom_cta = f'<p>{cta}</p>' if a.get('app_store_url') else ''
        body = f'''<div class="wrap"><article class="panel">
<p class="crumb"><a href="{{{{ROOT}}}}#apps">Apps</a> › {esc(a["short_name"])}</p>
<div class="apphead"><div class="img"><img src="{{{{ROOT}}}}{a["image"]}" alt="{esc(a["image_alt"])}" width="960" height="600"></div>
<div><h1>{esc(a["name"])}</h1><p class="lead">{esc(a["card_text"])}</p>{cta}</div></div>
<h2>{esc(a["exam_title"])}</h2>{a["exam_html"]}
<h2>What’s inside</h2><ul class="check">{inside}</ul>
<div class="grid2"><div class="box"><h2>Try it free</h2>{a["free_html"]}</div><div class="box"><h2>Full access</h2>{a["full_html"]}</div></div>
{faq_html}{bottom_cta}
<h2>About this app</h2>{a["about_html"]}
<p><a href="{{{{ROOT}}}}{s}/privacy/">Privacy Policy for {esc(a["name"])}</a> · <a href="{{{{ROOT}}}}support/">Support</a></p>
</article></div>'''
        pages.append(page(f'/{s}/', a.get('seo_title') or f'{a["name"]} – PassCresta', body, a.get('seo_desc') or a['card_text'], 'apps', image=a['image'], head=head))
        pages.append(doc_page(f'/{s}/privacy/', f'Privacy Policy – {a["name"]}', f'{a["name"]} Privacy Policy', read(a['privacy_file']),
                              f'Privacy policy for {a["name"]}: no account, no ads, no tracking; study progress stays on your device.', crumb=f'<a href="{{{{ROOT}}}}privacy/">Privacy Policy</a> › {esc(a["short_name"])}'))
        plist += f'<li><a href="{{{{ROOT}}}}{s}/privacy/">{esc(a["name"])} Privacy Policy</a></li>'
    # PassCresta Road (navigation app, subscription; separate from the exam apps)
    RD = 'December 25, 2026'
    road_body = f'''<div class="wrap"><article class="panel">
<h1>PassCresta Road</h1>
<p class="lead">Offline navigation and trip costs for trucks, motorhomes, vans and cars in Europe, Turkey and the USA.</p>
<p class="status">Coming soon to the App Store and Google Play.</p>
<h2>What it does</h2><ul class="check">
<li>Fuel cost and fuel needed for any trip, in km or miles, L/100 km, US mpg or UK mpg, per litre or gallon.</li>
<li>7 vehicle profiles with height, width, length and weight.</li>
<li>Routes that take your vehicle’s size and weight into account, using the road restrictions in the map data.</li>
<li>Offline maps, turn-by-turn navigation with voice guidance, alternative routes, stops, and truck and RV parking.</li>
<li>No account, no ads, no tracking. Your data stays on your phone. Available in 11 languages.</li></ul>
<h2>Free and Pro</h2><p>The fuel cost calculator and trip planner are free within the limits shown in the app. PassCresta Road Pro adds offline navigation, map downloads and updates, and unlimited calculations and trips, as a 6-month or 1-year subscription.</p>
<p><a href="{{{{ROOT}}}}road/privacy/">Privacy Policy</a> · <a href="{{{{ROOT}}}}road/terms/">Terms of Use</a> · <a href="{{{{ROOT}}}}support/">Support</a></p>
<p class="meta">Map data © OpenStreetMap contributors. Always follow road signs and local rules.</p>
</article></div>'''
    pages.append(page('/road/', 'PassCresta Road – Truck & RV Offline Navigation, Fuel Cost', road_body,
                      'PassCresta Road: offline navigation for trucks, motorhomes and vans with routes by vehicle size and weight, fuel cost calculator, trip planner and parking.'))
    crumb_r = '<a href="{{ROOT}}road/">PassCresta Road</a>'
    pages.append(doc_page('/road/privacy/', 'Privacy Policy – PassCresta Road', 'PassCresta Road Privacy Policy', read('road/privacy.html'),
                          'Privacy policy for PassCresta Road: no account, no ads, no tracking; location, vehicles and trips stay on your device.', crumb=crumb_r, effective=RD))
    pages.append(doc_page('/road/terms/', 'Terms of Use – PassCresta Road', 'PassCresta Road Terms of Use', read('road/terms.html'),
                          'Terms of use for PassCresta Road: navigation safety notice, map data, and PassCresta Road Pro auto-renewing subscription terms.', crumb=crumb_r, effective=RD))
    plist += '<li><a href="{{ROOT}}road/privacy/">PassCresta Road Privacy Policy</a> (see also the <a href="{{ROOT}}road/terms/">PassCresta Road Terms of Use</a>)</li>'
    pages.append(doc_page('/privacy/', 'Privacy Policy – PassCresta', 'Privacy Policy',
                          f'<p class="lead">Each PassCresta app has its own privacy policy. In short: no account, no ads, no analytics or tracking, and your study progress stays on your device.</p><ul class="list">{plist}</ul><p>This website does not use cookies, analytics or tracking. Like any website host, our hosting provider may keep standard server logs (such as IP address and pages requested) for security and operation.</p><p>Questions about privacy: {{{{CONTACT}}}}</p>',
                          'Privacy policies for the PassCresta apps: Part 107, CDL, Citizenship and EPA 608. No accounts, no ads, no tracking.'))
    pages.append(doc_page('/terms/', 'Terms of Use – PassCresta', 'Terms of Use', read('terms.html'), 'Terms of use for the PassCresta website and study materials, including the no-guarantee notice for exam results.'))
    pages.append(doc_page('/user-agreement/', 'User Agreement – PassCresta', 'User Agreement', read('user_agreement.html'), 'User agreement for the PassCresta apps, with the Apple Standard EULA, one-time purchase and restore terms.'))
    pages.append(page('/support/', 'Support – PassCresta',
                      f'<div class="wrap"><article class="panel"><h1>Support</h1>{read("support.html")}</article></div>',
                      'Get help with the PassCresta apps: contact support, report a question, restore a purchase, refunds and App Store links.', 'support'))
    page('404.html', 'Page not found – PassCresta',
         '<div class="wrap"><article class="panel"><h1>Page not found</h1><p>The page you are looking for does not exist. Go to the <a href="/">home page</a>.</p></article></div>',
         'Page not found.')
    page_lastmods = {p: '2026-12-30' for p in ('/', '/cdl/', '/flypoint/', '/citizenship/', '/epa608/')}
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'<url><loc>{base}{p}</loc><lastmod>{page_lastmods.get(p, LASTMOD)}</lastmod></url>\n' for p in pages) + '</urlset>\n')
    open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8', newline='\n').write(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    if site.get('indexnow_key'):  # IndexNow (Bing, Yandex, ...): key file at the site root
        open(os.path.join(OUT, site['indexnow_key'] + '.txt'), 'w', encoding='utf-8', newline='').write(site['indexnow_key'])
    # Google Search Console ownership verification; keep on every deployment.
    open(os.path.join(OUT, 'googleb805d4357831a267.html'), 'w', encoding='utf-8', newline='\n').write('google-site-verification: googleb805d4357831a267.html\n')
    if cname:
        open(os.path.join(OUT, 'CNAME'), 'w', encoding='utf-8', newline='\n').write(base.split('://', 1)[1] + '\n')
    print('built', len(pages), 'pages ->', OUT)


if __name__ == '__main__':
    build('--cname' in sys.argv)
