/* 启示录深读 v6.0.0 · 图标记忆地图：五种看法切换；入场交错；尊重减少动态。 */
(function(){
  'use strict';
  document.documentElement.classList.add('js');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function showPane(root, key){
    root.querySelectorAll('.mmap-tab').forEach(function(x){
      var on = x.getAttribute('data-pane') === key;
      x.classList.toggle('on', on);
      x.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    root.querySelectorAll('.mmap-pane').forEach(function(p){
      var show = p.getAttribute('data-pane') === key;
      if (show) p.removeAttribute('hidden'); else p.setAttribute('hidden', '');
      p.classList.toggle('hidden', !show);
      if (show && !reduce){
        p.classList.remove('armed');
        void p.offsetWidth;
        p.classList.add('armed');
      }
    });
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.mmap-tab');
    if (!b) return;
    var root = b.closest('.imap'); if (!root) return;
    showPane(root, b.getAttribute('data-pane'));
  });
  function arm(root){ root.classList.add('in'); }
  if ('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(es){
      es.forEach(function(en){ if (en.isIntersecting){ arm(en.target); io.unobserve(en.target); } });
    }, {rootMargin:'0px 0px -8% 0px'});
    document.querySelectorAll('.imap').forEach(function(m){ io.observe(m); });
  } else {
    document.querySelectorAll('.imap').forEach(arm);
  }
})();
