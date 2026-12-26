// Only the switch between years: no slider, since pointing at a piece already says everything (Ben)
(function(){var b=document.querySelectorAll('[data-year]');b.forEach(function(x){x.onclick=function(){var y=logPage.year=x.dataset.year;
document.querySelectorAll('[data-v]').forEach(function(e){e.hidden=e.dataset.v!==y});b.forEach(function(o){o.setAttribute('aria-pressed',o===x)})}})})();
function logPage(){}logPage.year='2026';
// Movies: slide across a strip of posters to open one; its title, day and rating go under it
document.querySelectorAll('.slits').forEach(function(s){
  var cap=s.nextElementSibling,cur=null,lock=0,lx=-99;
  function open(el){if(cur)cur.classList.remove('on');cur=el;el.classList.add('on');cap.textContent='';var b=document.createElement('b');b.textContent=el.dataset.t;cap.append(b,el.dataset.d+'  '+el.dataset.r);if(el.dataset.x){var x=document.createElement('span');x.textContent=el.dataset.x;cap.append(x)}}
  s.showFilm=open;open(s.querySelector('.on'));
  function at(e){var t=performance.now();if(t-lock<110||Math.abs(e.clientX-lx)<4)return;var el=document.elementFromPoint(e.clientX,e.clientY);if(el&&el!==cur&&el.parentNode===s){lock=t;lx=e.clientX;open(el)}}
  s.addEventListener('pointermove',at);s.addEventListener('pointerdown',at);
});
