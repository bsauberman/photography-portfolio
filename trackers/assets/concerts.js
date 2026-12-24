(function(){
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const G={folk:'Folk & country',rock:'Rock',pop:'Pop',edm:'Electronic',rap:'Hip-hop'};
const now=SHOWS.filter(s=>s.y===YEAR),fmt=(d,o)=>new Date(d+'T12:00').toLocaleDateString('en-US',o);
const last=now[now.length-1],venues=new Set(now.map(s=>s.venue)),states=new Set(now.map(s=>s.state)),acts=new Set(now.flatMap(s=>[s.act,...s.op]));
$('lede').textContent=`${now.length} shows in ${YEAR}, with ${acts.size} acts across ${venues.size} venues in ${states.size} states. Logged through ${fmt(last.d,{month:'long',day:'numeric'})}.`;
const years=[...new Set(SHOWS.map(s=>s.y))];
$('tl').innerHTML=years.map(y=>{const l=SHOWS.filter(s=>s.y===y);return `<div class="yr${y===YEAR?' on':''}"><span>${y}</span><div>${l.map(s=>`<i class="dot ${s.g}${s.fest?' fest':''}${s.fav?' fav':''}" title="${E(s.act)}, ${fmt(s.d,{month:'short',day:'numeric',year:'numeric'})}"></i>`).join('')}</div><em>${l.length}</em></div>`}).join('');
$('legend').innerHTML=`<span><i class="dot fest"></i>Festival day</span><span><i class="dot fav"></i>Favorite</span>`;
$('list').innerHTML=now.map(s=>`<li id="n${s.n}" class="${s.g}"><time>${fmt(s.d,{month:'short',day:'numeric'})}</time><div><h3>${E(s.act)}${s.fav?'<small>Favorite</small>':''}</h3>${s.op.length?`<p>${s.fest?'Also on the bill: ':'With '}${E(s.op.join(', '))}</p>`:''}</div><p class="where">${E(s.venue)}<span>, </span><br>${E(s.state)}${s.fest?', festival day':''}</p></li>`).join('');
const tally=(f)=>{const m=new Map();now.forEach(s=>{const k=f(s);m.set(k,(m.get(k)||0)+1)});return [...m].sort((a,b)=>b[1]-a[1])};
const block=(h,rows,cls)=>{const mx=rows[0][1];return `<div><h3>${h}</h3>${rows.map(([k,n])=>`<div class="r"><span>${E(cls?G[k]:k)}</span><b><i class="${cls?k:''}" style="width:${n/mx*100}%"></i></b><em>${n}</em></div>`).join('')}</div>`};
$('cols').innerHTML=block('Venues',tally(s=>s.venue))+block('Genre',tally(s=>s.g),1);
})();
