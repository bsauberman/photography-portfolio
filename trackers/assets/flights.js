// Shared by the pages with a slider.
(function(){
  // Keep room for the longest name, so the map and slider hold still while sliding.
  function room(){
    var d=document.getElementById('day').querySelector('.dh'),c=d.cloneNode(true),h=c.querySelector('h2'),u=c.querySelector('#dSum'),a=0;
    d.style.removeProperty('--nh');d.style.removeProperty('--sh');
    c.style.cssText='position:absolute;visibility:hidden;left:0;right:0';c.setAttribute('aria-hidden','true');d.parentNode.style.position='relative';d.parentNode.appendChild(c);
    var b=0,t=c.querySelector('#dDate');t.textContent='Wednesday, September 28';
    DAYS.forEach(function(x){h.textContent=x.n||x.m;a=Math.max(a,h.parentNode.offsetHeight);
      u.textContent='88.8 miles  ·  18,888 ft climbed  ·  '+(x.t||'');b=Math.max(b,u.offsetHeight)});
    d.style.setProperty('--nh',a+'px');d.style.setProperty('--sh',b+'px');c.remove();
  }
  addEventListener('resize',room);if(document.fonts)document.fonts.ready.then(room);room();
})();
// Flight scrubber: one flight drawn over the year's routes, and zoom buttons.
(function(){
  var $=function(i){return document.getElementById(i)},map=$('sky'),now=$('now'),marks=document.querySelectorAll('.bars [data-i]'),tabs=document.querySelectorAll('[data-view]'),i=DAYS.length-1,last=0;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches,num=function(v){return v.toLocaleString('en-US')};
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));
    var x=DAYS[i],t=Date.now(),still=calm||t-last<400;last=t;
    now.setAttribute('d',map.querySelector('.rt[data-r="'+x.r+'"]').getAttribute('d'));now.style.stroke='var('+x.c+')';
    now.classList.remove('in');if(!still){now.getBoundingClientRect();now.classList.add('in')}
    map.querySelectorAll('circle').forEach(function(c){c.classList.toggle('on',c.dataset.k===x.a||c.dataset.k===x.b)});
    $('dDate').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'});
    $('dName').textContent=x.n;$('dSum').textContent=num(x.m)+' miles  \u00b7  '+x.h.toFixed(1)+' hours  \u00b7  '+x.t;$('dHi').textContent=x.k;
    $('pos').textContent=(i+1)+' / '+DAYS.length;$('range').value=i;
    $('range').setAttribute('aria-valuetext',x.n+', '+$('dDate').textContent);
    $('prev').disabled=i===0;$('next').disabled=i===DAYS.length-1;
    marks.forEach(function(b){b.classList.toggle('on',+b.dataset.i===i)});
  }
  now.addEventListener('animationend',function(){now.classList.remove('in')});
  $('prev').onclick=function(){show(i-1)};$('next').onclick=function(){show(i+1)};
  $('range').oninput=function(){show(+this.value)};
  marks.forEach(function(b){b.onclick=function(){show(+b.dataset.i);
    $('day').scrollIntoView({block:'center',behavior:calm?'auto':'smooth'})}});
  map.addEventListener('click',function(e){                    // click a route: its next flight, around again after the last
    if(e.target.getAttribute('class')!=='hit')return;
    for(var j=1;j<=DAYS.length;j++){var k=(i+j)%DAYS.length;if(DAYS[k].r===+e.target.dataset.r){last=0;show(k);return}}
  });
  tabs.forEach(function(b){b.onclick=function(){
    map.setAttribute('viewBox',b.dataset.view);map.style.setProperty('--z',b.dataset.view.split(' ')[2]/1080);
    tabs.forEach(function(t){t.setAttribute('aria-pressed',t===b)})}});
  show(i);
})();
