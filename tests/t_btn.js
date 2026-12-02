const C=require('./lib_comp.js');const fs=require('fs');
const D=JSON.parse(fs.readFileSync('data3.json'));const G=JSON.parse(fs.readFileSync('geo/geo.json'));
const c=new C();c.state={data:D,geo:G};
let fails=0,calls=0;const log=[];
const bad=s=>/NaN|undefined|Infinity|\bnull\b/.test(s);
function scan(o,path,hits){if(o==null)return;if(typeof o==='string'){if(bad(o))hits.push(path+'='+o.slice(0,60));return;}if(typeof o==='number'){if(!isFinite(o))hits.push(path+'=num');return;}if(typeof o==='function')return;if(Array.isArray(o)){o.forEach((x,i)=>scan(x,path+'['+i+']',hits));return;}if(typeof o==='object')for(const k of Object.keys(o))scan(o[k],path+'.'+k,hits);}
function render(tag){try{const o=c.renderVals();const h=[];scan(o,'',h);if(h.length){fails++;log.push('ZŁE WARTOŚCI '+tag+': '+h.slice(0,3).join(' | '));}return o;}catch(e){fails++;log.push('WYJĄTEK '+tag+': '+e.message);return null;}}
function fire(tag,fn,arg){calls++;try{fn(arg);}catch(e){fails++;log.push('WYJĄTEK w '+tag+': '+e.message);}}
// 1) menu
let o=render('start');
o.navItems.forEach((n,i)=>{fire('nav'+i,n.pick);const s=c.state.view;o=render('view '+s);});
// 2) w każdym widoku: wszystkie funkcje
const views=['overview','products','countries','flows','stocks','reports'];
const stateChanges={};
for(const v of views){
  c.state.view=v;
  for(const prodIdx of [0,1,2,3]){
    o=render(v+'/prod'+prodIdx);fire('tab',o.tabs[prodIdx].pick);o=render(v+'/after tab');
    if(c.state.prod!==D.prods[prodIdx].k){fails++;log.push('Zakładka '+prodIdx+' nie zmieniła produktu');}
  }
  o=render(v);
  const fns=[];
  const walk=(x,p)=>{if(!x)return;if(Array.isArray(x)){x.forEach((it,i)=>walk(it,p+'['+i+']'));}else if(typeof x==='object'){for(const k of Object.keys(x)){if(typeof x[k]==='function')fns.push([p+'.'+k,x[k]]);else if(typeof x[k]==='object')walk(x[k],p+'.'+k);}}};
  for(const k of Object.keys(o)){if(typeof o[k]==='function')fns.push([k,o[k]]);else if(typeof o[k]==='object')walk(o[k],k);}
  // zredukuj powtórzenia (po 12 na typ)
  const cnt={};
  for(const [p,fn] of fns){const base=p.replace(/\[\d+\]/g,'[]');cnt[base]=(cnt[base]||0)+1;if(cnt[base]>12)continue;
    const before=JSON.stringify({p:c.state.prod,y:c.state.year,c:c.state.ctry,u:c.state.unit,v:c.state.view,z:c.state.zoom,h:c.state.hover,f:c.state.fsel,s:c.state.sortKey});
    const ev={target:{value:p.startsWith('onYear')?'2023':p.startsWith('onCtry')?'DE':p.startsWith('onSearch')?'niem':''}};
    fire(p,fn,ev);
    const after=JSON.stringify({p:c.state.prod,y:c.state.year,c:c.state.ctry,u:c.state.unit,v:c.state.view,z:c.state.zoom,h:c.state.hover,f:c.state.fsel,s:c.state.sortKey});
    stateChanges[v+' '+base]=stateChanges[v+' '+base]||(before!==after);
    render(v+' po '+p);
    // wróć do bazowego stanu
    c.state.view=v;c.state.prod='MG';c.state.year=2025;c.state.ctry='PL';c.state.unit='mt';c.state.zoom=1;c.state.hover=null;c.state.fsel=null;
  }
}
console.log('wywołań:',calls,'błędów:',fails);
log.slice(0,20).forEach(l=>console.log(l));
const noop=Object.entries(stateChanges).filter(([k,v])=>!v).map(([k])=>k);
console.log('Funkcje, które nie zmieniły stanu (w stanie bazowym):',noop.length);noop.forEach(k=>console.log('  ',k));
console.log('Funkcje zmieniające stan:',Object.entries(stateChanges).filter(([k,v])=>v).length);
