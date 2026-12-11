#!/usr/bin/env python3
"""Static build of supermazi.com.

Usage: python3 build.py [--base /supermazi] [--preview]
  --base     path prefix for a project-pages preview (e.g. /supermazi); empty for production
  --preview  adds noindex so the temporary address is not indexed
"""
import json, re, os, sys, html, shutil, datetime, urllib.parse

SRC = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(SRC, 'raw')
OUT = '/home/claude/supermazi'
SITE = 'https://supermazi.com'
GA = 'G-PH4SV9R82N'
WA = '972542580123'
PHONE_DISPLAY = '054-2580123'
EMAIL = 'mazinafshi@gmail.com'
TODAY = '2026-12-10'
LINKEDIN = os.environ.get('LINKEDIN', 'https://www.linkedin.com/in/mazi-nafshi/')  # full profile URL; empty = not shown
W3F_KEY = os.environ.get('W3F_KEY', 'e28c5529-4cef-4ed3-b969-c964344bde7b')

args = sys.argv[1:]
BASE = ''
if '--base' in args:
    BASE = args[args.index('--base') + 1].rstrip('/')
PREVIEW = '--preview' in args

PAGES = {p['id']: p for p in json.load(open(os.path.join(RAW, 'pages.json'), encoding='utf-8'))}
POSTS = {p['id']: p for p in json.load(open(os.path.join(RAW, 'posts.json'), encoding='utf-8'))}

# native articles (written after the WordPress migration)
NATIVE = [
    {'id': 2001, 'slug': 'port-storage-fees', 'date': '2026-12-10T19:00:00', 'modified': '2026-12-10T19:00:00',
     'file': 'port-storage-fees.html',
     'title': 'דמי שהייה בנמל: למה הם נוצרים ואיך מצמצמים אותם',
     'meta': ('דמי שהייה בנמל: למה הם נוצרים ואיך מצמצמים אותם | מזי נפשי',
              'דמי השהיה, עיכוב מכולה ואחסנה בנמל יכולים למחוק את הרווח ממשלוח. מה ההבדל ביניהם, למה הם נוצרים, ואיך מתכוננים מראש.'),
     'excerpt': 'דמי השהיה, עיכוב מכולה ואחסנה: מה ההבדל ביניהם, למה הם נוצרים, ורשימת בדיקה של מה לעשות לפני שהמשלוח מגיע לנמל.'},
]
for n in NATIVE:
    POSTS[n['id']] = {'id': n['id'], 'slug': n['slug'], 'date': n['date'], 'modified': n['modified'],
                      'title': {'rendered': n['title']}, 'excerpt': {'rendered': n['excerpt']},
                      'content': {'rendered': open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'articles', n['file']), encoding='utf-8').read()},
                      '_native': n}

# ---------------------------------------------------------------- helpers
IMG = {
    'https://supermazi.com/wp-content/uploads/2026/12/MAZI.png': '/assets/img/mazi-920.webp',
    'https://supermazi.com/wp-content/uploads/2024/02/Logo02-%D7%A9%D7%9E%D7%90%D7%9C.png': '/assets/img/logo-280.webp',
    'https://supermazi.com/wp-content/uploads/2024/02/Character-e1708675791984.png': '/assets/img/character-800.webp',
    'https://supermazi.com/wp-content/uploads/2024/04/רקע-ירוק-למזכירה1.png': '/assets/img/mint-bg.webp',
}


def clean_block(c):
    """Normalise a page body block taken from WordPress."""
    c = c.replace('&#038;', '&')
    c = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>', '', c)
    for k, v in IMG.items():
        c = c.replace(k, v)
    c = c.replace('https://supermazi.com/', '/')
    return c.strip()


def wa_link(lang):
    t = 'היי מזי, הגעתי מהאתר ואשמח לשיחת היכרות' if lang == 'he' else 'Hi Mazi, I found you on your website and would like an intro call'
    return f'https://wa.me/{WA}?text=' + urllib.parse.quote(t)


def esc(s):
    return html.escape(s, quote=True)


def strip_tags(s):
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))

# ---------------------------------------------------------------- layout
CSS = r"""
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:20px}
body{margin:0;font-family:Assistant,Arial,sans-serif;color:#1A1F36;background:#fff;font-size:18px;line-height:1.6;overflow-x:hidden}
a{color:#B8336A}
img{max-width:100%;height:auto}
.skip-link{position:absolute;inset-inline-start:-9999px;top:0;background:#1F2A55;color:#fff;padding:10px 16px;z-index:1000}
.skip-link:focus{inset-inline-start:8px;top:8px}
:focus-visible{outline:3px solid #B8336A;outline-offset:2px}
.site-header{background:#fff;position:relative;z-index:50}
.header-inner{max-width:1200px;margin:0 auto;padding:18px 5%;display:flex;align-items:center;justify-content:space-between;gap:24px}
.brand{display:flex;flex-direction:column;text-decoration:none}
.brand-title{display:inline-flex;align-items:center;gap:12px;font-family:Rubik,Assistant,sans-serif;font-weight:700;color:#B8336A;font-size:30px;line-height:1.1;text-decoration:none}
.brand-title img{width:48px;height:54px;object-fit:contain;flex:none}
.brand-desc{font-weight:600;color:#4A5068;font-size:16px;margin:4px 0 0}
.nav ul{list-style:none;margin:0;padding:0;display:flex;align-items:center;gap:6px}
.nav a{display:block;padding:8px 10px;color:#B8336A;font-weight:600;font-size:16px;text-decoration:none;border-radius:8px}
.nav a:hover{color:#9E2A5A;background:#FBF0F5}.nav a[aria-current="page"]{color:#9E2A5A}
.nav .has-sub{position:relative}
.nav .has-sub>a::after{content:'▾';font-size:12px;margin-inline-start:6px}
.nav .sub{display:none;position:absolute;top:100%;inset-inline-start:0;background:#fff;box-shadow:0 10px 30px rgba(31,42,85,.14);border-radius:12px;padding:8px;min-width:240px;flex-direction:column;align-items:stretch}
.nav .has-sub:hover>.sub,.nav .has-sub:focus-within>.sub{display:flex}
.menu-toggle{display:none;background:none;border:0;padding:10px;cursor:pointer;border-radius:8px}
.menu-toggle span,.menu-toggle span::before,.menu-toggle span::after{display:block;width:24px;height:2px;background:#1F2A55;position:relative;content:''}
.menu-toggle span::before{position:absolute;top:-7px}.menu-toggle span::after{position:absolute;top:7px}
@media(max-width:900px){
 .menu-toggle{display:block}
 .nav{display:none;position:absolute;top:100%;inset-inline:0;background:#fff;box-shadow:0 14px 30px rgba(31,42,85,.12);padding:10px 5% 18px}
 .nav.open{display:block}
 .nav ul{flex-direction:column;align-items:stretch;gap:0}
 .nav a{padding:12px 6px;font-size:18px;border-bottom:1px solid #F0EEF2;border-radius:0}
 .nav .sub{display:flex;position:static;box-shadow:none;padding:0 18px 0 0;min-width:0}
 .nav .has-sub>a::after{content:''}
}
@media(max-width:700px){.brand-title{font-size:24px}.brand-title img{width:40px;height:44px}.brand-desc{font-size:15px}.header-inner{padding:14px 5%}}
.site-footer{border-top:1px solid #ECEAF0;background:#fff}
.footer-inner{max-width:1200px;margin:0 auto;padding:26px 5%;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 24px;font-size:16px;color:#4A5068}
.footer-inner ul{list-style:none;margin:0;padding:0;display:flex;gap:20px;flex-wrap:wrap}
.footer-inner a{color:#B8336A;text-decoration:none}
.footer-inner a:hover{text-decoration:underline}
/* article / legal pages */
.page-main{max-width:820px;margin:0 auto;padding:40px 5% 72px}
.crumbs{font-size:15px;color:#4A5068;margin-bottom:18px}
.crumbs a{color:#4A5068}
.page-main h1{font-family:Rubik,Assistant,sans-serif;color:#1F2A55;font-size:40px;line-height:1.2;margin:0 0 14px}
.page-meta{color:#4A5068;font-size:15px;margin:0 0 28px}
.entry h2{font-family:Rubik,Assistant,sans-serif;color:#1F2A55;font-size:28px;line-height:1.25;margin:40px 0 12px}
.entry h3{font-family:Rubik,Assistant,sans-serif;color:#1F2A55;font-size:22px;margin:28px 0 10px}
.entry p{margin:0 0 16px}
.entry ul,.entry ol{margin:0 0 18px;padding-inline-start:24px}
.entry li{margin-bottom:8px}
.entry table{border-collapse:collapse;width:100%;margin:0 0 20px;font-size:16px}
.entry th,.entry td{border:1px solid #DCE0EC;padding:10px;text-align:start;vertical-align:top}
.entry th{background:#EEF7F4;color:#1F2A55}
.entry figure{margin:0 0 20px;overflow-x:auto}
.entry blockquote.field-note{margin:24px 0;padding:18px 22px;background:#EEF7F4;border-inline-start:4px solid #B8336A;border-radius:12px}
.entry blockquote.field-note p{margin:0}
.entry details{border:1px solid #DCE0EC;border-radius:12px;padding:14px 18px;margin:0 0 12px;background:#fff}
.entry summary{cursor:pointer;font-weight:700;color:#1F2A55}
.entry details p{margin:10px 0 0}
.entry ul.sources{font-size:15px}
.cta-box{background:#EEF7F4;border-radius:20px;padding:28px;margin:44px 0 0}
.cta-box h2{margin:0 0 10px!important;font-size:26px!important}
.cta-box p{margin:0 0 18px}
.cta-row{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.btn{display:inline-block;background:#B8336A;color:#fff!important;font-weight:700;font-size:18px;padding:14px 24px;border-radius:10px;text-decoration:none}
.btn:hover{background:#9E2A5A}
.btn2{display:inline-block;border:2px solid #1F2A55;color:#1F2A55!important;font-weight:700;font-size:18px;padding:12px 22px;border-radius:10px;text-decoration:none}
.btn2:hover{background:#1F2A55;color:#fff!important}
.related{margin-top:44px}
.related h2{font-size:24px!important}
.post-list{list-style:none;margin:0;padding:0;display:grid;gap:20px}
.post-card{background:#fff;border:1px solid #ECEAF0;border-radius:18px;padding:24px;box-shadow:0 6px 24px rgba(31,42,85,.05)}
.post-card h2{margin:0 0 10px!important;font-size:24px!important}
.post-card h2 a{color:#1F2A55;text-decoration:none}
.post-card h2 a:hover{color:#B8336A}
.post-card p{margin:0 0 12px;color:#4A5068}
.more{font-weight:700;color:#B8336A;text-decoration:none}
@media(max-width:700px){.page-main h1{font-size:32px}.entry h2{font-size:24px}}
/* contact form */
.smz-form{display:flex;flex-direction:column;gap:16px}
.smz-form label{display:block;color:#1F2A55;font-weight:600;margin-bottom:6px;font-size:17px}
.smz-form .req{color:#D33}
.smz-form input,.smz-form select{width:100%;border:1px solid #DCE0EC;border-radius:10px;padding:12px 14px;font-size:16px;font-family:inherit;background:#fff;color:#1A1F36}
.smz-form input:focus,.smz-form select:focus{outline:none;border-color:#B8336A;box-shadow:0 0 0 3px rgba(184,51,106,.15)}
.smz-form button{width:100%;background:#B8336A;border:0;color:#fff;border-radius:10px;padding:14px;font-size:18px;font-weight:700;font-family:Rubik,Assistant,sans-serif;cursor:pointer}
.smz-form button:hover{background:#9E2A5A}
.smz-form button[disabled]{opacity:.6;cursor:wait}
.smz-form .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.form-msg{border:1px solid #B8336A;border-radius:10px;padding:14px;color:#1F2A55;background:#FBF0F5}
.form-msg.err{border-color:#D33;background:#FFF2F2}
.sticky-cta{display:none}
@media(max-width:700px){.sticky-cta{display:flex;position:fixed;inset-inline:0;bottom:0;z-index:60;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:rgba(255,255,255,.97);box-shadow:0 -6px 20px rgba(31,42,85,.12);transform:translateY(110%);transition:transform .25s}
 .sticky-cta.show{transform:none}
 .sticky-cta a{flex:1;text-align:center;font-weight:700;font-size:16px;padding:12px 8px;border-radius:10px;text-decoration:none}
 .sticky-cta .s1{background:#B8336A;color:#fff}.sticky-cta .s2{border:2px solid #1F2A55;color:#1F2A55}
 body{padding-bottom:76px}}
.author-box{display:flex;gap:16px;align-items:center;border:1px solid #ECEAF0;border-radius:18px;padding:18px;margin-top:36px}
.author-box img{width:72px;height:72px;border-radius:50%;object-fit:cover;flex:none}
.author-box p{margin:0;font-size:16px;color:#4A5068}
.author-box strong{color:#1F2A55;font-size:18px;display:block}
.steps-list{counter-reset:st;list-style:none;padding:0;margin:0;display:grid;gap:14px}
.steps-list li{counter-increment:st;position:relative;padding-inline-start:52px;min-height:40px}
.steps-list li::before{content:counter(st);position:absolute;inset-inline-start:0;top:0;width:38px;height:38px;border-radius:50%;background:#FBF0F5;color:#B8336A;font-weight:700;font-family:Rubik,sans-serif;display:flex;align-items:center;justify-content:center}
.guide-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:20px}
.guide-card{background:#fff;border-radius:18px;padding:24px;box-shadow:0 6px 24px rgba(31,42,85,.07);display:flex;flex-direction:column;gap:10px}
.guide-card a.t{color:#1F2A55;font-family:Rubik,Assistant,sans-serif;font-weight:700;font-size:20px;text-decoration:none;line-height:1.3}
.guide-card a.t:hover{color:#B8336A}
.guide-card p{margin:0;color:#4A5068;font-size:16px}
"""

NAV = {
    'he': [
        ('SUPER MAZI', '/', None),
        ('השירותים שלי', '/#smz-services', [('ניהול יבוא במיקור חוץ', '/import-management/'), ('מנהלת תפעול במשרה חלקית', '/operations-manager/')]),
        ('מדריכים', '/category/guides/', None),
        ('צרו קשר', '/#smz-contact', None),
    ],
    'en': [
        ('SUPER MAZI', '/en/', None),
        ('Services', '/en/#smz-services', [('Part-Time Operations Manager', '/en/part-time-operations-manager/'), ('Outsourced Import Management', '/en/outsourced-import-management/')]),
        ('Contact', '/en/#smz-contact', None),
    ],
}


def header(lang, path, alt):
    he = lang == 'he'
    items = []
    for label, href, sub in NAV[lang]:
        cur = ' aria-current="page"' if href == path else ''
        if sub:
            subs = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == path else ""}>{l}</a></li>' for l, h in sub)
            items.append(f'<li class="has-sub"><a href="{href}">{label}</a><ul class="sub">{subs}</ul></li>')
        else:
            items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    he_url = path if he else (alt or '/')
    en_url = (alt or '/en/') if he else path
    items.append(f'<li><a href="{he_url}" lang="he" hreflang="he"{" aria-current=\"true\"" if he else ""}>עברית</a></li>')
    items.append(f'<li><a href="{en_url}" lang="en" hreflang="en"{" aria-current=\"true\"" if not he else ""}>English</a></li>')
    home = '/' if he else '/en/'
    title = 'מזי נפשי' if he else 'Mazi Nafshi'
    desc = 'מנהלת תפעול ויבוא במיקור חוץ' if he else 'Outsourced Import &amp; Operations Manager'
    return f'''<a class="skip-link" href="#content">{'דלג לתוכן' if he else 'Skip to content'}</a>
<header class="site-header"><div class="header-inner">
<div class="brand"><a class="brand-title" href="{home}" rel="home"><img src="{'/assets/img/logo-120.webp' if he else '/assets/img/logo-en-120.webp'}" width="48" height="{54 if he else 57}" alt="">{title}</a><p class="brand-desc">{desc}</p></div>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="{'תפריט' if he else 'Menu'}"><span></span></button>
<nav class="nav" id="main-nav" aria-label="{'תפריט ראשי' if he else 'Main menu'}"><ul>{''.join(items)}</ul></nav>
</div></header>'''


LI_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false" style="vertical-align:-3px;margin-inline-end:6px"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>'


def li_link(lang):
    if not LINKEDIN:
        return ''
    label = 'הפרופיל שלי ב־LinkedIn' if lang == 'he' else 'My LinkedIn profile'
    return f'<li><a href="{LINKEDIN}" target="_blank" rel="noopener me" aria-label="{label} ({"נפתח בחלון חדש" if lang == "he" else "opens in a new tab"})">{LI_SVG}LinkedIn</a></li>'


def footer(lang):
    if lang == 'he':
        links = '<li><a href="/privacy-policy/">מדיניות פרטיות</a></li><li><a href="/הצהרת-נגישות/">הצהרת נגישות</a></li>' + li_link('he')
        return f'<footer class="site-footer"><div class="footer-inner"><span>מנהלת תפעול ויבוא במיקור חוץ</span><ul>{links}</ul><span>© {TODAY[:4]} מזי נפשי · כל הזכויות שמורות</span></div></footer>'
    return f'<footer class="site-footer"><div class="footer-inner"><span>Outsourced Import &amp; Operations Manager</span><ul><li><a href="/privacy-policy/" hreflang="he">Privacy policy (Hebrew)</a></li>{li_link('en')}</ul><span>© {TODAY[:4]} Mazi Nafshi · All rights reserved</span></div></footer>'


FORM_HE = '''<form class="smz-form" id="lead-form" novalidate>
<div><label for="f-name">שם <span class="req" aria-hidden="true">*</span></label><input id="f-name" name="שם" type="text" placeholder="שם" autocomplete="name" required></div>
<div><label for="f-phone">טלפון <span class="req" aria-hidden="true">*</span></label><input id="f-phone" name="טלפון" type="tel" placeholder="טלפון" inputmode="tel" autocomplete="tel" dir="ltr" style="text-align:right" required></div>
<div><label for="f-biz">שם העסק</label><input id="f-biz" name="שם העסק" type="text" placeholder="שם העסק" autocomplete="organization"></div>
<div><label for="f-type">מה אתם מייבאים?</label><select id="f-type" name="מה אתם מייבאים"><option value="">בחרו תחום</option><option>אופנה / טקסטיל</option><option>מוצרים לבית</option><option>ציוד</option><option>אחר</option></select></div>
<div class="hp" aria-hidden="true"><label for="f-hp">השאירו ריק</label><input id="f-hp" name="_honey" type="text" tabindex="-1" autocomplete="off"></div>
<button type="submit">לקביעת שיחה</button>
<div class="form-msg" role="status" aria-live="polite" hidden></div>
</form>'''

JS = r"""
(function(){
var t=document.querySelector('.menu-toggle'),n=document.getElementById('main-nav');
if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o)});
n.addEventListener('click',function(e){if(e.target.tagName==='A'&&e.target.getAttribute('href').indexOf('#')>-1){n.classList.remove('open');t.setAttribute('aria-expanded','false')}})}
function ev(name,p){try{window.gtag&&gtag('event',name,p||{})}catch(e){}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'';
if(h.indexOf('wa.me/')>-1)ev('whatsapp_click',{link_url:h});else if(h.indexOf('mailto:')===0)ev('email_click');else if(h.indexOf('tel:')===0)ev('phone_click')});
var sc=document.querySelector('.sticky-cta');if(sc){var ct=document.getElementById('smz-contact');var vis=false;if(ct&&'IntersectionObserver' in window){new IntersectionObserver(function(e){vis=e[0].isIntersecting;upd()}).observe(ct)}function upd(){sc.classList.toggle('show',window.scrollY>500&&!vis)}window.addEventListener('scroll',upd,{passive:true});upd()}
var f=document.getElementById('lead-form');if(!f)return;
var msg=f.querySelector('.form-msg'),btn=f.querySelector('button');
function show(t,err){msg.hidden=false;msg.textContent=t;msg.className='form-msg'+(err?' err':'')}
f.addEventListener('submit',function(e){e.preventDefault();
var name=f.querySelector('#f-name'),phone=f.querySelector('#f-phone');
if(!name.value.trim()){show('נא למלא שם',1);name.focus();return}
if(phone.value.replace(/\D/g,'').length<9){show('נא למלא מספר טלפון תקין',1);phone.focus();return}
if(f.querySelector('#f-hp').value){return}
var d={};new FormData(f).forEach(function(v,k){if(k!=='_honey')d[k]=v});
d.access_key='""" + W3F_KEY + r"""';d.subject='SUPER MAZI – פנייה חדשה מהאתר';d.from_name='אתר SUPER MAZI';d['עמוד']=location.href;d.botcheck='';
btn.disabled=true;
var ac=window.AbortController?new AbortController():null,tm=setTimeout(function(){ac&&ac.abort()},15000);
fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d),signal:ac?ac.signal:undefined})
.then(function(r){return r.json()}).then(function(r){if(r&&r.success){f.reset();show('תודה! הפרטים התקבלו ואחזור אליכם בהקדם.');ev('generate_lead',{form:'contact'})}else{throw 0}})
.catch(function(){show('משהו השתבש בשליחה. אפשר לנסות שוב או לכתוב לי בוואטסאפ: """ + PHONE_DISPLAY + r"""',1)})
.then(function(){clearTimeout(tm);btn.disabled=false})});
})();
"""


def sticky(lang):
    if lang == 'he':
        return f'<div class="sticky-cta" aria-label="פנייה מהירה"><a class="s1" href="{wa_link("he")}" target="_blank" rel="noopener">וואטסאפ</a><a class="s2" href="/#smz-contact">השאירו פרטים</a></div>'
    return f'<div class="sticky-cta" aria-label="Quick contact"><a class="s1" href="{wa_link("en")}" target="_blank" rel="noopener">WhatsApp</a><a class="s2" href="mailto:{EMAIL}">Email</a></div>'


def page(lang, path, title, desc, body, alt=None, canonical=None, schema=None, og_type='website', og_image='/assets/img/og-mazi.jpg', noindex=False, hreflang=None):
    he = lang == 'he'
    canonical = canonical or (SITE + path)
    robots = 'noindex, nofollow' if (PREVIEW or noindex) else 'index, follow, max-image-preview:large, max-snippet:-1'
    alts = ''
    if hreflang:
        for hl, u in hreflang:
            alts += f'<link rel="alternate" hreflang="{hl}" href="{SITE + u}">\n'
    sch = ''
    if schema:
        sch = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False, separators=(',', ':')) + '</script>\n'
    doc = f'''<!DOCTYPE html>
<html lang="{'he' if he else 'en'}" dir="{'rtl' if he else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
{alts}<meta property="og:locale" content="{'he_IL' if he else 'en_US'}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{'מזי נפשי' if he else 'Mazi Nafshi'}">
<meta property="og:image" content="{SITE + og_image}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#B8336A">
<link rel="icon" href="/assets/img/favicon-32.png" sizes="32x32">
<link rel="icon" href="/assets/img/icon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700&family=Rubik:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
{sch}<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA}');</script>
</head>
<body>
{header(lang, path, alt)}
<main id="content">
{body}
</main>
{footer(lang)}
{sticky(lang)}
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
'''
    write(path, doc)


def prefix(doc):
    if not BASE:
        return doc
    doc = re.sub(r'((?:href|src|action)=")/(?!/)', r'\1' + BASE + '/', doc)
    return re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)/(?!/)', r'\1' + BASE + '/', m.group(1)) + '"', doc)


def write(path, doc):
    p = urllib.parse.unquote(path).strip('/')
    if p.endswith('.html'):
        fn = os.path.join(OUT, p)
    else:
        d = os.path.join(OUT, p)
        os.makedirs(d, exist_ok=True)
        fn = os.path.join(d, 'index.html')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write(prefix(doc))


def redirect(path, to):
    t2 = BASE + to
    doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Redirecting…</title><link rel="canonical" href="{SITE + to}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={t2}"><script>location.replace("{t2}"+location.hash)</script></head><body><a href="{to}">{SITE + to}</a></body></html>'''
    write(path, doc)

# ---------------------------------------------------------------- schema bits
PERSON = {"@type": "Person", "@id": SITE + "/#mazi", "name": "מזי נפשי", "alternateName": "Mazi Nafshi",
          "jobTitle": "מנהלת תפעול ויבוא במיקור חוץ", "url": SITE + "/", "image": SITE + "/assets/img/mazi-920.webp",
          "email": "mailto:" + EMAIL, "telephone": "+972-54-258-0123", "worksFor": {"@id": SITE + "/#business"}}
if LINKEDIN:
    PERSON["sameAs"] = [LINKEDIN]
BUSINESS = {"@type": "ProfessionalService", "@id": SITE + "/#business", "name": "SUPER MAZI", "alternateName": "מזי נפשי – מנהלת תפעול ויבוא",
            "url": SITE + "/", "logo": SITE + "/assets/img/logo-280.webp", "image": SITE + "/assets/img/og-mazi.jpg",
            "telephone": "+972-54-258-0123", "email": EMAIL, "areaServed": {"@type": "Country", "name": "Israel"},
            "founder": {"@id": SITE + "/#mazi"}, "knowsLanguage": ["he", "en"],
            "description": "ניהול יבוא, ספקים ושרשרת אספקה במיקור חוץ לעסקים שמייבאים."}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "SUPER MAZI", "inLanguage": ["he", "en"], "publisher": {"@id": SITE + "/#business"}}


def crumbs_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


def faq_schema(body):
    qs = re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>', body, re.S)
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip_tags(q).strip(), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a).strip()}} for q, a in qs]}


REV_HE = [
    ('אנחנו עובדים עם מזי כבר יותר משלוש שנים. היא דואגת שכל דבר ייעשה הכי טוב שאפשר, בצורה מקצועית, נעימה ואדיבה. בזכותה יש לנו שקט נפשי.', 'זיוית', 'מנהלת יבוא באל שרד'),
    ('מזי ניהלה בשבילי את התפעול של פגישות הזום. היא הייתה זמינה, מדויקת, מקצועית ואדיבה לאורך כל הדרך. ממליצה בחום.', 'לקוחה', 'תפעול פגישות'),
    ('עבדתי עם מזי ואני יכולה להגיד בביטחון: מי שיעבוד איתה ירוויח בגדול.', 'Natasha Margulis', ''),
    ('מזי מוכשרת ומקצועית. היא נכס לכל עסק שעובד איתה. ממליצה בחום.', 'Caroline Shalem', ''),
]
REV_EN = [
    ("We've been working with Mazi for more than three years. She makes sure everything is done as well as it can be – professionally, pleasantly and courteously. Thanks to her, we have peace of mind.", 'Zivit', 'Import Manager, Al Srad'),
    ('Mazi ran the operations of my Zoom meetings. She was available, precise, professional and courteous throughout. Highly recommended.', 'Client', 'Meeting operations'),
    ('I worked with Mazi and can say with confidence: whoever works with her will gain a lot.', 'Natasha Margulis', ''),
]


def about_li(b, lang):
    if not LINKEDIN:
        return b
    t = 'לפרופיל המלא שלי ב־LinkedIn ←' if lang == 'he' else 'See my full profile on LinkedIn →'
    a = f'<p><a href="{LINKEDIN}" target="_blank" rel="noopener me" style="color:#1F2A55;font-weight:700;text-decoration:underline">{LI_SVG}{t}</a></p>'
    i = b.find('id="smz-about"')
    j = b.find('</div></div></section>', i)
    return b[:j] + a + b[j:] if i > -1 and j > -1 else b


def reviews(lang):
    he = lang == 'he'
    items = REV_HE if he else REV_EN
    cards = ''.join(f'<blockquote class="smz-quote" style="margin:0"><p>{esc(q)}</p><footer><strong>{esc(n)}</strong>{esc(m)}</footer></blockquote>' for q, n, m in items)
    h2 = 'מה אומרים עליי' if he else 'What people say'
    note = '' if he else '<p style="color:#4A5068;font-size:15px;margin-top:16px!important">Translated from Hebrew.</p>'
    cta = ('<a class="smz-btn" href="#smz-contact">לקביעת שיחת היכרות</a><span class="smz-micro">20 דקות · ללא עלות · בלי התחייבות</span>' if he
           else '<a class="smz-btn" href="#smz-contact">Book a 20-minute intro call</a><span class="smz-micro">free · no commitment</span>')
    side = 'left' if he else 'right'
    return (f'<section class="smz-sec" id="smz-reviews" style="background:#FAF8F5"><span class="smz-blob b-mint" style="width:320px;height:300px;{side}:-170px;top:40px"></span>'
            f'<div class="smz-in"><h2 class="smz-h2">{h2}</h2><div class="smz-tgrid">{cards}</div>{note}<div class="smz-cta2">{cta}</div></div></section>')


GUIDES = {
    'storage': ('/port-storage-fees/', 'דמי שהייה בנמל: למה הם נוצרים ואיך מצמצמים אותם', 'שלושת החיובים שמפתיעים יבואנים, ורשימת בדיקה לפני שהמשלוח מגיע.'),
    'choose': ('/choose-freight-forwarder-customs-broker/', 'איך לבחור משלח בינלאומי ועמיל מכס', 'השאלות ששואלת מנהלת יבוא לפני שהיא ממליצה על משלח או עמיל מכס.'),
    'report': ('/weekly-import-status-report/', 'דוח סטטוס יבוא שבועי', 'מה צריך להופיע בדוח כדי לדעת תמיד איפה הסחורה – ומה צריך החלטה.'),
    'inhouse': ('/inhouse-vs-outsourced-import-manager/', 'מנהל/ת יבוא במשרה מלאה או מנהלת יבוא חיצונית?', 'השיקולים, העלויות הנסתרות והשאלות שכדאי לשאול לפני שמחליטים.'),
}


def guide_cards(keys, heading, sub=''):
    cards = ''.join(f'<div class="guide-card"><a class="t" href="{GUIDES[k][0]}">{GUIDES[k][1]}</a><p>{GUIDES[k][2]}</p><a href="{GUIDES[k][0]}" style="color:#B8336A;font-weight:700;text-decoration:none;margin-top:auto">לקריאה ←</a></div>' for k in keys)
    return (f'<section class="smz-sec" style="background:#fff"><div class="smz-in" style="max-width:1000px"><h2 class="smz-h2" style="margin-bottom:12px!important">{heading}</h2>'
            f'{sub}<div class="guide-cards" style="margin-top:24px">{cards}</div></div></section>')


def home_extra(b):
    b = b.replace('<h2 class="smz-h2">מנהלים את היבוא מהוואטסאפ? זה בשבילכם.</h2>',
                  '<h2 class="smz-h2" style="margin-bottom:12px!important">מנהלים את היבוא מהוואטסאפ? זה בשבילכם.</h2><p style="margin:0 0 28px;color:#4A5068;font-size:19px">לעסקים שמייבאים באופן קבוע – אופנה וטקסטיל, מוצרים לבית, ציוד ועוד – ואין להם מנהל/ת יבוא.</p>', 1)
    teaser = guide_cards(['storage', 'choose', 'report'], 'מדריכים מהשטח',
                         '<p style="color:#4A5068;font-size:19px;margin:0">מה שלמדתי בעשור של יבוא ותפעול, בלי ז׳רגון. <a href="/category/guides/" style="color:#1F2A55;font-weight:700;text-decoration:underline">לכל המדריכים</a></p>')
    b = b.replace('<section class="smz-sec" id="smz-faq"', teaser + '<section class="smz-sec" id="smz-faq"', 1)
    b = b.replace('>כתבו לי בוואטסאפ</a></div>', '>כתבו לי בוואטסאפ</a><p style="margin:12px 0 0;color:#4A5068;font-size:16px">או להתקשר: <a href="tel:+972542580123" dir="ltr" style="color:#1F2A55;font-weight:700">054-2580123</a></p></div>', 1)
    return b


def svc_extra(pid, b):
    if pid == 1266:
        steps = ['<strong>הזמנה מהספק</strong> – אישור מפרט, כמויות, מחיר ותנאי תשלום, ותיעוד של הכל במקום אחד.',
                 '<strong>מעקב ייצור</strong> – מועדי ייצור ומשלוח מול הספק, ועדכון שלכם כשמשהו זז.',
                 '<strong>הובלה</strong> – השוואת הצעות ממשלחים, בחירה בין ימי לאווירי והזמנת המשלוח.',
                 '<strong>מסמכים ותקנים</strong> – חשבונית, רשימת אריזה, שטר מטען, היתרים ותקנים, מוכנים לפני שהסחורה מגיעה לנמל.',
                 '<strong>שחרור מהמכס</strong> – עבודה מול עמיל המכס עד שהמשלוח משוחרר, בלי ימי המתנה מיותרים.',
                 '<strong>הגעה למחסן ודוח</strong> – תיאום ההובלה למחסן, וסיכום בדוח הסטטוס השבועי.']
        proc = ('<section class="smz-sec" style="background:#fff"><div class="smz-in" style="max-width:900px;display:flex;flex-direction:column;gap:18px">'
                '<h2 class="smz-h2" style="margin-bottom:0!important">איך זה עובד – מההזמנה ועד המחסן</h2><ol class="steps-list">'
                + ''.join(f'<li>{x}</li>' for x in steps) + '</ol></div></section>')
        i = b.find('<section class="smz-sec" style="background:#fff"><div class="smz-in" style="max-width:900px;display:flex;flex-direction:column;gap:18px"><h2 class="smz-h2" style="margin-bottom:0!important">למי זה מתאים')
        if i > -1:
            b = b[:i] + proc + b[i:]
        b = b.replace('אני עובדת בשבילכם מולם, ולא מרוויחה מהספקים.</p>',
                      'אני עובדת בשבילכם מולם, ולא מרוויחה מהספקים.</p><p><strong>מה לא כלול:</strong> את ההובלה עצמה מבצעת חברת השילוח, ואת השחרור מול המכס מבצע עמיל המכס. אני לא מחליפה אותם – אני מנהלת אותם בשמכם, ודואגת שיעבדו בזמן ובמחיר הנכון.</p>', 1)
        b = b.replace('<section class="smz-sec" style="background:#FAF8F5"><div class="smz-in" style="max-width:900px"><h2 class="smz-h2">שאלות נפוצות',
                      guide_cards(['storage', 'choose', 'report'], 'מדריכים שיעזרו לכם') + '<section class="smz-sec" style="background:#FAF8F5"><div class="smz-in" style="max-width:900px"><h2 class="smz-h2">שאלות נפוצות', 1)
    if pid == 1268:
        b = b.replace('<section class="smz-sec" style="background:#FAF8F5"><div class="smz-in" style="max-width:900px"><h2 class="smz-h2">שאלות נפוצות',
                      guide_cards(['report', 'inhouse'], 'מדריכים שיעזרו לכם') + '<section class="smz-sec" style="background:#FAF8F5"><div class="smz-in" style="max-width:900px"><h2 class="smz-h2">שאלות נפוצות', 1)
    return b


AUTHOR_BOX = ('<aside class="author-box"><img src="/assets/img/mazi-520.webp" width="72" height="72" alt="מזי נפשי" loading="lazy">'
              '<p><strong>מזי נפשי</strong>מנהלת יבוא ותפעול במיקור חוץ. ניהלה את היבוא הימי והאווירי של זארה ישראל בגוטקס ואת שרשרת האספקה באל שרד (פקטורי 54). עצמאית מאז 2023. '
              '<a href="{li}" target="_blank" rel="noopener me" style="color:#1F2A55;font-weight:700">LinkedIn</a></p></aside>')


# ---------------------------------------------------------------- build
def build():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n in ('.git', 'assets', 'CNAME', '_source', 'wp-content'):
                continue
            pth = os.path.join(OUT, n)
            shutil.rmtree(pth) if os.path.isdir(pth) else os.remove(pth)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    open(os.path.join(OUT, 'assets', 'site.css'), 'w').write(re.sub(r'\n', '', CSS))
    open(os.path.join(OUT, 'assets', 'site.js'), 'w').write(JS.strip())
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')

    pairs = {'/': '/en/', '/import-management/': '/en/outsourced-import-management/', '/operations-manager/': '/en/part-time-operations-manager/'}
    rev = {v: k for k, v in pairs.items()}

    def hl(path):
        he = path if path in pairs else rev.get(path)
        en = pairs.get(path) or (path if path in rev else None)
        return [('he', he), ('en', en), ('x-default', he)]

    # ---- home (he)
    home = clean_block(open('/home/claude/home13.html', encoding='utf-8').read())
    home = re.sub(r'<script>document\.addEventListener\("DOMContentLoaded".*?</script>', '', home, flags=re.S)
    home = home.replace('[fluentform id="1"]', FORM_HE)
    home = home.replace('href="' + 'https://wa.me/972542580123?text=היי%20מזי,%20הגעתי%20מהאתר%20ואשמח%20לשיחת%20היכרות', 'href="' + wa_link('he'))
    home = img_tune(home)
    home = about_li(home, 'he')
    home = home_extra(home)
    home = home.replace('<section class="smz-sec" id="smz-faq"', reviews('he') + '<section class="smz-sec" id="smz-faq"', 1)
    meta = ('מנהלת יבוא ותפעול במיקור חוץ לעסקים | מזי נפשי', 'מנהלת יבוא ותפעול חיצונית לעסקים שמייבאים: ספקים, משלחים, עמילי מכס ותהליכים – בלי משרה מלאה. עשור בתפעול ויבוא. שיחת היכרות ללא עלות.')
    page('he', '/', meta[0], meta[1], home, alt='/en/', hreflang=hl('/'),
         schema={"@context": "https://schema.org", "@graph": [WEBSITE, BUSINESS, PERSON,
                 {"@type": "WebPage", "@id": SITE + "/#webpage", "url": SITE + "/", "name": meta[0], "inLanguage": "he", "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"}},
                 faq_schema(home)]})

    # ---- home (en)
    en = clean_block(open('/home/claude/en_home5.html', encoding='utf-8').read())
    en = en.replace('https://wa.me/972542580123?text=Hi%20Mazi,%20I%20found%20you%20on%20your%20website%20and%20would%20like%20an%20intro%20call', wa_link('en'))
    en = img_tune(en)
    en = en.replace('<img class="smz-logo-lg" src="/assets/img/logo-280.webp" width="280" height="313"', '<img class="smz-logo-lg" src="/assets/img/logo-en-280.webp" width="280" height="331"')
    en = en.replace('<img class="smz-logo-sm" src="/assets/img/logo-120.webp" width="120" height="134"', '<img class="smz-logo-sm" src="/assets/img/logo-en-120.webp" width="120" height="142"')
    en = about_li(en, 'en')
    en = en.replace('<section class="smz-sec" id="smz-faq"', reviews('en') + '<section class="smz-sec" id="smz-faq"', 1)
    meta = yoast('p11.html')
    page('en', '/en/', meta[0], meta[1], en, alt='/', hreflang=hl('/en/'),
         schema={"@context": "https://schema.org", "@graph": [WEBSITE, BUSINESS, PERSON, {"@type": "WebPage", "url": SITE + "/en/", "name": meta[0], "inLanguage": "en", "isPartOf": {"@id": SITE + "/#website"}}, faq_schema(en)]})
    redirect('/en/home-2/', '/en/')

    # ---- service pages
    svc = [(1266, '/import-management/', 'p2.html', 'he', 'ניהול יבוא במיקור חוץ'),
           (1268, '/operations-manager/', 'p3.html', 'he', 'מנהלת תפעול במשרה חלקית'),
           (1295, '/en/outsourced-import-management/', 'p13.html', 'en', 'Outsourced Import Management'),
           (1297, '/en/part-time-operations-manager/', 'p14.html', 'en', 'Part-Time Operations Manager')]
    for pid, path, raw, lang, name in svc:
        b = clean_block(PAGES[pid]['content']['rendered'])
        b = re.sub(r'href="https://wa\.me/972542580123[^"]*"', 'href="' + wa_link(lang) + '"', b)
        b = img_tune(b)
        b = svc_extra(pid, b)
        meta = yoast(raw)
        home_u = '/' if lang == 'he' else '/en/'
        sch = {"@context": "https://schema.org", "@graph": [
            {"@type": "Service", "name": name, "serviceType": name, "provider": {"@id": SITE + "/#business"}, "areaServed": {"@type": "Country", "name": "Israel"}, "url": SITE + path, "description": meta[1]},
            crumbs_schema([('SUPER MAZI', home_u), (name, path)])]}
        if '<summary>' in b:
            sch['@graph'].append(faq_schema(b))
        page(lang, path, meta[0], meta[1], b, alt=pairs.get(path) or rev.get(path), hreflang=hl(path), schema=sch)

    # ---- guides
    posts = sorted(POSTS.values(), key=lambda p: p['date'], reverse=True)
    raws = {1276: 'p8.html', 1291: 'p9.html', 1305: 'p10.html'}
    links = {1276: ('/import-management/', 'ניהול יבוא במיקור חוץ'), 1291: ('/import-management/', 'ניהול יבוא במיקור חוץ'), 1305: ('/import-management/', 'ניהול יבוא במיקור חוץ')}
    for p in posts:
        path = '/' + p['slug'] + '/'
        h1 = html.unescape(p['title']['rendered'])
        if '_native' in p:
            body = p['content']['rendered']
            meta = p['_native']['meta']
        else:
            body = clean_block(p['content']['rendered'])
            body = re.sub(r' class="wp-block-[a-z-]+"', '', body)
            meta = yoast(raws[p['id']])
        d = datetime.date.fromisoformat(p['date'][:10])
        md = datetime.date.fromisoformat(p['modified'][:10])
        others = [o for o in posts if o['id'] != p['id']]
        rel = ''.join(f'<li class="post-card"><h2><a href="/{o["slug"]}/">{o["title"]["rendered"]}</a></h2></li>' for o in others)
        su, sn = links.get(p['id'], ('/import-management/', 'ניהול יבוא במיקור חוץ'))
        content = f'''<article class="page-main">
<nav class="crumbs" aria-label="פירורי לחם"><a href="/">דף הבית</a> › <a href="/category/guides/">מדריכים</a></nav>
<h1>{p['title']['rendered']}</h1>
<p class="page-meta">מאת מזי נפשי · <time datetime="{p['date'][:10]}">{d.day}.{d.month}.{d.year}</time></p>
<div class="entry">{body}</div>
{AUTHOR_BOX.format(li=LINKEDIN)}
<aside class="cta-box"><h2>רוצים שמישהי תנהל את זה בשבילכם?</h2><p>אני מנהלת את היבוא והתפעול השוטף של עסקים שאין להם מנהלת תפעול – מההזמנה מהספק ועד שהסחורה במחסן. שיחת היכרות של 20 דקות, ללא עלות.</p>
<div class="cta-row"><a class="btn" href="/#smz-contact">לקביעת שיחת היכרות</a><a class="btn2" href="{wa_link('he')}" target="_blank" rel="noopener">הודעה בוואטסאפ</a></div>
<p style="margin:16px 0 0"><a href="{su}">עוד על {sn} ←</a></p></aside>
<section class="related"><h2>מדריכים נוספים</h2><ul class="post-list">{rel}</ul></section>
</article>'''
        sch = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "headline": h1, "description": meta[1], "datePublished": p['date'] + '+02:00', "dateModified": p['modified'] + '+02:00',
             "inLanguage": "he", "author": PERSON, "publisher": {"@id": SITE + "/#business"}, "mainEntityOfPage": SITE + path, "image": SITE + "/assets/img/og-mazi.jpg"},
            crumbs_schema([('דף הבית', '/'), ('מדריכים', '/category/guides/'), (h1, path)])]}
        if '<summary>' in body:
            sch['@graph'].append(faq_schema(body))
        page('he', path, meta[0], meta[1], content, alt='/en/', schema=sch, og_type='article')

    cards = ''
    for p in posts:
        ex = strip_tags(p['excerpt']['rendered']).replace('[…]', '').replace('[&hellip;]', '').strip()
        ex = re.sub(r'\s+', ' ', ex)
        ex = ex[:220].rsplit(' ', 1)[0] + '…'
        cards += f'<li class="post-card"><h2><a href="/{p["slug"]}/">{p["title"]["rendered"]}</a></h2><p>{esc(ex)}</p><a class="more" href="/{p["slug"]}/" aria-label="להמשך קריאה: {esc(html.unescape(p["title"]["rendered"]))}">להמשך קריאה ←</a></li>'
    body = f'''<div class="page-main"><nav class="crumbs" aria-label="פירורי לחם"><a href="/">דף הבית</a> › מדריכים</nav>
<h1>מדריכים</h1><p class="page-meta" style="font-size:18px">מדריכים מעשיים לעסקים שמייבאים: ספקים, משלחים, עמילי מכס ודיווח שוטף – מתוך עשור בתפעול ויבוא.</p>
<ul class="post-list">{cards}</ul></div>'''
    page('he', '/category/guides/', 'מדריכים ליבוא ותפעול לעסקים | מזי נפשי', 'מדריכים מעשיים לעסקים שמייבאים: דמי שהייה בנמל, בחירת משלח ועמיל מכס, דוח סטטוס יבוא שבועי, ומתי כדאי מנהלת יבוא חיצונית.', body, alt='/en/',
         schema={"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": "מדריכים", "url": SITE + "/category/guides/", "inLanguage": "he"}, crumbs_schema([('דף הבית', '/'), ('מדריכים', '/category/guides/')])]})

    # ---- legal pages
    legal = [(1278, '/privacy-policy/', 'מדיניות פרטיות | מזי נפשי', 'איזה מידע נאסף באתר supermazi.com, למה, מי מקבל אליו גישה ומה הזכויות שלכם.'),
             (1195, '/הצהרת-נגישות/', 'הצהרת נגישות | מזי נפשי', 'הצהרת הנגישות של אתר supermazi.com: מה נעשה כדי להנגיש את האתר ואיך לפנות בבקשה או בהערה.'),
             (1228, '/מדיניות-פרטיות-עבור-קמפיינים-בפייסבו/', 'מדיניות פרטיות עבור קמפיינים בפייסבוק | מזי נפשי', 'מדיניות הפרטיות לטפסי לידים בקמפיינים של מזי נפשי בפייסבוק.')]
    for pid, path, t, dsc in legal:
        b = clean_block(PAGES[pid]['content']['rendered'])
        b = re.sub(r' class="wp-block-[a-z-]+"', '', b)
        if pid == 1278:
            b = privacy_fix(b)
        h1 = PAGES[pid]['title']['rendered']
        body = f'<article class="page-main"><nav class="crumbs" aria-label="פירורי לחם"><a href="/">דף הבית</a> › {h1}</nav><h1>{h1}</h1><div class="entry">{b}</div></article>'
        page('he', path, t, dsc, body, alt='/en/')
    redirect('/סופר-מאזי/', '/')
    redirect('/home/', '/')

    # ---- 404
    body = '<div class="page-main" style="text-align:center"><h1>העמוד לא נמצא</h1><p>ייתכן שהקישור השתנה. אפשר לחזור לדף הבית או לפנות אליי ישירות.</p><div class="cta-row" style="justify-content:center"><a class="btn" href="/">לדף הבית</a><a class="btn2" href="/category/guides/">למדריכים</a></div><p lang="en" style="margin-top:28px">Page not found – <a href="/en/">go to the English homepage</a></p></div>'
    page('he', '/404.html', 'העמוד לא נמצא | מזי נפשי', 'העמוד לא נמצא.', body, noindex=True)

    # ---- sitemap & robots
    urls = [('/', hl('/')), ('/import-management/', hl('/import-management/')), ('/operations-manager/', hl('/operations-manager/')),
            ('/category/guides/', None)] + [('/' + p['slug'] + '/', None) for p in posts] + \
           [('/en/', hl('/en/')), ('/en/outsourced-import-management/', hl('/en/outsourced-import-management/')), ('/en/part-time-operations-manager/', hl('/en/part-time-operations-manager/')),
            ('/privacy-policy/', None), ('/הצהרת-נגישות/', None)]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    for u, h in urls:
        loc = SITE + urllib.parse.quote(u)
        sm += f'<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod>'
        if h:
            for l, v in h:
                sm += f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE + v}"/>'
        sm += '</url>\n'
    sm += '</urlset>\n'
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    # keep the old Yoast sitemap address working
    for n in ('sitemap_index.xml',):
        open(os.path.join(OUT, n), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><sitemap><loc>' + SITE + '/sitemap.xml</loc><lastmod>' + TODAY + '</lastmod></sitemap></sitemapindex>\n')
    robots = 'User-agent: *\nDisallow: /\n' if PREVIEW else f'User-agent: *\nAllow: /\nDisallow: /_source/\n\nSitemap: {SITE}/sitemap.xml\n'
    open(os.path.join(OUT, 'robots.txt'), 'w').write(robots)


def yoast(raw):
    s = open(os.path.join(RAW, raw), encoding='utf-8').read()
    t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip().replace('| SUPER MAZI', '| מזי נפשי')
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    return t, html.unescape(m.group(1)) if m else ''


def img_tune(b):
    # hero photo: responsive, eager; other images lazy with intrinsic sizes
    b = b.replace('<img src="/assets/img/mazi-920.webp"', '<img src="/assets/img/mazi-920.webp" srcset="/assets/img/mazi-520.webp 520w, /assets/img/mazi-920.webp 920w" sizes="(max-width:700px) 250px, 460px" width="920" height="920" fetchpriority="high"')
    b = b.replace('<img class="smz-logo-lg" src="/assets/img/logo-280.webp"', '<img class="smz-logo-lg" src="/assets/img/logo-280.webp" width="280" height="313" loading="lazy"')
    b = b.replace('<img class="smz-logo-sm" src="/assets/img/logo-280.webp"', '<img class="smz-logo-sm" src="/assets/img/logo-120.webp" width="120" height="134" loading="lazy"')
    b = b.replace('<img class="bg" src="/assets/img/mint-bg.webp"', '<img class="bg" src="/assets/img/mint-bg.webp" width="817" height="669" loading="lazy"')
    b = b.replace('<img class="ch" src="/assets/img/character-800.webp"', '<img class="ch" src="/assets/img/character-800.webp" srcset="/assets/img/character-520.webp 520w, /assets/img/character-800.webp 800w" sizes="(max-width:860px) 270px, 370px" width="800" height="658" loading="lazy"')
    return b


def privacy_fix(b):
    b = re.sub(r'עודכן לאחרונה: [^<]*', 'עודכן לאחרונה: 10 בדצמבר 2026', b, count=1)
    b = re.sub(r'<li><strong>uPress</strong>[^<]*(?:<[^l][^>]*>[^<]*)*?</li>',
               '<li><strong>GitHub</strong>: שירות האחסון שבו האתר נמצא. הפניות מהטופס לא נשמרות בו.</li><li><strong>Web3Forms</strong>: השירות שמעביר את הפרטים שמילאתם בטופס אל תיבת המייל שלי.</li>', b, count=1)
    return b


if __name__ == '__main__':
    import hashlib
    ASSET_V = hashlib.md5((CSS + JS).encode()).hexdigest()[:8]
    build()
    print('built', 'base=' + (BASE or '/'), 'preview' if PREVIEW else 'production')
