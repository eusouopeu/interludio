// Plano de grupos animáveis dos slides do Figma (rodar com use_figma na cópia da grade, página "_video (temporária)").
// Copiar a grade "Frame 25" para essa página antes; ajustar PAGINA e GRADE (ids da página e da cópia da grade).
// Devolve o plano.json (gravar na pasta de trabalho) e guarda os ids dos grupos na página (shared plugin data "tccvideo").
const PAGINA='445:274', GRADE='445:275';
const pg=await figma.getNodeByIdAsync(PAGINA); await figma.setCurrentPageAsync(pg);
const grid=await figma.getNodeByIdAsync(GRADE);
const SX=1920/1428, SY=1080/810;
const vis=n=>n.visible!==false;
const hasPaint=n=>{const f=(n.fills&&n.fills!==figma.mixed)?n.fills.filter(p=>p.visible!==false&&(p.opacity??1)>0):[]; const s=(n.strokes||[]).filter(p=>p.visible!==false); const e=(n.effects||[]).filter(p=>p.visible!==false); return f.length||s.length||e.length;};
const txt=n=>n.type==='TEXT'?n.characters:(n.children?n.children.filter(vis).map(txt).join(' '):'');
let F; const box=n=>{const b=n.absoluteRenderBounds||n.absoluteBoundingBox, fb=F.absoluteBoundingBox; return [(b.x-fb.x)*SX,(b.y-fb.y)*SY,(b.x+b.width-fb.x)*SX,(b.y+b.height-fb.y)*SY];};
const ESPECIAL=new Set(['Tabela','Matriz · sensibilidade']);
function units(n,out){ if(!vis(n)) return;
  const wrap=(n.type==='FRAME'||n.type==='GROUP')&&n.children&&n.children.length&&!hasPaint(n)&&!ESPECIAL.has(n.name)&&!/^Gráfico|^Planta|^IMG/.test(n.name);
  if(wrap){ for(const c of n.children) units(c,out); return; } out.push(n); }
const U=(nome,nodes,extra={})=>({nome,ids:nodes.map(n=>n.id),nodes,txt:nodes.map(txt).join(' ').replace(/\s+/g,' '),...extra});
const cor=t=>{const f=t.fills[0]; return f&&f.color?'#'+[f.color.r,f.color.g,f.color.b].map(v=>Math.round(v*255).toString(16).padStart(2,'0')).join(''):'#334155';};
function contas(u){ const r=[]; for(const n of u.nodes){ const ts=n.type==='TEXT'?[n]:(n.findAll?n.findAll(t=>t.type==='TEXT'&&vis(t)):[]);
  for(const t of ts){ const s=t.characters.trim(); if(!/\d/.test(s)||/ a /.test(s)) continue;
    // texto com corpos diferentes (R$ e mil menores que o número): guarda os trechos para o número contar com o mesmo desenho
    const segs=t.getStyledTextSegments(['fontSize','fontName','fills']), maior=Math.max(...segs.map(g=>g.fontSize));
    if(maior<40) continue; const f0=segs.find(g=>g.fontSize===maior);
    const seg=segs.length>1?segs.map(g=>[g.characters,+(g.fontSize*SX).toFixed(1)]):undefined;
    r.push(U(u.nome+'-n',[t],{fx:'conta',conta:{txt:s,pt:+(maior*SX).toFixed(1),seg,fonte:f0.fontName.family,cor:cor(f0),alinha:t.textAlignHorizontal==='LEFT'?'left':'center'}})); } } return r; }
const plano=[];
for(const [i,f] of grid.children.entries()){
  F=f; let gs=[]; const corpo=f.findOne(n=>n.name==='Corpo');
  if(corpo && ![0,32,33].includes(i)){
    const us=[]; units(corpo,us);
    let raw=us.map(n=>U(n.name,[n]));
    const out=[];
    for(const u of raw){ const n=u.nodes[0];
      if(n.name==='Tabela'){ out.push(U('moldura',[n],{tab:true})); n.children.filter(vis).forEach((c,k)=>out.push(U('lin'+k,[c],{tab:true}))); }
      else if(n.name==='Matriz · sensibilidade'){
        const tit=n.children[0], labs=n.children[1].findAll(t=>t.type==='TEXT'), cols=n.findOne(x=>x.name==='Colunas · ticket médio').children;
        out.push(U('cab',[tit,labs[0],...cols.map(c=>c.children[0])],{tab:true}));
        for(let k=1;k<labs.length;k++) out.push(U('lin'+k,[labs[k],...cols.map(c=>c.children[k])],{tab:true}));
      } else out.push(u);
    }
    raw=out;
    const m=[]; for(let k=0;k<raw.length;k++){ const u=raw[k]; if(u.nodes.length===1&&u.nodes[0].type==='TEXT'&&u.nome==='Rótulo'&&k+1<raw.length&&!raw[k+1].tab){ const v=raw[k+1]; m.push(U(v.nome,[...u.nodes,...v.nodes])); k++; } else m.push(u); }
    gs=m;
    const juntar=(nome,pred,extra)=>{ const sel=gs.filter(pred); if(!sel.length) return; const idx=gs.indexOf(sel[0]); const novo=U(nome,sel.flatMap(u=>u.nodes),extra); gs=gs.filter(u=>!sel.includes(u)); gs.splice(idx,0,novo); };
    if(i===7) juntar('pilulas',u=>u.nome==='Etiqueta');
    if(i===18){ juntar('horas',u=>u.nodes[0].name.startsWith('Dia ·')||u.txt.startsWith('45 h')); const k=gs.findIndex(u=>u.nome.startsWith('LUDERIAS')); juntar('abertas',u=>gs.indexOf(u)>=k,{fx:'fade'}); }
    if(i===20){ juntar('inv',u=>box(u.nodes[0])[1]<500,{fx:'dir'}); juntar('pes',u=>u.nome!=='inv',{fx:'dir'}); }
    if(i===29) juntar('prob',u=>box(u.nodes[0])[1]<480&&box(u.nodes[0])[0]<1150,{fx:'passos'});   // waffle de 79 em 100, coluna a coluna
    for(const u of gs){ const n=u.nodes[0].name;
      if(/^Gráfico · (entrada|renda)/.test(n)) u.fx='dir';
      if(/^Gráfico · (elogio|Monte)|^Planta|^IMG:mapa/.test(n)) u.fx='fade';
      if(n==='Seta') u.fx='dir'; }
    if(i===12) gs=gs.filter(u=>!u.nome.startsWith('Gráfico'));
    const nv=[]; for(const u of gs){ nv.push(u);
      if(u.nome==='Gráfico · tornado'){ const g=u.nodes[0]; const vs=g.children.filter(c=>c.type==='VECTOR'&&c.height<60&&c.width>8);
        const vals=g.children.filter(c=>c.type==='GROUP'&&/^R\$/.test(txt(c).trim())); u.fx='fade';
        nv.push(U('barras',vs,{fx:'cresce'})); nv.push(U('valores',vals,{fx:'fade',atraso:1.0})); continue; }
      if(![1,3].includes(i)) nv.push(...contas(u)); }
    gs=nv;
  }
  const leg=f.findOne(n=>n.name==='Área da legenda');
  const rec={i,nome:f.name,leg:leg?box(leg.children[0]).map(Math.round):null,g:gs};
  if(i===25){ const cols=f.findOne(x=>x.name==='Colunas · ticket médio').children; rec.cel=[];
    for(const c of cols) for(const r of c.children.slice(1)){ const t=r.findOne(x=>x.type==='TEXT'); const v=parseFloat(t.characters.replace('−','-').replace(/\./g,'').replace(',','.')); rec.cel.push([...box(r).map(x=>Math.round(x)),v]); } }
  plano.push(rec);
}
pg.setSharedPluginData('tccvideo','plano',JSON.stringify(plano.map(r=>r.g.map(u=>u.ids))));
const comp=plano.map(r=>({i:r.i,leg:r.leg,cel:r.cel,g:r.g.map(u=>{F=grid.children[r.i]; const bs=u.nodes.map(box); const cx=[Math.min(...bs.map(b=>b[0])),Math.min(...bs.map(b=>b[1])),Math.max(...bs.map(b=>b[2])),Math.max(...bs.map(b=>b[3]))].map(Math.round);
  const o={n:u.nome.slice(0,24),cx,t:u.txt.slice(0,90)}; if(u.fx) o.fx=u.fx; if(u.tab) o.tab=1; if(u.atraso) o.at=u.atraso; if(u.conta) o.c=u.conta; return o;})}));
return JSON.stringify(comp);
