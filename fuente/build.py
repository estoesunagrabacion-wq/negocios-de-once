import re, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
B = HERE
(HERE/'salida').mkdir(exist_ok=True)
tpl = (B/'template.html').read_text()
data = (B/'data.js').read_text()
meta = '<meta name="claude:search" content="Guía de comercios del barrio de Once, en Buenos Aires, por rubros: camping y pesca, electrónica, bazar, ferretería, ropa, juguetería y librería. Buscador por nombre, calle o producto, filtro por venta mayorista o minorista, y ficha de cada negocio con dirección, horario, teléfono, WhatsApp, web, Instagram y resumen.">'

# ---------- Versión artefacto: plano SVG ----------
svg_css = """#map{display:block;width:100%;height:min(72vh,640px,112vw);background:light-dark(#d9d2c0,#2a2620);touch-action:pan-y;cursor:grab;user-select:none}
#map:active{cursor:grabbing}
#map .st{fill:light-dark(#d9d2c0,#2a2620)}
#map .bk{fill:light-dark(#fbf8f1,#3a352b)}
#map .av{stroke:light-dark(#cfc6b0,#24211b)}#map .bld{fill:light-dark(#e6dcc6,#4a4336)}
#map .lb{font:800 12px Archivo,sans-serif;fill:light-dark(#6b5f45,#d8ccb0);letter-spacing:.08em}
#map .cr{font:600 10px Archivo,sans-serif;fill:light-dark(#8a8170,#9a917e)}
#map .plaza{fill:light-dark(#b9d89a,#2f4a26)}#map .tree{fill:light-dark(#8fbf6a,#3f6332)}
#map .stn{fill:#4a4a4a}#map .rail{stroke:#8a8a8a;stroke-width:3;stroke-dasharray:2 6}
#map .stt{font:400 15px Anton,Impact,sans-serif;fill:#ffd400;letter-spacing:.06em}
#map .lm{font:400 19px Anton,Impact,sans-serif;fill:light-dark(#2f5a1d,#cfe8b8);letter-spacing:.08em}
#map .sn{font:700 11px Archivo,sans-serif;fill:light-dark(#7a7262,#b3aa94);letter-spacing:.02em;paint-order:stroke;stroke:light-dark(#fbf8f1,#2a2620);stroke-width:3px;stroke-linejoin:round}
#map .sn.av{font:800 14px Archivo,sans-serif;fill:light-dark(#3b372e,#e9e2cf);text-transform:uppercase;letter-spacing:.06em}
#map .sl{font:800 13px Archivo,sans-serif}
#map .rn{font:800 13px Archivo,sans-serif;fill:light-dark(#111,#f3efe4);paint-order:stroke;stroke:light-dark(#fbf8f1,#2a2620);stroke-width:4px;stroke-linejoin:round}
#map .compact .pin .full,#map g:not(.compact)>.pin .dot{display:none}#map .compact .pin.on .full{display:inline}#map .compact .pin.on .dot{display:none}
#map .pin{cursor:pointer}#map .pin:focus{outline:none}#map .pin:focus-visible path{stroke:var(--red);stroke-width:4}
#map .pl{font-family:Archivo,sans-serif;font-weight:800;fill:#111;paint-order:stroke;stroke:#fff;stroke-linejoin:round;pointer-events:none}
#map .pl.on{fill:#111;stroke:#ffd400}
.zoom{position:absolute;right:12px;top:12px;display:flex;flex-direction:column;gap:6px;z-index:2}
.zoom button{width:42px;height:42px;border:3px solid #111;background:#fff;color:#111;font:800 22px Archivo,sans-serif;box-shadow:3px 3px 0 #111;cursor:pointer;display:flex;align-items:center;justify-content:center}
.zoom button:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin:10px 2px 0;font-size:13px;font-weight:700;color:var(--mute);align-items:center}
.legend span{display:inline-flex;align-items:center;gap:6px}
.legend i{display:inline-block;width:16px;height:16px;border-radius:50%;border:2px solid #111;font:800 10px/12px Archivo,sans-serif;text-align:center;font-style:normal}"""
svg_el = '<div id="ghint" class="ghint" aria-hidden="true">Usá dos dedos para mover el plano</div><svg id="map" role="img" aria-label="Plano de Once con los negocios elegidos. Arrastrá para moverte y usá los botones para acercar."></svg><div class="zoom"><button id="zin" type="button" aria-label="Acercar">+</button><button id="zout" type="button" aria-label="Alejar">−</button><button id="zfit" type="button" aria-label="Ver todos los negocios elegidos"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="2.6"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>'
svg_note = '<span class="legend"><span><i style="background:#18a5d6;color:#fff">A</i><i style="background:#e03a3e;color:#fff">B</i><i style="background:#f2c200">H</i> Subte</span><span><i style="background:#ffd400;width:12px;height:12px"></i> Vende por mayor</span><span>En la compu arrastrá para moverte; en el celular, usá dos dedos para mover y acercar · «Cómo llegar» abre la ubicación exacta</span></span>'
svg_js = (HERE/'basemap.js').read_text()+(HERE/'svgmap.js').read_text()

# ---------- Versión GitHub: Leaflet + OSM ----------
lf_head = '''<link rel="stylesheet" href="vendor/leaflet/leaflet.css">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#ffd400">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="icon" type="image/svg+xml" href="icons/icon.svg">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Once">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="description" content="Guía de comercios del barrio de Once por rubros: mapa, fichas con WhatsApp, web e Instagram, y buscador.">
<meta property="og:type" content="website">
<meta property="og:title" content="Negocios de Once">
<meta property="og:description" content="Más de 100 negocios en 12 rubros, con mapa, fichas y buscador.">
<meta property="og:image" content="https://estoesunagrabacion-wq.github.io/negocios-de-once/icons/og.png">
<meta property="og:url" content="https://estoesunagrabacion-wq.github.io/negocios-de-once/">
<meta name="twitter:card" content="summary_large_image">'''
lf_css = """.legend{font-size:13px;font-weight:700;color:var(--mute)}
#map{height:min(64vh,580px);z-index:0;background:#e8e2d2}
.leaflet-tooltip{font:800 14px Archivo,sans-serif;border:2px solid #111;border-radius:0;box-shadow:3px 3px 0 #111}"""
lf_el = '<div id="ghint" class="ghint" aria-hidden="true">Usá dos dedos para mover el mapa</div><div id="map" role="region" aria-label="Mapa de Once con los negocios elegidos"></div>'
lf_note = '<span class="legend">El punto amarillo en el marcador indica que vende por mayor. Los círculos A, B y H son estaciones de subte. Mapa de © colaboradores de OpenStreetMap.</span>'
lf_lib = '<script src="vendor/leaflet/leaflet.js"></script>'
lf_js = (HERE/"basemap.js").read_text()+r"""
const MAP=(()=>{
 const mob=matchMedia('(pointer:coarse)').matches;const map=L.map('map',{dragging:!mob,tap:false}).setView([-34.6070,-58.4025],16);
 if(mob){const box=$('map');let t,sx,sy;box.addEventListener('touchstart',e=>{if(e.touches.length===1){sx=e.touches[0].clientX;sy=e.touches[0].clientY}},{passive:true});box.addEventListener('touchmove',e=>{if(e.touches.length!==1)return;const m=e.touches[0];if(Math.abs(m.clientX-sx)+Math.abs(m.clientY-sy)<10)return;const h=$('ghint');if(!h)return;h.classList.add('on');clearTimeout(t);t=setTimeout(()=>h.classList.remove('on'),1400)},{passive:true})}
 L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; colaboradores de <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(map);
 const layer=L.layerGroup().addTo(map),extra=L.layerGroup().addTo(map);let onPick=()=>{};
 const icon=(b,on,n)=>{const k=on?1.3:1,w=36*k,h=46*k,c=R[b.r].c;return L.divIcon({className:'',iconSize:[w,h],iconAnchor:[w/2,h],html:`<svg width="${w}" height="${h}" viewBox="-22 -48 40 50" style="overflow:visible"><path d="M0 0C-3.5-7-15-12.5-15-24A15 15 0 1 1 15-24C15-12.5 3.5-7 0 0Z" fill="${c}" stroke="#111" stroke-width="2.6"/><g transform="translate(-9.5 -33.5) scale(.8)" fill="#fff" style="color:#fff;--ic:${c}">${IC[b.r]}</g>${n?`<circle cx="-12" cy="-38" r="9" fill="#111" stroke="#ffd400" stroke-width="2"/><text x="-12" y="-34" text-anchor="middle" font-family="Archivo,sans-serif" font-weight="800" font-size="11" fill="#fff">${n}</text>`:b.m!=='menor'?'<circle cx="11" cy="-36" r="5" fill="#ffd400" stroke="#111" stroke-width="2"/>':''}</svg>`})};
 const subs=[['A','Plaza Miserere','#18a5d6',-34.6094,-58.4063],['H','Once','#f2c200',-34.6090,-58.4060],['B','Pueyrredón','#e03a3e',-34.6045,-58.4054],['H','Corrientes','#f2c200',-34.6038,-58.4053],['B','Pasteur-AMIA','#e03a3e',-34.6045,-58.3996]];
 subs.forEach(([l,n,c,la,lo])=>L.marker([la,lo],{icon:L.divIcon({className:'',iconSize:[26,26],iconAnchor:[13,13],html:`<div title="Subte ${l} · ${n}" style="width:26px;height:26px;border-radius:50%;background:${c};border:3px solid #111;box-sizing:border-box;font:800 12px/20px Archivo,sans-serif;text-align:center;color:${l==='H'?'#111':'#fff'}">${l}</div>`}),interactive:false,keyboard:false}).addTo(map));
 function draw(v,sel,fit,o={}){
  layer.clearLayers();extra.clearLayers();const ord=o.order;
  if(o.hl)L.polyline(o.hl,{color:'#ffd400',weight:16,opacity:.75,interactive:false}).addTo(extra);
  v.forEach(b=>L.marker([b.lat,b.lng],{icon:icon(b,sel===b.id,ord&&ord[b.id]),title:b.n,keyboard:true,zIndexOffset:sel===b.id?1000:0}).bindTooltip(b.n,{direction:'top',offset:[0,-40]}).on('click',()=>onPick(b.id)).addTo(layer));
  if(ord&&v.length){const pts=(o.start?[o.start]:[]).concat(v.map(b=>[b.lat,b.lng]));if(o.start)L.marker(o.start,{icon:L.divIcon({className:'',iconSize:[18,18],iconAnchor:[9,9],html:'<div title="Salida" style="width:18px;height:18px;background:#111;border:3px solid #ffd400;box-sizing:border-box"></div>'}),interactive:false}).bindTooltip('Salida',{permanent:true,direction:'right'}).addTo(extra);L.polyline(pts,{color:'#111',weight:7,opacity:.9}).addTo(extra);L.polyline(pts,{color:'#ffd400',weight:3}).addTo(extra)}
  if(o.me){L.circleMarker(o.me,{radius:16,stroke:false,fillColor:'#1a73e8',fillOpacity:.18}).addTo(extra);L.circleMarker(o.me,{radius:8,color:'#fff',weight:3,fillColor:'#1a73e8',fillOpacity:1}).addTo(extra)}
  if(fit&&v.length){const n=v.filter(b=>b.lng>-58.410),pts=(n.length?n:v).map(b=>[b.lat,b.lng]);if(o.me)pts.push(o.me);map.fitBounds(L.latLngBounds(pts),{padding:[40,40],maxZoom:17})}
 }
 return{init:f=>onPick=f,draw,focus:b=>map.setView([b.lat,b.lng],Math.max(map.getZoom(),17))};
})();"""

INSTALL = r'''
<style>
#inst{position:fixed;right:16px;bottom:16px;z-index:1000;display:none;align-items:center;gap:8px;background:#e3261c;color:#fff;border:3px solid #111;box-shadow:4px 4px 0 #111;font:800 16px Archivo,sans-serif;padding:0 16px;min-height:50px;cursor:pointer}
#inst:focus-visible{outline:3px solid #111;outline-offset:3px}
#ios{position:fixed;left:12px;right:12px;bottom:12px;z-index:1001;display:none;background:#fff;color:#111;border:3px solid #111;box-shadow:5px 5px 0 #111;padding:14px 46px 14px 16px;font:600 15px/1.45 Archivo,sans-serif}
#ios b{font-weight:800}#ios button{position:absolute;right:6px;top:6px;width:40px;height:40px;border:0;background:none;font:800 22px Archivo;cursor:pointer;color:#111}
@media (display-mode:standalone){#inst,#ios{display:none!important}}
</style>
<button id="inst" type="button"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6"><path d="M12 3v12M6 10l6 6 6-6M4 20h16"/></svg>Instalar app</button>
<div id="ios" role="dialog" aria-label="Cómo instalar"><b>Instalá la app en tu iPhone:</b> tocá <b>Compartir</b> (el cuadrado con la flecha) y elegí <b>Agregar a inicio</b>.<button type="button" aria-label="Cerrar">×</button></div>
<script>
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
(()=>{let ev=null;const b=document.getElementById('inst'),ios=document.getElementById('ios');
 const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;if(!standalone)b.style.display='flex'});
 b.onclick=async()=>{if(!ev)return;ev.prompt();await ev.userChoice;ev=null;b.style.display='none'};
 addEventListener('appinstalled',()=>{b.style.display='none'});
 let seen=false;try{seen=localStorage.getItem('once-ios-hint')}catch(e){}
 if(/iphone|ipad|ipod/i.test(navigator.userAgent)&&!standalone&&!seen)ios.style.display='block';
 ios.querySelector('button').onclick=()=>{ios.style.display='none';try{localStorage.setItem('once-ios-hint','1')}catch(e){}};
})();
</script>
</body>'''
def build(maphead, mapcss, mapel, mapnote, maplib, mapjs, foot, m=''):
    out = tpl
    for k, v in {'%%META%%': m, '%%MAPHEAD%%': maphead, '%%MAPCSS%%': mapcss, '%%MAPEL%%': mapel,
                 '%%MAPNOTE%%': mapnote, '%%MAPLIB%%': maplib, '%%MAPJS%%': mapjs, '%%FOOT%%': foot, '%%DATA%%': data}.items():
        out = out.replace(k, v)
    assert '%%' not in out
    return out

art = build('', svg_css, svg_el, svg_note, '', svg_js, '', meta)
gh = build(lf_head, lf_css, lf_el, lf_note, lf_lib, lf_js, 'Código en <a href="https://github.com/estoesunagrabacion-wq/negocios-de-once">GitHub</a>.')
(HERE/'salida'/'artefacto.html').write_text(art)
gh = gh.replace('</body>', INSTALL, 1)
(ROOT/'index.html').write_text(gh)
for f, s in [('art', art), ('gh', gh)]:
    js = re.findall(r'<script>(.*?)</script>', s, re.S)[-1]
    (B/f'{f}.js').write_text(js)
print(len(art), len(gh), data.count("r:'"))
