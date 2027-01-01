// Variante v da grade: grupos de índice >= v em opacidade 0 (os anteriores com a opacidade original).
// Depois de cada variante, exportar a grade em PNG na escala 1920/1428 (download_assets) e gravar como var/vNN.png.
// A variante 0 também guarda as opacidades originais ("op"), se ainda não estiverem guardadas.
const PAGINA='445:274';
const pg=await figma.getNodeByIdAsync(PAGINA); await figma.setCurrentPageAsync(pg);
const plano=JSON.parse(pg.getSharedPluginData('tccvideo','plano'));
if(!pg.getSharedPluginData('tccvideo','op')){ const m={}; for(const f of plano) for(const u of f) for(const id of u) m[id]=(await figma.getNodeByIdAsync(id)).opacity; pg.setSharedPluginData('tccvideo','op',JSON.stringify(m)); }
const op=JSON.parse(pg.getSharedPluginData('tccvideo','op'));
const v=1;  // trocar por 0, 1, 2… até o maior número de grupos de um quadro let n0=0;
for(const f of plano) for(const [k,u] of f.entries()) for(const id of u){ const n=await figma.getNodeByIdAsync(id); const alvo=k>=v?0:op[id]; if(n.opacity!==alvo){n.opacity=alvo;n0++;} }
return n0;
