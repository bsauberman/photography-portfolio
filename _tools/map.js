// The map of one outing: a drawn background (images/trackers/maps) with the route on top. Shared by route.js and skiing.js.
var drawMap=(function(){
  var box=document.getElementById('map'),img=box.querySelector('img'),svg=box.querySelector('svg'),none=box.querySelector('p'),now=0,last=0,slow;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches,url=function(x){return '../../../images/trackers/maps/'+x.k+'.webp'};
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
