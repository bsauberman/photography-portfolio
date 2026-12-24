// Running and Hiking scrubber: draws one outing's elevation. Indoor runs have none.
(function(){
  var $=function(i){return document.getElementById(i)},marks=document.querySelectorAll('[data-i]'),i=DAYS.length-1;
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));
    var x=DAYS[i],svg='',ax='No elevation recorded';
    if(x.e){
      var hi=Math.max.apply(0,x.e),lo=Math.min.apply(0,x.e),mid=(hi+lo)/2,span=Math.max(hi-lo,300);   // flat runs stay flat
      var pts=x.e.map(function(f,j){return (j/(x.e.length-1)*1080).toFixed(1)+' '+(130-(f-mid)/span*236).toFixed(1)}).join('L');
      svg='<path class="fill" d="M0 260L'+pts+'L1080 260Z"/><path d="M'+pts+'"/>';
      ax=lo.toLocaleString('en-US')+' to '+hi.toLocaleString('en-US')+' ft elevation';
    }
    $('prof').innerHTML=svg;$('dHi').textContent=ax;$('dPl').textContent=x.p;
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
