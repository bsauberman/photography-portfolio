// Concerts, with a switch between years. Replaces the copy publish.py makes.
(function(){
const VEN={.../*VENUES*/};
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const some=l=>l.slice(0,6).join(', ')+(l.length>6?' and '+(l.length-6)+' more':'');
const G={folk:'Folk & country',rock:'Rock',pop:'Pop',edm:'Electronic',rap:'Hip-hop'};
const fmt=(d,o)=>new Date(d+'T12:00').toLocaleDateString('en-US',o),many=(n,w)=>n+' '+w+(n===1?'':'s');
const years=[...new Set(SHOWS.map(s=>s.y))];
$('tl').innerHTML=years.map(y=>{const l=SHOWS.filter(s=>s.y===y);return `<div class="yr on"><span>${y}</span><div>${l.map(s=>`<i class="dot ${s.g}${s.fest?' fest':''}${s.fav?' fav':''}" title="${E([s.act,fmt(s.d,{month:'long',day:'numeric',year:'numeric'}),s.venue+', '+s.state,s.op.length?'With '+some(s.op):''].filter(Boolean).join('|'))}"></i>`).join('')}</div><em>${l.length}</em></div>`}).join('');
$('legend').innerHTML=`<span><i class="dot fest"></i>Festival day</span><span><i class="dot fav"></i>Favorite</span>`;
const block=(h,rows,cls)=>{const mx=rows[0][1];return `<div><h3>${h}</h3>${rows.map(([k,n,a])=>`<div class="r" title="${E([cls?G[k]:k,many(n,'show'),some(a)].join('|'))}"><span>${E(cls?G[k]:k)}</span><b><i class="${cls?k:''}" style="width:${n/mx*100}%"></i></b><em>${n}</em></div>`).join('')}</div>`};
function pick(y){
const all=y==='all',now=all?[...SHOWS].reverse():SHOWS.filter(s=>s.y===y),last=SHOWS[SHOWS.length-1];
const venues=new Set(now.map(s=>s.venue)),states=new Set(now.map(s=>s.state)),acts=new Set(now.flatMap(s=>[s.act,...s.op]));
$('lede').textContent=`${many(now.length,'show')} ${all?'since '+years[0]:'in '+y}, with ${many(acts.size,'act')} across ${many(venues.size,'venue')} in ${many(states.size,'state')}.${!all&&y!=='2026'?'':` Logged through ${fmt(last.d,{month:'long',day:'numeric'})}.`}`;
$('list').innerHTML=now.map(s=>`<li id="n${s.n}" class="${s.g}"><time>${fmt(s.d,all?{month:'short',day:'numeric',year:'numeric'}:{month:'short',day:'numeric'})}${VEN[s.venue]||''}</time><div><h3>${E(s.act)}${s.fav?'<i class="star" role="img" aria-label="Favorite" title="A favorite"></i>':''}</h3>${s.op.length?`<p>${s.fest?'Also on the bill: ':'With '}${E(s.op.join(', '))}</p>`:''}</div><p class="where">${E(s.venue)}<span>, </span><br>${E(s.state)}${s.fest?', festival day':''}</p></li>`).join('');
$('list').classList.toggle('long',all);
const tally=f=>{const m=new Map();now.forEach(s=>{const k=f(s);m.set(k,[...(m.get(k)||[]),s.act])});return [...m].map(([k,a])=>[k,a.length,[...new Set(a)]]).sort((a,b)=>b[1]-a[1])};
$('cols').innerHTML=block('Venues',tally(s=>s.venue).slice(0,12))+block('Genre',tally(s=>s.g),1);
$('tl').parentNode.hidden=!all;
document.querySelectorAll('[data-year]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.year===y));
}
document.querySelectorAll('[data-year]').forEach(b=>{b.onclick=()=>pick(b.dataset.year)});
pick('2026');
if(location.hash){const s=SHOWS.find(s=>'#n'+s.n===location.hash);if(s&&s.y!=='2026')pick(s.y);const e=document.querySelector(location.hash);if(e)e.scrollIntoView()}
})();
