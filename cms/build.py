from pathlib import Path as P
from bs4 import BeautifulSoup as B
import json, shutil, re, html, mistune
ROOT=P(__file__).resolve().parent.parent
import os
os.chdir(ROOT)
OUT=P('dist'); shutil.rmtree(OUT,ignore_errors=True); OUT.mkdir()
for name in ['assets','admin','styles.css','script.js','CNAME','robots.txt','.nojekyll']:
 p=P(name); dest=OUT/p
 if p.is_dir():shutil.copytree(p,dest)
 elif p.exists():shutil.copy(p,dest)
for p in P('.').iterdir():
 if p.is_file() and p.suffix.lower() in ['.jpg','.jpeg','.png','.pdf','.webp']:shutil.copy(p,OUT/p)
T=P('cms/templates'); C=P('cms/content')
def load(p):return json.loads(p.read_text())
def soup(p):return B((T/p).read_text(),'html.parser')
def write(p,s):
 d=OUT/p;d.parent.mkdir(parents=True,exist_ok=True);d.write_text(str(s))
def replace(node,content):node.clear();node.append(B(content,'html.parser'))
def esc(x):return html.escape(str(x),quote=True)
def body(x):return mistune.create_markdown(escape=False,plugins=["table"])(x)
def entries(folder):return sorted([(p.stem,load(p)) for p in (C/folder).glob('*.json')],key=lambda x:(x[1].get('order',999),x[0]))
def url(p):return '/'+p.lstrip('/') if p else ''
def title(s,t,path):s.title.string=t+' | Md Rashedul Islam';s.select_one('link[rel=canonical]')['href']='https://mdrashedulislam.com/'+path
blogs=entries('blogs'); projects=entries('projects')
visible_blogs=[x for x in blogs if x[1].get('visible',True)]
visible_projects=[x for x in projects if x[1].get('visible',True)]
for p in (C/'pages').glob('*.json'):
 d=load(p);s=soup(p.stem+'.html');replace(s.main,body(d['body']));s.title.string=d['title'];write(p.stem+'.html',s)
for slug,d in visible_blogs:
 path='insights/'+slug+'.html'; existing=(T/path).exists();s=soup(path if existing else 'insights/environmental-traceability-textile-manufacturing.html');a=s.select_one('.article-wrap');title(s,d['title'],path)
 if existing and a.select_one('.prose') and a.select_one('.lede') and a.select_one('.article-meta'):
  a.h1.string=d['title'];a.select_one('.lede').string=d['summary'];replace(a.select_one('.prose'),body(d['body']));m=a.select_one('.article-meta');m.string=d.get('date_label','') if m else ''
  for f in a.select('figure.editorial-photo'):f.decompose()
  if d.get('cover'):a.select_one('.lede').insert_after(B(f'<figure class="editorial-photo"><img src="{esc(url(d["cover"]))}" alt="{esc(d["title"])}"></figure>','html.parser'))
 else:
  replace(a,f'<div class="kicker-row">{esc(d["category"])}</div><h1 class="article-title">{esc(d["title"])}</h1><p class="lede">{esc(d["summary"])}</p><p class="article-meta">{esc(d.get("date_label",""))}</p>'+ (f'<figure class="editorial-photo"><img src="{esc(url(d["cover"]))}" alt=""></figure>' if d.get('cover') else '')+f'<div class="prose">{body(d["body"])}</div><a href="/insights.html">← All insights</a>')
 write(path,s)
for slug,d in visible_projects:
 path='project-'+slug+'.html';s=soup(path if (T/path).exists() else 'project-flood-risk.html');title(s,d['title'],path);s.h1.string=d['title'];s.select_one('.lede').string=d['details'];a=s.select_one('.article-wrap');replace(a,(f'<figure><img style="max-width:100%" src="{esc(url(d["cover"]))}" alt="Project figure"></figure>' if d.get('cover') else '')+body(d['body']));write(path,s)
def card(slug,d):return f'<a class="card project-card" href="/project-{esc(slug)}.html">'+(f'<img class="project-image" src="{esc(url(d["cover"]))}" alt="Project figure">' if d.get('cover') else '<div class="project-placeholder">Research &amp; engineering</div>')+f'<span class="tag">{esc(d["category"])}</span><h3>{esc(d["title"])}</h3><p>{esc(d["details"])}</p><p>{esc(d["summary"])}</p><span class="card-link">Project details →</span></a>'
s=soup('projects.html');replace(s.select_one('.grid-3'),''.join(card(*x) for x in visible_projects));write('projects.html',s)
s=soup('insights.html');s.select_one('.section-head h2').string=f'{len(visible_blogs)} professional insights.';replace(s.select_one('.insights-grid'),''.join(f'<article class="insight-card" data-context="{esc(d.get("context",""))}">'+(f'<div class="insight-thumb"><img src="{esc(url(d["cover"]))}" alt=""></div>' if d.get('cover') else '')+f'<div class="insight-body"><div class="insight-meta">{esc(d["category"])}</div><h3>{esc(d["title"])}</h3><p>{esc(d["summary"])}</p><a class="card-link" href="/insights/{esc(slug)}.html">Read Article →</a></div></article>' for slug,d in visible_blogs));write('insights.html',s)
s=soup('index.html');d=load(C/'profile.json');s.select_one('.portrait')['src']=url(d['photo']);s.select_one('.btn.ghost')['href']=url(d['resume']);s.select_one('.summary').string=d['intro'];replace(s.select_one('.project-card').parent,''.join(card(*x) for x in [x for x in visible_projects if x[1].get("featured",False)][:3]));s.find('a',string='Explore all seven projects →').string='Explore all projects →';write('index.html',s)
# Apply structured editor fields without changing original layout.
manifest=load(C/'editor-manifest.json'); settings=load(C/'settings.json')
for path in OUT.rglob('*.html'):
 if 'admin' in path.parts:continue
 s=B(path.read_text(),'html.parser'); n=path.stem
 if n in manifest:
  data=load(C/'editor'/f'{n}.json'); spec=manifest[n]
  original=B(spec['markup'],'html.parser'); root=original.main or original
  for i,(key,mapping) in enumerate(spec['sections']):
   sec=root.select_one(f'[data-cms-section="{key}"]'); live=s.main.find_all('section',recursive=False)[i]; values=data[key]
   # Transfer field edits using matching structural paths; dynamic sections retain generated cards.
   for k,attr in mapping:
    node=sec.select_one(f'[data-cms-field="{k}"]'); chain=[]; cur=node
    while cur is not sec:
     parent=cur.parent; chain.append(parent.find_all(recursive=False).index(cur));cur=parent
    target=live
    try:
     for idx in reversed(chain):target=target.find_all(recursive=False)[idx]
    except IndexError:continue
    if target.name!=node.name:continue
    value=values.get(k,'')
    if attr=='leading_text':
     from bs4 import NavigableString
     for child in list(target.contents):
      if isinstance(child,NavigableString):child.extract()
     target.insert(0,value)
    elif attr=='text':target.string=value
    else:target[attr]=value
   if not values.get('visible',True):live['hidden']='hidden'
  if n=='publications':
   items=data['publications']; replace(s.select_one('.pub-list'),''.join(f'<article class="pub"><span class="tag">{esc(x["category"])}</span><h3>{esc(x["title"])}</h3><p class="meta">{esc(x["details"])}</p><div class="links">'+''.join(f'<a href="{esc(a["url"])}" rel="noopener" target="_blank">{esc(a["label"])}</a>' for a in x.get('links',[]))+'</div></article>' for x in items));s.select_one('.section-head h2').string=f'{len(items)} publications'
  for seo in settings['seo']:
   if seo['page']==n:
    s.title.string=seo['title']; m=s.select_one('meta[name=description]')
    if m:m['content']=seo.get('description','')
 if n=='index':
  featured=[(slug,d) for slug,d in visible_blogs if d.get('featured',False)][:3]
  if featured:
   s.main.append(B('<section class="section"><div class="container"><div class="section-head"><h2>Featured insights</h2></div><div class="grid-3">'+''.join(f'<a class="card" href="/insights/{esc(slug)}.html"><h3>{esc(d["title"])}</h3><p>{esc(d["summary"])}</p></a>' for slug,d in featured)+'</div></div></section>','html.parser'))
 if n=='insights':s.select_one('.section-head h2').string=f'{len(visible_blogs)} professional insights.'
 if s.select_one('.nav-links'):
  replace(s.select_one('.nav-links'),''.join(f'<a href="/{esc(x["path"].lstrip("/"))}"'+(' class="cta"' if x['path']=='contact.html' else '')+f'>{esc(x["label"])}</a>' for x in settings['navigation'] if x.get('visible',True)))
 path.write_text(str(s))
# Selected theme variables, validated before insertion.
colors={k:settings[k] for k in ['primary','accent'] if re.fullmatch(r'#[0-9a-fA-F]{6}',settings.get(k,''))}
fonts={'system':'Inter,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif','Arial':'Arial,sans-serif','Georgia':'Georgia,serif','Verdana':'Verdana,sans-serif'}
with (OUT/'styles.css').open('a') as css:
 css.write('\n:root{--green:'+colors.get('primary','#0f4b3b')+';--green2:'+colors.get('accent','#1f6b55')+'}body{font-family:'+fonts.get(settings['font'],fonts['system'])+'}[hidden]{display:none!important}\n')
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://mdrashedulislam.com/'+str(p.relative_to(OUT))+'</loc></url>' for p in sorted(OUT.rglob('*.html')) if 'admin' not in p.parts)+'</urlset>')
