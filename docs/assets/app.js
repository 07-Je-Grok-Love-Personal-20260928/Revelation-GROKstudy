/* 启示录深读 GROKstudy v8.0.0 */
(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var html=document.documentElement,wide=function(){return innerWidth>1100};
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){}}
/* TOC: reference-style 3-level tree, level expanders, page/site tabs, resize, spy */
var toc=$('#toc');
function tocToggle(force){
  if(wide()){var off=force!==undefined?!force:!html.classList.contains('toc-off');html.classList.toggle('toc-off',off);store('rv-toc',off?'0':'1')}
  else{html.classList.toggle('toc-open',force!==undefined?force:!html.classList.contains('toc-open'))}
}
function fold(li,on){
  if(!li)return;
  var has=li.querySelector(':scope > ul'); if(!has)return;
  li.classList.toggle('closed',on);
  var tw=li.querySelector(':scope > .row > .tg');
  if(tw&&!tw.classList.contains('leaf')) tw.setAttribute('aria-expanded', on?'false':'true');
}
function expandParents(el){
  var li=el&&el.closest&&el.closest('.toc-n');
  while(li){fold(li,false);li=li.parentElement&&li.parentElement.closest('.toc-n')}
}
function setTocLevel(lv){
  $$('#toctree li.l1').forEach(function(li){fold(li, lv<2)});
  $$('#toctree li.l2').forEach(function(li){fold(li, lv<3)});
  $$('.toclv button[data-lv]').forEach(function(b){
    var on=Number(b.dataset.lv)===lv;
    b.classList.toggle('on',on); b.setAttribute('aria-pressed',on?'true':'false');
  });
}
if(toc){
  toc.addEventListener('click',function(e){
    var tw=e.target.closest('.tg');
    if(tw&&!tw.classList.contains('leaf')){
      e.preventDefault(); e.stopPropagation();
      var li=tw.closest('.toc-n'); fold(li,!li.classList.contains('closed'));
    }
    var lvb=e.target.closest('.toclv button[data-lv]');
    if(lvb){ setTocLevel(Number(lvb.dataset.lv)); }
    var tab=e.target.closest('.toctab');
    if(tab){
      var v=tab.dataset.view;
      $$('.toctab',toc).forEach(function(b){var on=b===tab;b.classList.toggle('on',on);b.setAttribute('aria-selected',on?'true':'false')});
      var pp=$('#tocPagePane'), sp=$('#tocsite');
      if(pp)pp.hidden=(v!=='page');
      if(sp)sp.hidden=(v!=='site');
    }
  });
  $$('#toc a').forEach(function(a){a.addEventListener('click',function(){if(!wide())html.classList.remove('toc-open')})});
}
$('#tocbtn').addEventListener('click',function(){tocToggle()});
$('#tocx').addEventListener('click',function(){tocToggle(false)});
$('#scrim').addEventListener('click',function(){html.classList.remove('toc-open')});
function closeGroups(){
  $$('.mainnav .ng.open').forEach(function(g){
    g.classList.remove('open');
    var b=g.querySelector('.ngb'); if(b)b.setAttribute('aria-expanded','false');
  });
}
$$('.mainnav .ngb').forEach(function(btn){
  btn.addEventListener('click',function(e){
    e.stopPropagation();
    var g=btn.closest('.ng'), was=g.classList.contains('open');
    closeGroups();
    if(!was){g.classList.add('open'); btn.setAttribute('aria-expanded','true')}
  });
});
document.addEventListener('click',function(e){
  if(!e.target.closest('.mainnav .ng')) closeGroups();
  if(!e.target.closest('#navdrop')) $('#navdrop').classList.remove('open');
});
document.addEventListener('keydown',function(e){
  if(/INPUT|TEXTAREA/.test(e.target.tagName))return;
  if(e.key==='t'||e.key==='T'){tocToggle()}
  if(e.key==='Escape'){html.classList.remove('toc-open');hidePop();$('#navdrop').classList.remove('open');closeGroups()}
  if(e.key==='ArrowLeft'&&e.altKey){var a=$('.pn a:first-child');if(a&&a.href)location.href=a.href}
  if(e.key==='ArrowRight'&&e.altKey){var a=$('.pn a:last-child');if(a&&a.href)location.href=a.href}
});
/* TOC filter */
var tocq=$('#tocq');
if(tocq)tocq.addEventListener('input',function(){
  var q=this.value.trim().toLowerCase();
  $$('#toctree .toc-n').forEach(function(li){
    var hit=!q||li.textContent.toLowerCase().indexOf(q)>=0;
    li.classList.toggle('hid',!!q&&!hit);
    if(q&&hit)expandParents(li);
  });
  html.classList.toggle('toc-filtering',!!q);
});
/* resize (pointer = mouse + touch) */
var MINW=220,MAXW=560;
function clampW(w){return Math.max(MINW,Math.min(MAXW,Math.min(w,Math.floor(innerWidth*0.72))))}
function applyTocW(w){w=clampW(w);html.style.setProperty('--tocw',w+'px');store('rv-tocw',String(Math.round(w)));return w}
(function(){
  var grip=$('#tocgrip'); if(!grip||!toc)return;
  var drag=false,x0=0,w0=0;
  function down(e){
    if(wide()&&html.classList.contains('toc-off'))return;
    drag=true; html.classList.add('toc-drag');
    x0=(e.clientX!=null?e.clientX:(e.touches&&e.touches[0].clientX));
    w0=toc.getBoundingClientRect().width;
    try{grip.setPointerCapture(e.pointerId)}catch(err){}
    e.preventDefault();
  }
  function move(e){
    if(!drag)return;
    var x=(e.clientX!=null?e.clientX:(e.touches&&e.touches[0].clientX));
    applyTocW(w0+(x-x0));
  }
  function up(){if(!drag)return;drag=false;html.classList.remove('toc-drag');store('rv-tocw',String(Math.round(toc.getBoundingClientRect().width)))}
  grip.addEventListener('pointerdown',down);
  grip.addEventListener('pointermove',move);
  grip.addEventListener('pointerup',up);
  grip.addEventListener('pointercancel',up);
  grip.addEventListener('keydown',function(e){
    if(e.key==='ArrowLeft'){applyTocW((toc.getBoundingClientRect().width||300)-16);e.preventDefault()}
    if(e.key==='ArrowRight'){applyTocW((toc.getBoundingClientRect().width||300)+16);e.preventDefault()}
    if(e.key==='Home'){applyTocW(MINW);e.preventDefault()}
    if(e.key==='End'){applyTocW(MAXW);e.preventDefault()}
  });
})();
/* mobile nav dropdown + theme */
$('#navbtn').addEventListener('click',function(e){e.stopPropagation();closeGroups();$('#navdrop').classList.toggle('open')});
$('#themebtn').addEventListener('click',function(){var t=html.dataset.theme==='light'?'night':'light';html.dataset.theme=t;store('rv-theme',t)});
/* progress (rAF) + IntersectionObserver scroll-spy */
var prog=$('#prog'),top=$('#totop'),ticking=false;
function onScrollLite(){
  var h=document.documentElement,sc=h.scrollTop||document.body.scrollTop,max=h.scrollHeight-h.clientHeight;
  if(prog)prog.style.width=(max>0?sc/max*100:0)+'%';
  if(top)top.classList.toggle('show',sc>600);
  ticking=false;
}
addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(onScrollLite)}},{passive:true});onScrollLite();
if(top)top.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})});
(function(){
  var links=$$('#toctree a[href^="#"]');
  var map=[];
  links.forEach(function(a){
    var id=(a.getAttribute('href')||'').slice(1);
    var el=id&&document.getElementById(id);
    if(el)map.push({el:el,a:a});
  });
  var act=null;
  function setAct(a){
    if(act===a)return;
    $$('#toctree a.act, #toctree a.anc').forEach(function(x){x.classList.remove('act','anc')});
    act=a; if(!a)return;
    a.classList.add('act'); expandParents(a);
    var p=a.closest('li.toc-n'); p=p&&p.parentElement&&p.parentElement.closest('li.toc-n');
    while(p){var pa=p.querySelector(':scope > .row > a'); if(pa)pa.classList.add('anc'); p=p.parentElement&&p.parentElement.closest('li.toc-n')}
    if(wide()&&toc){
      var tr=toc.getBoundingClientRect(),ar=a.getBoundingClientRect();
      if(ar.top<tr.top+110||ar.bottom>tr.bottom-24)toc.scrollTop+=ar.top-tr.top-tr.height/3;
    }
  }
  function pick(){
    var cur=null;
    for(var i=0;i<map.length;i++){if(map[i].el.getBoundingClientRect().top<130)cur=map[i].a}
    setAct(cur);
  }
  if('IntersectionObserver' in window && map.length){
    var spy=new IntersectionObserver(function(){pick()},{rootMargin:'-80px 0px -55% 0px',threshold:[0,1]});
    map.forEach(function(m){spy.observe(m.el)});
    pick();
  }else if(map.length){
    addEventListener('scroll',function(){if(!ticking)requestAnimationFrame(pick)},{passive:true});
    pick();
  }
})();
/* pause offscreen / hidden animations */
document.addEventListener('visibilitychange',function(){html.classList.toggle('paused',document.hidden)});
if('IntersectionObserver' in window){
  var hero=document.querySelector('.hero');
  if(hero){new IntersectionObserver(function(es){html.classList.toggle('hero-off',!es[0].isIntersecting)},{threshold:0}).observe(hero)}
}
/* reveal */
if('IntersectionObserver' in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  $$('.reveal').forEach(function(el){io.observe(el)});
}else $$('.reveal').forEach(function(el){el.classList.add('in')});
function hidePop(){if(window.__verse)window.__verse.close()}
/* 旧约暗引索引筛选（事件委托） */
document.addEventListener('click',function(e){
  var b=e.target.closest('.otf'); if(!b)return;
  var bar=b.closest('.ot-filter'); if(!bar)return;
  $$('.otf',bar).forEach(function(x){x.classList.toggle('on',x===b)});
  var f=b.dataset.ot;
  $$('.ote').forEach(function(tr){tr.classList.toggle('hid',f!=='all'&&tr.dataset.ot!==f)});
});
/* flip cards */
document.addEventListener('click',function(e){var f=e.target.closest('.flip');if(f&&!e.target.closest('.vs'))f.classList.toggle('on')});
document.addEventListener('keydown',function(e){var f=e.target.closest&&e.target.closest('.flip');if(f&&(e.key==='Enter'||e.key===' ')){e.preventDefault();f.classList.toggle('on')}});
/* timeline filter */
$$('.tlf button').forEach(function(b){b.addEventListener('click',function(){
  $$('.tlf button').forEach(function(x){x.classList.toggle('on',x===b)});var f=b.dataset.f;
  $$('.tli').forEach(function(li){var show=f==='all'||(f==='ep'?li.classList.contains('ep'):li.classList.contains('c-'+f));li.classList.toggle('hid',!show);if(show)li.classList.add('in')});
})});
/* maps (multiple) */
$$('.mapbox').forEach(function(box){
  var gm=$('.gmap',box);if(!gm)return;var info=$('.cityinfo',box);
  $$('.maptools .lb[data-l]',box).forEach(function(b){b.addEventListener('click',function(){b.classList.toggle('on');$$('.lyr[data-l="'+b.dataset.l+'"]',gm).forEach(function(g){g.classList.toggle('off',!b.classList.contains('on'))})})});
  var pl=$('#playroutes',box);if(pl)pl.addEventListener('click',function(){gm.classList.remove('playing');void gm.getBoundingClientRect();gm.classList.add('playing')});
  $$('.city[data-n]',gm).forEach(function(c){
    function sel(){$$('.city.sel',gm).forEach(function(x){x.classList.remove('sel')});c.classList.add('sel');if(!info)return;var i=c.dataset.i;info.innerHTML='';var b=document.createElement('b');b.textContent='📍 '+c.dataset.n+'：';info.appendChild(b);info.appendChild(document.createTextNode(i?i:'启示录相关地点。'))}
    c.addEventListener('click',sel);c.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sel()}});
  });
});
/* text-to-speech (browser, offline) */
var synth=window.speechSynthesis;
function speak(btn,text){if(!synth)return;if(btn.classList.contains('speaking')){synth.cancel();btn.classList.remove('speaking');return}
  synth.cancel();$$('.tts.speaking').forEach(function(x){x.classList.remove('speaking')});var u=new SpeechSynthesisUtterance(text);u.lang='zh-CN';u.rate=.95;
  u.onend=u.onerror=function(){btn.classList.remove('speaking')};btn.classList.add('speaking');synth.speak(u)}
$$('.recite .tts').forEach(function(b){if(!synth){b.style.display='none';return}b.addEventListener('click',function(e){e.stopPropagation();var r=b.closest('.recite');speak(b,$$('.rt',r).map(function(x){return x.dataset.o||x.textContent}).join(''))})});
$$('figure.kv').forEach(function(f){if(!synth)return;var b=document.createElement('button');b.type='button';b.className='tts kvtts';b.textContent='🔊';b.setAttribute('aria-label','朗读经文');b.addEventListener('click',function(){speak(b,$('blockquote',f).textContent)});f.appendChild(b)});
/* creed recite modes */
$$('.recite').forEach(function(r){
  var body=$('.rbody',r);
  $$('.rmodes button',r).forEach(function(b){b.addEventListener('click',function(){
    var m=b.dataset.m;if(m==='tts')return;
    if(m==='big'){b.classList.toggle('on');body.classList.toggle('big');return}
    $$('.rmodes button:not([data-m=big]):not([data-m=tts])',r).forEach(function(x){x.classList.toggle('on',x===b)});
    body.classList.remove('hint','hide');$$('.rt.show',body).forEach(function(x){x.classList.remove('show')});
    $$('.rt',body).forEach(function(x){if(x.dataset.o){x.textContent=x.dataset.o;delete x.dataset.o}});
    if(m==='hint'){body.classList.add('hint');$$('.rt',body).forEach(function(x){var t=x.textContent;x.dataset.o=t;var k=t.replace(/^\d+\)\s*/,'');var pre=t.slice(0,t.length-k.length);x.innerHTML='';x.appendChild(document.createTextNode(pre));var s=document.createElement('b');s.className='hint1';s.textContent=k.charAt(0);x.appendChild(s);x.appendChild(document.createTextNode(k.slice(1)))})}
    if(m==='hide')body.classList.add('hide');
  })});
  body.addEventListener('click',function(e){var t=e.target.closest('.rt');if(t&&(body.classList.contains('hint')||body.classList.contains('hide')))t.classList.toggle('show')});
});
/* memory page */
var dEl=$('#epdata');
if(dEl){
  var D=JSON.parse(dEl.textContent);
  var shuffle=function(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a};
  var fc=$('#fcards');
  $('#fcshuf').addEventListener('click',function(){shuffle($$('.flip',fc)).forEach(function(c){fc.appendChild(c)})});
  $('#fcall').addEventListener('click',function(){$$('.flip.on',fc).forEach(function(c){c.classList.remove('on')})});
  /* cloze */
  var cz=$('#cloze');
  shuffle(D).slice(0,6).forEach(function(d){
    var t=d.kvt,cands=['羔羊','宝座','神','基督','得胜','忍耐','见证','审判','新','圣灵','生命','荣耀','救恩','眼泪','阿们','冠冕','七','印','号','碗','国'].filter(function(w){return t.indexOf(w)>=0});
    var w=cands.length?cands[Math.floor(Math.random()*cands.length)]:t.slice(2,4),i=t.indexOf(w);
    var row=document.createElement('div');row.className='cz2';var p=document.createElement('p');
    p.appendChild(document.createTextNode(t.slice(0,i)));var g=document.createElement('span');g.className='gap';g.textContent=w;p.appendChild(g);p.appendChild(document.createTextNode(t.slice(i+w.length)));
    var s=document.createElement('small');s.textContent='— '+d.kv;var b=document.createElement('button');b.className='btn';b.textContent='显示';b.addEventListener('click',function(){row.classList.toggle('rev')});
    row.appendChild(p);row.appendChild(s);row.appendChild(b);cz.appendChild(row);
  });
  /* quiz (expanded v7 bank: 22 chapters + 7 churches + seals/trumpets/bowls + confessions/views) */
  var EXTRA_Q=[
    {c:'church',q:'七教会中，哪两间教会完全没有受到责备（「士非无责」）？',a:'士每拿与非拉铁非',o:['以弗所与士每拿','别迦摩与非拉铁非','撒狄与老底嘉']},
    {c:'church',q:'七教会中，哪一间教会几乎没有任何称赞，被责备「不冷也不热」？',a:'老底嘉',o:['撒狄','以弗所','推雅推喇']},
    {c:'church',q:'哪一间教会因「把起初的爱心离弃了」而受责备？',a:'以弗所',o:['士每拿','别迦摩','非拉铁非']},
    {c:'church',q:'「有撒但座位之处」指的是哪一座城？',a:'别迦摩',o:['推雅推喇','老底嘉','撒狄']},
    {c:'church',q:'哪一间教会容让自称先知的妇人「耶洗别」教导行淫与吃祭偶像之物？',a:'推雅推喇',o:['别迦摩','以弗所','老底嘉']},
    {c:'church',q:'「按名你是活的，其实是死的」是基督对哪一间教会的责备？',a:'撒狄',o:['老底嘉','以弗所','士每拿']},
    {c:'church',q:'给得胜者「赐他生命树的果子吃」（启2:7）是写给哪间教会的应许？',a:'以弗所',o:['士每拿','非拉铁非','老底嘉']},
    {c:'seven',q:'七印、七号、七碗的审判范围层层递增，口诀是？',a:'印 ¼ · 号 ⅓ · 碗 全',o:['印 ½ · 号 ⅓ · 碗 ¼','印 全 · 号 ⅓ · 碗 ¼','印 ⅓ · 号 ¼ · 碗 全']},
    {c:'seven',q:'第五印揭开时，约翰在祭坛底下看见了什么？',a:'为神的道被杀之人的灵魂呼求伸冤',o:['四匹马从天冲出','无底坑的蝗虫飞出','七位天使拿着金碗']},
    {c:'seven',q:'七号与七碗的灾祸（地、海、江河、日头、黑暗等）主要呼应旧约哪一段历史？',a:'出埃及十灾',o:['挪亚洪水','巴别塔变乱口音','士师时代循环']},
    {c:'seven',q:'第七号吹响（启11:15）时，天上有大声音宣告什么？',a:'世上的国成了我主和主基督的国',o:['大巴比伦倾倒了','天上寂静约有二刻','众水变成血']},
    {c:'seven',q:'启示录第 16 章第六碗倒在幼发拉底大河，引出哪一场象征性的终末决战？',a:'哈米吉多顿',o:['歌革与玛各','米吉多河谷之役','约沙法谷之战']},
    {c:'seven',q:'启示录第 6 章四骑士中，骑在灰马上的名叫什么？',a:'死（阴间也随着他）',o:['战争','饥荒','征服']},
    {c:'conf',q:'欧陆改革宗主流如何理解启示录的结构（Hendriksen）？',a:'七段渐进平行（七次重播直到终局）',o:['完全按时间线从头到尾顺叙','七个历史时代的连续编年','全书已在主后 70 年完全应验']},
    {c:'conf',q:'无千禧年（Amillennialism）如何理解启示录 20 章的「一千年」？',a:'基督升天到再来的整个福音时代（象征完满时期）',o:['基督再来后在地上字面统治一千年','教会建立世界黄金时期一千年','灾前被提后的七年大灾难']},
    {c:'conf',q:'《海德堡要理问答》哪一问教导「基督从天降临审判活人死人」带给信徒莫大安慰？',a:'第 52 问',o:['第 1 问','第 28 问','第 80 问']},
    {c:'conf',q:'《比利时信条》哪一条系统陈述「末日审判」与启示录 20 章白色大宝座呼应？',a:'第 37 条',o:['第 1 条','第 9 条','第 29 条']},
    {c:'conf',q:'《多特信经》哪一项教义与启示录 7:3、14:12「圣徒的忍耐与蒙保守」直接呼应？',a:'第五项教义（真信徒能持守信仰）',o:['第一项教义（拣选）','第二项教义（基督的死）','第三、四项教义（败坏与归正）']},
    {c:'conf',q:'三份普世信经中，哪一份明确用「与父同质」驳斥亚流主义？',a:'尼西亚信经',o:['使徒信经','亚他那修信经','迦克墩信经']},
    {c:'conf',q:'《海德堡要理问答》第 57 问如何教导信徒死后的「居间状态」（参启6:9-11）？',a:'灵魂死后立刻被提到元首基督那里',o:['灵魂在坟墓里沉睡直到末日','灵魂须经炼狱洁净后才进天堂','肉身与灵魂一同在死时立刻复活']}
  ];
  var kinds=[
    function(d){return{q:d.n+' 的钥字是？',a:d.kw,o:D.map(function(x){return x.kw})}},
    function(d){return{q:'“'+d.kvt.slice(0,40)+(d.kvt.length>40?'……':'')+'” 出自哪一章？',a:d.n,o:D.map(function(x){return x.n})}},
    function(d){return{q:d.n+' 属于哪一段异象？',a:d.place,o:D.map(function(x){return x.place}),p:1}},
    function(d){return{q:'记忆钩“'+d.mn.slice(0,34)+(d.mn.length>34?'……':'')+'”对应哪一章？',a:d.n,o:D.map(function(x){return x.n})}}
  ];
  var qi=0,sc=0,cur=null,done=false,ord=[],eord=[],qcat='all';
  function pickQ(){
    if(qcat==='ch' || (qcat==='all' && Math.random()<0.45)){
      if(!ord.length)ord=shuffle(D);var d=ord.pop();var k=kinds[Math.floor(Math.random()*kinds.length)](d);
      var opts=shuffle(k.o.filter(function(x,i,a){return x!==k.a&&a.indexOf(x)===i&&!(k.p&&x.slice(0,2)===k.a.slice(0,2))})).slice(0,3);
      opts.push(k.a);return{q:k.q,a:k.a,opts:opts};
    }else{
      var pool=EXTRA_Q.filter(function(x){return qcat==='all'||x.c===qcat});
      if(!eord.length)eord=shuffle(pool);
      var eq=eord.pop();
      if(!eq){eord=shuffle(pool);eq=eord.pop();}
      return{q:eq.q,a:eq.a,opts:eq.o.concat([eq.a])};
    }
  }
  function newQ(){
    var k=pickQ();cur=k;done=false;
    $('#qzn').textContent='第 '+(++qi)+' 题';$('#qzq').textContent=k.q;$('#qzf').textContent='';var o=$('#qzo');o.innerHTML='';
    shuffle(k.opts).forEach(function(t){var b=document.createElement('button');b.textContent=t;b.addEventListener('click',function(){if(done)return;done=true;var ok=t===k.a;if(ok)sc++;b.classList.add(ok?'ok':'no');$$('button',o).forEach(function(x){if(x.textContent===k.a)x.classList.add('ok')});$('#qzs').textContent='得分 '+sc+' / '+qi;$('#qzf').textContent=ok?'✅ 正确！':'❌ 正确答案：'+k.a});o.appendChild(b)});
  }
  $$('.qcat').forEach(function(b){b.addEventListener('click',function(){
    $$('.qcat').forEach(function(x){x.classList.toggle('on',x===b)});
    qcat=b.dataset.qc||'all';eord=[];qi=0;sc=0;$('#qzs').textContent='得分 0';newQ();
  })});
  $('#qznext').addEventListener('click',newQ);$('#qzre').addEventListener('click',function(){qi=0;sc=0;ord=[];eord=[];$('#qzs').textContent='得分 0';newQ()});newQ();
  /* plan */
  var saved={};try{saved=JSON.parse(store('rv-plan')||'{}')}catch(e){}
  $$('#plan input').forEach(function(c){c.checked=!!saved[c.dataset.d];c.addEventListener('change',function(){saved[c.dataset.d]=c.checked;store('rv-plan',JSON.stringify(saved))})});
}
/* draw svg in twoage */
$$('.twoage').forEach(function(f){var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){$$('.draw',f).forEach(function(d){d.classList.add('in')});o.disconnect()}})});o.observe(f)});
/* click-to-load privacy embeds + offline explainers */
document.addEventListener('click',function(e){
  var b=e.target.closest('.vid-play');
  if(b){
    e.preventDefault();
    var fig=b.closest('.vid'); if(!fig||fig.classList.contains('on'))return;
    var id=fig.dataset.yt; if(!id)return;
    var ifr=document.createElement('iframe');
    ifr.src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(id)+'?autoplay=1&rel=0&modestbranding=1';
    ifr.setAttribute('allow','accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen');
    ifr.allowFullscreen=true; ifr.title=(b.getAttribute('aria-label')||'视频').replace(/^播放：/,'');
    ifr.setAttribute('loading','lazy');
    fig.classList.add('on'); b.replaceWith(ifr);
    return;
  }
  var exb=e.target.closest('.ex-play, .ex-reset'); if(!exb)return;
  var box=exb.closest('.explainer'); if(!box)return;
  playExplainer(box, exb.classList.contains('ex-reset')||exb.classList.contains('ex-play'));
});
function playExplainer(box, restart){
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cap=box.querySelector('.ex-cap');
  if(box.dataset.ex==='parallel'){
    var caps=(box.dataset.caps||'').split('|');
    var lis=[].slice.call(box.querySelectorAll('.ex-bars li'));
    lis.forEach(function(li){li.classList.remove('on')});
    box.classList.remove('done','playing');
    if(reduce){lis.forEach(function(li){li.classList.add('on')});box.classList.add('done');if(cap)cap.textContent=caps[caps.length-1]||'';return}
    box.classList.add('playing'); var i=0;
    if(box._timer)clearTimeout(box._timer);
    (function step(){
      if(i<lis.length){lis[i].classList.add('on'); if(cap)cap.textContent=caps[i]||''; i++; box._timer=setTimeout(step, 900);}
      else{box.classList.add('done');}
    })();
    return;
  }
  if(box.dataset.ex==='cities'){
    var lines=['属世之城先以荣华出现——七山、客商、权势。','巴比伦必倾倒：凡自我神化的文明都不能存到永远。','新耶路撒冷从天而降：不是地上圣殿重修，而是神的帐幕在人间。','终点是圣约公式的完成：神要与人同住。'];
    box.classList.remove('playing','done'); void box.offsetWidth;
    if(reduce){box.classList.add('done'); if(cap)cap.textContent=lines[lines.length-1];return}
    box.classList.add('playing'); var j=0;
    if(box._timer)clearTimeout(box._timer);
    (function step(){
      if(cap)cap.textContent=lines[Math.min(j,lines.length-1)];
      if(j<lines.length-1){j++; box._timer=setTimeout(step, 1400);} else box.classList.add('done');
    })();
  }
}

/* v7: Desktop '更多 ▾' dropdown */
(function(){
  var mb=$('#morebtn'), mm=$('#moremenu');
  if(!mb||!mm)return;
  mb.addEventListener('click',function(e){
    e.stopPropagation();
    var on=!mm.classList.contains('open');
    mm.classList.toggle('open',on);
    mb.setAttribute('aria-expanded',on?'true':'false');
  });
  document.addEventListener('click',function(e){
    if(!e.target.closest('.nav-more')){mm.classList.remove('open');mb.setAttribute('aria-expanded','false')}
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){mm.classList.remove('open');mb.setAttribute('aria-expanded','false')}
  });
})();

/* v7: Hash-navigation auto-opener for collapsible <details> (HC/BC/Dort/Full Chapter Text) */
(function(){
  function openTarget(hash){
    if(!hash||hash.length<2)return;
    var id=decodeURIComponent(hash.slice(1));
    var el=document.getElementById(id);
    if(!el)return;
    var cur=el;
    while(cur){
      if(cur.tagName==='DETAILS')cur.open=true;
      cur=cur.parentElement;
    }
    setTimeout(function(){el.scrollIntoView({behavior:'smooth',block:'start'})},40);
  }
  if(location.hash)openTarget(location.hash);
  addEventListener('hashchange',function(){openTarget(location.hash)});
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="#"]');
    if(!a||a.closest('.imap.blind')&&!a.classList.contains('rev'))return;
    var h=a.getAttribute('href');
    if(h&&h.length>1){openTarget(h)}
  });
})();

/* v7: Interactive SVG Mind Map (#mindmap) */
(function(){
  var wrap=$('#mindmap'); if(!wrap)return;
  function selSec(sid){
    $$('.mm-sec',wrap).forEach(function(g){g.classList.toggle('on',g.dataset.sec===sid)});
    $$('.mm-panel',wrap).forEach(function(p){p.classList.toggle('on',p.dataset.sec===sid)});
    $$('.mm-edge,.mm-subedge',wrap).forEach(function(l){l.classList.toggle('hi',l.dataset.sec===sid)});
  }
  $$('.mm-sec',wrap).forEach(function(g){
    g.addEventListener('click',function(){selSec(g.dataset.sec)});
    g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();selSec(g.dataset.sec)}});
  });
})();

/* v7: Glossary live filter (#glossq + .gf) */
(function(){
  var gq=$('#glossq'), grid=$('#glossgrid');
  if(!grid)return;
  var cat='all';
  function apply(){
    var q=(gq&&gq.value||'').trim().toLowerCase();
    $$('.gterm',grid).forEach(function(el){
      var okC=cat==='all'||el.dataset.gc===cat;
      var okQ=!q||el.textContent.toLowerCase().indexOf(q)>=0;
      el.classList.toggle('hid',!(okC&&okQ));
    });
  }
  if(gq)gq.addEventListener('input',apply);
  $$('.gf').forEach(function(b){b.addEventListener('click',function(){
    $$('.gf').forEach(function(x){x.classList.toggle('on',x===b)});
    cat=b.dataset.gc||'all';apply();
  })});
})();

/* v7: Lightweight Client-Side Full-Site Search */
(function(){
  var btn=$('#searchbtn'), box=$('#searchbox'), sq=$('#sq'), sx=$('#sx'), sres=$('#sres'), smeta=$('#smeta');
  if(!btn||!box||!sq)return;
  var IDX=null, loading=false;
  function escH(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function hi(txt,q){
    var e=escH(txt); if(!q)return e;
    var re=new RegExp('('+q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi');
    return e.replace(re,'<mark>$1</mark>');
  }
  function render(){
    var q=sq.value.trim();
    if(!q){smeta.textContent='输入关键词即时检索全站 14 页标题与正文';sres.innerHTML='';return}
    if(!IDX){smeta.textContent='正在加载索引…';return}
    var ql=q.toLowerCase(), hits=[];
    for(var i=0;i<IDX.length;i++){
      var it=IDX[i], score=0;
      var h=(it.h||'').toLowerCase(), s=(it.s||'').toLowerCase(), t=(it.t||'').toLowerCase();
      if(h.indexOf(ql)>=0)score+=10;
      if(t.indexOf(ql)>=0)score+=4;
      var pos=s.indexOf(ql);
      if(pos>=0)score+=2;
      if(score>0)hits.push({it:it,score:score,pos:pos});
    }
    hits.sort(function(a,b){return b.score-a.score});
    smeta.textContent='找到 '+hits.length+' 条结果'+(hits.length>30?'（显示前 30 条）':'');
    if(!hits.length){sres.innerHTML='<p class="s-empty">未找到与「'+escH(q)+'」匹配的内容，试试更短的关键词（如：羔羊、千禧年、老底嘉、海德堡）。</p>';return}
    sres.innerHTML=hits.slice(0,30).map(function(x){
      var it=x.it, href=it.p+(it.id?'#'+it.id:'');
      var snip=it.s||'';
      if(x.pos>40)snip='…'+snip.slice(x.pos-30,x.pos+110)+'…';
      else if(snip.length>140)snip=snip.slice(0,140)+'…';
      return '<a class="s-it" href="'+href+'"><span class="s-pg">'+escH(it.t)+'</span><b>'+hi(it.h,q)+'</b><p>'+hi(snip,q)+'</p></a>';
    }).join('');
  }
  function openS(){
    box.hidden=false; sq.focus(); sq.select();
    if(!IDX&&!loading){
      loading=true; smeta.textContent='正在加载全站索引…';
      fetch('assets/data/search.json').then(function(r){return r.json()}).then(function(d){IDX=d;loading=false;render()}).catch(function(){loading=false;smeta.textContent='索引加载失败'});
    }
  }
  function closeS(){box.hidden=true}
  btn.addEventListener('click',openS);
  if(sx)sx.addEventListener('click',closeS);
  box.addEventListener('click',function(e){if(e.target===box)closeS()});
  sq.addEventListener('input',render);
  sres.addEventListener('click',function(e){if(e.target.closest('.s-it'))closeS()});
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'&&!box.hidden){closeS();return}
    if(e.key==='/'&&!/INPUT|TEXTAREA/.test(e.target.tagName)){e.preventDefault();openS()}
  });
})();

})();
