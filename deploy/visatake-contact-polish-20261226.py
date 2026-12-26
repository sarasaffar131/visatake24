#!/usr/bin/env python3
from pathlib import Path
import subprocess as s, shutil
p=Path('/opt/voyavisa')
w=p/'deploy/visatake-contact-polish-20261226'
index=p/'frontend/index.html'
old=p/'frontend/public/visatake-night-v2.css'
new=p/'frontend/public/visatake-night-v3.css'
extra="\n/* Give the three landlines a dedicated row; two social methods share the next. */\nhtml:has(.hero-wrap),html:has(main > .container.page):not(:has(main form,.dashboard-content)){background:#0b1018}\nbody:has(main > .container.page):not(:has(main form,.dashboard-content)){min-height:100vh}\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]){grid-template-columns:repeat(6,minmax(0,1fr))}\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]) > a{grid-column:span 3}\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]) > a[href^=\"tel:\"]{grid-column:span 2;color:#ffdc63;border-color:#a08b52}\n@media(max-width:700px){\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]){grid-template-columns:minmax(0,1fr)}\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]) > a,main .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid:has(> a[href^=\"tel:\"]) > a[href^=\"tel:\"]{grid-column:span 1}\n}\n"
assert index.is_file() and old.is_file() and not new.exists() and not w.exists()
def run(*a):
    print('RUN',*a,flush=True); s.run(a,cwd=p,check=True)
def patch(t):
    assert t.count(old.name)==1
    return t.replace(old.name,new.name)
w.mkdir()
si=patch(index.read_text())
shutil.copy2(index,w/'source-index.backup.html')
backup='voyavisa-frontend:pre-contact-polish-20261226'
image='voyavisa-frontend:contact-polish-20261226'
prod='voyavisa-frontend:production'
actual=s.check_output(['docker','inspect','-f','{{.Image}}','voyavisa-frontend'],text=True).strip()
run('docker','tag',actual,backup)
run('docker','cp','voyavisa-frontend:/usr/share/nginx/html/index.html',str(w/'index.html'))
shutil.copy2(w/'index.html',w/'live-index.backup.html')
(w/'index.html').write_text(patch((w/'index.html').read_text()))
run('docker','cp','voyavisa-frontend:/usr/share/nginx/html/'+old.name,str(w/old.name))
assert (w/old.name).read_bytes()==old.read_bytes()
css=old.read_text()+'\n'+extra
(w/new.name).write_text(css)
(w/'Dockerfile').write_text('FROM '+backup+'\nCOPY --chmod=644 index.html '+new.name+' /usr/share/nginx/html/\n')
run('docker','build','--pull=false','-t',image,str(w))
compose=['docker','compose','-f','docker-compose.yml','-f','compose.production.yml','up','-d','--no-build','--no-deps','--wait','frontend']
try:
    new.write_text(css); index.write_text(si)
    run('docker','tag',image,prod); run(*compose)
except Exception:
    shutil.copy2(w/'source-index.backup.html',index)
    new.unlink(missing_ok=True)
    run('docker','tag',backup,prod); run(*compose)
    raise
print('CONTACT GRID POLISHED',flush=True)
