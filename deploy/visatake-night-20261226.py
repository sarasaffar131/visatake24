#!/usr/bin/env python3
"""Stage a front-end-only theme from the current deployed image. Roll back on failure."""
from pathlib import Path
import subprocess as s, shutil
p=Path('/opt/voyavisa')
w=p/'deploy/visatake-night-20261226'
i=p/'frontend/index.html'
c=p/'frontend/public/visatake-night-v1.css'
css="/* VisaTake night theme - 2026-12-26. Home scope; transactional forms untouched. */\nbody:has(.hero-wrap){--surface:#152030;--ink:#f1f5f9;--muted:#b7c6d8;--mint:#101c2c;--border:#2b4059;--green:#80d4ff;--dark-green:#80d4ff;--brand-black:#080d15;--brand-yellow:#ffdc63;--shadow:0 12px 28px #0005;background:#0b1018;color:var(--ink)}\n.site-header,.footer{background:#080d15;border-color:#26364a}.site-header .nav-links a.active,.site-header .nav-links a:hover{color:#83d5ff}\nbody:has(.hero-wrap) .hero{--airport-tint:linear-gradient(180deg,#112743,#22648d 54%,#12314d 77%,#101722 79%);background-image:linear-gradient(270deg,#080d15fa,#0d182ac9 42%,transparent 77%),var(--airport-tint),var(--airport-art);border:1px solid #2b4059}\nbody:has(.hero-wrap) .hero h1{color:#ecf7ff}body:has(.hero-wrap) .hero h1 em{color:#ffdc63}body:has(.hero-wrap) .hero-kicker{border-color:#eb5063;color:#f1f5f9}\nbody:has(.hero-wrap) .button.primary,body:has(.hero-wrap) .hero-cta.button{background:#ffdc63;border-color:#ffdc63;color:#111a28;box-shadow:0 4px 16px #ffdc6320}body:has(.hero-wrap) .button.primary:hover{background:#fff0a1;color:#111a28}\nbody:has(.hero-wrap) .hero-search{background:#152030;border-color:#2b4059;color:#f1f5f9}body:has(.hero-wrap) .hero-search select{background:#152030;color:#e6f1ff;color-scheme:dark;appearance:auto}body:has(.hero-wrap) .hero-search svg{color:#80d4ff}body:has(.hero-wrap) .hero-search .button svg{color:#111a28}\nbody:has(.hero-wrap) main h2,body:has(.hero-wrap) .service-card h3{color:#8bd7ff}body:has(.hero-wrap) .section-soft,body:has(.hero-wrap) .benefits{background:#101c2c;border-color:#2b4059}body:has(.hero-wrap) .panel,body:has(.hero-wrap) .faq-list details{background:#152030;border-color:#2b4059;color:#f1f5f9}body:has(.hero-wrap) .soft-icon{background:#1d3047;color:#80d4ff}body:has(.hero-wrap) .green-link{color:#80d4ff}body:has(.hero-wrap) .button.outline{background:#152030;color:#92d9ff;border-color:#3c5775}body:has(.hero-wrap) .cta-band{background:linear-gradient(120deg,#142b48,#0a101b);border-color:#365474}body:has(.hero-wrap) .mobile-contact-panel{background:#152030;color:#f1f5f9}\n@media(max-width:650px){body:has(.hero-wrap) .hero{background:#080d15}body:has(.hero-wrap) .hero .takeoff-scene{background-image:var(--airport-tint),var(--airport-art)}}\n"
link='<link rel="stylesheet" href="/visatake-night-v1.css">'
def patch(t):
    assert t.count('</head>')==1 and 'visatake-night-v1.css' not in t
    return t.replace('</head>',link+'\n</head>')
def run(*a):
    print('RUN',*a,flush=True)
    s.run(a,cwd=p,check=True)
assert i.is_file() and not c.exists() and not w.exists()
assert (p/'compose.production.yml').is_file()
old=i.read_text()
new=patch(old)
w.mkdir()
shutil.copy2(i,w/'source-index.backup.html')
backup='voyavisa-frontend:pre-night-20261226'
image='voyavisa-frontend:night-20261226'
prod='voyavisa-frontend:production'
actual=s.check_output(['docker','inspect','-f','{{.Image}}','voyavisa-frontend'],text=True).strip()
run('docker','tag',actual,backup)
run('docker','cp','voyavisa-frontend:/usr/share/nginx/html/index.html',str(w/'index.html'))
shutil.copy2(w/'index.html',w/'live-index.backup.html')
(w/'index.html').write_text(patch((w/'index.html').read_text()))
(w/'visatake-night-v1.css').write_text(css)
(w/'Dockerfile').write_text('FROM '+backup+'\nCOPY --chmod=644 visatake-night-v1.css index.html /usr/share/nginx/html/\n')
run('docker','build','--pull=false','-t',image,str(w))
compose=['docker','compose','-f','docker-compose.yml','-f','compose.production.yml','up','-d','--no-build','--no-deps','--wait','frontend']
try:
    c.write_text(css)
    i.write_text(new)
    run('docker','tag',image,prod)
    run(*compose)
except Exception:
    shutil.copy2(w/'source-index.backup.html',i)
    c.unlink(missing_ok=True)
    run('docker','tag',backup,prod)
    run(*compose)
    raise
print('VISATAKE NIGHT DEPLOYED; previous image preserved:',backup,flush=True)
