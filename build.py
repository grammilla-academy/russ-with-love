"""Build dependency-free HTML. Run: python build.py. Never includes originals/ or qa/."""
from pathlib import Path
import html
import json
import re
import hashlib
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
BASE = 'https://grammilla-academy.github.io/russ-with-love/'
DATA = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
ROUTES = {'en': '', 'it': 'it/', 'fr': 'fr/', 'es': 'es/', 'de': 'de/', 'pt': 'pt/', 'ru': 'ru/'}
LANGS = {'en': ('en', 'English', 'en_GB'), 'it': ('it', 'Italiano', 'it_IT'), 'fr': ('fr', 'Français', 'fr_FR'), 'es': ('es', 'Español', 'es_ES'), 'de': ('de', 'Deutsch', 'de_DE'), 'pt': ('pt-BR', 'Português', 'pt_BR'), 'ru': ('ru', 'Русский', 'ru_RU')}
GUIDE_ROUTES = dict(zip(ROUTES, ['guides/russian-learning-resources/', 'it/guide/risorse-per-imparare-il-russo/', 'fr/guides/ressources-apprendre-russe/', 'es/guias/recursos-para-aprender-ruso/', 'de/ratgeber/russisch-lernen-ressourcen/', 'pt/guias/recursos-para-aprender-russo/', 'ru/guides/resursy-dlya-izucheniya-russkogo/']))
for language in ['fr', 'es', 'de', 'pt']:
    DATA[language] = json.loads((ROOT/'content'/f'pages-{language}.json').read_text(encoding='utf-8'))
GUIDES = {k: json.loads((ROOT/'content'/f'guides-{k}.json').read_text(encoding='utf-8')) for k in ROUTES}
LOCAL = '/russ-with-love/'
GOOGLE_SITE_VERIFICATION = 'zuluS6yuf3MvCARNWKIKWjeLZQMuFsAksyqGJu3H5Sc'
BING_SITE_VERIFICATION = '674CF7AF30E9AA2058EB2AFCB538A620'
SOCIAL = [
    ('YouTube', 'https://www.youtube.com/@russwithlove', '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 8 6 4-6 4Z" fill="var(--paper)"/>'),
    ('Instagram', 'https://www.instagram.com/russ.with.love/', '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.5" cy="6.5" r="1.2"/>'),
    ('Facebook', 'https://www.facebook.com/profile.php?id=61594652851311&sk=reels_tab', '<path d="M14 22v-9h3l.5-4H14V7c0-1 .4-2 2-2h2V1h-3c-4 0-6 2-6 6v2H6v4h3v9Z"/>'),
    ('TikTok', 'https://www.tiktok.com/@russ.with.love', '<path d="M14 2h4c0 3 2 5 5 5v4c-2 0-4-1-5-2v8a7 7 0 1 1-7-7v4a3 3 0 1 0 3 3Z"/>'),
    ('Telegram', 'https://t.me/russ_with_love', '<path d="M22 3 18 21l-6-5-3 3v-6l10-7-12 5-5-2Z"/>')
]

def e(s):
    return html.escape(str(s), quote=True)

def paragraphs(items):
    return ''.join(f'<p>{e(x)}</p>' for x in items)

def head(lang, privacy=False, guide=False):
    d = DATA[lang]
    family = GUIDE_ROUTES if guide else {k: v + ('privacy.html' if privacy else '') for k,v in ROUTES.items()}
    url = BASE + family[lang]
    title = GUIDES[lang]['title'] if guide else d['privacyTitle'] + ' | Russ with Love' if privacy else d['title']
    description = GUIDES[lang]['description'] if guide else d['privacyIntro'] if privacy else d['description']
    style_version = hashlib.sha256((ROOT/'site.css').read_bytes()).hexdigest()[:10]
    alternates = ''.join(f'<link rel="alternate" hreflang="{LANGS[k][0]}" href="{BASE}{v}">' for k, v in family.items())
    home = LOCAL + ROUTES[lang]
    extra_css = f'<link rel="stylesheet" href="{LOCAL}assets/guides.css?v={hashlib.sha256((ROOT/"assets/guides.css").read_bytes()).hexdigest()[:10]}">' if guide else ''
    return f'''<!doctype html>
<html lang="{LANGS[lang][0]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#ffffff"><meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}"><meta name="msvalidate.01" content="{BING_SITE_VERIFICATION}">
<link rel="canonical" href="{url}">{alternates}<link rel="alternate" hreflang="x-default" href="{BASE}{family['en']}">
<meta property="og:type" content="{'article' if guide else 'website'}"><meta property="og:site_name" content="Russ with Love"><meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
<meta property="og:locale" content="{LANGS[lang][2]}"><meta property="og:image" content="{BASE}assets/social.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(d['portraitAlt'])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{BASE}assets/social.jpg"><meta name="twitter:image:alt" content="{e(d['portraitAlt'])}">
<link rel="icon" type="image/svg+xml" href="{LOCAL}assets/favicon.svg"><link rel="icon" sizes="32x32" href="{LOCAL}assets/favicon.png"><link rel="preload" href="{LOCAL}assets/fonts/onest-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{LOCAL}site.css?v={style_version}">{extra_css}</head><body{' class="guide-page"' if guide else ''}>
<a class="skip" href="#main">{e(d['skip'])}</a><header><div class="wrap topbar"><a class="brand" href="{home}" lang="en">Russ <em>with Love</em><span class="heart" aria-hidden="true">♡</span></a>
<nav aria-label="{e(d['nav'][0] + ' / ' + d['nav'][3])}"><a href="{home}#lessons">{e(d['nav'][2])}</a><a href="{home}#about">{e(d['nav'][0])}</a><a href="{home}#reviews">{e(EXTRA[lang]['reviews_nav'])}</a><a href="{home}#contact">{e(d['nav'][3])}</a><a href="{LOCAL}{GUIDE_ROUTES[lang]}"{' aria-current="page"' if guide else ''}>{e(GUIDES[lang]['guides'])}</a></nav>
<div class="languages" role="navigation" aria-label="{e(d['languageLabel'])}">{''.join(f'<a lang="{LANGS[k][0]}" hreflang="{LANGS[k][0]}" aria-label="{LANGS[k][1]}" href="{LOCAL}{v}"'+(' aria-current="page"' if k==lang else '')+f'>{k.upper()}</a>' for k,v in family.items())}</div></div></header>'''

def footer(lang):
    d = DATA[lang]
    analytics = f'<script src="{LOCAL}assets/analytics.js?v={hashlib.sha256((ROOT/"assets/analytics.js").read_bytes()).hexdigest()[:10]}" defer></script>'
    return f'''<footer><div class="wrap footer-row"><span>© 2026 Russ with Love · Liuba</span><span>P.IVA 04015341201</span><a href="{LOCAL}{ROUTES[lang]}privacy.html">{e(d['privacyLabel'])}</a></div></footer>{analytics}</body></html>'''


EXTRA = json.loads((ROOT/'content'/'home-extra.json').read_text(encoding='utf-8'))
REVIEWS = json.loads((ROOT/'content'/'reviews.json').read_text(encoding='utf-8'))['reviews']
# Request form: a Google Apps Script web app in the school's Google account (grammilla.academy@gmail.com)
# saves each request to the sheet "Russ with Love — заявки с сайта" and emails it to the school address.
QUOTES = {'en': ('“', '”'), 'de': ('„', '“')}   # others use « »
FORM_ENDPOINT = 'https://script.google.com/macros/s/AKfycbzfyrB7DHk4WXF0fZ7Omg9_REHg-qq4FCIzzmY4eZ_4VwMoREYJKFrooyjZ635eD-X4/exec'
INDIVIDUAL = [(1, 1, 30, 33), (5, 5, 140, 155), (10, 10, 270, 298)]   # lessons, hours, daytime, evening
PAIR = [(6, 8, 160, 176), (15, 20, 370, 400)]
GROUP_PRICE, GROUP_HOURS = 225, 15   # full mini-group course per student: 10 lessons x 90 min
SUFFIX_EURO = {'fr', 'es', 'de', 'pt'}
HAND_NOTE = 'Прив<span class="st">е</span>т! Я Л<span class="st st-w">ю</span>ба.'  # stress marks drawn in CSS

def money(lang, value):
    text = str(int(value)) if float(value).is_integer() else f'{value:.2f}'
    if lang != 'en':
        text = text.replace('.', ',')
    return f'{text}\u00a0€' if lang in SUFFIX_EURO else f'€{text}'

def price_card(lang, d, x, label, lessons, hours, day, evening, best=False, person=False):
    per_hour = money(lang, day / hours)
    best_html = f'<span class="best" aria-hidden="true">{e(x["best_value"])}</span><span class="sr-only">{e(x["best_value"])}. </span>' if best else ''
    return (f'<li class="plan{" plan-best" if best else ""}">{best_html}<p class="plan-name">{e(label)}</p>'
            f'<p class="plan-price"><span class="amount">{money(lang, day)}</span>'
            f'<span class="per">{money(lang, day / hours)} {e(x["per_hour"])}</span></p>'
            f'<p class="plan-evening">{e(d["evening"])}: {money(lang, evening)}</p></li>')

def lessons_section(lang, d, x, mail):
    ind = ''.join(price_card(lang, d, x, label, *vals, best=(i == 2)) for i, (label, vals) in enumerate(zip(d['individualPackages'], INDIVIDUAL)))
    pair = ''.join(price_card(lang, d, x, label, *vals, best=(i == 1)) for i, (label, vals) in enumerate(zip(d['pairPackages'], PAIR)))
    group_price = d['groupPrice']
    group_hour = f'{money(lang, GROUP_PRICE / GROUP_HOURS)} {e(x["per_hour"])}'
    return f'''<section class="lessons" id="lessons" aria-labelledby="lessons-title"><div class="wrap">
<h2 id="lessons-title">{e(d['formatsTitle'])}</h2><p class="lessons-intro">{e(x['lessons_intro'])}</p>
<a class="free-call" href="#request"><span class="free-text"><strong>{e(x['free_call'])}</strong><span>{e(x['free_meta'])}</span></span><span class="free-price">{e(x['free_price'])}</span><span class="free-go">{e(d['cta'])}</span></a>
<div class="formats">
<article class="format" id="individual"><h3>{e(d['individualLabel'])}</h3><p class="format-meta">{e(d['individualMeta'])}</p><ul class="plans">{ind}</ul><p class="format-note">{e(d['individualTimes'])}</p></article>
<article class="format" id="pair"><h3>{e(d['pairTitle'])}</h3><p class="format-meta">{e(d['pairText'])}</p><p class="format-sub">{e(d['pairPricingTitle'])}</p><ul class="plans">{pair}</ul><p class="format-note">{e(d['pairTimes'])}</p></article>
<article class="format format-group" id="group"><h3>{e(d['groupLabel'])}</h3><p class="format-meta">{e(d['groupMeta'])}</p><p class="group-price">{e(group_price)}<span class="group-hour">{group_hour}</span></p><p class="format-note">{e(d['groupLevel'])}</p></article>
</div>
<ul class="price-notes"><li>{e(d['timezone'])}</li><li>{e(d['practical'][3][1])}</li><li>{e(d['priceNote'])}</li></ul>
</div></section>'''

def marked(text):
    """Escape review text and turn [[...]] into highlighted <mark> phrases."""
    return e(text).replace('[[', '<mark>').replace(']]', '</mark>')

def reviews_section(lang, d, x):
    cards = []
    for r in REVIEWS:
        name = r['name'][lang] if isinstance(r['name'], dict) else r['name']
        source = d['originalEnglish'] if r['original'] == 'en' else d['translated']
        body = ''.join(f'<p>{marked(p)}</p>' for p in r['text'][lang].split('\n\n'))
        key = re.findall(r'\[\[(.+?)\]\]', r['text'][lang])[r['key']].rstrip('.')
        key = ('…' if key[0].islower() else '') + key
        q_open, q_close = QUOTES.get(lang, ('«', '»'))
        cards.append(f'<li class="rv"><article aria-labelledby="rv-{r["id"]}-name"><header><span class="rv-av" aria-hidden="true">{e(name[0])}</span><div><h3 id="rv-{r["id"]}-name">{e(name)}</h3><p class="rv-tag">{e(r["tag"][lang])}</p></div></header>'
                     f'<p class="rv-key">{q_open}{e(key)}{q_close}</p><div class="rv-text" id="rv-{r["id"]}">{body}</div><button class="rv-toggle" type="button" aria-expanded="false" aria-controls="rv-{r["id"]}" data-less="{e(x["review_less"])}" hidden>{e(x["review_more"])}</button><p class="rv-src">{e(source)}</p></article></li>')
    return (f'<section class="reviews" id="reviews" aria-labelledby="reviews-title"><div class="wrap">'
            f'<div class="reviews-head"><h2 id="reviews-title">{e(d["reviewsTitle"])}</h2><div class="rv-nav" hidden><button class="rv-prev" type="button" aria-label="{e(x["prev"])}" aria-controls="rv-track">←</button><button class="rv-next" type="button" aria-label="{e(x["next"])}" aria-controls="rv-track">→</button></div></div>'
            f'<ul class="rv-track" id="rv-track" tabindex="0" aria-label="{e(d["reviewsTitle"])}">{"".join(cards)}</ul><p class="note">{e(x["reviews_note"])}</p></div></section>')

def request_form(lang, x):
    values = ['beginner', 'intermediate', 'advanced', 'unsure']
    levels = ''.join(f'<label class="chip"><input type="radio" name="level" value="{v}"{" required" if i == 0 else ""}><span>{e(t)}</span></label>' for i, (v, t) in enumerate(zip(values, x['levels'])))
    return (f'<form class="request" id="request" action="{FORM_ENDPOINT}" method="post" accept-charset="UTF-8" data-sending="{e(x["f_sending"])}" data-ok="{e(x["f_ok"])}" data-err="{e(x["f_err"])}">'
            f'<h3>{e(x["form_title"])}</h3><p class="form-intro">{e(x["form_intro"])}</p>'
            f'<div class="form-row"><label>{e(x["f_name"])}<input name="name" required maxlength="100" autocomplete="name"></label>'
            f'<label>{e(x["f_email"])}<input type="email" name="email" required maxlength="200" autocomplete="email" inputmode="email"></label></div>'
            f'<label><span>{e(x["f_phone"])} <span class="opt">({e(x["f_optional"])})</span></span><input type="tel" name="phone" maxlength="40" autocomplete="tel"></label>'
            f'<fieldset class="levels"><legend>{e(x["f_level"])}</legend><div class="chips">{levels}</div></fieldset>'
            f'<label><span>{e(x["f_message"])} <span class="opt">({e(x["f_optional"])})</span></span><textarea name="message" rows="4" maxlength="3000" placeholder="{e(x["f_placeholder"])}"></textarea></label>'
            f'<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>'
            f'<input type="hidden" name="lang" value="{lang}"><input type="hidden" name="page" value="{BASE}{ROUTES[lang]}">'
            f'<p class="form-privacy">{e(x["f_privacy"])} <a href="privacy.html">{e(x["f_privacy_link"])}</a></p>'
            f'<button class="button" type="submit">{e(x["f_submit"])}</button><p class="form-status" role="status" aria-live="polite"></p></form>')

def home(lang, d, prefix, mail, cta):
    x = EXTRA[lang]
    audience = ''.join(f'<li><strong>{e(t)}</strong><span>{e(p)}</span></li>' for t, p in d['audience'])
    steps = [d['call'][1], d['call'][2], d['call'][4]]
    gx = GUIDES[lang]
    return f'''<main id="main">
<section class="hero" aria-labelledby="hero-title"><div class="wrap hero-grid">
<div class="hero-copy"><h1 id="hero-title">{d['h1']}</h1><p class="lead">{e(d['hero'][0])}</p><p class="experience">{e(d['experience'])}</p>
<div class="actions"><a class="button" href="#lessons">{e(d['nav'][2])}</a>{cta(x['free_call'], 'button button-ghost')}</div><p class="note">{e(x['hero_note'])}</p></div>
<figure class="portrait"><img src="{prefix}assets/liuba-1080.webp" srcset="{prefix}assets/liuba-540.webp 540w, {prefix}assets/liuba-1080.webp 1080w" sizes="(max-width:760px) 82vw, 440px" width="1080" height="1080" alt="{e(d['portraitAlt'])}" fetchpriority="high">
<figcaption><span class="hand" lang="ru" aria-hidden="true">{HAND_NOTE}</span>{"" if lang == "ru" else f'<span class="hand-tr">{e(d["aboutTitle"])}</span>'}<span class="sr-only">{e(d['caption'])}</span></figcaption></figure>
</div></section>
<section class="about" id="about" aria-labelledby="about-title"><div class="wrap about-grid">
<div><h2 id="about-title">{e(d['aboutTitle'])}</h2><p class="aside">{e(d['aside'])}</p></div>
<div class="about-body">{paragraphs(d['about'][:2])}<details class="more"><summary>{e(x['read_more'])}</summary>{paragraphs(d['about'][2:])}</details></div>
</div></section>
{lessons_section(lang, d, x, mail)}
<section class="approach" id="approach" aria-labelledby="approach-title"><div class="wrap approach-grid">
<div><h2 id="approach-title">{d['approachTitle']}</h2><p class="steps-line">{e(d['steps'])}</p><p>{e(d['approach'][0])}</p></div>
<div><h3>{e(d['audienceTitle'])}</h3><ul class="audience">{audience}</ul></div>
</div></section>
{reviews_section(lang, d, x)}
<section class="start" id="start" aria-labelledby="start-title"><div class="wrap start-grid">
<div><h2 id="start-title">{d['callTitle']}</h2><p>{e(d['call'][0])}</p><ol class="start-steps">{''.join(f'<li>{e(t)}</li>' for t in steps)}</ol></div>
<div>{request_form(lang, x)}</div>
</div></section>
<section class="more-row" aria-label="Grammilla · {e(gx['guides'])}"><div class="wrap more-grid">
<article class="mini" id="app"><p class="mini-label">{e(d['appLabel'])}</p><h2>{e(d['appTitle'])}</h2><p>{e(d['app'][0])}</p><a class="text-link" href="{gx['app_url']}">{e(d['appCta'])}</a></article>
<article class="mini" id="resources"><p class="mini-label">{e(gx['guides'])}</p><h2>{e(gx['home_card_title'])}</h2><p>{e(gx['home_card_text'])}</p><a class="text-link" href="{LOCAL}{GUIDE_ROUTES[lang]}">{e(gx['read'])}</a></article>
</div></section>
<section class="faq" aria-labelledby="faq-title"><div class="wrap faq-wrap"><h2 id="faq-title">{e(d['faqTitle'])}</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in d['faq'])}</div></section>
<section class="contact" id="contact" aria-labelledby="contact-title"><div class="wrap contact-grid"><div><h2 id="contact-title">{e(d['contactTitle'])}</h2><p>{e(d['contactText'])}</p><a class="email" href="mailto:grammilla.academy@gmail.com">grammilla.academy@gmail.com</a></div><div><p>{e(d['socialIntro'])}</p><div class="socials">{''.join(f'<a href="{e(url)}"><svg viewBox="0 0 24 24" aria-hidden="true">{svg}</svg>{name}</a>' for name,url,svg in SOCIAL)}</div></div></div></section>
</main>
<nav class="mobile-bar" aria-label="{e(d['nav'][2])}"><a href="#lessons">{e(d['nav'][2])}</a><a class="mobile-cta" href="#request">{e(x['free_short'])}</a></nav>'''

def build(lang):
    d = DATA[lang]
    x = EXTRA[lang]
    prefix = '../' if lang != 'en' else './'
    mail = 'mailto:grammilla.academy@gmail.com?subject=' + quote(d['emailSubject'])
    cta = lambda label, cls='button': f'<a class="{cls}" href="#request">{e(label)}</a>'
    offers = [{'@type':'Offer','name':label,'price':f'{day:.2f}','priceCurrency':'EUR','category':d['individualLabel']} for label,(_,_,day,_) in zip(d['individualPackages'], INDIVIDUAL)]
    offers += [{'@type':'Offer','name':label,'price':f'{day:.2f}','priceCurrency':'EUR','category':d['pairPricingTitle']} for label,(_,_,day,_) in zip(d['pairPackages'], PAIR)]
    offers += [{'@type':'Offer','name':d['groupLabel'],'price':'225.00','priceCurrency':'EUR','category':d['groupLabel']}, {'@type':'Offer','name':x['free_call'],'price':'0','priceCurrency':'EUR'}]
    graph = {'@context':'https://schema.org','@graph':[
        {'@type':'Person','@id':BASE+'#liuba','name':'Liuba','alternateName':'Люба','jobTitle':{'en':'Russian language teacher','it':'Insegnante di russo','ru':'Преподаватель русского языка','fr':'Professeure de russe','es':'Profesora de ruso','de':'Russischlehrerin','pt':'Professora de russo'}[lang], 'description':d['about'][0], 'knowsLanguage':['Russian','English','Italian'], 'url':BASE,'image':BASE+'assets/liuba-1080.webp','sameAs':[s[1] for s in SOCIAL], 'makesOffer': offers},
        {'@type':'WebSite','@id':BASE+'#website','name':'Russ with Love','url':BASE,'inLanguage':[LANGS[k][0] for k in ROUTES]},
        {'@type':'WebPage','@id':BASE+ROUTES[lang]+'#page','url':BASE+ROUTES[lang], 'name':d['title'],'description':d['description'],'inLanguage':LANGS[lang][0],'isPartOf':{'@id':BASE+'#website'},'about':{'@id':BASE+'#liuba'},'primaryImageOfPage':{'@type':'ImageObject','contentUrl':BASE+'assets/liuba-1080.webp','width':1080,'height':1080,'caption':d['portraitAlt']}}]}
    page = head(lang) + home(lang, d, prefix, mail, cta) + f'<script type="application/ld+json">{json.dumps(graph,ensure_ascii=False)}</script><script src="{prefix}assets/site.js?v={hashlib.sha256((ROOT/'assets/site.js').read_bytes()).hexdigest()[:10]}" defer></script>' + footer(lang)
    path = ROOT / ROUTES[lang]
    path.mkdir(parents=True, exist_ok=True)
    (path/'index.html').write_text(page,encoding='utf-8')
    privacy = head(lang,True)+f'<main class="wrap privacy" id="main"><p class="eyebrow">Russ with Love</p><h1>{e(d["privacyTitle"])}</h1><p>{e(d["privacyIntro"])}</p>'+''.join(f'<h2>{e(t)}</h2><p>{e(p)}</p>' for t,p in [x['privacy_browsing'], x['privacy_form'], *d['privacySections'][2:]])+f'<p><a href="#" data-analytics-reset>{e(x["analytics_reset"])}</a></p><p><a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a> · <a href="https://policies.google.com/privacy">Google Privacy Policy</a></p><a class="text-link" href="./">{e(d["back"])}</a></main>'+footer(lang)
    (path/'privacy.html').write_text(privacy,encoding='utf-8')

if __name__ == '__main__':
    for language in DATA:
        build(language)
    from build_guides import build_guides
    build_guides()
    # lastmod per page: home pages 2026-12-12 (request form, reviews); privacy 2026-12-23 (GA4 with consent); guide articles 2026-12-26 (new titles)
    dated = [(BASE + r, '2026-12-12') for r in ROUTES.values()] + [(BASE + r + 'privacy.html', '2026-12-23') for r in ROUTES.values()] + [(BASE + r, '2026-12-26') for r in GUIDE_ROUTES.values()]
    urls = [u for u, _ in dated]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in dated)+'</urlset>\n'
    (ROOT/'sitemap.xml').write_text(sitemap,encoding='utf-8')
    (ROOT/'sitemap.txt').write_text('\n'.join(urls)+'\n',encoding='utf-8')
    (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /russ-with-love/\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf-8')
    print('Built seven home pages, privacy notices and resource guides; English remains the default.')
