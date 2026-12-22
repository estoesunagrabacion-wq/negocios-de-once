const BM=(()=>{
 const L0=-58.4097,L1=-58.3955,T0=-34.6006,T1=-34.6120,K=82300,KY=100000;
 const W=Math.round((L1-L0)*K),H=Math.round((T0-T1)*KY),X=l=>(l-L0)*K,Y=l=>(T0-l)*KY;
 // calles: [coordenada, nombre, avenida, desde, hasta]
 const EW=[[-34.6020,'Tucumán'],[-34.6032,'Lavalle'],[-34.6046,'Av. Corrientes',1],[-34.6054,'Valentín Gómez'],[-34.6062,'Sarmiento'],[-34.6074,'Perón'],[-34.6086,'Bartolomé Mitre'],[-34.6100,'Av. Rivadavia',1],[-34.6113,'Av. H. Yrigoyen',1]];
 const NSs=[[-58.3967],[-58.3980,'Uriburu'],[-58.3993,'Pasteur'],[-58.4007,'Azcuénaga'],[-58.4019,'Larrea'],[-58.4032,'Paso'],[-58.4048,'Castelli'],[-58.4060,'Av. Pueyrredón',1],[-58.4072,'Boulogne Sur Mer',0,-34.6006,-34.6074],[-58.4088,'',0,-34.6006,-34.6074]];
 const sw=a=>a?26:14;
 const ys=EW.map(e=>Y(e[0])).sort((a,b)=>a-b);
 let base=`<rect width="${W}" height="${H}" class="st"/>`;
 // manzanas: celdas entre calles; las calles cortas se cortan en Perón
 const xsAll=NSs.map(n=>X(n[0])),xsN=NSs.filter(n=>!n[3]).map(n=>X(n[0]));
 const cut=Y(-34.6074);
 const rows=[0,...ys,H];
 for(let i=0;i<rows.length-1;i++){
  const y0=rows[i],y1=rows[i+1],north=y1<=cut+1;
  const xs=[0,...(north?xsAll:xsN).sort((a,b)=>a-b),W];
  const hw=y=>{const e=EW.find(e=>Math.abs(Y(e[0])-y)<.5);return e?sw(e[2])/2:0};
  for(let j=0;j<xs.length-1;j++){
   const x0=xs[j],x1=xs[j+1];
   const nw=x=>{const n=NSs.find(n=>Math.abs(X(n[0])-x)<.5);return n?sw(n[2])/2:0};
   const bx=x0+nw(x0),by=y0+hw(y0),bw=x1-nw(x1)-bx,bh=y1-hw(y1)-by;
   if(bw>2&&bh>2)base+=`<rect class="bk" x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="5"/>`;
  }
 }
 // plaza Miserere y estación Once (al oeste de Pueyrredón)
 const eX=X(-58.4060)-13,wX=-60;
 const pY=Y(-34.6086)+7,pH=Y(-34.6100)-13-pY,pW=eX-wX;
 base+=`<rect class="plaza" x="${wX}" y="${pY}" width="${pW}" height="${pH}" rx="6"/>`;
 [[.12,.3,9],[.3,.7,11],[.5,.25,8],[.62,.72,10],[.8,.35,9],[.9,.75,7],[.4,.5,6],[.72,.55,6]].forEach(([a,b,r])=>base+=`<circle class="tree" cx="${wX+a*pW}" cy="${pY+b*pH}" r="${r}"/>`);
 base+=`<text class="lm" x="${wX+pW*.55}" y="${pY+pH/2+7}" text-anchor="middle">PLAZA MISERERE</text>`;
 const sY=Y(-34.6074)+7,sH=Y(-34.6086)-7-sY;
 base+=`<rect class="stn" x="${wX}" y="${sY}" width="${pW}" height="${sH}" rx="4"/>`;
 for(let i=0;i<4;i++){const ry=sY+12+i*(sH-24)/3;base+=`<line class="rail" x1="${wX}" y1="${ry}" x2="${eX-112}" y2="${ry}"/>`}
 base+=`<rect x="${eX-104}" y="${sY+5}" width="98" height="${sH-10}" rx="3" fill="#222"/><text class="stt" x="${eX-55}" y="${sY+sH/2-2}" text-anchor="middle">ESTACIÓN</text><text class="stt" x="${eX-55}" y="${sY+sH/2+16}" text-anchor="middle">ONCE</text>`;
 // líneas de subte bajo las avenidas
 const sub=(c,pts)=>`<polyline points="${pts.map(p=>X(p[1])+','+Y(p[0])).join(' ')}" fill="none" stroke="${c}" stroke-width="5" stroke-dasharray="14 7" opacity=".9"/>`;
 base+=sub('#18a5d6',[[-34.6100,-58.4097],[-34.6100,-58.3955]])+sub('#e03a3e',[[-34.6046,-58.4097],[-34.6046,-58.3955]])+sub('#f2c200',[[-34.6006,-58.4060],[-34.6120,-58.4060]]);
 // nombres de calles
 EW.forEach(([l,n,a])=>{if(!n)return;const y=Y(l)+(a?6:5);[X(-58.4027),X(-58.3975)].forEach(x=>base+=`<text class="sn${a?' av':''}" x="${x}" y="${y}" text-anchor="middle">${n}</text>`)});
 NSs.forEach(([l,n,a,f])=>{if(!n)return;[Y(-34.6026),Y(-34.6068)].forEach((y,i)=>{if(f&&i)return;base+=`<text class="sn${a?' av':''}" transform="translate(${X(l)-(a?6:5)} ${y}) rotate(90)" text-anchor="middle">${n}</text>`})});
 // referencias
 const subSt=[['A','Plaza Miserere','#18a5d6',-34.6100,-58.4066,'s'],['H','Once','#f2c200',-34.6092,-58.4060,'w'],['B','Pueyrredón','#e03a3e',-34.6046,-58.4068,'n'],['H','Corrientes','#f2c200',-34.6037,-58.4060,'w'],['B','Pasteur-AMIA','#e03a3e',-34.6046,-58.3993,'n']];
 let marks='';
 subSt.forEach(([L,n,c,la,lo,side])=>{const x=X(lo),y=Y(la),dk=c==='#f2c200';
  const lx=side==='w'?x-20:x,ly=side==='n'?y-22:side==='s'?y+32:y+5,an=side==='w'?'end':'middle';
  marks+=`<g class="ref"><circle cx="${x}" cy="${y}" r="12" fill="${c}" stroke="#111" stroke-width="3"/><text x="${x}" y="${y+5}" text-anchor="middle" class="sl" fill="${dk?'#111':'#fff'}">${L}</text><text class="rn" x="${lx}" y="${ly}" text-anchor="${an}">${n}</text></g>`});
 const ax=X(-58.39966),ay=Y(-34.60184);
 marks+=`<g class="ref"><rect x="${ax-9}" y="${ay-9}" width="18" height="18" fill="#fff" stroke="#111" stroke-width="3"/><text class="rn" x="${ax+16}" y="${ay+5}">AMIA</text></g>`;
 base+=`<g id="refs">${marks}</g>`;

 return{W,H,X,Y,base};
})();
