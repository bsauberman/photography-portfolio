// The Movies page's years before 2026, and All. PAST holds the films by year from _tools/movies_past.json; 2026's come from the page itself.
(function(){
var $=function(i){return document.getElementById(i)},E=function(s){return String(s).replace(/[&<>"|]/g,function(c){return '&#'+c.charCodeAt(0)+';'})};
var st=function(r){return '★'.repeat(r)+(r%1?'½':'')},day=function(d,o){return new Date(d+'T12:00').toLocaleDateString('en-US',o||{month:'long',day:'numeric'})};
var len=function(m){return m<60?m+' min':Math.floor(m/60)+' h '+(m%60?m%60+' min':'')},sum=function(L,f){return L.reduce(function(a,x){return a+f(x)},0)};
var more=function(f){return [f.t+' ('+f.y+')','Watched '+day(f.d,{weekday:'long',month:'long',day:'numeric',year:'numeric'}),st(f.r)+(f.a?', Letterboxd says '+f.a.toFixed(1):''),len(f.m)+(f.dir.length?', directed by '+f.dir.join(' and '):'')].map(E).join('|')};
var btn=function(f,css,inner,tip){return '<button data-n="'+PAST.indexOf(f)+'" style="'+(css||'')+'" aria-label="'+E(f.t)+', '+f.r+' stars"'+(tip?' data-h="'+more(f)+'"':'')+'>'+(inner||'')+'</button>'};
var src=function(f){return (f.o?'../../../images/trackers/posters/':'posters/')+f.s+'.webp'};
var img=function(f){return '<img src="'+src(f)+'" alt="" loading="lazy" width="300" height="450">'};
var strip=function(L){return '<div class="slits">'+L.map(function(f){return btn(f,'background-image:url('+src(f)+')')}).join('')+'</div>'};
function films(L){return new Set(L.map(function(f){return f.s})).size}
function draw(y){
  var all=y==='all',L=all?PAST:PAST.filter(function(f){return f.d.slice(0,4)===y}),n=films(L),mean=sum(L,function(f){return f.r})/L.length,R=L.filter(function(f){return f.a}),them=sum(R,function(f){return f.a})/R.length,h=Math.round(sum(L,function(f){return f.m})/60);
  var twice=L.length-n,best=Math.max.apply(0,L.map(function(f){return f.r})),top=L.filter(function(f,i){return f.r===best&&L.findIndex(function(g){return g.s===f.s})===i}),long=L.reduce(function(a,f){return f.m>a.m?f:a}),short=L.reduce(function(a,f){return f.m<a.m?f:a});
  var out='<header class="hero"><div class="in"><h1>I watched '+n+' films '+(all?'since May 2022':'in '+y)+'</h1><p>'+(twice?(twice===1?'One of them':(twice===2?'Two':twice)+' of them')+' more than once. ':'')+'I gave them '+mean.toFixed(1)+' stars on average. Letterboxd gives the same films '+them.toFixed(1)+'.</p></div>';
  if(all){out+='<div class="in rows">'+[2026,2025,2024,2023,2022].map(function(k){var l=L.filter(function(f){return f.d.slice(0,4)==k});return '<div><h2>'+k+' <small>'+films(l)+' films</small></h2>'+strip(l)+'</div>'}).join('')+'</div>'}else out+=strip(L);
  out+='<div class="in cap" aria-live="polite"></div></header>';
  if(!all)out+='<section class="band"><div class="in"><h2 style="margin-bottom:30px">Month by month</h2><div class="piles">'+Array.from({length:12},function(_,m){var l=L.filter(function(f){return +f.d.slice(5,7)===m+1});
    return '<div class="pile"><div class="n">'+(l.length||'')+'</div>'+l.map(function(f){return btn(f,'',img(f),1)}).join('')+'<div class="m">'+day('2026-'+String(m+1).padStart(2,'0')+'-15',{month:'short'})+'</div></div>'}).join('')+'</div></div></section>';
  out+='<section class="band"><div class="in"><div class="facts" style="margin-top:0"><p><span class="big">'+h+' hours</span>Every film, end to end.</p><p><span class="big">'+len(long.m)+'</span>'+E(long.t)+', the longest.</p><p><span class="big">'+len(short.m)+'</span>'+E(short.t)+', the shortest.</p></div></div></section>';
  out+='<section class="band"><div class="in"><h2 style="margin-bottom:30px">'+(best===5?'The full five stars':'My favorites, '+st(best))+'</h2><div class="best">'+top.map(function(f){return btn(f,'',img(f)+'<b>'+E(f.t)+'</b>'+day(f.d,all?{month:'long',day:'numeric',year:'numeric'}:0),1)}).join('')+'</div></div></section>'+
    '<footer class="band" style="padding-block:28px"><div class="in"><p>Dates and ratings come from my Letterboxd. Posters, runtimes and average ratings were read from Letterboxd in December 2026.</p></div></footer>';
  $('yr').innerHTML=out;
  var cap=$('yr').querySelector('.cap'),sl=[].slice.call($('yr').querySelectorAll('.slits button')),lock=0,lx=-99;
  function open(b){var f=PAST[+b.dataset.n];[].forEach.call(b.parentNode.children,function(c){c.classList.toggle('on',c===b)});cap.innerHTML='<span><b>'+E(f.t)+'</b> &nbsp;'+day(f.d,{month:'long',day:'numeric',year:'numeric'})+'</span><span class="st">'+st(f.r)+'</span>'}
  $('yr').querySelectorAll('.slits').forEach(function(s){var b=[].slice.call(s.children);open(b.reduce(function(a,c){return PAST[+c.dataset.n].r>PAST[+a.dataset.n].r?c:a}));
    s.addEventListener('pointermove',function(e){var t=performance.now();if(t-lock<110||Math.abs(e.clientX-lx)<4)return;var el=document.elementFromPoint(e.clientX,e.clientY);if(el&&el.parentNode===s&&!el.classList.contains('on')){lock=t;lx=e.clientX;open(el)}});
    s.addEventListener('click',function(e){if(e.target.parentNode===s)open(e.target)});
    s.addEventListener('focusin',function(e){if(e.target.matches(':focus-visible'))open(e.target)})});
  open($('yr').querySelector('.slits .on'));
}
document.querySelectorAll('[data-year]').forEach(function(b){b.onclick=function(){
  var y=b.dataset.year;$('y2026').hidden=y!=='2026';if(y==='2026')$('yr').innerHTML='';else draw(y);
  document.querySelectorAll('[data-year]').forEach(function(c){c.setAttribute('aria-pressed',c===b)});
}});
})();
