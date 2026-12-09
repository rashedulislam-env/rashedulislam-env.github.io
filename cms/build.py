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
for p in (C/'pages').glob('*.json'):
 d=load(p);s=soup(p.stem+'.html');replace(s.main,body(d['body']));s.title.string=d['title'];write(p.stem+'.html',s)
for slug,d in blogs:
 path='insights/'+slug+'.html'; existing=(T/path).exists();s=soup(path if existing else 'insights/environmental-traceability-textile-manufacturing.html');a=s.select_one('.article-wrap');title(s,d['title'],path)
 if existing and a.select_one('.prose') and a.select_one('.lede') and a.select_one('.article-meta'):
  a.h1.string=d['title'];a.select_one('.lede').string=d['summary'];replace(a.select_one('.prose'),body(d['body']));m=a.select_one('.article-meta');m.string=d['date_label'] if m else ''
  for f in a.select('figure.editorial-photo'):f.decompose()
  if d.get('cover'):a.select_one('.lede').insert_after(B(f'<figure class="editorial-photo"><img src="{esc(url(d["cover"]))}" alt="{esc(d["title"])}"></figure>','html.parser'))
 else:
  replace(a,f'<div class="kicker-row">{esc(d["category"])}</div><h1 class="article-title">{esc(d["title"])}</h1><p class="lede">{esc(d["summary"])}</p><p class="article-meta">{esc(d.get("date_label",""))}</p>'+ (f'<figure class="editorial-photo"><img src="{esc(url(d["cover"]))}" alt=""></figure>' if d.get('cover') else '')+f'<div class="prose">{body(d["body"])}</div><a href="/insights.html">← All insights</a>')
 write(path,s)
for slug,d in projects:
 path='project-'+slug+'.html';s=soup(path if (T/path).exists() else 'project-flood-risk.html');title(s,d['title'],path);s.h1.string=d['title'];s.select_one('.lede').string=d['details'];a=s.select_one('.article-wrap');replace(a,(f'<figure><img style="max-width:100%" src="{esc(url(d["cover"]))}" alt="Project figure"></figure>' if d.get('cover') else '')+body(d['body']));write(path,s)
def card(slug,d):return f'<a class="card project-card" href="/project-{esc(slug)}.html">'+(f'<img class="project-image" src="{esc(url(d["cover"]))}" alt="Project figure">' if d.get('cover') else '<div class="project-placeholder">Research &amp; engineering</div>')+f'<span class="tag">{esc(d["category"])}</span><h3>{esc(d["title"])}</h3><p>{esc(d["details"])}</p><p>{esc(d["summary"])}</p><span class="card-link">Project details →</span></a>'
s=soup('projects.html');replace(s.select_one('.grid-3'),''.join(card(*x) for x in projects));write('projects.html',s)
s=soup('insights.html');s.select_one('.section-head h2').string=f'{len(blogs)} professional insights.';replace(s.select_one('.insights-grid'),''.join(f'<article class="insight-card" data-context="{esc(d.get("context",""))}">'+(f'<div class="insight-thumb"><img src="{esc(url(d["cover"]))}" alt=""></div>' if d.get('cover') else '')+f'<div class="insight-body"><div class="insight-meta">{esc(d["category"])}</div><h3>{esc(d["title"])}</h3><p>{esc(d["summary"])}</p><a class="card-link" href="/insights/{esc(slug)}.html">Read Article →</a></div></article>' for slug,d in blogs));write('insights.html',s)
s=soup('index.html');d=load(C/'profile.json');s.select_one('.portrait')['src']=url(d['photo']);s.select_one('.btn.ghost')['href']=url(d['resume']);s.select_one('.summary').string=d['intro'];replace(s.select_one('.project-card').parent,''.join(card(*x) for x in projects[:3]));s.find('a',string='Explore all seven projects →').string='Explore all projects →';write('index.html',s)
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://mdrashedulislam.com/'+str(p.relative_to(OUT))+'</loc></url>' for p in sorted(OUT.rglob('*.html')) if 'admin' not in p.parts)+'</urlset>')
