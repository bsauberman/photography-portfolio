// Every tracker page: a piece of a graph leads to that very thing (Ben: a click should bring me to the specific activity).
// data-go is what the piece stands for, the part of the address after #: a date (2026-07-27), a flight (2026-10-22-DEN-EWR), a show (n71), a film, a book, an album in a month.
// A week's bars hold several days in data-days, each with how high it reaches. The page it leads to finds the same data-go (or the same date on its slider, in log.js) and points it out.
(function(){
  var one=function(s,b){return (b||document).querySelector(s)},all=function(s){return [].slice.call(document.querySelectorAll(s))};
  function under(e){
    var s=e.target.closest('.slits'),t=e.target.closest('[data-go]'),d=e.target.closest('[data-days]');
    if(s&&e.pointerType!=='touch')t=one('.on',s);
    if(d){var b=d.getBoundingClientRect(),up=(b.bottom-e.clientY)/b.height,L=d.dataset.days.split(' ').map(function(x){return x.split('@')});return (L.filter(function(x){return +x[1]>=up})[0]||L[L.length-1])[0]}
    return t?t.dataset.go:''}
  function link(e){
    var a=e.target.closest&&e.target.closest('a.row,a.sub,a.own');if(!a)return;
    if(a.dataset.to===undefined){var u=(a.getAttribute('href')||'').split('#');a.dataset.to=u[0];a.dataset.yr=u[1]||''}      // an earlier year's page links to that year (#2024)
    var g=under(e)||a.dataset.yr;if(g||a.dataset.to)a.setAttribute('href',a.dataset.to+(g?'#'+g:''));else a.removeAttribute('href');
    a.classList.toggle('to',!!g);
    if(e.type==='click'&&g&&!a.dataset.to&&location.hash==='#'+g){e.preventDefault();dispatchEvent(new HashChangeEvent('hashchange'))}}
  ['pointerover','pointermove','pointerdown','click'].forEach(function(t){document.addEventListener(t,link,true)});

  // the calendars, the two running totals and the map of flights on the year page aren't inside a link
  var first=one('a.sub:not(.own)'),base=first&&first.getAttribute('href').replace(/climbing\/.*/,''),sport=['climbing','hiking','running','skiing','biking','lifting'];
  function off(e,u){if(e.metaKey||e.ctrlKey||e.button===1)open(u);else location.href=u}
  // a day on the calendar: a small menu of its sports, even if there's only one (Ben). Pointing at the day shows the same thing, and a click keeps it open
  var menu=null;
  function shut(){if(menu){menu.of.classList.remove('on');menu.remove();menu=null;document.body.classList.remove('picking')}}
  function pick(c,peek){
    var w=c.dataset.w.split('|'),el=function(p,t,x){var q=p.appendChild(document.createElement(t));if(x)q.textContent=x;return q},b=c.getBoundingClientRect();
    menu=document.createElement('div');menu.className=peek?'pick peek':'pick';menu.of=c;menu.peek=!!peek;el(menu,'p',c.dataset.h.split('|')[0]);
    c.dataset.s.split('').forEach(function(s,i){
      var k=one('.ck [data-s="'+s+'"]'),r=el(menu,c.dataset.g[i]==='-'?'div':'a');if(r.tagName==='A')r.href=base+sport[s]+'/#'+c.dataset.d;
      el(r,'i').style.background='var('+k.dataset.c+')';var t=el(r,'span');el(t,'b',k.textContent);w.forEach(function(x,j){if(c.dataset.l[j]===s)el(t,'span',x)})});
    document.body.appendChild(menu);document.body.classList.add('picking');c.classList.add('on');
    var W=document.documentElement.clientWidth,h=menu.offsetHeight,up=b.top-h-10>0;
    menu.style.left=Math.max(8,Math.min(W-menu.offsetWidth-8,b.left+b.width/2-menu.offsetWidth/2))+'px';menu.style.top=(up?b.top-h-7:b.bottom+7)+scrollY+'px'}
  document.addEventListener('keydown',function(e){if(e.key==='Escape')shut()});addEventListener('resize',shut);
  function unpeek(){if(menu&&menu.peek)shut()}
  document.addEventListener('pointerover',function(e){
    if(!base||menu&&!menu.peek||e.pointerType==='touch')return;var c=e.target.closest&&e.target.closest('.cal i[data-l]');
    if(!c)unpeek();else if(!menu||menu.of!==c){shut();pick(c,true)}});
  document.documentElement.addEventListener('pointerleave',unpeek);addEventListener('scroll',unpeek,{passive:true,capture:true});
  function click(e){
    if(!base||e.button>1)return;
    var c=e.target.closest('.cal i[data-g]'),h=e.target.closest('.hc svg'),f=e.target.closest('.fly svg');
    if(menu&&menu.contains(e.target)){if(e.target.closest('a')&&!e.metaKey&&!e.ctrlKey&&!e.button)shut();return}
    var was=menu&&!menu.peek&&menu.of;shut();
    if(c){if(was!==c)pick(c)}
    if(h){                                                   // the last day of that sport in or before that week
      var p=document.elementsFromPoint(e.clientX,e.clientY).filter(function(x){return x.dataset&&x.dataset.s})[0],r=e.target.closest('[data-end]');if(!p||!sport[p.dataset.s])return;
      var L=all('.cal i[data-g*="'+p.dataset.s+'"]').map(function(x){return x.dataset.d}).filter(function(d){return d>=r.dataset.end.slice(0,4)&&d<=r.dataset.end}).sort();
      off(e,base+sport[p.dataset.s]+'/'+(L.length?'#'+L.pop():''))}
    if(f&&window.flyNow){var w=flyNow();off(e,base+'flights/'+(w?'#'+w:''))}}
  document.addEventListener('click',click);document.addEventListener('auxclick',function(e){if(e.button===1)click(e)});

  function point(el,more){
    all('.here').forEach(function(x){x.classList.remove('here')});[el].concat(more||[]).forEach(function(x){x.classList.add('here')});
    el.scrollIntoView({block:'center'});setTimeout(function(){if(window.hoverAt)hoverAt(el)},120)}
  window.pointOut=point;
  function land(){
    var h=decodeURIComponent(location.hash.slice(1)),el,at=h.split('@')[1];if(/^20\d\d$/.test(h)&&!base){el=one('[data-year="'+h+'"]');if(el)el.click();return}h=h.split('@')[0];      // a film's address ends in the year it was watched, @2024
    if(!h||one('#range')||one('#sessRange')||base)return;
    el=document.getElementById(h);if(el)return /^(H1|H2)$/.test(el.tagName)?0:point(el);
    var L=all('[data-go]').filter(function(x){return x.dataset.go===h});
    if(!L.length&&typeof DAYS==='object')L=DAYS.reduce(function(a,x,i){return x.d===h?a.concat(all('.bars [data-i="'+i+'"]')):a},[]);
    L=L.filter(function(x){var v=x.closest('[data-v]');return !v||(at?v.dataset.v===at:v.dataset.v!=='all')});if(!L.length)return;
    var v=L[0].closest('[data-v]'),b=v&&v.hidden&&one('[data-year="'+v.dataset.v+'"]');if(b)b.click();
    var s=L[0].closest('.slits');if(s&&s.showFilm){s.showFilm(L[0]);all('.here').forEach(function(x){x.classList.remove('here')});L.slice(1).forEach(function(x){x.classList.add('here')});s.scrollIntoView({block:'center'})}else point(L[0])}
  // the big cube on the year page goes through the eight steps once each time it comes into view, and stays solved
  var big=one('.big');
  if(big&&window.IntersectionObserver&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
    var pics=all('.big svg'),say=one('p',big),clock,at=0;
    var show=function(i){pics.forEach(function(p,j){p.classList.toggle('on',j===i)});say.textContent=pics[i].dataset.n},done=function(){clearTimeout(clock);show(pics.length-1);say.textContent='Solved'};
    var step=function(){show(at);clock=setTimeout(++at<pics.length?step:done,1100)};
    new IntersectionObserver(function(L){if(L[L.length-1].isIntersecting){clearTimeout(clock);at=0;step()}else done()},{threshold:.6}).observe(big)}

  addEventListener('hashchange',land);document.addEventListener('DOMContentLoaded',land);
})();
