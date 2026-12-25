/* 启示录深读 v7.0.0 · 图标记忆地图：五种看法切换；默记模式（点按单个揭晓）；入场交错；尊重减少动态。 */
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
  function setBlind(root, on){
    root.classList.toggle('blind', on);
    var btn = root.querySelector('.mmap-blind');
    var rev = root.querySelector('.mmap-revall');
    if (btn){
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.textContent = on ? '🙈 退出默记' : '🙈 默记';
    }
    if (rev){
      if (on) rev.removeAttribute('hidden'); else rev.setAttribute('hidden', '');
    }
    root.querySelectorAll('.icm-t.rev, .mmap-kw.rev').forEach(function(el){ el.classList.remove('rev'); });
  }
  document.addEventListener('click', function(e){
    var b = e.target.closest && e.target.closest('.mmap-tab');
    if (b){
      var root = b.closest('.imap'); if (!root) return;
      showPane(root, b.getAttribute('data-pane'));
      return;
    }
    var bl = e.target.closest && e.target.closest('.mmap-blind');
    if (bl){
      var r1 = bl.closest('.imap'); if (!r1) return;
      setBlind(r1, !r1.classList.contains('blind'));
      return;
    }
    var ra = e.target.closest && e.target.closest('.mmap-revall');
    if (ra){
      var r2 = ra.closest('.imap'); if (!r2) return;
      r2.querySelectorAll('.icm-t, .mmap-kw').forEach(function(el){ el.classList.add('rev'); });
      return;
    }
    var tile = e.target.closest && e.target.closest('.imap.blind .icm-t, .imap.blind .mmap-kw');
    if (tile && !tile.classList.contains('rev')){
      e.preventDefault();
      tile.classList.add('rev');
      return;
    }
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
