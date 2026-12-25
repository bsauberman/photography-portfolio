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
    var d=DAYS.filter(function(x){return x[0]===on})[0],n=function(v){return Math.round(v).toLocaleString('en-US')};
    say.textContent=d?d[0]+': '+d[1]+(d[1]===1?' flight, ':' flights, ')+n(d[2])+' miles, '+n(d[3])+' hours':all;
  }
  years.forEach(function(b){b.onclick=function(){pick(+b.dataset.y)}});
  map.addEventListener('pointerover',function(e){if(e.target.dataset.n)say.textContent=e.target.dataset.n});
  map.addEventListener('pointerout',function(e){if(e.target.dataset.n){var y=on;on=0;if(y)pick(y);else say.textContent=all}});
})();
