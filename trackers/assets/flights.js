// Shared by the pages with a slider: the switch between years, and one entry at a time.
// DAYS is every entry, oldest first: d date (or just the month), n name, t details. draw(entry, neighbors) does the rest of the page.
function logPage(draw){
  var $=function(i){return document.getElementById(i)},marks=document.querySelectorAll('.bars [data-i]'),years=document.querySelectorAll('[data-year]'),list=[],at=0,lit=[];
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches,by={};
  marks.forEach(function(b){(by[b.dataset.i]=by[b.dataset.i]||[]).push(b);b.onclick=function(){show(list.indexOf(+b.dataset.i));
    if(!$('day').contains(b))$('day').scrollIntoView({block:'center',behavior:calm?'auto':'smooth'})}});
  function when(x,all){
    var o=x.d.length>7?{weekday:'long',month:'long',day:'numeric'}:{month:'long'};if(all||x.d<'2026')o.year='numeric';
    return new Date((x.d+'-01').slice(0,10)+'T12:00').toLocaleDateString('en-US',o);
  }
  function show(n){
    at=Math.max(0,Math.min(list.length-1,n));var x=DAYS[list[at]],r=$('range');
    $('dDate').textContent=when(x,year==='all');$('dName').textContent=x.n;$('dSum').textContent=x.t;
    draw(x,[DAYS[list[at-1]],DAYS[list[at+1]]]);
    $('pos').textContent=(at+1)+' / '+list.length;r.value=at;r.setAttribute('aria-valuetext',x.n+', '+$('dDate').textContent);
    $('prev').disabled=at===0;$('next').disabled=at===list.length-1;
    lit.forEach(function(b){b.classList.remove('on')});lit=by[list[at]]||[];lit.forEach(function(b){b.classList.add('on')});
  }
  var year;
  function pick(y){
    year=y;list=[];DAYS.forEach(function(x,i){if(y==='all'||x.d.slice(0,4)===y)list.push(i)});
    document.querySelectorAll('[data-v]').forEach(function(e){e.hidden=e.dataset.v!==y});document.querySelectorAll('[data-not]').forEach(function(e){e.hidden=e.dataset.not===y});
    years.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.year===y)});
    if($('map'))$('map').hidden=!list.some(function(i){return DAYS[i].k});      // a year with no routes shows no map
    $('range').max=list.length-1;logPage.year=y;room();show(list.length-1);
  }
  // Keep room for the longest name, so the map and slider hold still while sliding.
  function room(){
    var d=$('day').querySelector('.dh'),c=d.cloneNode(true),h=c.querySelector('h2'),u=c.querySelector('#dSum'),a=0,b=0,seen={};
    d.style.removeProperty('--nh');d.style.removeProperty('--sh');
    c.style.cssText='position:absolute;visibility:hidden;left:0;right:0';c.setAttribute('aria-hidden','true');d.parentNode.style.position='relative';d.parentNode.appendChild(c);
    c.querySelector('#dDate').textContent='Wednesday, September 28, 2026';
    var L=list.map(function(i){return DAYS[i]}),long=function(k){return L.slice().sort(function(p,q){return q[k].length-p[k].length}).slice(0,40)};
    long('n').forEach(function(x){h.textContent=x.n;a=Math.max(a,Math.ceil(h.parentNode.getBoundingClientRect().height))});
    long('t').forEach(function(x){u.textContent=x.t;b=Math.max(b,Math.ceil(u.getBoundingClientRect().height))});
    d.style.setProperty('--nh',a+'px');d.style.setProperty('--sh',b+'px');c.remove();
  }
  $('prev').onclick=function(){show(at-1)};$('next').onclick=function(){show(at+1)};
  $('range').oninput=function(){show(+this.value)};
  years.forEach(function(b){b.onclick=function(){if(b.dataset.year!==year)pick(b.dataset.year)}});
  pick('2026');
  function land(){                                         // an address ending in #2026-07-27, or #2026-10-22-DEN-EWR for a flight, opens that one
    var h=/^#(\d{4}-\d\d(?:-\d\d)?)(?:-(\w+)-(\w+))?$/.exec(location.hash),i=-1;if(!h)return;
    DAYS.forEach(function(x,j){if(i<0&&x.d===h[1]&&(!h[2]||x.a===h[2]&&x.b===h[3]))i=j});if(i<0)return;
    if(year!==h[1].slice(0,4)&&year!=='all')pick(h[1].slice(0,4));show(list.indexOf(i));$('day').scrollIntoView({block:'center'})}
  land();addEventListener('hashchange',land);
  addEventListener('resize',room);if(document.fonts)document.fonts.ready.then(room);
  return {show:function(i){show(list.indexOf(i))},now:function(){return list[at]},list:function(){return list}};
}
// Flights: one flight drawn over the routes of the years on show, and zoom buttons.
(function(){
  var $=function(i){return document.getElementById(i)},map=$('sky'),now=$('now'),tabs=document.querySelectorAll('[data-view]'),last=0,shown;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  var log=logPage(function(x){
    if(logPage.year==='2026'){if(shown==='2026')flyTo(x.d+'-'+x.a+'-'+x.b);shown='2026';return}      // 2026 has the plane instead (fly.js)
    var t=Date.now(),still=calm||t-last<400,y=logPage.year;last=t;
    if(y!==shown){                                               // only the routes and airports of this year
      map.querySelectorAll('[data-in]').forEach(function(e){e.style.display=y==='all'||e.dataset.in.indexOf(y)>=0?'':'none'});shown=y;
    }
    now.setAttribute('d',map.querySelector('.rt[data-r="'+x.r+'"]').getAttribute('d'));now.style.stroke='var('+x.c+')';
    now.classList.remove('in');if(!still){now.getBoundingClientRect();now.classList.add('in')}
    map.querySelectorAll('circle').forEach(function(c){c.classList.toggle('on',c.dataset.k===x.a||c.dataset.k===x.b)});
  });
  window.flyLeg=function(id){if(logPage.year==='2026')document.querySelectorAll('.bars [data-i]').forEach(function(b){var x=DAYS[+b.dataset.i];b.classList.toggle('on',x.d+'-'+x.a+'-'+x.b===id)})};flyLeg(flyNow());
  now.addEventListener('animationend',function(){now.classList.remove('in')});
  map.addEventListener('click',function(e){                    // click a route: its next flight, around again after the last
    if(e.target.getAttribute('class')!=='hit')return;
    var L=log.list(),i=L.indexOf(log.now());
    for(var j=1;j<=L.length;j++){var k=L[(i+j)%L.length];if(DAYS[k].r===+e.target.dataset.r){last=0;log.show(k);return}}
  });
  tabs.forEach(function(b){b.onclick=function(){
    map.setAttribute('viewBox',b.dataset.view);map.style.setProperty('--z',b.dataset.view.split(' ')[2]/1080);
    tabs.forEach(function(t){t.setAttribute('aria-pressed',t===b)})}});
})();
