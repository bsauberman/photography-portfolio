// Lift log: select a block, or step through with the slider, to read one session.
(function(){
  var $=function(i){return document.getElementById(i)},marks=document.querySelectorAll('.bars [data-i]'),i=DAYS.length-1;
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));var x=DAYS[i];
    $('dDate').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{weekday:'long'});
    $('dName').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{month:'long',day:'numeric'});
    $('dSum').textContent=x.m+' minutes  ·  '+x.w;
    $('pos').textContent=(i+1)+' / '+DAYS.length;$('range').value=i;
    $('range').setAttribute('aria-valuetext',$('dName').textContent+', '+x.m+' minutes');
    $('prev').disabled=i===0;$('next').disabled=i===DAYS.length-1;
    marks.forEach(function(b){b.classList.toggle('on',+b.dataset.i===i)});
  }
  $('prev').onclick=function(){show(i-1)};$('next').onclick=function(){show(i+1)};
  $('range').oninput=function(){show(+this.value)};
  marks.forEach(function(b){b.onclick=function(){show(+b.dataset.i)}});
  show(i);
})();
