// Skiing, Running, Hiking and Biking: the map under the slider.
logPage(function(x,near){
  var $=function(i){return document.getElementById(i)};
  drawMap(x,'Map of '+x.n+(x.p?', '+x.p:''),near);
  $('dHi').textContent=x.e?x.e[0].toLocaleString('en-US')+' to '+x.e[1].toLocaleString('en-US')+' ft elevation':'';
  if($('dPl'))$('dPl').textContent=x.p;
  if($('dPh')){$('dPh').hidden=!x.c;if(x.c)$('dPh').href='../../../'+x.c+'/'}
});
