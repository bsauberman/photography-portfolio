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
