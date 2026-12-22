const MAP=(()=>{
 const svg=$('map'),NS='http://www.w3.org/2000/svg',{W,H,X,Y,base}=BM;
 const PIN='M0 0C-3.5-7-15-12.5-15-24A15 15 0 1 1 15-24C15-12.5 3.5-7 0 0Z';
 let view={x:0,y:0,w:W,h:H},onPick=()=>{},cur=[],curSel=null,curOrd=null,curMe=null;
 const box=()=>{const r=svg.getBoundingClientRect();return{w:r.width||800,h:r.height||600}};
 const px=()=>view.w/box().w; // unidades por píxel
 const pos=b=>{let x=X(b.lng),y=Y(b.lat);const out=x<0||x>W||y<0||y>H;return{x:Math.min(W-20,Math.max(20,x)),y:Math.min(H-20,Math.max(40,y)),out}};
 function spread(v){ // separa marcadores superpuestos
  const P=v.map(b=>({b,...pos(b)}));
  const g={};P.forEach(p=>{const k=Math.round(p.x/14)+'_'+Math.round(p.y/14);(g[k]=g[k]||[]).push(p)});
  Object.values(g).forEach(a=>{if(a.length<2)return;a.forEach((p,i)=>{const t=i/a.length*2*Math.PI;p.x+=Math.cos(t)*12;p.y+=Math.sin(t)*12})});
  return P;
 }
 const layer=document.createElementNS(NS,'g'),lbl=document.createElementNS(NS,'g'),rte=document.createElementNS(NS,'g'),meL=document.createElementNS(NS,'g');
 function paint(){
  const u=px(),compact=u>0.75&&cur.length>12,s=u*(compact?0.9:1),showAll=view.w<W*0.38;
  svg.setAttribute('viewBox',`${view.x} ${view.y} ${view.w} ${view.h}`);
  layer.classList.toggle('compact',compact&&!curOrd);
  rte.querySelectorAll('polyline').forEach((l,i)=>l.setAttribute('stroke-width',(i?3:7)*u));rte.querySelectorAll('.start').forEach(g=>g.setAttribute('transform',`translate(${g.dataset.x} ${g.dataset.y}) scale(${u})`));
  meL.querySelectorAll('g').forEach(g=>g.setAttribute('transform',`translate(${g.dataset.x} ${g.dataset.y}) scale(${u})`));
  layer.querySelectorAll('.pin').forEach(g=>{const on=+g.dataset.id===curSel;g.setAttribute('transform',`translate(${g.dataset.x} ${g.dataset.y}) scale(${s*(on?1.3:1)})`)});
  svg.querySelectorAll('#refs .ref').forEach(r=>r.style.opacity=view.w>W*0.9&&innerWidth<600?'.85':'1');
  let t='';
  cur.forEach(p=>{const on=p.b.id===curSel;if(!on&&!showAll)return;
   const fs=(on?15:12.5)*s,ty=p.y-(compact&&!on?18:on?44:36)*s;
   t+=`<text class="pl${on?' on':''}" x="${p.x}" y="${ty}" text-anchor="middle" font-size="${fs}" stroke-width="${4*s}">${esc(p.b.n)}${p.out?' (fuera del plano)':''}</text>`});
  lbl.innerHTML=t;
 }
 function draw(v,sel,fit,o={}){
  curSel=sel;cur=spread(v);curOrd=o.order||null;curMe=o.me||null;const curStart=o.start||null;
  const sorted=[...cur].sort((a,b)=>(a.b.id===sel)-(b.b.id===sel)||a.y-b.y);
  layer.innerHTML=sorted.map(p=>{const c=R[p.b.r].c,on=p.b.id===sel;
   return `<g class="pin${on?' on':''}" data-id="${p.b.id}" data-x="${p.x}" data-y="${p.y}" tabindex="0" role="button" aria-label="${esc(p.b.n)}, ${esc(p.b.a)}"><g class="dot"><circle r="11" fill="${c}" stroke="#111" stroke-width="2.2"/><g transform="translate(-6.6 -6.6) scale(.55)" fill="#fff" style="color:#fff;--ic:${c}">${IC[p.b.r]}</g>${p.b.m!=='menor'?'<circle cx="8.5" cy="-8.5" r="3.6" fill="#ffd400" stroke="#111" stroke-width="1.6"/>':''}</g><g class="full">${p.out?'<circle r="30" cy="-24" fill="none" stroke="#111" stroke-width="2.5" stroke-dasharray="5 4"/>':''}<path d="${PIN}" fill="${c}" stroke="#111" stroke-width="2.6"/><g transform="translate(-9.5 -33.5) scale(.8)" fill="#fff" style="color:#fff;--ic:${c}">${IC[p.b.r]}</g>${p.b.m!=='menor'&&!curOrd?'<circle cx="11" cy="-36" r="5" fill="#ffd400" stroke="#111" stroke-width="2"/>':''}${curOrd?`<circle cx="-12" cy="-38" r="9" fill="#111" stroke="#ffd400" stroke-width="2"/><text x="-12" y="-34" text-anchor="middle" font-family="Archivo,sans-serif" font-weight="800" font-size="11" fill="#fff">${curOrd[p.b.id]}</text>`:''}</g></g>`}).join('');
  // recorrido
  if(curOrd&&cur.length){const sx=curStart?X(curStart[1]):null,sy=curStart?Y(curStart[0]):null;
   const pts=(curStart?[sx+','+sy]:[]).concat([...cur].sort((a,b)=>curOrd[a.b.id]-curOrd[b.b.id]).map(p=>p.x+','+p.y)).join(' ');
   rte.innerHTML=(curStart?`<g data-x="${sx}" data-y="${sy}" class="start"><rect x="-9" y="-9" width="18" height="18" fill="#111" stroke="#ffd400" stroke-width="3"/><text x="13" y="5" font-family="Archivo,sans-serif" font-weight="800" font-size="13" fill="#111" paint-order="stroke" stroke="#fff" stroke-width="4">Salida</text></g>`:'')+`<polyline points="${pts}" fill="none" stroke="#111" stroke-linejoin="round" stroke-linecap="round"/><polyline points="${pts}" fill="none" stroke="#ffd400" stroke-dasharray="1 0" stroke-linejoin="round" stroke-linecap="round"/>`}else rte.innerHTML='';
  if(o.hl){const [a,b]=o.hl;rte.insertAdjacentHTML('afterbegin',`<line x1="${X(a[1])}" y1="${Y(a[0])}" x2="${X(b[1])}" y2="${Y(b[0])}" stroke="#ffd400" stroke-opacity=".75" stroke-width="16" stroke-linecap="round" vector-effect="non-scaling-stroke"/><line x1="${X(a[1])}" y1="${Y(a[0])}" x2="${X(b[1])}" y2="${Y(b[0])}" stroke="#111" stroke-width="2" stroke-dasharray="6 5" vector-effect="non-scaling-stroke"/>`)}
  // tu ubicación
  if(curMe){const x=X(curMe[1]),y=Y(curMe[0]),out=x<0||x>W||y<0||y>H;meL.innerHTML=out?'':`<g data-x="${x}" data-y="${y}"><circle r="22" fill="#1a73e8" opacity=".18"/><circle r="9" fill="#1a73e8" stroke="#fff" stroke-width="3"/></g>`}else meL.innerHTML='';
  if(fit){const extra=curMe&&!(X(curMe[1])<0||X(curMe[1])>W||Y(curMe[0])<0||Y(curMe[0])>H)?[{x:X(curMe[1]),y:Y(curMe[0])}]:[];if(curStart)extra.push({x:X(curStart[1]),y:Y(curStart[0])});fitTo(cur.concat(extra))}
  paint();
 }
 function clamp(){
  const b=box(),ar=b.h/b.w;
  view.w=Math.max(180,Math.min(view.w,W*1.15));view.h=view.w*ar;
  view.x=Math.max(-view.w*.3,Math.min(view.x,W-view.w*.7));view.y=Math.max(-view.h*.3,Math.min(view.y,H-view.h*.7));
 }
 function fitTo(P){
  const b=box(),ar=b.h/b.w;
  if(!P.length){view={x:0,y:0,w:W,h:W*ar};clamp();return}
  const inn=P.filter(p=>!p.out),Q=inn.length?inn:P;
  let x0=Math.min(...Q.map(p=>p.x)),x1=Math.max(...Q.map(p=>p.x)),y0=Math.min(...Q.map(p=>p.y)),y1=Math.max(...Q.map(p=>p.y));
  const pad=90;x0-=pad;x1+=pad;y0-=pad+30;y1+=pad;
  let w=Math.max(x1-x0,420),h=Math.max(y1-y0,420*ar);
  if(h/w>ar)w=h/ar;else h=w*ar;
  view={x:(x0+x1)/2-w/2,y:(y0+y1)/2-h/2,w,h};clamp();
 }
 function zoom(f,cx,cy){
  const b=box();const mx=view.x+(cx??b.w/2)/b.w*view.w,my=view.y+(cy??b.h/2)/b.h*view.h;
  const nw=Math.max(180,Math.min(view.w*f,W*1.15)),k=nw/view.w;
  view.x=mx-(mx-view.x)*k;view.y=my-(my-view.y)*k;view.w=nw;clamp();paint();
 }
 function init(f){
  onPick=f;
  svg.innerHTML=base;svg.appendChild(rte);svg.appendChild(layer);svg.appendChild(meL);svg.appendChild(lbl);meL.style.pointerEvents='none';
  const pts=new Map();let moved=0,last=null,pinch=null;
  let hintT;const hint=()=>{const h=$('ghint');if(!h)return;h.classList.add('on');clearTimeout(hintT);hintT=setTimeout(()=>h.classList.remove('on'),1400)};
  svg.addEventListener('touchmove',e=>{if(e.touches.length>1)e.preventDefault()},{passive:false});
  svg.addEventListener('pointerdown',e=>{pts.set(e.pointerId,{x:e.clientX,y:e.clientY,t:e.pointerType==='touch'});moved=0;if(pts.size===2){const[a,b]=[...pts.values()];pinch=Math.hypot(a.x-b.x,a.y-b.y)}});
  svg.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;const p=pts.get(e.pointerId),dx=e.clientX-p.x,dy=e.clientY-p.y;
   if(pts.size===1&&p.t){if(Math.abs(dx)+Math.abs(dy)>8){moved=1;hint()}return}
   if(pts.size===1){if(Math.abs(dx)+Math.abs(dy)>3||moved){moved=1;svg.setPointerCapture(e.pointerId);const u=px();view.x-=dx*u;view.y-=dy*u;clamp();paint()}}
   pts.set(e.pointerId,{x:e.clientX,y:e.clientY,t:p.t});
   if(pts.size===2&&pinch){const[a,b]=[...pts.values()],d=Math.hypot(a.x-b.x,a.y-b.y),r=svg.getBoundingClientRect(),u=px();moved=1;view.x-=dx/2*u;view.y-=dy/2*u;clamp();zoom(pinch/d,(a.x+b.x)/2-r.left,(a.y+b.y)/2-r.top);pinch=d}});
  const up=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null};
  svg.addEventListener('pointerup',e=>{const was=moved;up(e);if(!was){const g=e.target.closest('.pin');if(g)onPick(+g.dataset.id)}});
  svg.addEventListener('pointercancel',up);
  svg.addEventListener('wheel',e=>{e.preventDefault();const r=svg.getBoundingClientRect();zoom(e.deltaY>0?1.2:1/1.2,e.clientX-r.left,e.clientY-r.top)},{passive:false});
  svg.addEventListener('keydown',e=>{if(e.key!=='Enter'&&e.key!==' ')return;const g=e.target.closest('.pin');if(g){e.preventDefault();onPick(+g.dataset.id)}});
  $('zin').onclick=()=>zoom(1/1.5);$('zout').onclick=()=>zoom(1.5);$('zfit').onclick=()=>{fitTo(cur);paint()};
  addEventListener('resize',()=>{clamp();paint()});
 }
 function focus(b){const p=cur.find(p=>p.b.id===b.id);if(!p)return;const w=Math.min(view.w,520),h=w*box().h/box().w;view={x:p.x-w/2,y:p.y-h/2-20,w,h};clamp();paint()}
 return{init,draw,focus};
})();
