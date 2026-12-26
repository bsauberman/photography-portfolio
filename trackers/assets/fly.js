// Year page: a plane flies the year's flights in order over a world map, drawing each route as it goes. sports.py writes the map.
(function(){
  var box=document.querySelector('.fly');if(!box)return;
  var svg=box.querySelector('svg'),q=function(s){return [].slice.call(box.querySelectorAll(s))},legs=q('.lg'),dots={},plane=box.querySelector('.jet'),A=box.querySelector('.la'),B=box.querySelector('.lb');
  var name=box.querySelector('.fn'),when=box.querySelector('.fw'),far=box.querySelector('.fm'),btn=box.querySelector('button'),bar=box.querySelector('input'),drag=false,only=-1;
  var hops=[].map.call(document.querySelectorAll('.hop svg'),function(s){return [].slice.call(s.querySelectorAll('g>g'))});
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches,play=!calm,seen=false,raf=0,was=0,i=0,t=0,z=1,total=0;
  q('.ap').forEach(function(c){dots[c.dataset.k]=c});
  legs=legs.map(function(p){
    var n=p.getTotalLength(),x={p:p,n:n,a:p.dataset.a,b:p.dataset.b,mi:+p.dataset.mi||0,gap:!p.dataset.mi,w:p.dataset.w,no:+p.dataset.no,id:p.dataset.id,before:total};
    x.time=x.gap?500:650+Math.sqrt(x.mi)*17;total+=x.mi;return x});
  function size(){z=svg.viewBox.baseVal.width/Math.max(1,svg.clientWidth);box.style.setProperty('--z',z)}
  function draw(x,k){                                        // k is how much of the leg is drawn; gaps are dashed, so they fade in
    if(x.gap)x.p.style.opacity=k;else{x.p.style.strokeDasharray=x.n+' '+x.n;x.p.style.strokeDashoffset=x.n*(1-k)}
    x.p.style.visibility=k?'visible':'hidden'}
  function tag(el,k,left){var c=dots[k],s=6*z;el.textContent=k;el.setAttribute('x',+c.getAttribute('cx')+(left?-s:s));el.setAttribute('y',+c.getAttribute('cy')+3.5*z);el.setAttribute('text-anchor',left?'end':'start')}
  function light(no){hops.forEach(function(L){L.forEach(function(g,j){g.classList.toggle('on',j===no)})})}
  function begin(){
    var x=legs[i],l=+dots[x.a].getAttribute('cx')<+dots[x.b].getAttribute('cx');
    tag(A,x.a,l);tag(B,x.b,!l);dots[x.a].classList.add('in');light(x.gap?-1:x.no);if(window.flyLeg&&!x.gap)flyLeg(x.id);plane.style.visibility=x.gap?'hidden':'visible';plane.style.color=x.p.style.color;
    if(!x.gap){name.textContent=x.p.dataset.n;when.textContent=x.w+' · Flight '+(x.no+1)+' of '+box.dataset.n}}
  function put(k){
    var x=legs[i];draw(x,k);
    if(x.gap)return;
    var e=x.n*k,p=x.p.getPointAtLength(e),a=x.p.getPointAtLength(Math.max(0,e-1)),b=x.p.getPointAtLength(Math.min(x.n,e+1));
    plane.setAttribute('transform','translate('+p.x+' '+p.y+') rotate('+Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI+') scale('+1.7*z+')');
    far.textContent=Math.round(x.before+x.mi*k).toLocaleString('en-US')+' miles'}
  function clear(){legs.forEach(function(x){draw(x,0)});for(var k in dots)dots[k].classList.remove('in');i=0;t=0;begin()}
  function all(){                                            // the whole year at once
    legs.forEach(function(x){draw(x,1)});for(var k in dots)dots[k].classList.add('in');A.textContent=B.textContent='';plane.style.visibility='hidden';light(-1);
    name.textContent=box.dataset.end;when.textContent=box.dataset.n+' flights';far.textContent=total.toLocaleString('en-US')+' miles';i=legs.length}
  function jump(v){                                          // the slider: v is how many legs in, with the fraction of the next one
    if(v>=legs.length-.001){t=0;return all()}
    i=Math.floor(v);var k=v-i;for(var d in dots)dots[d].classList.remove('in');
    legs.forEach(function(x,j){draw(x,j<i?1:0);if(j<i){dots[x.a].classList.add('in');dots[x.b].classList.add('in')}});
    t=k*legs[i].time;begin();if(legs[i].gap)far.textContent=legs[i].before.toLocaleString('en-US')+' miles';put(k)}
  function step(now){
    raf=0;var d=Math.min(60,now-(was||now));was=now;t+=d;
    if(i>=legs.length){if(t>5000)clear()}
    else{
      var x=legs[i],k=Math.min(1,t/x.time),e=k<.5?2*k*k:1-Math.pow(2-2*k,2)/2;put(e);bar.value=i+e;
      if(k===1&&x.no===only){only=-1;play=false;say()}
      else if(k===1){dots[x.b].classList.add('in');if(t>x.time+(x.gap?0:260)){i++;t=0;if(i<legs.length)begin();else{all();bar.value=legs.length}}}
    }
    go()}
  function go(){if(play&&!drag&&seen&&!document.hidden){if(!raf)raf=requestAnimationFrame(step)}else{cancelAnimationFrame(raf);raf=0;was=0}}
  function say(){btn.textContent=play?'Pause':'Play'}
  window.flyNow=function(){var x=legs[Math.min(i,legs.length-1)];return i>=legs.length?'':x.gap?(legs[i+1]||x).id:x.id};
  window.flyTo=function(id){                                  // flies this one flight, then stops
    legs.forEach(function(x,j){if(x.id===id){jump(calm?j+.999:j);bar.value=j;if(!calm){only=x.no;play=true}say();go()}})};
  btn.onclick=function(){only=-1;play=!play;if(play&&calm&&i>=legs.length)clear();say();go()};
  bar.max=legs.length;bar.oninput=function(){drag=true;only=-1;go();jump(+bar.value)};      // it stops while the slider is held, then carries on from there
  bar.onchange=function(){drag=false;go()};
  addEventListener('resize',function(){size();if(i<legs.length){begin();put(Math.min(1,t/legs[i].time))}});
  document.addEventListener('visibilitychange',go);
  size();say();if(calm){all();bar.value=legs.length}else clear();
  new IntersectionObserver(function(e){seen=e[e.length-1].isIntersecting;go()},{threshold:.25}).observe(svg);
})();
