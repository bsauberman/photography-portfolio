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
