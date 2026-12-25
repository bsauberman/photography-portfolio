// The map of one outing: a drawn background (images/trackers/maps) with the route on top. Shared by route.js and skiing.js.
var drawMap=(function(){
  var box=document.getElementById('map'),img=box.querySelector('img'),svg=box.querySelector('svg'),none=box.querySelector('p'),now=0;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  return function(x,label,near){
    var turn=++now;
    box.classList.toggle('none',!x.g);
    if(!x.g){svg.innerHTML='';none.textContent=x.w||'No route recorded';return}
    var src='../../../images/trackers/maps/'+x.k+'.webp',next=new Image();
    function put(){
      if(turn!==now)return;                                  // slid past it while it loaded
      img.src=src;img.alt=label;box.style.setProperty('--c','var('+x.c1+')');
      svg.innerHTML=(x.u?'<path class="lift" d="'+x.u+'"/>':'')+'<path class="case" d="'+x.g+'"/><path class="go" pathLength="1" d="'+x.g+'"/>';
      if(!calm)svg.querySelectorAll('.case,.go').forEach(function(p){p.classList.add('in')});
      near.forEach(function(n){if(n&&n.g)new Image().src='../../../images/trackers/maps/'+n.k+'.webp'});
    }
    next.src=src;
    if(next.decode)next.decode().then(put,put);else{next.onload=next.onerror=put}
  };
})();
// Ski day scrubber: maps one day, runs solid and lifts dashed.
(function(){
  var $=function(i){return document.getElementById(i)},bars=document.querySelectorAll('.bars button'),i=DAYS.length-1;
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));
    var x=DAYS[i];
    drawMap(x,'Map of the day at '+x.m,[DAYS[i-1],DAYS[i+1]]);
    $('dDate').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'});
    $('dName').textContent=x.m;
    $('dSum').textContent=x.r+' runs  ·  '+(x.s/3600).toFixed(1)+' hours  ·  '+x.v.toFixed(1)+' mph top speed';
    $('dHi').textContent=x.e[0].toLocaleString('en-US')+' to '+x.e[1].toLocaleString('en-US')+' ft elevation';
    $('pos').textContent=(i+1)+' / '+DAYS.length;$('range').value=i;
    $('range').setAttribute('aria-valuetext',x.m+', '+$('dDate').textContent);
    $('prev').disabled=i===0;$('next').disabled=i===DAYS.length-1;
    bars.forEach(function(b,j){b.classList.toggle('on',j===i)});
  }
  $('prev').onclick=function(){show(i-1)};$('next').onclick=function(){show(i+1)};
  $('range').oninput=function(){show(+this.value)};
  bars.forEach(function(b){b.onclick=function(){show(+b.dataset.i);
    $('day').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});
  show(i);
})();
