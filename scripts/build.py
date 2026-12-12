#!/usr/bin/env python3
"""Build the five-language static site. Python 3, standard library only."""
from pathlib import Path
from html import escape, unescape
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://www.foscolo.com.br'
BUILD_DATE = datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()
BUILD_YEAR = int(BUILD_DATE[:4])
MONTH_NUM = int(BUILD_DATE[5:7])
MONTHS = {
 'pt':['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'],
 'en':['January','February','March','April','May','June','July','August','September','October','November','December'],
 'es':['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'],
 'fr':['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'],
 'zh':['一月','二月','三月','四月','五月','六月','七月','八月','九月','十月','十一月','十二月']
}
EMAIL = 'contato@foscolo.com.br'
ORDER_FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSeYfL55vULLDgJFV-JY9EhCxzPX-IMV3bTDnm93cS4VTkWccw/viewform'
AMAZON_EN_PAPERBACK = 'https://www.amazon.com/dp/6502080553'
AMAZON_BR_SEARCH = 'https://www.amazon.com.br/s?k=Notas+sobre+cuidado%2C+risco+e+conhecimento+Maria+Carolina+F%C3%B3scolo+Gomes'
AMAZON_US_SEARCH = 'https://www.amazon.com/s?k=Notas+sobre+cuidado%2C+risco+e+conhecimento+Maria+Carolina+F%C3%B3scolo+Gomes'
# Compatibility name: this now points to the Portuguese second-edition ebook search.
BR = AMAZON_BR_SEARCH
INSTAGRAM = 'https://www.instagram.com/foscolocompany/'

ROUTES = {
 'pt': {
  'home':'index','catalog':'publicacoes','journal':'caderno','repertoire':'repertorio','about':'sobre','author':'autora','contact':'contato','projects':'projetos','manifesto':'manifesto','press':'imprensa',
  'notes':'notes-on-care','todos':'todos-ou-nenhum','essay':'caderno-01','article':'por-dentro-da-edicao','research':'pesquisa',
  'edition_editorial':'edicao-ampliada-em-portugues','research_editorial':'pesquisa-memoria-e-saude','plague_editorial':'noticias-de-peste-londres-1593','form_editorial':'quando-a-pesquisa-vira-livro',
  'circulation':'publicar-nao-encerra','place':'de-que-lugar-esta-mesa-olha-o-mundo','space':'o-vazio-tambem-e-uma-decisao-editorial','repertoire2':'repertorio-02-missa-do-galo','search':'arquivo','now':'agora','topics':'temas'
 },
 'en': {
  'home':'index','catalog':'publications','journal':'journal','repertoire':'repertoire','about':'about','author':'author','contact':'contact','projects':'projects','manifesto':'manifesto','press':'press',
  'notes':'notes-on-care','todos':'todos-ou-nenhum','essay':'caderno-01','article':'por-dentro-da-edicao','research':'research',
  'circulation':'publishing-does-not-end','place':'where-does-this-table-look-from','space':'empty-space-is-an-editorial-decision','repertoire2':'repertoire-02-missa-do-galo','search':'archive','now':'now','topics':'themes'
 },
 'es': {
  'home':'index','catalog':'publicaciones','journal':'cuaderno','repertoire':'repertorio','about':'sobre','author':'autora','contact':'contacto','projects':'proyectos','manifesto':'manifiesto','press':'prensa',
  'notes':'notes-on-care','todos':'todos-ou-nenhum','essay':'caderno-01','article':'por-dentro-da-edicao','research':'investigacion',
  'circulation':'publicar-no-termina','place':'desde-que-lugar-mira-el-mundo-esta-mesa','space':'el-vacio-tambien-es-una-decision-editorial','repertoire2':'repertorio-02-missa-do-galo','search':'archivo','now':'ahora','topics':'temas'
 },
 'fr': {
  'home':'index','catalog':'publications','journal':'carnet','repertoire':'repertoire','about':'a-propos','author':'autrice','contact':'contact','projects':'projets','manifesto':'manifeste','press':'presse',
  'notes':'notes-on-care','todos':'todos-ou-nenhum','essay':'caderno-01','article':'por-dentro-da-edicao','research':'recherche',
  'circulation':'publier-ne-clot-pas','place':'depuis-quel-endroit-cette-table-regarde-le-monde','space':'le-vide-est-aussi-une-decision-editoriale','repertoire2':'repertoire-02-missa-do-galo','search':'archives','now':'maintenant','topics':'themes'
 },
 'zh': {
  'home':'index','catalog':'publications','journal':'journal','repertoire':'repertoire','about':'about','author':'author','contact':'contact','projects':'projects','manifesto':'manifesto','press':'press',
  'notes':'notes-on-care','todos':'todos-ou-nenhum','essay':'caderno-01','article':'por-dentro-da-edicao','research':'research',
  'circulation':'publishing-does-not-end','place':'where-does-this-table-look-from','space':'empty-space-editorial-decision','repertoire2':'repertoire-02-missa-do-galo','search':'archive','now':'now','topics':'topics'
 }
}
NAV_KEYS = ['home','catalog','journal','repertoire','about','author','contact','projects','manifesto','press']
NAV_INDEX = {k:i for i,k in enumerate(NAV_KEYS)}
DATA = {lang:json.loads((ROOT/'content'/f'{lang}.json').read_text()) for lang in ROUTES}
LEGACY = json.loads((ROOT/'content/legacy.json').read_text())
ARTICLE_DATA = {'circulation':'circulationArticle','place':'placeArticle','space':'spaceArticle','repertoire2':'repertoireArticle'}
BLOG_POST_KEYS = {'edition_editorial','research_editorial','plague_editorial','form_editorial'}
BLOG_POSTS = DATA['pt'].pop('blogPosts', [])

def published_posts(d):
 if d.get('lang') != 'pt': return []
 return [post for post in BLOG_POSTS if post.get('publishDate','9999-12-31') <= BUILD_DATE]
def blog_post(d,key):
 return next((post for post in published_posts(d) if post['key']==key),None)
def site_update_label(lang):
 if lang=='zh': return f'网站更新 · {BUILD_YEAR}年{MONTH_NUM}月'
 prefixes={'pt':'Edição do site','en':'Site updated','es':'Sitio actualizado','fr':'Site mis à jour'}
 return f'{prefixes[lang]} · {MONTHS[lang][MONTH_NUM-1]} {BUILD_YEAR}' if lang=='en' else f'{prefixes[lang]} · {MONTHS[lang][MONTH_NUM-1]} de {BUILD_YEAR}'
def journal_entries(d):
 posts=[{'key':p['key'],'meta':p['meta'],'title':p['title'],'desc':p['desc']} for p in sorted(published_posts(d),key=lambda item:item['publishDate'],reverse=True)]
 return posts+d['journal']['entries']

def e(value): return escape(str(value), quote=True)
def path(lang,key): return f'/{lang}/{ROUTES[lang][key]}.html'
def nl(value): return e(value).replace('\n','<br>')
def paragraphs(values): return ''.join(f'<p>{e(v)}</p>' for v in values)
def plain(value):
 value=re.sub(r'<script[\\s\\S]*?</script>|<style[\\s\\S]*?</style>',' ',value,flags=re.I)
 value=re.sub(r'<[^>]+>',' ',value)
 return re.sub(r'\\s+',' ',unescape(value)).strip()
def link(href,label,cls='text-link',external=False):
 return f'<a class="{cls}" href="{e(href)}"'+(' rel="noopener noreferrer"' if external else '')+f'>{e(label)}<span aria-hidden="true"> ↗</span></a>'
def project_target_link(lang,target,label):
 route,separator,anchor=target.partition('#')
 return link(path(lang,route)+('#'+anchor if separator else ''),label)
def image(name,alt,cls='',eager=False):
 sizes={'notes-brasil.webp':(994,1536),'notas-segunda-edicao.webp':(1009,1575),'todos-forest.webp':(766,1191),'todos-title.webp':(766,1191),'todos-prologue.webp':(766,1191),'notes-international.webp':(600,900)}
 w,h=sizes.get(name,(1000,1000))
 return f'<img src="/assets/images/{name}" alt="{e(alt)}" class="{cls}" width="{w}" height="{h}" decoding="async" '+('fetchpriority="high"' if eager else 'loading="lazy"')+'>'
def section_head(number,title,intro=''):
 return f'<div class="section-head"><span class="index-number" aria-hidden="true">{number}</span><div><h2>{nl(title)}</h2>'+ (f'<p>{e(intro)}</p>' if intro else '')+'</div></div>'
def tiles(items):
 return '<div class="three-columns">'+''.join(f'<div class="text-card"><span class="eyebrow" aria-hidden="true">0{i+1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i,(a,b) in enumerate(items))+'</div>'
def researchcards(d):
 return '<div class="research-grid">'+''.join(f'<article class="research-card"><p class="eyebrow">0{i+1}</p><h3>{e(a)}</h3><p>{e(b)}</p></article>' for i,(a,b) in enumerate(d['research']['questions']))+'</div>'
def circulationlist(d):
 return '<div class="circulation-list">'+''.join(f'<article class="circulation-item"><p class="eyebrow">{e(meta)}</p><div><h3>{e(title)}</h3><p>{e(body)}</p></div></article>' for meta,title,body in d['research']['circulation'])+'</div>'
def hero(d,title,intro='',eyebrow='',small=False):
 return f'<section class="page-hero wrap {"compact" if small else ""}"><p class="eyebrow">{e(eyebrow or d["ui"]["edition"])}</p><h1>{nl(title)}</h1>'+ (f'<p class="lead">{e(intro)}</p>' if intro else '')+'</section>'
def bookcards(lang,d):
 u=d['ui'];cards=[];s=d['secondEdition'];n=d['notes'];t=d['todos']
 entries=[
  ('notes','notas-segunda-edicao.webp',s['title'],s['status'],s['subtitle'],s['summary'],'#portuguese-edition'),
  ('notes','notes-brasil.webp','Notes on Care, Risk & Knowledge',n['brTitle'],n['internationalTitle'],n['brText'],'#english-first-edition'),
  ('todos','todos-forest.webp','Todos ou nenhum?',u['forthcoming'],t['subtitle'],t['description'],'')]
 for key,art,title,status,subtitle,description,anchor in entries:
  href=path(lang,key)+anchor
  cards.append(f'<article class="book-card {key}"><a class="book-art" href="{href}">'+image(art,title)+f'</a><div class="book-copy"><p class="eyebrow">{e(status)}</p><h3><a href="{href}">{e(title)}</a></h3><p class="subtitle">{e(subtitle)}</p><p>{e(description)}</p>'+link(href,u['discover'])+'</div></article>')
 return '<div class="book-grid">'+''.join(cards)+'</div>'
def journalcards(lang,d,limit=None):
 all_entries=journal_entries(d);entries=all_entries[:limit] if limit else all_entries
 cards=[]
 for entry in entries:
  key=entry['key'];href=path(lang,key)
  if key=='article':
   visual=f'<a class="journal-art forest" href="{href}">'+image('todos-forest.webp',entry['title'])+'</a>'
  elif key=='essay':
   visual=f'<a class="journal-art notes-art" href="{href}">'+image('notes-brasil.webp','Notes on Care, Risk & Knowledge')+'</a>'
  else:
   visual=f'<a class="journal-art journal-text-art" href="{href}"><span class="journal-text-mark">F&amp;C</span><strong>{e(entry["title"])}</strong></a>'
  cards.append(f'<article class="journal-card">{visual}<p class="eyebrow">{e(entry["meta"])}</p><h3><a href="{href}">{e(entry["title"])}</a></h3><p>{e(entry["desc"])}</p>'+link(href,d['ui']['read'])+'</article>')
 return '<div class="journal-grid archive-grid">'+''.join(cards)+'</div>'
def topic_url(lang,d,topic):
 return path(lang,'search')+'?q='+quote(topic['query'])
def topicchips(lang,d,limit=None):
 items=d['topics']['items'][:limit] if limit else d['topics']['items']
 return '<div class="topic-chips">'+''.join(f'<a class="topic-chip" href="{e(topic_url(lang,d,item))}">{e(item["label"])}</a>' for item in items)+'</div>'
def topiccards(lang,d):
 return '<div class="topic-grid">'+''.join(f'<article class="topic-card"><p class="eyebrow">{e(d["topics"]["nav"])}</p><h2>{e(item["label"])}</h2><p>{e(item["desc"])}</p>'+link(topic_url(lang,d,item),d['ui']['explore'])+'</article>' for item in d['topics']['items'])+'</div>'
def latestcards(lang,d):
 entries=journal_entries(d)[:3]
 cards=[]
 for entry in entries:
  cards.append(f'<article class="latest-card"><p class="eyebrow">{e(entry["meta"])}</p><h3><a href="{path(lang,entry["key"])}">{e(entry["title"])}</a></h3><p>{e(entry["desc"])}</p>'+link(path(lang,entry['key']),d['ui']['read'])+'</article>')
 if len(d['research']['circulation'])>1:
  meta,title,body=d['research']['circulation'][-1]
  cards.append(f'<article class="latest-card"><p class="eyebrow">{e(meta)}</p><h3><a href="{path(lang,"research")}">{e(title)}</a></h3><p>{e(body)}</p>'+link(path(lang,'research'),d['ui']['explore'])+'</article>')
 return '<div class="latest-grid">'+''.join(cards)+'</div>'
def contactband(lang,d,text=None):
 return f'<section class="contact-band"><div class="wrap split"><h2>{e(d["ui"]["contact"])}</h2><div><p>{e(text or d["contact"]["intro"])}</p>'+link('mailto:'+EMAIL,EMAIL,'button gold')+'</div></div></section>'
DISCOVERY_MAP = {
 'research':['notes','journal','author'],
 'journal':['repertoire','research','notes'],
 'article':['todos','space','journal'],
 'essay':['notes','research','journal'],
 'circulation':['notes','research','journal'],
 'place':['about','research','catalog'],
 'space':['article','todos','repertoire'],
 'repertoire':['repertoire2','journal','notes'],
 'repertoire2':['repertoire','journal','catalog'],
 'about':['catalog','place','research'],
 'projects':['notes','todos','journal'],
 'author':['research','notes','journal'],
 'press':['notes','about','contact'],
 'contact':['catalog','press','about'],
 'manifesto':['about','projects','catalog'],
 'now':['notes','research','journal'],
 'topics':['search','journal','research']
}
for blog_key in BLOG_POST_KEYS:
 DISCOVERY_MAP[blog_key]=['catalog','journal','research']
def route_meta(d,key):
 u=d['ui'];nav=d['nav']
 post=blog_post(d,key)
 if post:return (post['meta'],post['title'],post['intro'])
 if key=='notes': return (u['published'],d['secondEdition']['title'] if d['lang']=='pt-BR' else 'Notes on Care, Risk & Knowledge',d['secondEdition']['summary'] if d['lang']=='pt-BR' else d['notes']['description'])
 if key=='todos': return (u['forthcoming'],'Todos ou nenhum?',d['todos']['description'])
 if key=='catalog': return (nav[NAV_INDEX['catalog']],d['catalog']['title'].replace('\n',' '),d['catalog']['intro'])
 if key=='journal': return (nav[NAV_INDEX['journal']],d['journal']['title'],d['journal']['intro'])
 if key=='repertoire': return (nav[NAV_INDEX['repertoire']],d['repertoire']['title'],d['repertoire']['intro'])
 if key=='research': return (d['research']['nav'],d['research']['title'],d['research']['intro'])
 if key=='about': return (nav[NAV_INDEX['about']],d['about']['title'],d['about']['intro'])
 if key=='author': return (nav[NAV_INDEX['author']],d['author']['title'],d['author']['intro'])
 if key=='projects': return (nav[NAV_INDEX['projects']],d['projects']['title'],d['projects']['intro'])
 if key=='press':
  return (nav[NAV_INDEX['press']],d['press']['title'],d['press']['intro'])
 if key=='contact': return (nav[NAV_INDEX['contact']],d['contact']['title'],d['contact']['intro'])
 if key=='manifesto': return (nav[NAV_INDEX['manifesto']],d['manifestoTitle'],d['home']['aboutText'])
 if key=='now': return (d['now']['nav'],d['now']['title'],d['now']['intro'])
 if key=='topics': return (d['topics']['nav'],d['topics']['title'],d['topics']['intro'])
 if key=='article': return (d['journal']['newMeta'],d['article']['title'],d['article']['intro'])
 if key=='essay': return (d['ui']['previous'],d['journal']['originalTitle'],d['journal']['originalDesc'])
 if key in ARTICLE_DATA:
  a=d[ARTICLE_DATA[key]];return (a['meta'],a['title'],a['intro'])
 return ('Fóscolo & Company',key,d['home']['intro'])
def discovery(lang,d,current):
 targets=DISCOVERY_MAP.get(current,[])
 if not targets:return ''
 cards=[]
 for target in targets:
  meta,title,desc=route_meta(d,target)
  cards.append(f'<article class="discovery-card"><p class="eyebrow">{e(meta)}</p><h3>{e(title)}</h3><p>{e(desc)}</p>'+link(path(lang,target),d['ui']['explore'])+'</article>')
 return '<section class="discovery-band"><div class="wrap section"><div class="discovery-heading"><p class="eyebrow">Fóscolo & Company</p><h2>'+e(d['ui']['continueExploring'])+'</h2></div><div class="discovery-grid">'+''.join(cards)+'</div></div></section>'
def rss_feed(lang,d):
 items=journal_entries(d)+[{'key':'repertoire2','meta':d['repertoireFeature']['meta'],'title':d['repertoireFeature']['title'],'desc':d['repertoireFeature']['desc']},{'key':'notes','meta':d['ui']['published'],'title':'Notes on Care, Risk & Knowledge','desc':d['notes']['description']}]
 feed_title=d['journal']['title']+' & '+d['repertoire']['title']
 xml=['<?xml version="1.0" encoding="UTF-8"?>','<rss version="2.0"><channel>',f'<title>{e(feed_title)}</title>',f'<link>{ORIGIN+path(lang,"journal")}</link>',f'<description>{e(d["journal"]["intro"])}</description>',f'<language>{e(d["lang"])}</language>']
 for item in items:
  if item['key'] in BLOG_POST_KEYS and item['key'] not in ROUTES[lang]: continue
  url=ORIGIN+path(lang,item['key'])
  xml.extend(['<item>',f'<title>{e(item["title"])}</title>',f'<link>{url}</link>',f'<guid isPermaLink="true">{url}</guid>',f'<description>{e(item["desc"])}</description>',f'<category>{e(item["meta"])}</category>','</item>'])
 for meta,title,desc in d['research']['circulation']:
  url=ORIGIN+path(lang,'research')
  xml.extend(['<item>',f'<title>{e(title)}</title>',f'<link>{url}</link>',f'<guid isPermaLink="false">{e(url+"#"+title)}</guid>',f'<description>{e(desc)}</description>',f'<category>{e(meta)}</category>','</item>'])
 xml.append('</channel></rss>')
 return '\n'.join(xml)+'\n'

def generic_article(lang,d,key):
 a=d[ARTICLE_DATA[key]]
 target={'circulation':'notes','place':'about','space':'journal'}[key]
 actions=link(path(lang,target),a['cta'],'button dark')
 if target!='journal': actions+=link(path(lang,'journal'),d['ui']['back'])
 return hero(d,a['title'],a['intro'],a['meta'],True)+f'<article class="prose wrap"><p class="byline">Fóscolo & Company Edições</p>'+paragraphs(a['paragraphs'])+f'<div class="actions">{actions}</div></article>'+discovery(lang,d,key)

def content(lang,key,d):
 u=d['ui'];h=d['home'];n=d['notes'];t=d['todos'];s=d['secondEdition']
 if key=='home':
  sale=f'<section class="wrap section home-sale">'+section_head('01',h['saleTitle'],h['saleIntro'])+f'<div class="home-sale-panel top-line"><div><p class="eyebrow">{e(s["status"])}</p><h2>{e(s["title"])}</h2><p class="subtitle">{e(s["subtitle"])}</p></div><div><p class="lead">{e(s["summary"])}</p><p class="caption">{e(s["format"])} · {e(s["pages"])} · {e(s["price"])}</p><div class="actions">'+link(path(lang,"notes")+'#portuguese-edition',s['detailsCta'],'button dark')+link(ORDER_FORM,s['orderCta'],external=True)+link(AMAZON_BR_SEARCH,s['ebookBrazilCta'],external=True)+'</div></div></div></section>'
  latest='<section class="wrap section home-latest">'+section_head('02',h['latestTitle'],h['latestIntro'])+latestcards(lang,d)+'<div class="actions">'+link(path(lang,'now'),h['latestCta'],'button dark')+'</div></section>'
  research=f'<section class="paper-deep"><div class="wrap section">'+section_head('03',h['researchTitle'],h['researchIntro'])+researchcards(d)+f'<div class="actions">'+link(path(lang,'research'),d['research']['nav'],'button dark')+'</div></div></section>'
  topics='<section class="wrap section home-topics">'+section_head('06',h['topicsTitle'],h['topicsIntro'])+topicchips(lang,d,6)+'<div class="actions">'+link(path(lang,'topics'),h['topicsCta'],'button dark')+'</div></section>'
  editorial=f'<section class="wrap section split top-line"><h2>{e(d["editorial"][0][0])}</h2><div><p class="lead">{e(d["editorial"][0][1])}</p>'+link(path(lang,'journal'),d['nav'][2])+'</div></section>'
  return f'<section class="home-hero wrap"><div class="hero-copy"><p class="eyebrow">{e(h["eyebrow"])} · BH / BR</p><h1>{nl(h["title"])}</h1><p class="lead">{e(h["intro"])}</p><div class="actions">'+link(path(lang,'notes')+'#portuguese-edition',s['detailsCta'],'button dark')+link(path(lang,'catalog'),u['catalog'])+'</div></div><div class="hero-feature"><a class="hero-art" href="'+path(lang,'notes')+'#portuguese-edition">'+image('notas-segunda-edicao.webp',s['title'],'',True)+f'</a><div class="feature-caption"><p class="eyebrow">{e(s["status"])}</p><h2><a href="{path(lang,"notes")}#portuguese-edition">{e(s["title"])}</a></h2><p>{e(s["subtitle"])}</p></div></div></section><div class="ticker" aria-hidden="true"><span>FÓSCOLO & COMPANY</span><span>{e(h["eyebrow"])}</span><span>BELO HORIZONTE · BRASIL</span></div>'+sale+latest+research+'<section class="wrap section">'+section_head('04',h['catalogTitle'],h['catalogIntro'])+bookcards(lang,d)+'</section><section class="ink-section"><div class="wrap section">'+section_head('05',h['journalTitle'],h['journalIntro'])+journalcards(lang,d,3)+'</div></section>'+topics+editorial+'<section class="wrap section split about-teaser"><div><p class="eyebrow">Fóscolo & Company Edições</p><h2>'+nl(h['aboutTitle'])+'</h2></div><div><p class="lead">'+e(h['aboutText'])+'</p>'+link(path(lang,'about'),u['more'])+'</div></section>'+contactband(lang,d)
 if key=='catalog':
  c=d['catalog']
  available='<section class="wrap section catalog-available top-line"><div class="catalog-feature-grid"><a class="catalog-feature-art" href="'+path(lang,'notes')+'#portuguese-edition">'+image('notas-segunda-edicao.webp',s['title'])+'</a><div class="catalog-feature-copy"><p class="eyebrow">'+e(c['availableLabel'])+'</p><h2>'+e(c['featureTitle'])+'</h2><h3>'+e(s['title'])+'</h3><p class="lead">'+e(c['featureText'])+'</p><p class="caption">'+e(s['format'])+' · '+e(s['pages'])+' · '+e(s['price'])+'</p><div class="actions">'+link(path(lang,'notes')+'#portuguese-edition',s['detailsCta'],'button dark')+link(ORDER_FORM,s['orderCta'],external=True)+link(AMAZON_BR_SEARCH,s['ebookBrazilCta'],external=True)+'</div></div></div></section>'
  next_book='<section class="paper-deep"><div class="wrap section catalog-next"><div><p class="eyebrow">'+e(c['nextLabel'])+'</p><h2>'+e(c['nextTitle'])+'</h2><p class="lead">'+e(c['nextText'])+'</p><div class="actions">'+link(path(lang,'todos'),u['discover'],'button dark')+link(path(lang,'article'),u['read'])+'</div></div><a class="catalog-next-art" href="'+path(lang,'todos')+'">'+image('todos-forest.webp','Todos ou nenhum?')+'</a></div></section>'
  connection='<section class="wrap section split top-line"><h2>'+e(c['connectTitle'])+'</h2><p class="lead">'+e(c['connectText'])+'</p></section>'
  return hero(d,c['title'],c['intro'],d['nav'][1])+available+'<section class="wrap section">'+section_head('02',h['catalogTitle'],h['catalogIntro'])+bookcards(lang,d)+'</section>'+next_book+connection+'<section class="wrap section">'+section_head('04',c['linesTitle'])+tiles(c['lines'])+'</section>'
 if key=='notes':
  body=f'<section class="wrap book-hero"><div class="book-hero-image notes">'+image('notas-segunda-edicao.webp',s['title'],'',True)+f'<p class="caption">{e(s["format"])} · {e(s["pages"])}</p></div><div><p class="eyebrow">{e(s["status"])}</p><h1>{e(s["title"])}</h1><p class="book-subtitle">{e(s["subtitle"])}</p><p class="byline">Maria Carolina Fóscolo Gomes</p><p class="lead">{e(s["summary"])}</p><div class="actions">'+link('#portuguese-edition',s['detailsCta'],'button dark')+link(ORDER_FORM,s['orderCta'],external=True)+link(AMAZON_BR_SEARCH,s['ebookBrazilCta'],external=True)+'</div></div></section>'
  body+=f'<section class="paper-deep" id="portuguese-edition"><div class="wrap section">'+section_head('01',s['sectionTitle'],s['summary'])+f'<div class="edition-grid"><article class="edition-card"><p class="eyebrow">{e(s["status"])}</p><h3>{e(s["title"])}</h3><p>{e(s["subtitle"])}</p><dl class="facts">'+''.join(f'<div><dt>{e(label)}</dt><dd>{e(value)}</dd></div>' for label,value in [(s['formatLabel'],s['format']),(s['pagesLabel'],s['pages']),(s['isbnLabel'],s['isbn']),(s['priceLabel'],s['price'])])+'</dl><p>'+e(s['orderTerms'])+'</p><p class="caption">'+e(s['ebookText'])+'</p><div class="actions">'+link(ORDER_FORM,s['orderCta'],'button dark',external=True)+link(AMAZON_BR_SEARCH,s['ebookBrazilCta'],external=True)+link(AMAZON_US_SEARCH,s['ebookInternationalCta'],external=True)+link(INSTAGRAM,s['instagramCta'],external=True)+'</div></article></div></div></section>'
  body+='<section class="wrap section top-line">'+tiles(n['sections'])+'</section>'
  body+='<section class="paper-deep"><div class="wrap section">'+section_head('02',n['formTitle'],n['formIntro'])+tiles(n['formItems'])+'</div></section>'
  body+='<section class="wrap section notes-reader">'+section_head('03',n['readerTitle'])+tiles(n['readerItems'])+'</section>'
  body+='<section class="paper-deep" id="editions"><div class="wrap section">'+section_head('04',u['formats'])+f'<div class="edition-grid"><article class="edition-card"><p class="eyebrow">{e(n["brTitle"])}</p><h3>Notes on Care, Risk & Knowledge</h3><p>{e(n["brText"])}</p><dl class="facts">'
  for a,bv in [(n['languageLabel'],n['languageValue']),(n['pagesLabel'],n['pagesValue']),(n['sizeLabel'],'10 × 15 cm'),(n['publisherLabel'],'Fóscolo & Company Edições')]: body+=f'<div><dt>{e(a)}</dt><dd>{e(bv)}</dd></div>'
  body+='</dl>'+f'<p class="caption">{e(n["firstEditionNote"])}</p></article><article class="edition-card" id="english-first-edition"><p class="eyebrow">KDP</p><h3>{e(n["internationalTitle"])}</h3><p>{e(n["internationalText"])}</p><ul class="edition-links">'
  for label,asin in [('Kindle','B0H7L24BDH'),('Paperback','6502080553'),('Hardcover','6502203957')]: body+='<li>'+link('https://www.amazon.com/dp/'+asin,label,external=True)+'</li>'
  body+=f'</ul><p class="caption">{e(u["availability"])}</p></article></div></div></section>'
  body+=f'<section class="wrap section"><div class="section-head">{section_head("05",n["sampleTitle"],n["sampleText"])}</div><div class="actions">'+link('/assets/press/notes-on-care-sample.pdf',u['download'],'button dark')+'</div></section>'
  body+=f'<section class="wrap section notes-continue top-line"><div><h2>{e(n["continueTitle"])}</h2></div><div><p class="lead">{e(n["continueText"])}</p><div class="actions">'+link(path(lang,'research'),n['researchCta'],'button dark')+link(path(lang,'journal'),n['journalCta'])+link(path(lang,'press'),n['pressCta'])+'</div></div></section>'
  body+=f'<section class="buy-band"><div class="wrap split"><h2>{e(n["buyTitle"])}</h2><div><p>{e(n["buyText"])}</p>'+link(ORDER_FORM,s['orderCta'],'button gold',external=True)+link(INSTAGRAM,s['instagramCta'],'text-link',True)+'</div></div></section>'
  return body
 if key=='todos':
  body=f'<section class="wrap book-hero"><div class="book-hero-image todos">'+image('todos-forest.webp','Todos ou nenhum?','',True)+f'<p class="caption">{e(u["proof"])}</p></div><div><p class="eyebrow">{e(u["forthcoming"])}</p><h1>Todos ou nenhum?</h1><p class="book-subtitle">{e(t["subtitle"])}</p><p class="byline">Maria Carolina Fóscolo</p><p class="lead">{e(t["description"])}</p><div class="actions">'+link('#process',t['processCta'],'button dark')+f'</div><p class="status-note">{e(t["status"])}</p></div></section>'
  body+=f'<section class="ink-section" id="process"><div class="wrap section split"><h2>{e(t["question"])}</h2><div><p class="lead">{e(t["body"])}</p><p>{e(t["body2"])}</p></div></div></section>'
  body+='<section class="wrap section">'+section_head('02',t['processTitle'],t['processIntro'])+tiles(t['processItems'])+'</section>'
  body+='<section class="paper-deep"><div class="wrap section">'+section_head('03',t['structureTitle'],t['structureIntro'])+tiles(t['structureItems'])+'</div></section>'
  body+=f'<section class="wrap section split top-line"><h2>{e(t["reserveTitle"])}</h2><div><p class="lead">{e(t["reserveText"])}</p><p class="status-note">{e(t["reserveNote"])}</p></div></section>'
  body+=f'<section class="ink-section"><div class="wrap section todos-pathways"><div><p class="eyebrow">04</p><h2>{e(t["pathwaysTitle"])}</h2></div><div><p class="lead">{e(t["pathwaysText"])}</p><div class="actions">'+link(path(lang,'article'),t['inside'],'button gold')+link(path(lang,'space'),t['spaceCta'])+link(path(lang,'journal'),t['journalCta'])+link(path(lang,'catalog'),t['catalogCta'])+'</div></div></div></section>'
  return body
 if key=='research':
  r=d['research'];return hero(d,r['title'],r['intro'],r['eyebrow'])+'<section class="wrap section">'+section_head('01',r['questionsTitle'])+researchcards(d)+'</section><section class="paper-deep"><div class="wrap section">'+section_head('02',r['circulationTitle'])+circulationlist(d)+'</div></section><section class="wrap section split top-line"><h2>'+e(r['bridgeTitle'])+'</h2><div><p class="lead">'+e(r['bridgeText'])+'</p><p class="status-note">'+e(r['privateNote'])+'</p><div class="actions">'+link(path(lang,'notes'),r['cta'],'button dark')+link(path(lang,'catalog'),u['catalog'])+'</div></div></section>'+discovery(lang,d,key)
 if key=='journal':
  j=d['journal'];return hero(d,j['title'],j['intro'])+'<section class="wrap section top-line">'+section_head('01',j['archiveTitle'],j['archiveIntro'])+journalcards(lang,d)+'</section><section class="paper-deep"><div class="wrap section split"><h2>'+e(d['repertoire']['title'])+'</h2><div><p>'+e(j['instagramText'])+'</p>'+link(path(lang,'repertoire'),d['nav'][3],'button dark')+'</div></div></section>'+discovery(lang,d,key)
 if key=='article':
  a=d['article'];return hero(d,a['title'],a['intro'],d['journal']['newMeta'],True)+f'<article class="prose wrap"><p class="byline">Fóscolo & Company Edições</p>'+paragraphs(a['paragraphs'])+'<div class="actions">'+link(path(lang,'todos'),u['discover'],'button dark')+link(path(lang,'journal'),u['back'])+'</div></article>'+discovery(lang,d,key)
 if key=='essay':
  old=LEGACY[lang]['essay'];match=re.search(r'<div class="article-body">([\s\S]*?)</div>',old)
  article=match.group(1) if match else ''.join(re.findall(r'<p[^>]*>[\s\S]*?</p>',old))
  return hero(d,d['journal']['originalTitle'],'',u['previous'],True)+'<article class="prose wrap"><p class="byline">Maria Carolina Fóscolo Gomes</p>'+article+'<div class="actions">'+link(path(lang,'notes'),u['discover'],'button dark')+link(path(lang,'journal'),u['back'])+'</div></article>'+discovery(lang,d,key)
 if key in ('circulation','place','space'): return generic_article(lang,d,key)
 if key=='repertoire':
  r=d['repertoire'];f=d['repertoireFeature']
  feature=f'<section class="wrap section repertoire-feature"><p class="eyebrow">{e(f["meta"])}</p><div class="split"><h2>{e(f["title"])}</h2><div><p class="lead">{e(f["desc"])}</p>'+link(path(lang,'repertoire2'),f['cta'],'button dark')+'</div></div></section>'
  return hero(d,r['title'],r['intro'])+f'<section class="ink-section"><div class="wrap section split"><h2>{e(r["heading"])}</h2><div>'+paragraphs(r['paragraphs'])+'</div></div></section>'+feature+'<section class="paper-deep"><div class="wrap section">'+tiles(r['lenses'])+f'<p class="lead section-end">{e(r["closing"])}</p></div></section>'+discovery(lang,d,key)
 if key=='repertoire2':
  a=d['repertoireArticle']
  return hero(d,a['title'],a['intro'],a['meta'],True)+f'<article class="prose wrap"><p class="byline">Fóscolo & Company Edições</p><blockquote lang="pt-BR">{e(a["quote"])}</blockquote><p class="caption quote-source">{e(a["source"])}</p>'+paragraphs(a['paragraphs'])+'<div class="actions">'+link(path(lang,'repertoire'),a['back'],'button dark')+'</div></article>'+discovery(lang,d,key)
 if key in BLOG_POST_KEYS:
  post=blog_post(d,key)
  if post is None: raise ValueError('Scheduled blog post is not public yet')
  return hero(d,post['title'],post['intro'],post['meta'],True)+f'<article class="prose wrap"><p class="byline">Fóscolo & Company Edições · {e(post["publishDate"])}</p>'+paragraphs(post['paragraphs'])+'<div class="actions">'+link(path(lang,'catalog'),d['nav'][1],'button dark')+link(path(lang,'journal'),d['nav'][2])+'</div></article>'+discovery(lang,d,key)
 if key=='about':
  a=d['about']
  return hero(d,a['title'],a['intro'])+'<section class="wrap section split top-line"><div class="seal-block">'+image('seal.png','Fóscolo & Company Edições')+'</div><div class="lead">'+paragraphs(a['paragraphs'])+'</div></section><section class="paper-deep"><div class="wrap section split"><h2>'+e(a['catalogTitle'])+'</h2><p class="lead">'+e(a['catalogText'])+'</p></div></section><section class="wrap section">'+section_head('02',a['methodTitle'])+tiles(a['methodItems'])+'</section><section class="wrap section split top-line"><h2>'+e(a['placeTitle'])+'</h2><div><p class="lead">'+e(a['placeText'])+'</p>'+link(path(lang,'place'),a['placeCta'],'button dark')+'</div></section><section class="ink-section"><div class="wrap section split"><h2>'+e(a['independenceTitle'])+'</h2><div><p class="lead">'+e(a['independenceText'])+'</p>'+link(path(lang,'research'),d['research']['nav'],'button gold')+'</div></div></section><section class="wrap section">'+tiles(a['values'])+f'</section><section class="paper-deep"><div class="wrap section split"><h2>{e(a["manifestoTitle"])}</h2><div><p>{e(a["manifestoText"])}</p>'+link(path(lang,'manifesto'),d['nav'][8],'button dark')+'</div></div></section>'+discovery(lang,d,key)
 if key=='projects':
  p=d['projects']
  paths='<div class="project-paths">'+''.join(f'<article class="project-path"><p class="eyebrow">{e(item["status"])}</p><h3>{e(item["title"])}</h3><p>{e(item["text"])}</p>'+project_target_link(lang,item['target'],u['discover'])+'</article>' for item in p['paths'])+'</div>'
  return hero(d,p['title'],p['intro'])+'<section class="wrap section">'+section_head('01',p['deskTitle'],p['deskIntro'])+tiles(p['desk'])+f'<p class="status-note project-note">{e(p["publicNote"])}</p></section><section class="paper-deep"><div class="wrap section">'+section_head('02',p['pathsTitle'],p['pathsIntro'])+paths+'</div></section><section class="wrap section split top-line"><h2>'+e(p['boundaryTitle'])+'</h2><div><p class="lead">'+e(p['boundaryText'])+'</p>'+link(path(lang,'journal'),d['nav'][2],'button dark')+'</div></section><section class="wrap section">'+section_head('03',p['title'])+bookcards(lang,d)+'</section><section class="ink-section"><div class="wrap section">'+tiles(p['steps'])+'</div></section>'+discovery(lang,d,key)+f'<section class="contact-band"><div class="wrap split"><h2>{e(p["partnershipTitle"])}</h2><div><p>{e(p["contactText"])}</p>'+link('mailto:'+EMAIL,EMAIL,'button gold')+'</div></div></section>'
 if key=='author':
  a=d['author'];return hero(d,a['title'],a['intro'])+'<section class="wrap section split top-line"><div class="monogram" aria-hidden="true">MCF<span>Belo Horizonte / Brasil</span></div><div class="prose-inline">'+paragraphs(a['paragraphs'])+link('https://orcid.org/0009-0000-6000-2751',a['orcid'],'button dark',True)+f'</div></section><section class="wrap section">'+section_head('02',a['workTitle'])+tiles(a['workItems'])+f'</section><section class="paper-deep"><div class="wrap section split"><h2>{e(a["researchTitle"])}</h2><div><p class="lead">{e(a["researchText"])}</p>'+link(path(lang,'research'),d['research']['nav'],'button dark')+f'</div></div></section><section class="wrap section split top-line"><h2>{e(a["circulationTitle"])}</h2><div><p class="lead">{e(a["circulationText"])}</p></div></section><section class="wrap section">'+bookcards(lang,d)+'</section>'+discovery(lang,d,key)
 if key=='press':
  p=d['press']
  ptcard=f'<article class="edition-card"><p class="eyebrow">{e(s["status"])}</p><h2>{e(s["title"])}</h2>'+image('notas-segunda-edicao.webp',s['title'],'press-cover')+f'<p>{e(s["summary"])}</p><dl class="facts">'+''.join(f'<div><dt>{e(label)}</dt><dd>{e(value)}</dd></div>' for label,value in [(s['formatLabel'],s['format']),(s['pagesLabel'],s['pages']),(s['isbnLabel'],s['isbn']),(s['priceLabel'],s['price'])])+'</dl>'+f'<p>{e(s["orderTerms"])}</p><div class="stack-links">'+link(ORDER_FORM,s['orderCta'],external=True)+link(AMAZON_BR_SEARCH,s['ebookBrazilCta'],external=True)+link(AMAZON_US_SEARCH,s['ebookInternationalCta'],external=True)+link(INSTAGRAM,s['instagramCta'],external=True)+'</div></article>'
  enlinks=''.join('<li>'+link('https://www.amazon.com/dp/'+asin,label,external=True)+'</li>' for label,asin in [('Kindle','B0H7L24BDH'),('Paperback','6502080553'),('Hardcover','6502203957')])
  encard=f'<article class="edition-card"><p class="eyebrow">{e(n["brTitle"])}</p><h2>Notes on Care, Risk & Knowledge</h2><p>{e(n["brText"])}</p><div class="stack-links">'+link('/assets/press/notes-on-care-sample.pdf',u['download'])+link('/assets/images/notes-brasil.webp',u['cover'])+link(path(lang,'notes')+'#editions',u['formats'])+'</div><ul class="edition-links">'+enlinks+'</ul>'+f'<p class="caption">{e(u["sampleNote"])}</p></article>'
  todoscard=f'<article class="edition-card"><p class="eyebrow">{e(u["forthcoming"])}</p><h2>Todos ou nenhum?</h2><p>{e(t["description"])}</p><p class="caption">{e(p["unpublishedNote"])}</p>'+link('/assets/images/todos-title.webp',p['todosAsset'])+'</article>'
  edition='<section class="wrap section top-line"><div class="edition-grid">'+ptcard+encard+todoscard+'</div></section>'
  return hero(d,p['title'],p['intro'])+'<section class="wrap section">'+section_head('01',p['factsTitle'])+tiles(p['facts'])+'</section><section class="paper-deep"><div class="wrap section">'+section_head('02',p['anglesTitle'])+tiles(p['angles'])+'</div></section>'+edition+f'<section class="wrap section split"><h2>{e(p["bioTitle"])}</h2><p class="lead">{e(p["bio"])}</p></section><section class="ink-section"><div class="wrap section split"><h2>{e(p["buyTitle"])}</h2><div><p class="lead">{e(p["buyText"])}</p>'+link(AMAZON_EN_PAPERBACK,p['buyCta'],'button gold',True)+f'</div></div></section><section class="wrap section split"><h2>{e(p["reviewTitle"])}</h2><p class="lead">{e(p["reviewText"])}</p></section>'+discovery(lang,d,key)+contactband(lang,d,p['request'])
 if key=='contact':
  c=d['contact'];return hero(d,c['title'],c['intro'])+f'<section class="wrap section split top-line"><div><p class="eyebrow">{e(c["location"])}</p><a class="contact-email" href="mailto:{EMAIL}?subject={quote(c["subject"])}">{EMAIL}</a><p>{e(c["socialText"])}</p>'+link(INSTAGRAM,'@foscolocompany',external=True)+f'</div><div class="text-card"><h2>{e(c["tipsTitle"])}</h2><ul class="plain-list">'+''.join(f'<li>{e(v)}</li>' for v in c['tips'])+f'</ul></div></section>'+discovery(lang,d,key)+f'<div class="wrap privacy-note"><p>{e(u["privacy"])}</p></div>'
 if key=='manifesto':
  old=LEGACY[lang]['manifesto'].replace('Fóscolo & Company Editora','Fóscolo & Company Edições')
  blocks=re.findall(r'<(?:p|h2|blockquote)\b[^>]*>[\s\S]*?</(?:p|h2|blockquote)>',old)
  return hero(d,d['manifestoTitle'],'',d['nav'][8],True)+'<article class="prose wrap manifesto-prose">'+''.join(blocks)+'</article>'+discovery(lang,d,key)
 if key=='now':
  a=d['now'];r=d['research'];j=d['journal']
  current=f'<section class="wrap section now-status"><div class="now-grid"><article class="now-card available"><p class="eyebrow">{e(s["status"])}</p><h2>{e(s["title"])}</h2><p>{e(s["summary"])}</p><p class="caption">{e(s["format"])} · {e(s["pages"])} · {e(s["price"])}</p>'+link(path(lang,'notes')+'#portuguese-edition',s['detailsCta'],'button dark')+link(ORDER_FORM,s['orderCta'],external=True)+'</article><article class="now-card available"><p class="eyebrow">{e(n["brTitle"])}</p><h2>Notes on Care, Risk & Knowledge</h2><p>{e(n["description"])}</p>'+link(path(lang,'notes'),a['bookCta'],'button dark')+'</article><article class="now-card editing"><p class="eyebrow">{e(a["editingTitle"])}</p><h2>Todos ou nenhum?</h2><p>{e(t["description"])}</p>'+link(path(lang,'todos'),a['processCta'],'button dark')+'</article></div></section>'
  research_now='<section class="paper-deep"><div class="wrap section">'+section_head('02',a['researchTitle'])+researchcards(d)+'<div class="actions">'+link(path(lang,'research'),a['researchCta'],'button dark')+'</div></div></section>'
  upcoming='<section class="wrap section">'+section_head('03',a['circulationTitle'])+'<div class="circulation-list">'+''.join(f'<article class="circulation-item"><p class="eyebrow">{e(meta)}</p><div><h3>{e(title)}</h3><p>{e(body)}</p></div></article>' for meta,title,body in r['circulation'][-1:])+'</div></section>'
  entry=journal_entries(d)[0]
  latest='<section class="ink-section"><div class="wrap section split"><div><p class="eyebrow">'+e(a['latestTitle'])+f'</p><h2>{e(entry["title"])}</h2></div><div><p class="lead">{e(entry["desc"])}</p>'+link(path(lang,entry['key']),a['journalCta'],'button gold')+'</div></div></section>'
  return hero(d,a['title'],a['intro'],site_update_label(lang))+current+research_now+upcoming+latest+discovery(lang,d,key)
 if key=='topics':
  q=d['topics']
  return hero(d,q['title'],q['intro'],q['nav'])+'<section class="wrap section"><p class="lead topic-prompt">'+e(q['prompt'])+'</p>'+topiccards(lang,d)+'</section>'+discovery(lang,d,key)
 if key=='search':
  q=d['search']
  return hero(d,q['title'],q['intro'],q['nav'])+'<section class="wrap search-topics">'+topicchips(lang,d)+'</section>'+f'<section class="wrap section search-archive" data-search-page data-lang="{lang}" data-empty="{e(q["noResults"])}" data-one="{e(q["result"])}" data-many="{e(q["results"])}" data-all="{e(q["all"])}" data-open="{e(u["explore"])}"><form class="search-form" role="search"><label for="site-search" class="eyebrow">{e(q["nav"])}</label><div class="search-form-row"><input id="site-search" name="q" type="search" autocomplete="off" placeholder="{e(q["placeholder"])}"><button class="button dark" type="submit">{e(q["button"])}</button></div></form><p class="search-privacy">{e(q["privacy"])}</p><div class="search-status" aria-live="polite"></div><div class="search-results"></div></section>'
 raise ValueError(key)

def title_for(key,d):
 if key=='home': return 'Fóscolo & Company Edições'
 if key=='notes': return d['secondEdition']['title'] if d['lang']=='pt-BR' else 'Notes on Care, Risk & Knowledge'
 if key=='todos': return 'Todos ou nenhum? — Livro I'
 if key=='essay': return d['journal']['originalTitle']
 if key=='article': return d['article']['title']
 if key=='research': return d['research']['title']
 if key=='search': return d['search']['title']
 if key=='now': return d['now']['title']
 if key=='topics': return d['topics']['title']
 if key in ARTICLE_DATA: return d[ARTICLE_DATA[key]]['title']
 post=blog_post(d,key)
 if post:return post['title']
 return d['nav'][NAV_INDEX[key]]

def desc_for(key,d):
 if key=='notes' and d['lang']=='pt-BR': return d['secondEdition']['summary']
 if key in ARTICLE_DATA: return d[ARTICLE_DATA[key]]['intro']
 post=blog_post(d,key)
 if post:return post['intro']
 if key=='essay': return d['journal']['originalDesc']
 if key=='article': return d['article']['intro']
 if key=='research': return d['research']['intro']
 if key=='search': return d['search']['intro']
 if key=='now': return d['now']['intro']
 if key=='topics': return d['topics']['intro']
 if key in d and isinstance(d[key],dict): return d[key].get('intro',d[key].get('description',d['home']['intro']))
 return d['home']['intro']

def page(lang,key,body,d,root=False):
 u=d['ui'];nav=d['nav'];canonical=ORIGIN+('/' if root else path(lang,key));title=title_for(key,d);desc=desc_for(key,d)
 active='journal' if key in {'journal','repertoire','essay','article','circulation','place','space','repertoire2'}|BLOG_POST_KEYS else ('catalog' if key in {'catalog','notes','todos'} else key)
 menu=[('catalog',nav[NAV_INDEX['catalog']]),('journal',nav[NAV_INDEX['journal']]),('research',d['research']['nav']),('about',nav[NAV_INDEX['about']]),('author',nav[NAV_INDEX['author']]),('contact',nav[NAV_INDEX['contact']])]
 navhtml=''.join(f'<a href="{path(lang,k)}"'+(' aria-current="page"' if k==active else '')+f'>{e(label)}</a>' for k,label in menu)
 languages=''.join(f'<a href="{path(l,key)}" lang="{DATA[l]["lang"]}" hreflang="{DATA[l]["lang"]}"'+(' aria-current="true"' if l==lang else '')+f'>{e({"pt":"PT","en":"EN","es":"ES","fr":"FR","zh":"中文"}[l])}</a>' for l in DATA if key in ROUTES[l])
 alternates=''.join(f'<link rel="alternate" hreflang="{DATA[l]["lang"]}" href="{ORIGIN+path(l,key)}">' for l in DATA if key in ROUTES[l])
 ogimg=ORIGIN+'/assets/images/'+('todos-forest.webp' if key in ['todos','article'] else ('notas-segunda-edicao.webp' if key in ['home','notes','catalog','press'] else 'notes-brasil.webp'))
 schema={'@context':'https://schema.org','@type':'CollectionPage' if key in {'search','now','topics'} else 'WebPage','name':title,'description':desc,'url':canonical,'inLanguage':d['lang'],'publisher':{'@type':'Organization','name':'Fóscolo & Company Edições','url':ORIGIN,'email':EMAIL,'sameAs':[INSTAGRAM]}}
 article_keys={'essay','article','circulation','place','space','repertoire2'}
 if key in article_keys:
  schema={'@context':'https://schema.org','@type':'Article','headline':title,'description':desc,'url':canonical,'inLanguage':d['lang'],'mainEntityOfPage':canonical,'author':{'@type':'Person','name':'Maria Carolina Fóscolo'},'publisher':{'@type':'Organization','name':'Fóscolo & Company Edições','url':ORIGIN}}
 if key in ['notes','todos']:
  schema['mainEntity']={'@type':'Book','name':title,'description':desc,'url':canonical,'author':{'@type':'Person','name':'Maria Carolina Fóscolo'},'inLanguage':'en' if key=='notes' else 'pt-BR','publisher':{'@type':'Organization','name':'Fóscolo & Company Edições'}}
  if key=='notes':
   if d['lang']=='pt-BR':
    s=d['secondEdition'];schema['mainEntity'].update({'bookFormat':'https://schema.org/Hardcover','numberOfPages':174,'isbn':s['isbn'],'inLanguage':'pt-BR','sameAs':[AMAZON_BR_SEARCH]})
   else:
    schema['mainEntity']['bookFormat']='https://schema.org/Paperback';schema['mainEntity']['numberOfPages']=64;schema['mainEntity']['sameAs']=[AMAZON_EN_PAPERBACK,'https://www.amazon.com/dp/B0H7L24BDH','https://www.amazon.com/dp/6502080553','https://www.amazon.com/dp/6502203957']
 if key=='author':
  schema['mainEntity']={'@type':'Person','name':'Maria Carolina Fóscolo','url':canonical,'sameAs':['https://orcid.org/0009-0000-6000-2751']}
 if key=='about':
  schema['mainEntity']={'@type':'Organization','name':'Fóscolo & Company Edições','url':ORIGIN,'email':EMAIL,'sameAs':[INSTAGRAM]}
 schema['breadcrumb']={'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':d['nav'][0],'item':ORIGIN+path(lang,'home')},{'@type':'ListItem','position':2,'name':title,'item':canonical}]}
 schema['isPartOf']={'@type':'WebSite','name':'Fóscolo & Company Edições','url':ORIGIN,'potentialAction':{'@type':'SearchAction','target':ORIGIN+path(lang,'search')+'?q={search_term_string}','query-input':'required name=search_term_string'}}
 footerlinks=''.join(link(path(lang,k),nav[NAV_INDEX[k]],'footer-link') for k in ['catalog','projects','manifesto','press','contact'])+link(path(lang,'now'),d['now']['nav'],'footer-link')+link(path(lang,'topics'),d['topics']['nav'],'footer-link')+link(path(lang,'search'),d['search']['nav'],'footer-link')+link('/feeds/'+lang+'.xml',d['search']['rssLabel'],'footer-link')
 return f'''<!doctype html>
<html lang="{d['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}{' | Fóscolo & Company' if key!='home' else ''}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#F5F2EB"><link rel="icon" href="/favicon.png"><link rel="canonical" href="{canonical}">{alternates}<link rel="alternate" hreflang="x-default" href="{ORIGIN+path('pt',key)}"><link rel="alternate" type="application/rss+xml" title="{e(d['search']['rssLabel'])}" href="/feeds/{lang}.xml"><meta property="og:type" content="website"><meta property="og:site_name" content="Fóscolo & Company Edições"><meta property="og:locale" content="{d['locale']}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{ogimg}"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/fonts/chinese.css"><link rel="stylesheet" href="/assets/site.css"><script src="/assets/site.js" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('</','<\\/')}</script></head>
<body><a class="skip-link" href="#main">{e(u['skip'])}</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="{path(lang,'home')}" aria-label="Fóscolo & Company — {e(nav[0])}"><img src="/assets/images/logo.png" width="240" height="85" alt="Fóscolo & Company Edições"></a><button class="menu-toggle" aria-expanded="false" aria-controls="main-nav" data-open="{e(u['open'])}" data-close="{e(u['close'])}" aria-label="{e(u['open'])}" hidden>{e(u['menu'])}<span aria-hidden="true"> +</span></button><nav id="main-nav" class="main-nav" aria-label="{e(u['menu'])}">{navhtml}</nav></div><div class="wrap language-bar"><div class="language-tools"><span>{e(u['edition'])}</span><a class="utility-link" href="{path(lang,'now')}"{(' aria-current="page"' if key=='now' else '')}>{e(d['now']['nav'])}</a><a class="utility-link" href="{path(lang,'topics')}"{(' aria-current="page"' if key=='topics' else '')}>{e(d['topics']['nav'])}</a><a class="archive-link" href="{path(lang,'search')}"{(' aria-current="page"' if key=='search' else '')}>{e(d['search']['nav'])}</a></div><nav aria-label="{e(u['languages'])}">{languages}</nav></div></header>
<main id="main">{body}</main><footer class="site-footer"><div class="wrap footer-grid"><div><p class="footer-wordmark">FÓSCOLO<br>& COMPANY<span>EDIÇÕES</span></p><p>{nl(d['home']['title'])}</p></div><nav aria-label="{e(u['more'])}">{footerlinks}</nav><div><p class="eyebrow">{e(d['contact']['location'])}</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>{link(INSTAGRAM,'Instagram','footer-link',True)}</div></div><div class="wrap footer-bottom"><span>© 2026{'–'+str(BUILD_YEAR) if BUILD_YEAR>2026 else ''} Fóscolo & Company Edições. {e(u['rights'])}</span><span>{e(site_update_label(lang))}</span></div></footer></body></html>'''

def build():
 outputs=[]
 search_dir=ROOT/'assets'/'search';search_dir.mkdir(parents=True,exist_ok=True)
 feed_dir=ROOT/'feeds';feed_dir.mkdir(parents=True,exist_ok=True)
 for lang,d in DATA.items():
  docs=[]
  for key,slug in ROUTES[lang].items():
   if key in BLOG_POST_KEYS and blog_post(d,key) is None: continue
   body=content(lang,key,d)
   dest=ROOT/lang/(slug+'.html');dest.parent.mkdir(exist_ok=True);dest.write_text(page(lang,key,body,d));outputs.append(path(lang,key))
   if key not in {'home','search'}:
    meta,title,desc=route_meta(d,key)
    docs.append({'key':key,'meta':plain(meta),'title':plain(title),'desc':plain(desc),'url':path(lang,key),'text':plain(body)})
  (search_dir/f'{lang}.json').write_text(json.dumps(docs,ensure_ascii=False,separators=(',',':')))
  (feed_dir/f'{lang}.xml').write_text(rss_feed(lang,d))
 (ROOT/'index.html').write_text(page('pt','home',content('pt','home',DATA['pt']),DATA['pt'],root=True))
 (ROOT/'404.html').write_text('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Página não encontrada | Fóscolo & Company</title><link rel="stylesheet" href="/assets/fonts/chinese.css"><link rel="stylesheet" href="/assets/site.css"></head><body><main class="wrap page-hero"><p class="eyebrow">404</p><h1>Esta página mudou de lugar.</h1><p>Encontre livros, leituras e informações da editora a partir da página inicial.</p><a class="button dark" href="/pt/index.html">Ir para o início</a></main></body></html>')
 sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{ORIGIN+p}</loc><lastmod>{BUILD_DATE}</lastmod></url>\n' for p in ['/']+outputs)+'</urlset>\n'
 (ROOT/'sitemap.xml').write_text(sitemap)
 (ROOT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n')
 (ROOT/'.nojekyll').touch()
 print(f'Built {len(outputs)+2} HTML pages in {len(DATA)} languages.')

if __name__=='__main__': build()

