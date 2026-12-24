// Poster strip: slide across to open a poster. The whole row links to the Movies page.
var strip=document.querySelector('.slits'),cap=document.querySelector('.cap'),cur=null,lock=0,lx=-99;
function open(el){
  if(cur)cur.classList.remove('on');cur=el;el.classList.add('on');cap.textContent='';
  var b=document.createElement('b');b.textContent=el.dataset.t;cap.append(b,el.dataset.d+'  '+el.dataset.r);
}
open(strip.querySelector('.on'));
strip.addEventListener('pointermove',function(e){
  var t=performance.now();if(t-lock<110||Math.abs(e.clientX-lx)<4)return;
  var el=document.elementFromPoint(e.clientX,e.clientY);
  if(el&&el!==cur&&el.parentNode===strip){lock=t;lx=e.clientX;open(el)}
});
