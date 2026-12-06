"""Build seven useful resource guides on Liuba's website, without app-site mutations."""
import html, json, re
from build import ROOT, BASE, LOCAL, ROUTES, LANGS, GUIDE_ROUTES, GUIDES as DATA, DATA as PAGES, head, footer
E=lambda s:html.escape(str(s),quote=True)
TOOLS=[('grammilla','Grammilla','#grammilla'),('lingua','Lingua.com','https://lingua.com/russian/reading/'),('easy','Easy Russian','https://www.easy-languages.org/easy-russian'),('max','Russian with Max','https://www.russianwithmax.com/'),('quizlet','Quizlet','https://quizlet.com/'),('tandem','Tandem','https://tandem.net/'),('openrussian','OpenRussian','https://en.openrussian.org/'),('forvo','Forvo','https://forvo.com/languages/ru/')]
def article_path(k):return GUIDE_ROUTES[k]
def buttons(d):
 return f'<div class="actions"><a class="button" href="{d["app_url"]}">{E(d["app_cta"])}</a></div>'
def portable_paths(page):
 # Keep canonical, hreflang, social metadata and JSON-LD absolute.
 before,body=page.split('</head>',1)
 body=re.sub(r'((?:href|src)=")'+re.escape(BASE),lambda m:m[1]+LOCAL,body)
 return before+'</head>'+body
IMAGES=json.loads((ROOT/'content/resource-images.json').read_text(encoding='utf-8'))
def resource(k,key,name,link):
 d=DATA[k];im=IMAGES[key];src=BASE+'assets/resources/'+key
 if key=='openrussian' and k=='de':link='https://de.openrussian.org/'
 return f'''<article class="guide-resource" id="tool-{key}"><div class="guide-resource-heading"><h3>{name}</h3></div><p>{E(d['resources'][key][0])}</p><figure class="resource-visual"><a href="{src}-960.webp" aria-label="{E(d['image_view'])} · {name}"><img src="{src}-960.webp" srcset="{src}-480.webp 480w, {src}-960.webp 960w" sizes="(max-width:760px) calc(100vw - 36px), 780px" width="{im['width']}" height="{im['height']}" loading="lazy" decoding="async" alt="{E(d['image_alts'][key])}"></a><figcaption>{E(d['image_caption'])} <a href="{src}-960.webp">{E(d['image_view'])}</a></figcaption></figure><p><strong>{E(d['try'])}:</strong> {E(d['resources'][key][1])}</p><p class="guide-caution"><strong>{E(d['limit'])}:</strong> {E(d['resources'][key][2])}</p><a class="text-link" href="{link}">{E(d['visit'])} · {name}</a></article>'''

def gallery(d):
 shots=''.join(f'<a href="{BASE}assets/{im["file"]}" aria-label="{E(d["image_view"])} · Grammilla"><img src="{BASE}assets/{im["file"]}" width="{im["width"]}" height="{im["height"]}" alt="{E(d["gallery_caption"])}" loading="lazy" decoding="async"></a>' for im in d['app_gallery'])
 return f'<div class="app-gallery"><h3>{E(d["gallery_title"])}</h3><figure><div class="app-gallery-shots">{shots}</div><figcaption>{E(d["gallery_caption"])}</figcaption></figure></div>'

def article(k):
 d=DATA[k];route=ROUTES[k];lang,_,locale=LANGS[k];url=BASE+article_path(k)
 topic_ids=['choose','compare','grammilla','resources','routine','questions']
 topic_labels=[d['choose'],d['compare'],'Grammilla',d['resources_title'],d['routine_title'],d['faq_title']]
 graph={'@context':'https://schema.org','@graph':[
  {'@type':'Article','@id':url+'#article','headline':re.sub('<[^>]+>',' ',d['h1']).strip(),'description':d['description'],'inLanguage':lang,'datePublished':'2026-12-06','dateModified':'2026-12-06','mainEntityOfPage':url,'author':{'@type':'Person','@id':BASE+'#liuba','name':'Liuba','url':BASE+'#about'},'publisher':{'@type':'Organization','name':'Russ with Love','url':BASE},'image':[BASE+'assets/social.jpg']},
  {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Russ with Love','item':BASE+route},{'@type':'ListItem','position':2,'name':d['guides'],'item':url}]}
 ]}
 rows=''.join(f'<tr><th scope="row"><a href="{("#grammilla" if key=="grammilla" else "#tool-"+key)}">{name}</a></th><td>{E(d["jobs"][i])}</td><td>{E(d["access"][i])}</td></tr>' for i,(key,name,link) in enumerate(TOOLS))
 resources=''.join(resource(k,key,name,link) for key,name,link in TOOLS[1:])
 page=head(k,guide=True)+f'''<main class="wrap" id="main"><div class="guide-breadcrumbs"><a href="{BASE+route}">Russ with Love</a><span aria-hidden="true">/</span><span>{E(d['guides'])}</span></div><div class="guide-hero"><div><p class="eyebrow">{E(d['eyebrow'])}</p><h1>{d['h1']}</h1><p class="guide-dek">{E(d['dek'])}</p><div class="guide-meta"><span>{E(d['byline'])}</span><time datetime="2026-12-06">{E(d['date'])}</time></div></div><figure class="guide-cover"><img src="{BASE}assets/liuba-540.webp" width="540" height="540" alt="{E(PAGES[k]['portraitAlt'])}" fetchpriority="high"></figure></div>
<aside class="guide-intro"><h2>{E(d['short_title'])}</h2><p>{E(d['short'])}</p></aside><div class="guide-layout"><aside class="guide-toc" aria-label="{E(d['toc'])}"><strong>{E(d['toc'])}</strong><div>{''.join(f'<a href="#{anchor}">{E(label)}</a>' for anchor,label in zip(topic_ids,topic_labels))}</div></aside><div class="guide-body"><p class="guide-disclosure">{E(d['disclosure'])}</p>
<section id="choose" aria-labelledby="choose-title"><h2 id="choose-title">{E(d['choose'])}</h2><p class="guide-lead">{E(d['route_intro'])}</p><div class="guide-routes">{''.join(f'<article class="guide-route"><h3>{E(title)}</h3><p>{E(text)}</p><a href="{link}">{E(label)}</a></article>' for (title,text),link,label in zip(d['routes'],['#grammilla','#grammilla','#resources'],['Grammilla','Grammilla',d['resources_title']]))}</div></section>
<section id="compare" aria-labelledby="compare-title"><h2 id="compare-title">{E(d['compare'])}</h2><div class="guide-table-wrap" role="region" aria-label="{E(d['compare'])}" tabindex="0"><table class="guide-table"><caption class="guide-sr-only">{E(d['compare'])}</caption><thead><tr>{''.join(f'<th scope="col">{E(x)}</th>' for x in d['columns'])}</tr></thead><tbody>{rows}</tbody></table></div></section>
<section id="grammilla" class="guide-feature" aria-labelledby="grammilla-title"><p class="eyebrow">Grammilla</p><h2 id="grammilla-title">{E(d['grammilla_title'])}</h2><figure class="grammilla-brand-art"><a href="{E(d['app_url'])}" aria-label="{E(d['app_cta'])}"><img src="{BASE}assets/grammilla-lukomorye.webp" width="2172" height="724" loading="lazy" decoding="async" alt="{E(d['grammilla_art_alt'])}"><span class="grammilla-art-wordmark" lang="en" aria-hidden="true">Grammilla</span></a><figcaption><a href="{E(d['app_url'])}">{E(d['app_cta'])}</a></figcaption></figure><p>{E(d['grammilla_text'])}</p>{gallery(d)}<div class="guide-demo"><div class="guide-demo-box"><h3>{E(d['demo_title'])}</h3><p>{E(d['demo_rule'])}</p><p class="question">{E(d['demo_question'])}</p><details><summary>{E(d['reveal'])}</summary><p>{E(d['demo_answer'])}</p></details></div></div><h3 style="margin-top:28px">{E(d['download'])}</h3>{buttons(d)}<aside class="guide-language-note"><strong>{E(d['languages_title'])}</strong><p>{E(d['languages_note'])}</p></aside></section>
<section id="resources" aria-labelledby="resources-title"><h2 id="resources-title">{E(d['resources_title'])}</h2><p class="guide-lead">{E(d['resources_intro'])}</p>{resources}</section>
<section id="routine" aria-labelledby="routine-title"><h2 id="routine-title">{E(d['routine_title'])}</h2><div class="guide-session"><ol>{''.join(f'<li><strong>{E(title)}</strong><span>{E(text)}</span></li>' for title,text in d['routine'])}</ol></div></section>
<section id="questions" class="guide-faq" aria-labelledby="questions-title"><h2 id="questions-title">{E(d['faq_title'])}</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in d['faq'])}</section>
<section class="guide-close"><h2>{E(d['next_title'])}</h2><p>{E(d['next_text'])}</p>{buttons(d)}</section><div class="guide-source-note"><p>{E(d['sources_note'])}</p><p><a href="{BASE+route}#lessons">{E(d['teacher_note'])}</a></p></div></div></div></main><script type="application/ld+json">{json.dumps(graph,ensure_ascii=False)}</script>'''+footer(k)
 path=ROOT/article_path(k)/'index.html';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(portable_paths(page)+'\n',encoding='utf-8')

def build_guides():
 for k in ROUTES:article(k)
if __name__=='__main__':build_guides()
