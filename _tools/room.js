// Shared by the pages with a slider.
(function(){
  // Keep room for the longest name, so the map and slider hold still while sliding.
  function room(){
    var d=document.getElementById('day').querySelector('.dh'),c=d.cloneNode(true),h=c.querySelector('h2'),u=c.querySelector('#dSum'),a=0;
    d.style.removeProperty('--nh');d.style.removeProperty('--sh');
    c.style.cssText='position:absolute;visibility:hidden;left:0;right:0';c.setAttribute('aria-hidden','true');d.parentNode.style.position='relative';d.parentNode.appendChild(c);
    var b=0,t=c.querySelector('#dDate');t.textContent='Wednesday, September 28';
    DAYS.forEach(function(x){h.textContent=x.n||x.m;a=Math.max(a,h.parentNode.offsetHeight);
      u.textContent='88.8 miles  ·  18,888 ft climbed  ·  '+(x.t||'');b=Math.max(b,u.offsetHeight)});
    d.style.setProperty('--nh',a+'px');d.style.setProperty('--sh',b+'px');c.remove();
  }
  addEventListener('resize',room);if(document.fonts)document.fonts.ready.then(room);room();
})();
