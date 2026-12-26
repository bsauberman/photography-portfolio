// The Music page's years before 2026, and All. YEARS is the totals from _tools/music_years.json, SAW the shows by act, HAVE where each photo is.
(function(){
var $=function(i){return document.getElementById(i)},E=function(s){return String(s).replace(/[&<>"|]/g,function(c){return '&#'+c.charCodeAt(0)+';'})};
var n=function(x){return x.toLocaleString('en-US')},many=function(x,w){return n(x)+' '+w+(x===1?'':'s')},lede=$('lede').textContent;
var img=function(a,s){return !HAVE[s]?'<span class="nopic"></span>':'<img src="'+(HAVE[s]===1?'artists/':'../../../images/trackers/artists/')+s+'.webp" alt="'+E(a)+'" loading="lazy">'};
var date=function(y,d){return new Date(y,0,1+d)},day=function(d,o){return d.toLocaleDateString('en-US',o||{month:'long',day:'numeric'})};
function over(y,o){
  var all=y==='all',w=all?1:7,N=all?12:o[2].length,W=N*w,mx=Math.max.apply(0,o[2]),pk=o[2].indexOf(mx),gap=all?.12:.8;
  var name=function(i){if(all)return String(2015+i);var a=date(+y,i*7),b=i===51?new Date(+y,11,31):date(+y,i*7+6);return day(a)+' to '+(a.getMonth()===b.getMonth()?b.getDate():day(b))};
  return '<div class="wk">'+img(o[0],o[1])+'<b>'+E(o[0])+'</b><div class="g"><svg viewBox="0 0 '+W+' 40" preserveAspectRatio="none" aria-hidden="true">'+o[2].map(function(v,i){var h=v/mx*40;
    return '<rect x="'+(i*w+gap)+'" y="'+(40-h).toFixed(1)+'" width="'+(w-2*gap)+'" height="'+h.toFixed(1)+'"'+(i===pk?' class="pk"':'')+'/><rect x="'+i*w+'" y="0" width="'+w+'" height="40" fill="none" pointer-events="all" data-h="'+E(o[0])+'|'+name(i)+'|'+many(v,'play')+'"/>'}).join('')+'</svg>'+
    (SAW[o[1]]||[]).filter(function(d){return all||d.slice(0,4)===y}).map(function(d){var t=new Date(d+'T12:00'),x=all?(t.getFullYear()-2015+.5)/12:(t-new Date(+y,0,1))/864e5/W;
      return '<i style="left:'+(x*100).toFixed(2)+'%" data-h="Saw them live|'+day(t,{month:'long',day:'numeric',year:'numeric'})+'"></i>'}).join('')+
    '</div><span>'+n(mx)+(all?' in '+name(pk):' the week of '+day(date(+y,pk*7),{month:'short',day:'numeric'}))+'</span></div>';
}
// Albums, from _tools/music_albums.json: most played, the top one each month, and the ones played song after song
function albums(y){
  var N=ALBUMS.names,d=ALBUMS.years[y],all=y==='all',M='January February March April May June July August September October November December'.split(' ');
  var pic=function(k){return ALBUMS.none.indexOf(k)>=0?'<span class="noc"></span>':'<img src="../../../images/trackers/albums/'+k+'.webp" alt="'+E(N[k][0])+' by '+E(N[k][1])+'" width="400" height="400" loading="lazy">'},tip=function(k,t){return ' data-h="'+E(N[k][0])+'|'+E(N[k][1])+'|'+t+'"'};
  if(!d||!d.top.length)return '';
  return '<section><h2>Albums I played most</h2><p class="sub">By songs played. Singles aren’t counted.</p><div class="al">'+d.top.map(function(t){return '<figure'+tip(t[0],many(t[1],'play')+(all?'':' in '+y))+'>'+pic(t[0])+'<figcaption><b>'+E(N[t[0]][0])+'</b><span>'+E(N[t[0]][1])+'</span><span>'+many(t[1],'play')+'</span></figcaption></figure>'}).join('')+'</div></section>'+
  (y==='2015'?'':'<section><h2>'+(all?'Album of the year':'Album of the month')+'</h2><p class="sub">The one I played most each '+(all?'year':'month')+'.</p><div class="am">'+d.by.map(function(t,i){if(!t)return '';return '<figure'+tip(t[0],many(t[1],'play')+' in '+(all?2015+i:M[i]+' '+y))+'><h3>'+(all?2015+i:M[i].slice(0,3))+'</h3>'+pic(t[0])+'<figcaption><b>'+E(N[t[0]][0])+'</b><span>'+E(N[t[0]][1])+'</span></figcaption></figure>'}).join('')+'</div></section>')+
  (d.sat[0]?'<section><h2>Song after song</h2><p class="sub">'+many(d.sat[0],'time')+(all?'':' in '+y)+', I played six or more different songs from one album in a row, with nothing else in between. That’s '+d.sat[1]+'% of everything I played.</p>'+
  (all?'<div class="sh">'+Object.keys(ALBUMS.years).filter(function(k){return k!=='all'&&k!=='2015'}).map(function(k){var q=ALBUMS.years[k].sat;return '<div data-h="'+k+'|'+q[1]+'% of plays were an album in a row|'+many(q[0],'time')+'">'+q[1]+'%<i style="--v:'+q[1]+'"></i>'+k+'</div>'}).join('')+'</div>':'')+
  '<ol class="sg">'+d.full.map(function(t){return '<li'+tip(t[0],many(t[1],'time')+(all?'':' in '+y))+'>'+pic(t[0])+'<div><b>'+E(N[t[0]][0])+'</b><span>'+E(N[t[0]][1])+'</span></div><div class="bar"><i style="width:'+(t[1]/d.full[0][1]*100).toFixed(1)+'%"></i></div><em>'+n(t[1])+'</em></li>'}).join('')+'</ol></section>':'');
}
function draw(y){
  var d=YEARS[y],all=y==='all',L=all?Array.from({length:12},function(_,i){return 2015+i}):'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '),saw=d.over.some(function(o){return (SAW[o[1]]||[]).some(function(t){return all||t.slice(0,4)===y})});
  $('lede').textContent=n(d.plays)+' plays '+(all?'since December 2015':y==='2015'?'in December 2015, when I started logging':'in '+y)+', from '+n(d.artists)+' artists.'+(all||y==='2015'?'':' Something played on '+d.days+' days.');
  $('years').innerHTML='<section><h2>Who I played most</h2><div class="wall">'+d.top.map(function(t){return '<figure>'+img(t[0],t[1])+'<figcaption><b>'+E(t[0])+'</b><span>'+n(t[2])+' plays</span><em>'+E(t[3])+'</em></figcaption></figure>'}).join('')+'</div></section>'+albums(y)+
  (y==='2015'?'':'<section><h2>When each one took over</h2><p class="sub">Plays per '+(all?'year':'week')+'. Each artist is drawn to their own scale, so compare the shape and not the height.</p><div class="key"><span><i class="k1"></i>Biggest '+(all?'year':'week')+'</span>'+(saw?'<span><i class="k2"></i>Saw them live</span>':'')+'</div><div class="ax" aria-hidden="true">'+L.map(function(m){return '<span>'+m+'</span>'}).join('')+'</div>'+d.over.map(function(o){return over(y,o)}).join('')+'</section>')+
  '<section><h2>On repeat</h2><ol class="sg">'+d.songs.map(function(s){return '<li data-h="'+E(s[0])+'|'+E(s[1])+'|'+many(s[3],'play')+(all?'':' in '+y)+'">'+img(s[1],s[2])+'<div><b>'+E(s[0])+'</b><span>'+E(s[1])+'</span></div><div class="bar"><i style="width:'+(s[3]/d.songs[0][3]*100).toFixed(1)+'%"></i></div><em>'+n(s[3])+'</em></li>'}).join('')+'</ol></section>'+
  (d.new?'<section><h2>New to me</h2><p class="sub">'+n(d.new[0])+' artists played for the first time since I started logging in December 2015. The three I went on to play most that year:</p><div class="new">'+d.new[1].map(function(a){return '<figure>'+img(a[0],a[1])+'<figcaption><b>'+E(a[0])+'</b><span>'+n(a[2])+' plays from '+day(new Date(a[3]+'T12:00'))+'</span></figcaption></figure>'}).join('')+'</div></section>':'');
}
$('y2026').firstElementChild.insertAdjacentHTML('afterend',albums('2026'));
document.querySelectorAll('[data-year]').forEach(function(b){b.onclick=function(){
  var y=b.dataset.year,now=y==='2026';if(now){$('lede').textContent=lede;$('years').innerHTML=''}else draw(y);
  $('y2026').hidden=!now;$('allyears').hidden=y!=='all';
  document.querySelectorAll('[data-year]').forEach(function(c){c.setAttribute('aria-pressed',c===b)});
}});
})();
