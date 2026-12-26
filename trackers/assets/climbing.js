// Climbing: hours only exist for 2026, and an address ending in #2026-05-10 opens that day (_tools/sports.py)
(function(){
  var $=function(i){return document.getElementById(i)},hrs=$('hoursPanel');
  $('yearToggle').addEventListener('click',function(){hrs.hidden=year!=='2026'});
  function land(){
    var m=/^#((\d{4})-\d\d-\d\d)$/.exec(location.hash);if(!m||!$('y-'+m[2]))return;
    if(year!==m[2]&&year!=='all')$('y-'+m[2]).click();
    var i=sessDates.indexOf(m[1]);
    if(i>=0){sessIdx=i;$('sessRange').value=i;showSession();$('latest').scrollIntoView({block:'center'});return}
    var c=document.querySelector('#calendar [data-date="'+m[1]+'"]');if(!c)return;            // a day at the gym, or one with no pitches logged: its square
    c.closest('.panel').classList.remove('collapsed');pointOut(c);setTimeout(function(){showCalTip(c)},150)}
  addEventListener('hashchange',land);land();
})();
