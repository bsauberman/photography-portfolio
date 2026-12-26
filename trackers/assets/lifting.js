// Only the switch between years: no slider here, since pointing at a session already says everything (Ben)
(function(){var b=document.querySelectorAll('[data-year]');b.forEach(function(x){x.onclick=function(){var y=logPage.year=x.dataset.year;
document.querySelectorAll('[data-v]').forEach(function(e){e.hidden=e.dataset.v!==y});b.forEach(function(o){o.setAttribute('aria-pressed',o===x)})}})})();
function logPage(){}logPage.year='2026';
