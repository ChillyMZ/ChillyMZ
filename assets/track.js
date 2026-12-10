// Visit analytics for the home site. Shares the cookie choice, visitor ID and visit (session) with the
// ratings site at /IMDb-website, so one person's path across both shows up as one visit in owner analytics.
// Detailed, per-visit data is sent only after Yes on the cookie banner. A cookie-free count (page or button,
// source, device; no ID) is sent for everyone. No ads, no third-party trackers.
(function(){
 var API='https://ysxaabrbngghbhfdfcqy.supabase.co/functions/v1/chillymz-analytics',VISITOR='chillymz.analytics.visitor',SESSION='chillymz.analytics.session';
 var body=document.body,view=body.getAttribute('data-view')||'site-home',book=body.getAttribute('data-ratings-book')||undefined,chap=parseInt(body.getAttribute('data-chapter-num')||'',10)||undefined;
 function cookie(k){return document.cookie.split('; ').indexOf(k)>=0}
 // Banner shows until the visitor answers the current notice (version 5); a Yes to version 4 still counts meanwhile.
 function choice(){if(!cookie('chillymz_metrics_version=5'))return null;return cookie('chillymz_metrics=allow')?'allow':cookie('chillymz_metrics=deny')?'deny':null}
 function allowed(){return cookie('chillymz_metrics=allow')&&(cookie('chillymz_metrics_version=4')||cookie('chillymz_metrics_version=5'))&&navigator.doNotTrack!=='1'&&!navigator.globalPrivacyControl}
 function uuid(){return crypto.randomUUID?crypto.randomUUID():'10000000-1000-4000-8000-100000000000'.replace(/[018]/g,function(c){return(c^crypto.getRandomValues(new Uint8Array(1))[0]&15>>c/4).toString(16)})}
 function ids(){var now=Date.now(),v,s;try{v=JSON.parse(localStorage.getItem(VISITOR)||'null');s=JSON.parse(sessionStorage.getItem(SESSION)||'null')}catch(e){}
  if(!v||v.expires<now){v={id:uuid(),expires:now+90*86400000};try{localStorage.setItem(VISITOR,JSON.stringify(v))}catch(e){}}
  if(!s||s.last<now-30*60000)s={id:uuid(),last:now};s.last=now;try{sessionStorage.setItem(SESSION,JSON.stringify(s))}catch(e){}return {visitor:v.id,session:s.id}}
 var TAGS={ig:'instagram',instagram:'instagram',tt:'tiktok',tiktok:'tiktok',th:'threads',threads:'threads',yt:'youtube',youtube:'youtube',fb:'facebook',facebook:'facebook'};
 function source(){try{var kept=sessionStorage.getItem('chillymz.source');if(kept)return kept;var tag=(new URLSearchParams(location.search).get('src')||'').toLowerCase(),ua=navigator.userAgent,f=TAGS[tag]||(/Barcelona/.test(ua)?'threads':/Instagram/.test(ua)?'instagram':/musical_ly|BytedanceWebview|TikTok/i.test(ua)?'tiktok':/FBAN|FBAV/.test(ua)?'facebook':'');if(f){sessionStorage.setItem('chillymz.source',f);return f}}catch(e){}
  try{if(document.referrer){var h=new URL(document.referrer).hostname;return h===location.hostname?'internal':(/instagram|facebook|tiktok|youtube|google|bing|duckduckgo/.exec(h)||['external'])[0]}}catch(e){}return 'direct'}
 // Carry the social source onto links to the ratings site. In-app browsers (TikTok especially) can lose
 // storage between pages, which made those visitors look like new "direct" visitors there.
 try{var tagOf={instagram:'ig',tiktok:'tt',threads:'th',youtube:'yt',facebook:'fb'}[source()];if(tagOf)document.querySelectorAll('a[href*="/IMDb-website/"]').forEach(function(a){try{var u=new URL(a.href);if(!u.searchParams.get('src')){u.searchParams.set('src',tagOf);a.href=u.toString()}}catch(e){}})}catch(e){}
 var started=document.visibilityState==='visible'?performance.now():0;
 function visible(){var now=performance.now(),ms=started?Math.round(now-started):0;started=document.visibilityState==='visible'?now:0;return Math.max(0,Math.min(120000,ms))}
 function send(event,code){if(!allowed())return;try{var p=ids();p.id=uuid();p.event=event;p.view=view;if(book)p.book=book;if(chap)p.chapter=chap;if(code)p.code=String(code).slice(0,50);p.consent=2;p.durationMs=visible();p.device=matchMedia('(max-width:800px)').matches?'mobile':'desktop';p.source=source();var nav=performance.getEntriesByType('navigation')[0];p.loadMs=nav&&nav.loadEventEnd>0?Math.min(60000,Math.round(nav.loadEventEnd/100)*100):null;
  fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p),keepalive:true}).catch(function(){})}catch(e){}}
 // Cookie-free count for everyone: page or button, source and device only. No ID, nothing stored.
 function count(kind,code){if(navigator.doNotTrack==='1'||navigator.globalPrivacyControl)return;try{var p={event:'count',site:'home',kind:kind,view:view,source:source(),device:matchMedia('(max-width:800px)').matches?'mobile':'desktop'};if(code)p.code=String(code).slice(0,50);if(chap)p.chapter=chap;fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p),keepalive:true}).catch(function(){})}catch(e){}}
 count('view');
 // Clicks on anything marked data-track
 document.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('[data-track]');if(t){count('click',t.getAttribute('data-track'));send('click',t.getAttribute('data-track'))}},true);
 document.addEventListener('submit',function(e){var t=e.target.closest('[data-track]');if(t){count('click',t.getAttribute('data-track'));send('click',t.getAttribute('data-track'))}},true);
 // Scroll depth (once per mark) and finishing a chapter
 var marks=[25,50,75,100],hit={},done=false;
 addEventListener('scroll',function(){var h=document.documentElement,max=h.scrollHeight-h.clientHeight,pct=max>0?h.scrollTop/max*100:100;
  if(view==='site-chapter'){if(!done&&pct>92){done=true;send('chapter_finished')}return}
  marks.forEach(function(m){if(pct>=m-2&&!hit[m]){hit[m]=1;send('scroll_depth',m)}})},{passive:true});
 document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden')send('heartbeat');else started=performance.now()});
 addEventListener('pagehide',function(){send('exit')});
 setInterval(function(){if(document.visibilityState==='visible')send('heartbeat')},30000);
 // Cookie banner, same choice as the ratings site
 var startedOnce=false;function start(){startedOnce=true;started=performance.now();send('view')}
 if(allowed())start();
 if(choice())return;
 var box=document.createElement('section');box.className='consent';box.setAttribute('role','dialog');box.setAttribute('aria-label','Cookie preferences');
 var MAIN='<h2>We value your privacy</h2><p>We use cookies to enhance your experience and improve our services.</p><button type="button" class="cc-primary" data-c="allow">Accept All Cookies</button><div class="cc-links"><button type="button" data-v="settings">Cookie settings</button></div>';
 var SETTINGS='<h2>Cookie settings</h2><div class="cc-row"><div><b>Essential</b><span>Your cookie choice. Always on.</span></div><span class="cc-always">Always on</span></div><label class="cc-row"><div><b>Analytics</b><span>Return visits, which pages and buttons are used, how far people read. Never used for ads.</span></div><input type="checkbox" role="switch" id="cc-analytics"></label><button type="button" class="cc-primary" data-c="save">Save choices</button><button type="button" class="cc-secondary" data-c="deny">Reject all</button><div class="cc-links"><button type="button" data-v="main">Back</button><a href="https://chillymz.github.io/IMDb-website/cookies/">Cookie details</a></div>';
 box.innerHTML=MAIN;
 box.addEventListener('click',function(e){var t=e.target;if(!t.getAttribute)return;var vw=t.getAttribute('data-v');if(vw){box.innerHTML=vw==='settings'?SETTINGS:MAIN;return}var v=t.getAttribute('data-c');if(!v)return;if(v==='save'){var sw=box.querySelector('#cc-analytics');v=sw&&sw.checked?'allow':'deny'}var dnt=navigator.doNotTrack==='1'||navigator.globalPrivacyControl;if(dnt)v='deny';var sec=location.protocol==='https:'?'; Secure':'';
  document.cookie='chillymz_metrics='+v+'; Path=/; Max-Age=15552000; SameSite=Lax'+sec;document.cookie='chillymz_metrics_version=5; Path=/; Max-Age=15552000; SameSite=Lax'+sec;box.remove();if(v==='allow'){if(!startedOnce)start()}else{try{localStorage.removeItem(VISITOR);sessionStorage.removeItem(SESSION)}catch(e){}}});
 document.body.appendChild(box);
})();
