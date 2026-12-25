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
