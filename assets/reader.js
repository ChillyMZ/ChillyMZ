// Remembers night mode, text size and the last chapter read, in this browser only.
(function(){
 var root=document.documentElement,body=document.body;
 function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
 function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
 if(get('cmz-night')==='1')body.classList.add('night');
 var fs=parseInt(get('cmz-fs')||'21',10);root.style.setProperty('--fs',fs+'px');
 document.querySelectorAll('[data-night]').forEach(function(b){b.addEventListener('click',function(){var on=!body.classList.contains('night');body.classList.toggle('night',on);set('cmz-night',on?'1':'0');b.setAttribute('aria-pressed',on)})});
 document.querySelectorAll('[data-size]').forEach(function(b){b.addEventListener('click',function(){fs=Math.max(16,Math.min(28,fs+parseInt(b.getAttribute('data-size'),10)));root.style.setProperty('--fs',fs+'px');set('cmz-fs',fs)})});
 var here=body.getAttribute('data-chapter');
 if(here){
  set('cmz-last',here);var read=JSON.parse(get('cmz-read')||'[]');
  var bar=document.querySelector('.progress');
  function onScroll(){var h=document.documentElement,max=h.scrollHeight-h.clientHeight,p=max>0?h.scrollTop/max:1;if(bar)bar.style.width=(p*100)+'%';if(p>.92&&read.indexOf(here)<0){read.push(here);set('cmz-read',JSON.stringify(read))}}
  addEventListener('scroll',onScroll,{passive:true});onScroll();
  addEventListener('keydown',function(e){if(e.target.closest('input,textarea'))return;var a=e.key==='ArrowRight'?document.querySelector('[rel=next]'):e.key==='ArrowLeft'?document.querySelector('[rel=prev]'):null;if(a)location.href=a.href});
 }else{
  var last=get('cmz-last'),c=document.querySelector('.continue');
  if(last&&c){var link=c.querySelector('a');link.href=last+'/';link.textContent='Continue reading · '+(last==='epilogue'?'Epilogue':'Chapter '+last)+' →';c.classList.add('on')}
  var done=JSON.parse(get('cmz-read')||'[]');document.querySelectorAll('.toc li a').forEach(function(a){if(done.indexOf(a.getAttribute('data-id'))>=0)a.classList.add('done')});
 }
})();
