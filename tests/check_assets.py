from pathlib import Path
import json, subprocess, tempfile, sys, hashlib
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
modules=[p for p in root.iterdir() if p.is_dir() and p.name.startswith('openrest')]
for name in ['openrest-ui.css','openrest-ui.js','openrest-icon.png']:
 assert len({hashlib.sha256((p/name).read_bytes()).hexdigest() for p in modules})==1,name
assert json.loads((root/'openrest-dataset/docs/schema.json').read_text(encoding='utf-8'))==json.loads((root/'openrest-ontology/docs/source-schema.json').read_text(encoding='utf-8'))
count=0
for p in modules:
 for js in p.glob('*.js'):
  subprocess.run(['node','--check',str(js)],check=True);count+=1
 for f in p.rglob('*.html'):
  s=BeautifulSoup(f.read_text(encoding='utf-8'),'html.parser')
  for a in s.find_all(['a','link','script','img']):
   u=a.get('href') or a.get('src') or '';parts=urlsplit(u)
   if not parts.scheme and not parts.netloc and parts.path:
    target=(f.parent/unquote(parts.path)).resolve();assert target.exists(),(f,u)
    if not parts.scheme and not parts.netloc and parts.fragment and (not parts.path or target.is_dir() or target.suffix=='.html'):
     page=(target/'index.html' if target.is_dir() else target) if parts.path else f
     assert BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser').find(id=unquote(parts.fragment)),(f,u)
  for sc in s.find_all('script',src=False):
   if sc.get('type','text/javascript') not in ['text/javascript','application/javascript','module']:continue
   with tempfile.NamedTemporaryFile(suffix='.js',mode='w',encoding='utf-8') as tmp:
    tmp.write(sc.get_text());tmp.flush();subprocess.run(['node','--check',tmp.name],check=True);count+=1
print('PASS common assets, source schema, relative links, JS syntax',count)
sys.path.insert(0,str(root/'openrest-dataset/tools'))
import candidates
total,located=candidates.verify(root/'openrest-dataset/data')
assert total>=11 and located<=total
# Every page that lists candidate layers must know all of them.
for page in ('openrest/index.html','openrest-dataset/seed.html','openrest-collector/app.js'):
 text=(root/page).read_text(encoding='utf-8')
 for layer in candidates.LAYERS:assert layer+'.json' in text,(page,layer)
print('PASS candidate layers separate and consistent')

# Public apps may link to one another, but never to the project portal or research modules.
allowed={'openrest-map','openrest-collector'}
for module in sorted(allowed):
 for page in (root/module).rglob('*.html'):
  s=BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser')
  nav=s.select('.or-nav a');assert len(nav)==2,page
  assert s.select_one('.or-brand').name=='div',page
  for a in s.select('a[href]'):
   u=urlsplit(a['href'])
   if not u.scheme and not u.netloc and u.path:
    dest=(page.parent/unquote(u.path)).resolve().relative_to(root)
    assert dest.parts[0] in allowed,(page,a['href'])
  ids=[e['id'] for e in s.select('[id]')];assert len(ids)==len(set(ids)),page
print('PASS public navigation boundary and unique public page IDs')
