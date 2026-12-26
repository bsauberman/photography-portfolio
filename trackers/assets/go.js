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
    if(a.dataset.to===undefined)a.dataset.to=(a.getAttribute('href')||'').split('#')[0];
    var g=under(e);if(g||a.dataset.to)a.setAttribute('href',a.dataset.to+(g?'#'+g:''));else a.removeAttribute('href');
    a.classList.toggle('to',!!g);
    if(e.type==='click'&&g&&!a.dataset.to&&location.hash==='#'+g){e.preventDefault();dispatchEvent(new HashChangeEvent('hashchange'))}}
  ['pointerover','pointermove','pointerdown','click'].forEach(function(t){document.addEventListener(t,link,true)});

  // the calendars, the two running totals and the map of flights on the year page aren't inside a link
  var first=one('a.sub:not(.own)'),base=first&&first.getAttribute('href').replace(/climbing\/.*/,''),sport=['climbing','hiking','running','skiing','biking','lifting'];
  function off(e,u){if(e.metaKey||e.ctrlKey||e.button===1)open(u);else location.href=u}
  function click(e){
    if(!base||e.button>1)return;
    var c=e.target.closest('.cal i[data-g]'),h=e.target.closest('.hc svg'),f=e.target.closest('.fly svg');
    if(c){                                                   // a day with several sports: the stripe that was clicked, if it has a page
      var b=c.getBoundingClientRect(),n=c.dataset.g.length,k=Math.max(0,Math.min(n-1,Math.floor(((e.clientX-b.left)/b.width+(e.clientY-b.top)/b.height)/2*n))),s=c.dataset.g[k];
      if(s==='-')s=c.dataset.g.replace(/-/g,'')[0];if(s)off(e,base+sport[s]+'/#'+c.dataset.d)}
    if(h){                                                   // the last day of that sport in or before that week
      var p=document.elementsFromPoint(e.clientX,e.clientY).filter(function(x){return x.dataset&&x.dataset.s})[0],r=e.target.closest('[data-end]');if(!p||!sport[p.dataset.s])return;
      var L=all('.cal i[data-g*="'+p.dataset.s+'"]').map(function(x){return x.dataset.d}).filter(function(d){return d>='2026'&&d<=r.dataset.end}).sort();
      off(e,base+sport[p.dataset.s]+'/'+(L.length?'#'+L.pop():''))}
    if(f&&window.flyNow){var w=flyNow();off(e,base+'flights/'+(w?'#'+w:''))}}
  document.addEventListener('click',click);document.addEventListener('auxclick',function(e){if(e.button===1)click(e)});

  function point(el,more){
    all('.here').forEach(function(x){x.classList.remove('here')});[el].concat(more||[]).forEach(function(x){x.classList.add('here')});
    el.scrollIntoView({block:'center'});setTimeout(function(){if(window.hoverAt)hoverAt(el)},120)}
  window.pointOut=point;
  function land(){
    var h=decodeURIComponent(location.hash.slice(1)),el;if(!h||one('#range')||one('#sessRange')||base)return;
    el=document.getElementById(h);if(el)return /^(H1|H2)$/.test(el.tagName)?0:point(el);
    var L=all('[data-go]').filter(function(x){return x.dataset.go===h});
    if(!L.length&&typeof DAYS==='object')L=DAYS.reduce(function(a,x,i){return x.d===h?a.concat(all('.bars [data-i="'+i+'"]')):a},[]);
    L=L.filter(function(x){var v=x.closest('[data-v]');return !v||v.dataset.v!=='all'});if(!L.length)return;
    var v=L[0].closest('[data-v]'),b=v&&v.hidden&&one('[data-year="'+v.dataset.v+'"]');if(b)b.click();
    var s=L[0].closest('.slits');if(s&&s.showFilm){s.showFilm(L[0]);all('.here').forEach(function(x){x.classList.remove('here')});L.slice(1).forEach(function(x){x.classList.add('here')});s.scrollIntoView({block:'center'})}else point(L[0])}
  addEventListener('hashchange',land);document.addEventListener('DOMContentLoaded',land);
})();
