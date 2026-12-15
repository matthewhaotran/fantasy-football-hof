const D = (()=>{const d=window.FFDATA;
 d.seasons.forEach(s=>{s.standings=s.standings.map(r=>({rank:r[0],team:r[1],manager:r[2],w:r[3],l:r[4],t:r[5],pf:r[6],pa:r[7],playoff:!!r[8],seed:r[9]}));
  const mg=Object.fromEntries(s.standings.map(r=>[r.team,r.manager]));
  s.playoffs=s.playoffs.map(g=>{const sd=x=>({seed:x[0],team:x[1],score:x[2],win:!!x[3],manager:mg[x[1]]});return {week:g[0],round:g[1],a:sd(g[2]),b:sd(g[3])};});});
 d.live.standings=d.live.standings.map(r=>({rank:r[0],team:r[1],manager:r[2],w:r[3],l:r[4],pf:r[5],playoff:r[0]<=6}));
 d.managers.forEach(m=>{m.finishes=[];d.seasons.forEach(s=>s.standings.forEach(r=>{if(r.manager===m.name)m.finishes.push({year:s.year,rank:r.rank,of:s.teams,team:r.team});}));});
 return d;})();