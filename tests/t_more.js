const C=require('./lib_comp.js');const fs=require('fs');
const D=JSON.parse(fs.readFileSync('data3.json'));const G=JSON.parse(fs.readFileSync('geo/geo.json'));
const num=s=>{const m=String(s).replace(/−/g,'-').replace(/\s/g,'').replace(',','.').match(/[+-]?[0-9.]+/);return m?parseFloat(m[0]):NaN;};
const dec=s=>{const m=String(s).replace(/\s/g,'').replace(',','.').match(/\.(\d+)/);return m?m[1].length:0;};
let issues=[];let n=0;
const c=new C();c.state={data:D,geo:G};
// 1) pełna macierz: brak NaN/undefined na wszystkich widokach i jednostkach
const bad=s=>/NaN|undefined|Infinity|\bnull\b/.test(s);
const scan=(o,h,p='')=>{if(o==null)return;if(typeof o==='string'){if(bad(o))h.push(p+'='+o);return;}if(typeof o==='number'){if(!isFinite(o))h.push(p);return;}if(typeof o==='function')return;if(Array.isArray(o)){o.forEach((x,i)=>scan(x,h,p+'['+i+']'));return;}for(const k of Object.keys(o))scan(o[k],h,p+'.'+k);};
let combos=0,badc=0;
for(const view of ['overview','products','countries','flows','stocks','reports'])for(const p of D.prods.map(x=>x.k))for(const y of D.years)for(const u of ['mt','kbd'])for(const k of Object.keys(D.ctry)){
  if(view!=='overview'&&k!=='PL'&&k!=='UA')continue;
  c.state=Object.assign(c.state,{view,prod:p,year:y,unit:u,ctry:k,hover:k,fsel:null});combos++;
  try{const h=[];scan(c.renderVals(),h);if(h.length){badc++;if(badc<6)issues.push('NaN/undefined '+[view,p,y,u,k]+': '+h[0]);}}catch(e){badc++;issues.push('wyjątek '+[view,p,y,u,k]+': '+e.message);}
}
console.log('kombinacji widok×produkt×rok×jednostka×kraj:',combos,'z błędami:',badc);
// 2) kb/d vs Mt
for(const p of D.prods)for(const k of ['PL','DE','UA']){c.state=Object.assign(c.state,{view:'overview',prod:p.k,year:2025,ctry:k,hover:null});
  c.state.unit='mt';const a=num(c.renderVals().kpis[0].val);c.state.unit='kbd';const o2=c.renderVals();const b=num(o2.kpis[0].val);n++;
  const expd=a*1000*p.bbl/365;const tol=0.5*Math.pow(10,-dec(o2.kpis[0].val))+0.5*Math.pow(10,-dec(0))*0+Math.abs(expd)*0.01;
  if(Math.abs(b-expd)>tol)issues.push('kb/d '+p.k+' '+k+': '+b+' vs '+expd.toFixed(2));}
// 3) wykresy kołowe
c.state=Object.assign(c.state,{unit:'mt'});
for(const p of D.prods.map(x=>x.k))for(const y of D.years)for(const k of Object.keys(D.ctry).filter(k=>D.ctry[k].t===1)){
  c.state=Object.assign(c.state,{view:'overview',prod:p,year:y,ctry:k});const o=c.renderVals();
  for(const segs of [o.impSegs,o.expSegs]){if(!segs.length)continue;n++;const s=segs.reduce((a,x)=>a+num(x.pct),0);if(Math.abs(s-100)>0.6)issues.push('suma % '+[p,y,k]+': '+s.toFixed(1));}
  // Inne nie ujemne
  for(const r of o.imports.concat(o.exports)){if(r.name==='Inne'&&num(r.val)<0){issues.push('Inne<0 '+[p,y,k]);}}
}
// 4) sortowanie krajów
c.state=Object.assign(c.state,{view:'countries',prod:'MG',year:2025,ctry:'PL'});
for(const sk of [0,1,2,3]){const o=c.renderVals();o.sortBtns[sk].pick();const o2=c.renderVals();const key=['cons','imp','exp','net'][sk];
  const vals=o2.cRows.map(r=>num(r[key])).filter(x=>!isNaN(x));n++;
  let ok=true;for(let i=1;i<vals.length;i++){if(vals[i]>vals[i-1]+0.051){ok=false;}}
  if(!ok)issues.push('sortowanie '+key+' nie jest malejące: '+vals.slice(0,6).join(','));}
// 5) kraje spoza OECD: konsumpcja = GLOBALDEM
const non=Object.keys(D.ctry).filter(k=>D.ctry[k].t!==1);
c.state=Object.assign(c.state,{view:'overview',unit:'mt'});let nn=0;
for(const p of D.prods)for(const k of non)for(let i=0;i<D.years.length;i++){
  c.state=Object.assign(c.state,{prod:p.k,ctry:k,year:D.years[i]});const o=c.renderVals();const dv=D.dem[p.k][k]&&D.dem[p.k][k][i];nn++;
  if(dv==null){continue;}const exp=dv*365/p.bbl/1000;const sh=o.kpis[0].val;if(Math.abs(num(sh)-exp)>0.5*Math.pow(10,-dec(sh))+1e-6)issues.push('spoza OECD '+[p.k,k,D.years[i]]+': '+sh+' vs '+exp.toFixed(4));}
console.log('kraje spoza OECD sprawdzone:',nn);
console.log('sprawdzeń dodatkowych:',n,'problemów:',issues.length);issues.slice(0,15).forEach(x=>console.log(' -',x));
