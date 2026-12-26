#!/usr/bin/env python3
"""Add three verified public service URLs to sitemap; improve footer and consultation CTA contrast."""
from pathlib import Path
import subprocess as s, shutil, xml.etree.ElementTree as ET
p=Path('/opt/voyavisa')
w=p/'deploy/visatake-seo-20261226'
css=p/'frontend/public/visatake-night-v1.css'
sitemap=p/'frontend/public/sitemap.xml'
names=('passport-pickup','visa-verification','embassy-booking')
urls=['https://visatake.ir/services/'+n for n in names]
patch_css='\n/* Accessible footer and consultation action */\n.footer p{color:#b7c6d8}\nbody:has(.hero-wrap) a.button[href="/services/consultation"]{background:#ffdc63;border-color:#ffdc63;color:#111a28}\n'
def add_urls(text):
    root=ET.fromstring(text)
    present={x.text for x in root.findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
    missing=[u for u in urls if u not in present]
    assert text.count('</urlset>')==1
    text=text.replace('</urlset>',''.join('  <url><loc>'+u+'</loc></url>\n' for u in missing)+'</urlset>')
    ET.fromstring(text)
    return text,len(missing)
def run(*a):
    print('RUN',*a,flush=True)
    s.run(a,cwd=p,check=True)
assert css.is_file() and sitemap.is_file() and not w.exists()
w.mkdir()
for f in (css,sitemap):
    shutil.copy2(f,w/(f.name+'.source-backup'))
assert 'Accessible footer and consultation action' not in css.read_text()
new_css=css.read_text()+patch_css
new_map,source_added=add_urls(sitemap.read_text())
backup='voyavisa-frontend:pre-seo-20261226'
image='voyavisa-frontend:seo-20261226'
prod='voyavisa-frontend:production'
actual=s.check_output(['docker','inspect','-f','{{.Image}}','voyavisa-frontend'],text=True).strip()
run('docker','tag',actual,backup)
for f in (css,sitemap):
    run('docker','cp','voyavisa-frontend:/usr/share/nginx/html/'+f.name,str(w/f.name))
    shutil.copy2(w/f.name,w/(f.name+'.live-backup'))
live_css=w/css.name
live_map=w/sitemap.name
assert 'Accessible footer and consultation action' not in live_css.read_text()
live_css.write_text(live_css.read_text()+patch_css)
new_live_map,live_added=add_urls(live_map.read_text())
assert live_added==3
live_map.write_text(new_live_map)
(w/'Dockerfile').write_text('FROM '+backup+'\nCOPY --chmod=644 visatake-night-v1.css sitemap.xml /usr/share/nginx/html/\n')
run('docker','build','--pull=false','-t',image,str(w))
compose=['docker','compose','-f','docker-compose.yml','-f','compose.production.yml','up','-d','--no-build','--no-deps','--wait','frontend']
try:
    css.write_text(new_css)
    sitemap.write_text(new_map)
    run('docker','tag',image,prod)
    run(*compose)
except Exception:
    for f in (css,sitemap): shutil.copy2(w/(f.name+'.source-backup'),f)
    run('docker','tag',backup,prod)
    run(*compose)
    raise
print('SEO and contrast deployed; sitemap URLs added:',live_added,flush=True)
