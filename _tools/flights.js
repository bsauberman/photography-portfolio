// Flight map: zoom buttons, and one year at a time from the columns under it. DAYS is [[year, flights, miles, hours], ...].
(function(){
  var map=document.getElementById('sky'),say=document.getElementById('say'),all=say.textContent,on=0;
  var tabs=document.querySelectorAll('[data-view]'),years=document.querySelectorAll('[data-y]');
  tabs.forEach(function(b){b.onclick=function(){
    map.setAttribute('viewBox',b.dataset.view);tabs.forEach(function(t){t.setAttribute('aria-pressed',t===b)});
    map.style.setProperty('--z',b.dataset.view.split(' ')[2]/1080)}});
  function pick(y){
    on=on===y?0:y;map.classList.toggle('one',!!on);
    map.querySelectorAll('path[data-in],circle').forEach(function(p){p.classList.toggle('in',p.dataset.in.split(' ').indexOf(String(on))>=0)});
    years.forEach(function(b){b.setAttribute('aria-pressed',+b.dataset.y===on);b.classList.toggle('off',!!on&&+b.dataset.y!==on)});
    tell();
  }
  function tell(){
    var d=DAYS.filter(function(x){return x[0]===on})[0],n=function(v){return Math.round(v).toLocaleString('en-US')};
    say.textContent=d?d[0]+': '+d[1]+(d[1]===1?' flight, ':' flights, ')+n(d[2])+' miles, '+n(d[3])+' hours':all;
  }
  years.forEach(function(b){b.onclick=function(){pick(+b.dataset.y)}});
  // the lines are thin, so each gets a wide invisible one to point at, under the airports
  var first=map.querySelector('circle');
  map.querySelectorAll('path[data-in]').forEach(function(p){var h=p.cloneNode();h.removeAttribute('style');h.setAttribute('class','hit');h.line=p;map.insertBefore(h,first)});
  map.addEventListener('pointerover',function(e){if(e.target.dataset.n){say.textContent=e.target.dataset.n;if(e.target.line)e.target.line.classList.add('hot')}});
  map.addEventListener('pointerout',function(e){if(e.target.dataset.n){tell();if(e.target.line)e.target.line.classList.remove('hot')}});
})();
