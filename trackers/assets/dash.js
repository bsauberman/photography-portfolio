// Small stand-in for the dashboard host: runs the drawings over the finished numbers in data.js.
window.dash=(function(){
  var draws={},cbs=[];
  function val(n){return n in YF_DATA?{status:'ok',data:YF_DATA[n]}:{status:'error',error:new Error('no '+n)}}
  function run(){cbs.forEach(function(c){c()});document.querySelectorAll('[data-draw]').forEach(function(el){try{draws[el.dataset.draw](el)}catch(e){console.error('draw '+el.dataset.draw,e)}})}
  var w=0;addEventListener('resize',function(){if(innerWidth!==w){w=innerWidth;clearTimeout(run.t);run.t=setTimeout(run,150)}});
  return{data:val,onData:function(c){cbs.push(c)},draw:function(n,f){draws[n]=f},start:function(){w=innerWidth;document.fonts.ready.then(run)}};
})();
