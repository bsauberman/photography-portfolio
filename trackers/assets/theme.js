// Light/dark button in the bar. Shares localStorage.theme with the rest of the site.
document.getElementById('theme').addEventListener('click',function(){
  var r=document.documentElement,t=r.dataset.theme==='dark'?'light':'dark';
  r.dataset.theme=t;try{localStorage.setItem('theme',t)}catch(e){}
  window.dispatchEvent(new Event('themechange'));
});
