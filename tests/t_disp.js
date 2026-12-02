const C=require('./lib_comp.js');const fs=require('fs');
const D=JSON.parse(fs.readFileSync('data3.json'));const G=JSON.parse(fs.readFileSync('geo/geo.json'));
const c=new C();c.state.data=D;c.state.geo=G;
const num=s=>{if(s==null)return null;const m=String(s).replace(/−/g,'-').replace(/\s/g,'').replace(',','.').match(/[+-]?[0-9.]+/);return m?parseFloat(m[0]):null;};
const out={};
const oecd=Object.keys(D.ctry).filter(k=>D.ctry[k].t===1);
for(const p of ['MG','ON','JET','LPG'])for(const y of D.years)for(const k of oecd){
  c.state.prod=p;c.state.year=y;c.state.ctry=k;c.state.unit='mt';c.state.view='overview';c.state.fsel=null;
  const o=c.renderVals();
  const rec={cons:o.kpis[0].val,bars:o.bars.map(b=>[b.c1,b.lbl]),imp:o.imports.map(r=>[r.name,r.val]),exp:o.exports.map(r=>[r.name,r.val]),hasWf:o.hasWf};
  out[p+'|'+k+'|'+y]=rec;
}
fs.writeFileSync('disp.json',JSON.stringify(out));console.log(Object.keys(out).length);
