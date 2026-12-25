// The map of places on the Climbing, Skiing, Running, Hiking and Biking pages. PLACES is [lat, lng, name, {year: what}], colored by year.
// Follows the page's year buttons. Pins that would overlap become one numbered pin; click it to zoom in.
(function(){
  var el=document.getElementById('places');if(!el||typeof L==='undefined')return;
  var key=document.getElementById('placesKey'),sec=el.closest('section'),year='2026',on=[],esri='https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_';
  var map=L.map(el,{scrollWheelZoom:false,zoomSnap:.5,maxZoom:16}),layer=L.layerGroup().addTo(map);
  L.tileLayer(esri+'Base/MapServer/tile/{z}/{y}/{x}',{attribution:'&copy; Esri',maxZoom:16}).addTo(map);
  L.tileLayer(esri+'Reference/MapServer/tile/{z}/{y}/{x}',{maxZoom:16}).addTo(map);
  map.setView([40,-105],6);
  var col=function(y){return 'var(--y'+y+')'};
  function paint(ys){return ys.length===1?col(ys[0]):'linear-gradient(135deg,'+ys.map(function(y,i){return col(y)+' '+100*i/ys.length+'% '+100*(i+1)/ys.length+'%'}).join(',')+')'}
  function years(l){var s={};l.forEach(function(p){Object.keys(p[3]).forEach(function(y){if(year==='all'||y===year)s[y]=1})});return Object.keys(s).sort().reverse()}
  function draw(){
    layer.clearLayers();
    var groups=on.map(function(p){var q=map.project([p[0],p[1]]);return {x:q.x,y:q.y,l:[p]}}),r=function(g){return g.l.length>1?12:7.5};
    for(var again=true;again;){again=false;           // merge until no two pins touch
      for(var i=0;i<groups.length;i++)for(var j=i+1;j<groups.length;j++){
        var a=groups[i],b=groups[j],n=a.l.length,m=b.l.length;
        if(Math.hypot(a.x-b.x,a.y-b.y)>r(a)+r(b)+1)continue;
        groups[i]={x:(a.x*n+b.x*m)/(n+m),y:(a.y*n+b.y*m)/(n+m),l:a.l.concat(b.l)};groups.splice(j--,1);again=true;
      }}
    groups.forEach(function(g){
      var n=g.l.length,ys=years(g.l),s=n>1?24:15,d=document.createElement('div');
      d.className='pin'+(n>1?' many':'');d.style.background=paint(ys);if(n>1)d.textContent=n;
      d.dataset.h=n>1?[n+' places'].concat(g.l.slice(0,6).map(function(p){return p[2]}),n>6?['and '+(n-6)+' more']:[]).join('|'):[g.l[0][2]].concat(ys.map(function(y){return y+': '+g.l[0][3][y]})).join('|');
      var b=L.latLngBounds(g.l.map(function(p){return [p[0],p[1]]}));
      L.marker(map.unproject([g.x,g.y]),{icon:L.divIcon({className:'',html:d,iconSize:[s,s]}),alt:d.dataset.h.replace(/\|/g,', ')}).on('click',function(){
        if(n>1)map.fitBounds(b,{padding:[50,50],maxZoom:Math.min(16,Math.max(map.getZoom()+2,15))});
      }).addTo(layer);
    });
  }
  function fit(){if(on.length)map.fitBounds(on.map(function(p){return [p[0],p[1]]}),{paddingTopLeft:[62,34],paddingBottomRight:[34,34],maxZoom:12,animate:false})}
  function pick(y){
    year=y;on=PLACES.filter(function(p){return y==='all'||p[3][y]});sec.hidden=!on.length;if(!on.length)return;
    key.innerHTML=years(on).map(function(y){return '<span><i style="background:'+col(y)+'"></i>'+y+'</span>'}).join('');
    map.invalidateSize(false);fit();draw();
  }
  map.on('zoomend',draw);
  document.querySelectorAll('button[data-year]').forEach(function(b){b.addEventListener('click',function(){pick(b.dataset.year)})});
  pick('2026');var w=el.clientWidth;
  addEventListener('resize',function(){if(el.clientWidth!==w&&!sec.hidden){w=el.clientWidth;map.invalidateSize(false);fit()}});
})();
