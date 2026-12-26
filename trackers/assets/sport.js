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
// The map of one outing: a drawn background (images/trackers/maps) with the route on top. Shared by route.js and skiing.js.
var drawMap=(function(){
  var box=document.getElementById('map'),img=box.querySelector('img'),svg=box.querySelector('svg'),none=box.querySelector('p'),now=0,last=0,slow;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches,url=function(x){return '../../../images/trackers/maps/'+x.k+'.webp'};
  return function(x,label,near){
    var turn=++now,t=Date.now(),still=calm||t-last<400;last=t;          // sliding: no drawing-on, just the maps
    clearTimeout(slow);box.classList.toggle('none',!x.g);
    if(!x.g){box.classList.remove('wait');svg.innerHTML='';none.textContent=x.w||'No route recorded';return}
    slow=setTimeout(function(){box.classList.add('wait')},150);         // slow connection: don't show the last map under this name
    var next=new Image();
    function put(){
      if(turn!==now)return;                                             // slid past it while it loaded
      clearTimeout(slow);box.classList.remove('wait');
      img.src=next.src;img.alt=label;box.style.setProperty('--c','var('+x.c1+')');
      svg.innerHTML=(x.u?'<path class="lift" d="'+x.u+'"/>':'')+'<path class="case" d="'+x.g+'"/><path class="go" pathLength="1" d="'+x.g+'"/>';
      if(!still)svg.querySelectorAll('.case,.go').forEach(function(p){p.classList.add('in');p.onanimationend=function(){p.classList.remove('in')}});
      near.forEach(function(n){if(n&&n.g)new Image().src=url(n)});
    }
    next.src=url(x);
    if(next.decode)next.decode().then(put,put);else{next.onload=next.onerror=put}
  };
})();
// Skiing, Running, Hiking and Biking: the map under the slider.
logPage(function(x,near){
  var $=function(i){return document.getElementById(i)};
  drawMap(x,'Map of '+x.n+(x.p?', '+x.p:''),near);
  $('dHi').textContent=x.e?x.e[0].toLocaleString('en-US')+' to '+x.e[1].toLocaleString('en-US')+' ft elevation':'';
  if($('dPl'))$('dPl').textContent=x.p;
  if($('dPh')){$('dPh').hidden=!x.c;if(x.c)$('dPh').href='../../../'+x.c+'/'}
});
