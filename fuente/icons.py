import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import re
from playwright.sync_api import sync_playwright
tpl=open('template.html').read()
IC=dict(re.findall(r"^ (\w+):'(.*)',?$",tpl[tpl.index('const IC={'):tpl.index('};',tpl.index('const IC={'))],re.M))
cols={'camping':'#1f7a3a','electronica':'#1450c8','bazar':'#e2520c','ferreteria':'#3d4a5c','ropa':'#c4136b','jugueteria':'#7434d6','libreria':'#0b7f93','telas':'#a21caf','calzado':'#7c2d12','cotillon':'#9f1239','importados':'#b45309','artesanos':'#4d7c0f'}
PIN='M0 0C-3.5-7-15-12.5-15-24A15 15 0 1 1 15-24C15-12.5 3.5-7 0 0Z'
def icon(sz,mask):
    # contenido dentro del 80% central para íconos maskable
    k=0.78 if mask else 0.92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{sz}" height="{sz}" viewBox="0 0 512 512">
<rect width="512" height="512" fill="#ffd400" {'' if mask else 'rx="96"'}/>
<g transform="translate(256 256) scale({k}) translate(-256 -256)">
<rect x="40" y="40" width="432" height="432" rx="40" fill="none" stroke="#111" stroke-width="18" {'opacity="0"' if mask else ''}/>
<g transform="translate(256 300) scale(6.2)"><path d="{PIN}" fill="#111"/><circle cy="-24" r="10.5" fill="#ffd400"/>
<text y="-19.6" text-anchor="middle" font-family="Anton" font-size="13" fill="#111">11</text></g>
<text x="256" y="420" text-anchor="middle" font-family="Anton" font-size="92" fill="#111" letter-spacing="4">ONCE</text>
</g></svg>'''
D=open('data.js').read();NB=D.count("{r:'");NR=len(cols)
chips=''.join(f'<div class="c" style="background:{c}"><svg viewBox="0 0 24 24" fill="#fff" style="color:#fff;--ic:{c}">{IC[k]}</svg></div>' for k,c in cols.items())
og=f'''<html><body style="margin:0"><div style="width:1200px;height:630px;background:#ffd400;position:relative;font-family:Archivo,sans-serif;overflow:hidden;border-bottom:18px solid #111;box-sizing:border-box">
<div style="position:absolute;left:70px;top:70px;background:#e3261c;color:#fff;font:800 30px Archivo,sans-serif;padding:8px 18px;border:4px solid #111;transform:rotate(-2deg)">Guía de comercios · Balvanera</div>
<div style="position:absolute;left:66px;top:140px;font:400 168px/0.92 Anton;color:#111">NEGOCIOS<br>DE ONCE</div>
<div style="position:absolute;left:70px;top:500px;display:flex;gap:8px">{chips}</div>
<svg style="position:absolute;right:70px;top:90px" width="260" height="330" viewBox="-20 -46 40 50"><path d="{PIN}" fill="#111"/><circle cy="-24" r="10.5" fill="#ffd400"/><text y="-19.6" text-anchor="middle" font-family="Anton" font-size="13" fill="#111">11</text></svg>
<div style="position:absolute;right:70px;top:440px;font:800 28px Archivo,sans-serif;color:#111;text-align:right">{NB} negocios · {NR} rubros<br>mapa, fichas y buscador</div>
</div><style>.c{{width:50px;height:50px;border:4px solid #111;box-shadow:4px 4px 0 #111;display:flex;align-items:center;justify-content:center;box-sizing:border-box}}.c svg{{width:30px;height:30px}}</style></body></html>'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,sz,mask in [('icon-192',192,False),('icon-512',512,False),('icon-maskable-512',512,True),('apple-touch-icon',180,True),('favicon-32',32,False)]:
        pg=b.new_page(viewport={'width':sz,'height':sz})
        pg.set_content(f'<html><body style="margin:0;background:transparent">{icon(sz,mask)}</body></html>');pg.wait_for_timeout(200)
        pg.screenshot(path=f'../icons/{name}.png',omit_background=True)
    open('../icons/icon.svg','w').write(icon(512,False))
    pg=b.new_page(viewport={'width':1200,'height':630});pg.set_content(og);pg.wait_for_timeout(300)
    pg.screenshot(path='../icons/og.png')
    b.close()
print(len(IC))
