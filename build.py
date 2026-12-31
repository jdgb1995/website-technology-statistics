"""Builds the website (docs/) and the data files from data/2026-12/source.csv.

Usage: python build.py
"""
import csv, html, json, pathlib, shutil

ROOT = pathlib.Path(__file__).parent
MONTH, MONTH_NAME = '2026-12', 'December 2026'
TOTAL = 14_913_335            # websites in the index for this month
SITE = 'https://jdgb1995.github.io/website-technology-statistics/'
REPO = 'https://github.com/jdgb1995/website-technology-statistics'
STORE = 'https://apify.com/jdgbo_o/'
W = STORE + 'websites-by-technology'
EX = W + '/examples/'
DOCS = ROOT / 'docs'

rows = list(csv.DictReader((ROOT / 'data' / MONTH / 'source.csv').open(encoding='utf-8')))
for r in rows:
    r['n'] = int(r['websites'])
    r['cats'] = [c.strip() for c in r['categories'].split(';') if c.strip()]
tech = [r for r in rows if r['type'] == 'Technology' and r['n'] >= 5]
themes = [r for r in rows if r['type'] == 'Shopify theme' and r['n'] >= 100]
count = {r['name']: r['n'] for r in tech}
SHOPIFY = count['Shopify']

e = html.escape
f = lambda n: f'{n:,}'


def pct(n, of):
    p = 100 * n / of
    return f'{p:.0f}%' if p >= 10 else f'{p:.1f}%' if p >= 0.1 else 'under 0.1%'


def group(category, skip=()):
    return sorted((r for r in tech if category in r['cats'] and r['name'] not in skip), key=lambda r: -r['n'])


# slug, link text, heading, browser title, category (None = themes), share base, intro, call to action
PAGES = [
    ('ecommerce-platforms', 'Online store platforms', 'Most used online store platforms', 'Most used ecommerce platforms: WooCommerce, Shopify and 98 more', 'Ecommerce', TOTAL,
     f'WooCommerce is on {f(count["WooCommerce"])} websites and Shopify on {f(SHOPIFY)}. Both are far ahead of Magento ({f(count["Magento"])}) and BigCommerce ({f(count["BigCommerce"])}). A few entries, such as Amazon Webstore, are store features or older products and not full platforms.',
     ('Need the stores, not the count?', 'Pick a platform, a country and a size, and export the list of stores with their apps.', W, 'Get a list of stores')),
    ('shopify-themes', 'Shopify themes', 'Most used Shopify themes', 'Most used Shopify themes: Dawn, Horizon, Prestige and 97 more', None, SHOPIFY,
     f'Dawn, the free theme Shopify has offered since 2021, is on {f(themes[0]["n"])} stores. That is {pct(themes[0]["n"], SHOPIFY)} of the {f(SHOPIFY)} Shopify sites in the data. Horizon comes second with {f(themes[1]["n"])}. The name is the one the store shows in its code, so renamed copies count apart.',
     ('Need the stores that use a theme?', 'Choose one or more themes and export the stores, with country, currency and apps.', W, 'Get stores by theme')),
    ('shopify-apps', 'Shopify apps', 'Most detected Shopify apps', 'Most used Shopify apps, by number of stores', 'Shopify apps', SHOPIFY,
     'These are apps that leave a trace in the page a shopper sees. Apps that only work in the Shopify admin cannot be seen from outside, so they are not here. Big tools that also work on other platforms, such as Klaviyo and Judge.me, are in the email marketing and reviews tables.',
     ('Selling a Shopify app?', 'Get the stores that use a competing app, or the ones that have nothing of the kind yet.', EX + 'find-shopify-stores-without-a-reviews-app', 'See stores without a reviews app')),
    ('email-marketing', 'Email and marketing tools', 'Most used email and marketing automation tools', 'Most used email marketing tools: Mailchimp, HubSpot, Klaviyo', 'Marketing automation', TOTAL,
     f'Mailchimp leads with {f(count["MailChimp"])} websites, followed by HubSpot with {f(count["HubSpot"])} and Klaviyo with {f(count["Klaviyo"])}. Four in five Klaviyo websites (175,686) are Shopify stores, so about one Shopify site in five uses it. Brevo appears under its old name, Sendinblue, and Kit as ConvertKit.',
     ('Need the stores that use Klaviyo?', 'Export Shopify stores that run Klaviyo, most visited first, with country and every app detected.', EX + 'find-shopify-stores-that-use-klaviyo', 'Get Shopify stores with Klaviyo')),
    ('review-tools', 'Review tools', 'Most used review tools', 'Most used review apps and widgets: Judge.me, Trustindex, Trustpilot', 'Reviews', TOTAL,
     f'Judge.me is the most detected review tool, on {f(count["Judge.me"])} websites. Trustindex follows with {f(count["Trustindex"])} and Trustpilot with {f(count["Trustpilot"])}. A store can use more than one.',
     ('Looking for stores with no reviews?', 'Export Shopify stores where no review tool was detected.', EX + 'find-shopify-stores-without-a-reviews-app', 'Get stores without a reviews app')),
    ('live-chat', 'Live chat', 'Most used live chat and support tools', 'Most used live chat software: WhatsApp, Zendesk, Tawk.to, Intercom', 'Live chat', TOTAL,
     f'A WhatsApp button is by far the most common way to chat with a business: {f(count["WhatsApp Business Chat"])} websites have one. Among chat products, Zendesk is on {f(count["Zendesk"])}, Tawk.to on {f(count["Tawk.to"])} and Intercom on {f(count["Intercom"])}.',
     ('Selling a chat product?', 'Get websites that use one of these tools, or that have none, by country and size.', W, 'Get websites by chat tool')),
    ('cms', 'CMS and site builders', 'Most used content management systems', 'Most used CMS: WordPress, Shopify, Wix, Squarespace, Webflow', 'CMS', TOTAL,
     f'WordPress runs {f(count["WordPress"])} websites, {pct(count["WordPress"], TOTAL)} of all the websites in the data. Shopify is second with {f(SHOPIFY)} and Wix third with {f(count["Wix"])}.',
     ('Need the websites on a CMS?', 'Export them by country, popularity and any other technology they use.', W, 'Get websites by CMS')),
    ('wordpress-plugins', 'WordPress plugins', 'Most detected WordPress plugins', 'Most used WordPress plugins: Yoast SEO, Elementor, Contact Form 7', 'WordPress plugins', count['WordPress'],
     f'Yoast SEO is on {f(count["Yoast SEO"])} websites, {pct(count["Yoast SEO"], count["WordPress"])} of the WordPress sites in the data. Elementor is on {f(count["Elementor"])}. Only plugins that leave a trace in the public page can be counted.',
     ('Building a WordPress plugin or service?', 'Get the websites that use a plugin, or that have WordPress and lack it.', W, 'Get websites by plugin')),
    ('analytics', 'Analytics and ad pixels', 'Most used analytics tools and ad pixels', 'Most used analytics tools: Google Analytics, Meta Pixel, Clarity', 'Analytics', TOTAL,
     f'Google Analytics is on {f(count["Google Analytics"])} websites, {pct(count["Google Analytics"], TOTAL)} of the data. The Facebook Pixel is on {f(count["Facebook Pixel"])}, Microsoft Clarity on {f(count["Microsoft Clarity"])} and the TikTok Pixel on {f(count["TikTok Pixel"])}.',
     ('Want to know who advertises where?', 'Export websites with a given pixel, by country and popularity.', W, 'Get websites by pixel')),
    ('page-builders', 'Page builders', 'Most used page builders', 'Most used page builders: Elementor, Divi, Webflow', 'Page builders', TOTAL,
     f'Elementor is on {f(count["Elementor"])} websites. Divi is on {f(count["Divi"])} and Webflow on {f(count["Webflow"])}.',
     ('Need the websites behind a builder?', 'Export them by country, popularity and any other technology they use.', W, 'Get websites by builder')),
    ('crm', 'CRM', 'Most detected CRM tools', 'Most detected CRM software on websites: Zoho, Salesforce, HighLevel', 'CRM', TOTAL,
     f'Zoho is on {f(count["Zoho"])} websites and Salesforce on {f(count["Salesforce"])}. A CRM is only visible when it adds a form, a chat or a tracking script to the page, so real use is higher. HubSpot is in the email and marketing table.',
     ('Migrating or integrating CRMs?', 'Export the websites where one of them was detected.', W, 'Get websites by CRM')),
    ('buy-now-pay-later', 'Buy now, pay later', 'Most used buy now, pay later services', 'Most used buy now, pay later services: Klarna, Affirm, Sezzle', 'Buy now pay later', TOTAL,
     f'Klarna is on {f(count["Klarna Checkout"])} websites, well ahead of Affirm ({f(count["Affirm"])}) and Sezzle ({f(count["Sezzle"])}). Only services visible on the pages that were visited are counted. Many stores show theirs only at checkout, so real use is higher.',
     ('Need the stores behind these numbers?', 'Export them by country, platform and size.', W, 'Get stores by payment service')),
]

TOOLS = [
    ('websites-by-technology', 'Websites by technology', 'Give it one or more technologies and get the websites that use them, with country, popularity and full tech stack. The numbers on this site come from its index. Counting is free. You pay only for websites you export.'),
    ('company-hiring-signals', 'Hiring signals and company jobs', 'Paste company websites and see their open roles, by team, seniority and country, and what changed since your last check. It reads public job boards such as Greenhouse, Lever and Ashby.'),
    ('shopify-variant-radar', 'Shopify price tracker and restock monitor', 'Follow public Shopify stores and get price changes, restocks and sold-out sizes for each variant and SKU.'),
    ('shopify-best-selling-products-tracker', 'Shopify best sellers tracker', 'Record the order of best seller collections and see which products climb, drop or enter.'),
    ('shopify-new-products-launch-monitor', 'Shopify new products monitor', 'See what Shopify stores have launched recently and what appeared since your last check.'),
]

DISCLOSURE = 'This site is made by the developer of the Apify tools it links to.'


def layout(slug, title, description, body, extra=''):
    url = SITE + (slug + '.html' if slug else '')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="preload" href="archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="top"><a class="home" href="./">Website technology statistics</a><nav aria-label="Site"><a href="./#tables">Tables</a><a href="tools.html">Tools</a><a href="./#method">Method</a></nav></header>
<main id="main">
{body}
</main>
<footer>
<p>Data for {MONTH_NAME}. Technologies from <a href="https://httparchive.org/">HTTP Archive</a>, popularity from the <a href="https://developer.chrome.com/docs/crux">Chrome UX Report</a> by Google (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</p>
<p>You can reuse these numbers under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>: link to this site as the source. <a href="{REPO}">Data files on GitHub</a>.</p>
<p>{DISCLOSURE} It is not affiliated with HTTP Archive, Google, Shopify or any other company named here.</p>
</footer>
</body>
</html>
'''


def table(items, base, base_name, caption, first=None, ranked=True):
    top = items[0]['n']
    out = [f'<div class="sheet"><table><caption>{e(caption)}</caption><thead><tr>{'<th scope="col" class="rank">Rank</th>' if ranked else ''}<th scope="col">Name</th><th scope="col" class="num">Websites</th><th scope="col" class="num share">{e(base_name)}</th></tr></thead><tbody>']
    for i, r in enumerate(items[:first], 1):
        rank = f'<td class="rank">{i}</td>' if ranked else ''
        label = r['name'] + (' (Shopify theme)' if not ranked and r['type'] == 'Shopify theme' else '')
        out.append(f'<tr>{rank}<th scope="row">{e(label)}<span class="bar" style="--w:{100 * r["n"] / top:.2f}%"></span></th><td class="num">{f(r["n"])}</td><td class="num share">{pct(r["n"], base)}</td></tr>')
    out.append('</tbody></table></div>')
    return '\n'.join(out)


def dataset(name, description, slug, file):
    data = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': name, 'description': description, 'url': SITE + (slug + '.html' if slug else ''),
            'license': 'https://creativecommons.org/licenses/by/4.0/', 'temporalCoverage': MONTH, 'isAccessibleForFree': True,
            'creator': {'@type': 'Organization', 'name': 'Website technology statistics', 'url': SITE}, 'isBasedOn': 'https://httparchive.org/',
            'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': SITE + file}]}
    return f'<script type="application/ld+json">{json.dumps(data)}</script>\n'


def write_csv(path, items, base=None):
    with path.open('w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['name', 'categories', 'websites', 'month'])
        w.writerows([r['name'], '; '.join(r['cats']), r['n'], MONTH] for r in items)


DOCS.mkdir(exist_ok=True)
(DOCS / 'data').mkdir(exist_ok=True)
for old in DOCS.glob('*.html'):
    old.unlink()

index_rows = []
for slug, link, h1, title, category, base, intro, (ask, detail, href, label) in PAGES:
    items = group(category) if category else themes
    items = [r for r in items if r['n'] >= 100][:100]
    base_name = {TOTAL: 'Share of all', SHOPIFY: 'Share of Shopify', count['WordPress']: 'Share of WordPress'}[base]
    write_csv(DOCS / 'data' / f'{slug}.csv', items)
    description = f'{h1} in {MONTH_NAME}, by number of websites: ' + ', '.join(f'{r["name"]} ({f(r["n"])})' for r in items[:3]) + f' and {len(items) - 3} more. Free table and CSV.'
    body = f'''<article>
<h1>{e(h1)}</h1>
<p class="lead">{e(intro)}</p>
<p class="meta">{MONTH_NAME}. {len(items)} rows. <a href="data/{slug}.csv" download>Download the CSV</a></p>
{table(items, base, base_name, f'{h1}, {MONTH_NAME}')}
<aside class="ask"><h2>{e(ask)}</h2><p>{e(detail)} You pay per website, with no subscription.</p><p><a class="button" href="{href}">{e(label)}</a></p></aside>
<p>Shares are of {'the ' + f(base) + (' Shopify' if base == SHOPIFY else ' WordPress' if base != TOTAL else '') + ' websites in the data'}. Rows with fewer than 100 websites are left out. <a href="./#method">How the data is collected</a>.</p>
</article>'''
    (DOCS / f'{slug}.html').write_text(layout(slug, f'{title} ({MONTH_NAME})', description, body, dataset(f'{h1}, {MONTH_NAME}', description, slug, f'data/{slug}.csv')), encoding='utf-8')
    index_rows.append(f'<tr><th scope="row"><a href="{slug}.html">{e(link)}</a></th><td>{e(items[0]["name"])}</td><td class="num">{f(items[0]["n"])}</td></tr>')

tools_body = '<article><h1>Tools behind the numbers</h1><p class="lead">Five small tools for people who sell to, compete with or study online businesses. They run on Apify, export to Excel, CSV or JSON, and have no subscription of their own.</p><dl class="tools">' + ''.join(
    f'<dt><a href="{STORE}{s}">{e(n)}</a></dt><dd>{e(d)}</dd>' for s, n, d in TOOLS) + f'</dl><p>{DISCLOSURE} You need an Apify account to run them. They work only with public information.</p></article>'
(DOCS / 'tools.html').write_text(layout('tools', 'Tools: website lists by technology, hiring signals, Shopify trackers', 'Five pay-per-result tools on Apify: website lists by technology, company hiring signals, Shopify price, best seller and new product trackers.', tools_body), encoding='utf-8')

DEFAULT = 'Shopify'
top_rows = sorted((r for r in tech + themes if DEFAULT.lower() in r['name'].lower()), key=lambda r: (r['name'] != DEFAULT, -r['n']))[:8]
home = f'''<section class="hero">
<form id="search" role="search"><h1><label for="q">How many websites use</label></h1><input id="q" name="q" type="search" value="{DEFAULT}" autocomplete="off" autocapitalize="off" spellcheck="false" aria-describedby="answer"></form>
<p id="answer" class="answer" aria-live="polite"><strong>{f(SHOPIFY)}</strong> <span>That is {pct(SHOPIFY, TOTAL)} of the {f(TOTAL)} websites in the {MONTH_NAME} data.</span></p>
<div class="sheet" id="results">{table(top_rows, TOTAL, 'Share of all', f'Technologies that match “{DEFAULT}”', ranked=False).removeprefix('<div class="sheet">').removesuffix('</div>')}</div>
<p class="meta">Try <button type="button" data-q="Klaviyo">Klaviyo</button> <button type="button" data-q="HubSpot">HubSpot</button> <button type="button" data-q="WooCommerce">WooCommerce</button> <button type="button" data-q="Webflow">Webflow</button> or a Shopify theme such as <button type="button" data-q="Dawn">Dawn</button></p>
</section>
<section class="split"><div><h2>Need the list, not the count?</h2><p>The same data can give you the websites themselves: domain, country, popularity and every technology detected. Combine technologies, leave some out, and export to Excel or CSV. You pay per website, with no subscription.</p><p><a class="button" href="{W}">Get a list of websites</a></p></div>
<div><h2>Lists you can get</h2><ul><li><a href="{EX}find-shopify-stores-that-use-klaviyo">Shopify stores that use Klaviyo</a></li><li><a href="{EX}find-new-shopify-stores-in-the-united-states">New Shopify stores in the United States</a></li><li><a href="{EX}find-shopify-stores-without-a-reviews-app">Shopify stores without a reviews app</a></li><li><a href="{EX}check-the-tech-stack-of-a-list-of-websites">The tech stack of a list of websites</a></li></ul></div></section>
<section id="tables"><h2>Tables by type of tool</h2><div class="sheet"><table><caption>{len(PAGES)} tables, with the leader of each one</caption><thead><tr><th scope="col">Table</th><th scope="col">Most used</th><th scope="col" class="num">Websites</th></tr></thead><tbody>{''.join(index_rows)}</tbody></table></div></section>
<section id="method" class="prose"><h2>How the data is collected</h2>
<p>Every month <a href="https://httparchive.org/">HTTP Archive</a>, an open project, visits millions of websites with a real browser and records the technologies it finds. This site counts the {f(TOTAL)} websites from the {MONTH_NAME} crawl that also have visitor data in the <a href="https://developer.chrome.com/docs/crux">Chrome UX Report</a>.</p>
<h3>What to keep in mind</h3>
<ul>
<li>Only what a browser can see is counted. Internal tools do not show up.</li>
<li>Very small websites with few Chrome visitors are missing, so these are not totals for the whole web.</li>
<li>Some large websites block automated visits and are missing too.</li>
<li>Subdomains such as shop.example.com count as separate websites.</li>
<li>Names are the ones HTTP Archive uses. Brevo, for example, is still Sendinblue.</li>
</ul>
<h3>Can I use these numbers?</h3>
<p>Yes. Reuse them in an article, a deck or a product under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, with a link to this site. The full files are <a href="{REPO}">on GitHub</a>.</p></section>
<script src="search.js" defer></script>'''
home_title = f'How many websites use Shopify, Klaviyo or HubSpot? {MONTH_NAME} statistics'
home_desc = f'Search {f(len(tech))} technologies and see how many websites use each one. {MONTH_NAME} data on {f(TOTAL)} websites: store platforms, Shopify apps and themes, CMS, email, chat.'
(DOCS / 'index.html').write_text(layout('', home_title, home_desc, home, dataset(f'Website technology statistics, {MONTH_NAME}', home_desc, '', 'data/technologies.csv')), encoding='utf-8')

write_csv(DOCS / 'data' / 'technologies.csv', tech)
write_csv(DOCS / 'data' / 'all-shopify-themes.csv', themes)
(DOCS / 'data.json').write_text(json.dumps({'total': TOTAL, 'shopify': SHOPIFY, 'month': MONTH_NAME,
    'rows': [[r['name'], r['n']] for r in tech] + [[r['name'], r['n'], 1] for r in themes]}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
urls = [''] + [p[0] + '.html' for p in PAGES] + ['tools.html']
(DOCS / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
(DOCS / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
(DOCS / '.nojekyll').write_text('')
for asset in (ROOT / 'assets').iterdir():
    shutil.copy(asset, DOCS / asset.name)

# README
md = lambda items, k: '\n'.join(f'| {r["name"]} | {f(r["n"])} |' for r in items[:k])
readme = f'''# Website technology statistics

How many websites use Shopify, Klaviyo or HubSpot? Counts of {f(len(tech))} technologies for {MONTH_NAME}, taken from {f(TOTAL)} websites.

**[Search every technology on the website]({SITE})**

## Online store platforms

| Platform | Websites |
| --- | ---: |
{md(group('Ecommerce'), 12)}

[Full table]({SITE}ecommerce-platforms.html)

## Shopify themes

| Theme | Stores |
| --- | ---: |
{md(themes, 12)}

[Full table]({SITE}shopify-themes.html)

## Email and marketing tools

| Tool | Websites |
| --- | ---: |
{md(group('Marketing automation'), 12)}

[Full table]({SITE}email-marketing.html)

## More tables

{chr(10).join(f'- [{p[1]}]({SITE}{p[0]}.html)' for p in PAGES if p[0] not in ('ecommerce-platforms', 'shopify-themes', 'email-marketing'))}

## Data files

CSV files are in [`docs/data`](docs/data). [`technologies.csv`](docs/data/technologies.csv) has every technology and [`all-shopify-themes.csv`](docs/data/all-shopify-themes.csv) has Shopify themes with at least 100 stores.

## Need the websites, not the count?

These numbers come from the index behind [Websites by technology]({W}), a tool on Apify that returns the websites themselves, with country, popularity and full tech stack. You pay per website and there is no subscription. For example:

- [Shopify stores that use Klaviyo]({EX}find-shopify-stores-that-use-klaviyo)
- [New Shopify stores in the United States]({EX}find-new-shopify-stores-in-the-united-states)
- [Shopify stores without a reviews app]({EX}find-shopify-stores-without-a-reviews-app)

Other tools by the same developer:

{chr(10).join(f'- [{n}]({STORE}{s}): {d}' for s, n, d in TOOLS[1:])}

{DISCLOSURE.replace('site is', 'project is')}

## Method

[HTTP Archive](https://httparchive.org/) visits millions of websites every month with a real browser and records the technologies it finds. These counts cover the websites of that crawl that also have visitor data in the [Chrome UX Report](https://developer.chrome.com/docs/crux) by Google.

- Only what a browser can see is counted.
- Very small websites are missing, and so are some large ones that block automated visits. These are not totals for the whole web.
- Subdomains count as separate websites.

## License

Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Link to [the website]({SITE}) as the source. Popularity data from the Chrome UX Report, CC BY 4.0. The Archivo font is under the [SIL Open Font License](assets/OFL.txt).

Not affiliated with HTTP Archive, Google, Shopify or any other company named here.
'''
(ROOT / 'README.md').write_text(readme, encoding='utf-8')
print(len(tech), 'technologies,', len(themes), 'themes,', len(urls), 'pages')
