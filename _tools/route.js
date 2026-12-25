// Running, Hiking and Biking scrubber: maps one outing.
(function(){
  var $=function(i){return document.getElementById(i)},marks=document.querySelectorAll('[data-i]'),i=DAYS.length-1;
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));
    var x=DAYS[i];
    drawMap(x,'Map of '+x.n+', '+x.p,[DAYS[i-1],DAYS[i+1]]);
    $('dHi').textContent=x.e?x.e[0].toLocaleString('en-US')+' to '+x.e[1].toLocaleString('en-US')+' ft elevation':'';$('dPl').textContent=x.p;
    if($('dPh')){$('dPh').hidden=!x.c;if(x.c)$('dPh').href='../../../'+x.c+'/'}
    $('dDate').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'});
    $('dName').textContent=x.n;
    $('dSum').textContent=x.m.toFixed(1)+' miles  ·  '+(x.f?x.f.toLocaleString('en-US')+' ft climbed  ·  ':'')+x.t;
    $('pos').textContent=(i+1)+' / '+DAYS.length;$('range').value=i;
    $('range').setAttribute('aria-valuetext',x.n+', '+$('dDate').textContent);
    $('prev').disabled=i===0;$('next').disabled=i===DAYS.length-1;
    marks.forEach(function(b){b.classList.toggle('on',+b.dataset.i===i)});
  }
  $('prev').onclick=function(){show(i-1)};$('next').onclick=function(){show(i+1)};
  $('range').oninput=function(){show(+this.value)};
  marks.forEach(function(b){b.onclick=function(){show(+b.dataset.i);
    $('day').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});
  show(i);
})();
