// Remembers night mode, text size and the last chapter read (per book), in this browser only.
(function(){
 var root=document.documentElement,body=document.body,book=body.getAttribute('data-book')||'book';
 function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
 function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
 var night=get('cmz-night')==='1';if(night&&body.classList.contains('reader'))body.classList.add('night');
 document.querySelectorAll('[data-night]').forEach(function(b){b.setAttribute('aria-pressed',night);b.addEventListener('click',function(){night=!body.classList.contains('night');body.classList.toggle('night',night);set('cmz-night',night?'1':'0');b.setAttribute('aria-pressed',night)})});
 var fs=parseInt(get('cmz-fs')||'21',10);root.style.setProperty('--fs',fs+'px');
 document.querySelectorAll('[data-size]').forEach(function(b){b.addEventListener('click',function(){fs=Math.max(16,Math.min(28,fs+parseInt(b.getAttribute('data-size'),10)));root.style.setProperty('--fs',fs+'px');set('cmz-fs',fs)})});
 var here=body.getAttribute('data-chapter'),readKey='cmz-read-'+book,lastKey='cmz-last-'+book,read=JSON.parse(get(readKey)||'[]');
 if(here){
  set(lastKey,here);var bar=document.querySelector('.progress');
  function onScroll(){var h=document.documentElement,max=h.scrollHeight-h.clientHeight,p=max>0?h.scrollTop/max:1;if(bar)bar.style.width=(p*100)+'%';if(p>.92&&read.indexOf(here)<0){read.push(here);set(readKey,JSON.stringify(read))}}
  addEventListener('scroll',onScroll,{passive:true});onScroll();
  addEventListener('keydown',function(e){if(e.target.closest&&e.target.closest('input,textarea'))return;var a=e.key==='ArrowRight'?document.querySelector('[rel=next]'):e.key==='ArrowLeft'?document.querySelector('[rel=prev]'):null;if(a)location.href=a.href});
 }else{
  var last=get(lastKey),c=document.querySelector('.continue');
  if(last&&c){c.href=last+'/';c.textContent='Continue · '+(last==='epilogue'?'Epilogue':'Chapter '+last);c.classList.add('on')}
  document.querySelectorAll('.chapters li a').forEach(function(a){if(read.indexOf(a.getAttribute('data-id'))>=0)a.classList.add('done')});
 }
})();
