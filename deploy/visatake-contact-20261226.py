#!/usr/bin/env python3
"""Rebuild actual source with contact corrections; retain active design assets, backup and rollback."""
from pathlib import Path
import subprocess as s, shutil, re, uuid
p=Path('/opt/voyavisa')
f=p/'frontend'
w=p/'deploy/visatake-contact-20261226'
src=f/'src/components/mobile-contact.tsx'
pages=f/'src/features/public/pages.tsx'
index=f/'index.html'
current_css=f/'public/visatake-night-v1.css'
new_css=f/'public/visatake-night-v2.css'
old_label='visatake-night-v1.css'
new_label='visatake-night-v2.css'
extra_css="/* Visatake design corrections; review and append after the existing night stylesheet. */\n/* White passenger aircraft, with gray shading and dark cabin windows. */\n.takeoff-plane [fill=\"#EAF0F6\"] { fill: #ffffff; }\n.takeoff-plane [fill=\"#9db0c8\"] { fill: #eef3f8; }\n.takeoff-plane [fill=\"#a7bbd1\"] { fill: #dce6ef; }\n.takeoff-plane [fill=\"#142B49\"] { fill: #172d43; }\n.takeoff-plane [stroke=\"#142B49\"] { stroke: #172d43; }\n.takeoff-plane [stroke=\"#C6A15B\"] { stroke: #a4b7cb; }\n\n/* Keep the contact popover legible on all public routes, including the dark home. */\nbody .mobile-contact-panel,\nbody:has(.hero-wrap) .mobile-contact-panel {\n  background:#152030; border-color:#3c5775; color:#f1f5f9;\n  width:min(19rem, calc(100vw - 2rem));\n  padding:0.5rem;\n  box-shadow:0 12px 32px #0007;\n}\nbody .mobile-contact-panel a,\nbody:has(.hero-wrap) .mobile-contact-panel a {\n  color:#f1f5f9; font-size:0.95rem; font-weight:600; min-height:44px;\n  gap:0.75rem; padding:0.65rem 0.85rem; text-decoration:none;\n}\nbody .mobile-contact-panel a svg { color:#8bd7ff; flex-shrink:0; }\nbody .mobile-contact-panel a img { filter:brightness(0) invert(1); flex-shrink:0; }\nbody .mobile-contact-panel a:hover,\nbody .mobile-contact-panel a:focus-visible {\n  background:#263b53; color:#ffdc63;\n}\nbody .mobile-contact-panel a:focus-visible { outline:2px solid #ffdc63; }\n/* Contact and consultation information panels align with the page container. */\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) {\n  max-width:none; width:100%; box-sizing:border-box;\n}\nmain .container.page > article.panel.prose:has(> section[aria-label=\"راه‌های مشاوره رایگان\"]) .grid {\n  grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));\n}\n\n/* Public non-transactional pages: follow home palette and container sizing. */\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) {\n  --surface:#152030;--ink:#f1f5f9;--muted:#b7c6d8;--mint:#101c2c;\n  --border:#2b4059;--green:#80d4ff;--dark-green:#80d4ff;\n  --brand-black:#080d15;--brand-yellow:#ffdc63;--sky-surface:#152030;\n  --shadow:0 12px 28px #0005;background:#0b1018;color:var(--ink);\n}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main { min-height:60vh; }\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main h1,\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main h2,\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main h3 {color:#8bd7ff}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main :is(p,.breadcrumbs,.muted) {color:#b7c6d8}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main :is(.panel,.faq-list details,.search-box,.state) {background:#152030;color:#f1f5f9;border-color:#2b4059}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main :is(.green-link,.breadcrumbs a) {color:#8bd7ff}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main .soft-icon {background:#1d3047;color:#80d4ff}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main .button.outline {background:#152030;color:#eaf4ff;border-color:#3c5775}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main .button.outline:hover {background:#263b53;border-color:#8bd7ff;color:#ffdc63}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main .button.primary {background:#ffdc63;color:#111a28;border-color:#ffdc63}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main :is(input,select,textarea) {color:#f1f5f9;background:#152030;border-color:#3c5775;color-scheme:dark}\nbody:has(main > .container.page):not(:has(main form, .dashboard-content)) main :is(input,textarea)::placeholder {color:#b7c6d8}\nmain .container.page > article.panel.prose {width:100%;max-width:none;box-sizing:border-box}\n.company-address {border-top:1px solid var(--border);padding-block-start:1.2rem;margin-block-start:0.7rem;}\n.company-address h2 {font-size:1.1rem;margin:0 0 .45rem;}\n.company-address address {font-style:normal;line-height:1.9;color:var(--ink);}\nmain .button[href^=\"tel:\"] {direction:ltr; unicode-bidi:isolate;font-variant-numeric:tabular-nums;}\n.mobile-contact-panel a[href^=\"tel:\"] {direction:ltr;unicode-bidi:isolate;font-variant-numeric:tabular-nums;}\n@media(max-width:650px){.company-address{padding-block-start:1rem}main .container.page > article.panel.prose{padding:1rem}}\n"
office='تهران، نیاوران، خیابان موحد دانش، نرسیده به سه‌راه اقدسیه، پلاک ۱۲۸، طبقه همکف، واحد ۳'
def run(*a, timeout=480):
    print('RUN',*a,flush=True)
    s.run(a,cwd=p,check=True,timeout=timeout)
def out(*a):
    return s.check_output(a,cwd=p,text=True).strip()
def once(t,a,b):
    assert t.count(a)==1, ('Unexpected source occurrence',a,t.count(a))
    return t.replace(a,b,1)
def patch_contacts(t):
    t=once(t,'Phone, Smartphone, X','Phone, X')
    lines=t.splitlines(keepends=True)
    removed_mobile=removed_phone=added=0
    new=[]
    for line in lines:
        if line.startswith('const mobile = '):
            removed_mobile+=1; continue
        if line.startswith('const phone = '):
            removed_phone+=1; continue
        if 'href: mobile ?' in line and 'Icon: Smartphone' in line:
            for number in ['02126127043','02126127984','02126126315']:
                new.append('  { label: "'+number[:3]+'-'+number[3:]+'", href: "tel:+98'+number[1:]+'", Icon: Phone },\\n'.replace('\\n','\n'))
            added+=1; continue
        if 'href: phone ?' in line and 'Icon: Phone' in line:
            continue
        new.append(line)
    assert (removed_mobile,removed_phone,added)==(1,1,1)
    t=''.join(new)
    assert 'href: mobile ?' not in t and 'href: phone ?' not in t and 'Smartphone' not in t
    t=once(t,'export function ConsultationContacts() {','export function ConsultationContacts({ showAddress = false }: { showAddress?: boolean }) {')
    marker='    </section>'
    assert t.count(marker)==1
    address='      {showAddress && (\n        <div className="company-address">\n          <h2>نشانی دفتر ویزاتک</h2>\n          <address>'+office+'</address>\n        </div>\n      )}\n'
    return once(t,marker,address+marker)
assert all(x.is_file() for x in [src,pages,index,current_css]) and not new_css.exists() and not w.exists()
new_src=patch_contacts(src.read_text())
new_pages=once(pages.read_text(),'{name === "contact" && <ConsultationContacts />}','{name === "contact" && <ConsultationContacts showAddress />}')
new_index=once(index.read_text(),old_label,new_label)
combined=current_css.read_text()+'\n'+extra_css
assert 'tel:+982126127043' in new_src and 'tel:+982126127984' in new_src and 'tel:+982126126315' in new_src and '9909274990' not in new_src
w.mkdir()
for name,file in [('mobile-contact.backup.tsx',src),('pages.backup.tsx',pages),('source-index.backup.html',index)]:
    shutil.copy2(file,w/name)
stage=w/'frontend'
shutil.copytree(f,stage,ignore=shutil.ignore_patterns('node_modules','dist','.git'))
(stage/'src/components/mobile-contact.tsx').write_text(new_src)
(stage/'src/features/public/pages.tsx').write_text(new_pages)
(stage/'index.html').write_text(new_index)
(stage/'public'/new_label).write_text(combined)
backup='voyavisa-frontend:pre-contact-20261226'
candidate='voyavisa-frontend:contact-source-20261226'
image='voyavisa-frontend:contact-20261226'
prod='voyavisa-frontend:production'
actual=out('docker','inspect','-f','{{.Image}}','voyavisa-frontend')
run('docker','tag',actual,backup)
run('docker','cp','voyavisa-frontend:/usr/share/nginx/html/index.html',str(w/'live-index.backup.html'))
run('docker','build','--pull=false','-t',candidate,str(stage))
cid=out('docker','create',candidate)
try:
    run('docker','cp',cid+':/usr/share/nginx/html/index.html',str(w/'candidate-index.html'))
finally:
    run('docker','rm',cid)
live=(w/'live-index.backup.html').read_text()
built=(w/'candidate-index.html').read_text()
def asset(text,ext):
    matches=re.findall(r'/assets/index-[A-Za-z0-9_-]+\.'+ext+r'(?=["\'])',text)
    assert len(set(matches))==1, ('asset match',ext,matches)
    return matches[0]
old_js,new_js=asset(live,'js'),asset(built,'js')
old_style,new_style=asset(live,'css'),asset(built,'css')
assert old_js!=new_js
# Existing overrides are not present in the base source, so preserve production index order.
modified=once(once(live,old_js,new_js),old_label,new_label)
if new_style!=old_style:
    modified=once(modified,old_style,new_style)
    print('Compiled stylesheet changed; preserving all production override styles',flush=True)
(w/'index.html').write_text(modified)
(w/new_label).write_text(combined)
(w/'Dockerfile').write_text('FROM '+backup+'\nCOPY --from='+candidate+' /usr/share/nginx/html/assets/ /usr/share/nginx/html/assets/\nCOPY --chmod=644 index.html '+new_label+' /usr/share/nginx/html/\n')
run('docker','build','--pull=false','-t',image,str(w))
compose=['docker','compose','-f','docker-compose.yml','-f','compose.production.yml','up','-d','--no-build','--no-deps','--wait','frontend']
try:
    src.write_text(new_src); pages.write_text(new_pages); index.write_text(new_index); new_css.write_text(combined)
    run('docker','tag',image,prod)
    run(*compose)
except Exception:
    shutil.copy2(w/'mobile-contact.backup.tsx',src)
    shutil.copy2(w/'pages.backup.tsx',pages)
    shutil.copy2(w/'source-index.backup.html',index)
    new_css.unlink(missing_ok=True)
    run('docker','tag',backup,prod)
    run(*compose)
    raise
print('VISATAKE CONTACT DEPLOYED: 3 landlines, address, white aircraft and public design. Backup:',backup,flush=True)
