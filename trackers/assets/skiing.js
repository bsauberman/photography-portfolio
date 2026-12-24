// Ski day scrubber: draws one day's elevation, runs solid and lifts dashed.
(function(){
  var $=function(i){return document.getElementById(i)},bars=document.querySelectorAll('.bars button'),i=DAYS.length-1;
  function show(n){
    i=Math.max(0,Math.min(DAYS.length-1,n));
    var x=DAYS[i],all=[].concat.apply([],x.ft),hi=Math.max.apply(0,all),lo=Math.min.apply(0,all),N=all.length,k=0,run='',lift='';
    var Y=function(f){return (252-(f-lo)/(hi-lo)*244).toFixed(1)},X=function(j){return (j/(N-1)*1080).toFixed(1)};
    x.ft.forEach(function(a){a.forEach(function(f,j){
      var pt=X(k)+' '+Y(f);
      if(j&&f-a[j-1]>100){lift+='M'+X(k-1)+' '+Y(a[j-1])+'L'+pt;run+='M'+pt}else run+=(j?'L':'M')+pt;
      k++})});
    $('prof').innerHTML='<path class="lift" d="'+lift+'"/><path d="'+run+'"/>';
    $('dDate').textContent=new Date(x.d+'T12:00').toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'});
    $('dName').textContent=x.m;
    $('dSum').textContent=x.r+' runs  ·  '+(x.s/3600).toFixed(1)+' hours  ·  '+x.v.toFixed(1)+' mph top speed';
    $('dHi').textContent=lo.toLocaleString('en-US')+' to '+hi.toLocaleString('en-US')+' ft';
    $('pos').textContent=(i+1)+' / '+DAYS.length;$('range').value=i;
    $('range').setAttribute('aria-valuetext',x.m+', '+$('dDate').textContent);
    $('prev').disabled=i===0;$('next').disabled=i===DAYS.length-1;
    bars.forEach(function(b,j){b.classList.toggle('on',j===i)});
  }
  $('prev').onclick=function(){show(i-1)};$('next').onclick=function(){show(i+1)};
  $('range').oninput=function(){show(+this.value)};
  bars.forEach(function(b){b.onclick=function(){show(+b.dataset.i);
    $('day').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}});
  show(i);
})();
