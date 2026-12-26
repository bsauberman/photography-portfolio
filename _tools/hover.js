// Every graph on every tracker page: point at a piece of it to see more. Loaded by all of them.
// A piece says what to show in data-h (or title), lines split by |. Three are worked out here:
// bars on the pages with a slider (from DAYS), and overnight elevation profiles (data-prof).
(function(){
  var t=document.createElement('div'),cur=null;t.className='hv';t.hidden=true;document.body.appendChild(t);
  function off(){t.hidden=true;cur=null}
  function day(d){return new Date((d+'-01').slice(0,10)+'T12:00').toLocaleDateString('en-US',d.length>7?{weekday:'long',month:'long',day:'numeric',year:'numeric'}:{month:'long',year:'numeric'})}
  function say(e){
    var n=e.querySelector&&e.querySelector(':scope>title');
    if(n){e.dataset.h=e.dataset.h||n.textContent;n.remove()}
    if(e.hasAttribute('title')){e.dataset.h=e.dataset.h||e.getAttribute('title');if(!e.hasAttribute('aria-label')&&e.tagName==='BUTTON')e.setAttribute('aria-label',e.dataset.h.replace(/\|/g,', '));e.removeAttribute('title')}      // so the browser doesn't show its own as well
    if(e.dataset.i&&typeof DAYS!=='undefined'){var x=DAYS[+e.dataset.i];var w=day(x.d);return (w.indexOf(x.n)>=0?[]:[x.n]).concat(w,x.t||[])}
    return e.dataset.h?e.dataset.h.split('|'):null;
  }
  function show(L,x,top,bottom){
    t.textContent='';L.forEach(function(l){t.appendChild(document.createElement('span')).textContent=l});t.hidden=false;
    var w=document.documentElement.clientWidth,h=t.offsetHeight;
    t.style.left=Math.max(8,Math.min(w-t.offsetWidth-8,x-t.offsetWidth/2))+'px';
    t.style.top=(top-h-9>4?top-h-9:Math.min(innerHeight-h-4,bottom+9))+'px';
  }
  function profile(s,x){                                   // where on the trail the pointer is
    var p=JSON.parse(s.dataset.prof),b=s.getBoundingClientRect(),v=Math.max(0,Math.min(1,(x-b.left)/b.width))*1000,a=s.pts;
    if(!a){a=s.pts=[];s.querySelectorAll('path:not(.fill)').forEach(function(q,d){q.getAttribute('d').slice(1).split('L').forEach(function(c){c=c.split(' ');a.push([+c[0],+c[1],d])})})}
    var i=1;while(i<a.length-1&&a[i][0]<v)i++;
    var q=a[i-1],r=a[i],k=r[0]>q[0]?Math.max(0,Math.min(1,(v-q[0])/(r[0]-q[0]))):0,y=q[1]+(r[1]-q[1])*k;
    var ft=p.lo+(p.h-2-y)/150*p.tall,py=b.top+y/p.h*b.height;
    show([Math.round(ft).toLocaleString('en-US')+' ft','Mile '+(v/1000*p.miles).toFixed(1)+' of '+p.miles.toFixed(1),p.days[r[2]]],b.left+v/1000*b.width,py,py);
  }
  function at(e){
    var g=e.target,s=g.closest&&g.closest('svg[data-prof]');
    if(s){cur=s;return profile(s,e.clientX)}
    var p=g.closest&&g.closest('[data-h],[title],.bars [data-i],svg :has(>title)');
    if(!p||p.closest('.subs svg path')||p.matches('.cal i[data-l]')&&window.pointOut)return off();      // go.js shows a day on the calendar
    if(p!==cur){var L=say(p);if(!L)return off();cur=p;t.lines=L}
    var b=p.getBoundingClientRect(),far=b.height>240||p.tagName==='path';
    show(t.lines,b.width>60?e.clientX:b.left+b.width/2,far?e.clientY-6:b.top,far?e.clientY+14:b.bottom);
  }
  window.hoverAt=function(p){var L=say(p);if(!L)return;var b=p.getBoundingClientRect();cur=p;t.lines=L;show(L,b.left+b.width/2,Math.max(b.top,60),b.bottom)};
  document.addEventListener('pointerover',at);document.addEventListener('pointermove',at);
  document.documentElement.addEventListener('pointerleave',off);addEventListener('scroll',off,{passive:true,capture:true});
  document.addEventListener('focusin',function(e){
    if(!e.target.matches(':focus-visible'))return;var p=e.target.closest('[data-h],[title],.bars [data-i]'),L=p&&say(p);
    if(L){var b=p.getBoundingClientRect();cur=p;t.lines=L;show(L,b.left+b.width/2,b.top,b.bottom)}else off();
  });
  document.addEventListener('focusout',off);
})();
