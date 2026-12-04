"""The two pages that go with the Network's relay: track.html (one request's tracker) and account.html (sign in, then
every request sent under that email). Built from pages.html by build.py.

While data.RELAY_URL is empty there is no relay: both pages say that sign-in and tracking are not open yet, and show a
clearly labelled made-up example instead, so nobody is asked to type anything into a page that goes nowhere.
"""
import html

import data as D

TRACK_BODY = """<section id="loading"><p class="lede">Loading your request&hellip;</p></section>
<section id="oops" hidden>
  <h1 class="d">We can't find that request</h1>
  <p class="lede" id="oops-why">Check that the whole link from your email was opened. If you are signed in, your requests are on <a href="account.html">your account</a>.</p>
</section>
<section id="closed" hidden>
  <h1 class="d">Tracking is not open yet</h1>
  <p class="lede">When the Network opens, the link you receive after sending a request brings you here. <a href="track.html?preview">See a made-up example</a>.</p>
</section>
<section id="req" hidden>
  <p class="tag" id="sample" hidden>Made-up example. Nothing here is a real request.</p>
  <h1 class="d" id="hello"></h1>
  <p class="lede" id="what"></p>
  <div class="card" aria-live="polite">
    <p class="now"><b class="d" id="now"></b><span id="now-when"></span></p>
    <ol class="stops" id="stops"></ol>
  </div>
  <div class="card" id="quote-box" hidden><h2 class="d">Your quote</h2><p id="quote"></p></div>
  <div class="card" id="proofs-box" hidden><h2 class="d">For your review</h2><div id="proofs"></div><p class="err" id="proof-err" role="alert" hidden></p></div>
  <div class="card" id="steps-box" hidden><h2 class="d">Setting up</h2><ul class="list" id="steps"></ul></div>
  <div class="card"><h2 class="d">What has happened</h2><ul class="list" id="events"></ul></div>
  <p class="foot">This page is private to you: keep the link to yourself. <a href="account.html">Sign in</a> to see all your requests in one place.</p>
</section>"""

ACCOUNT_BODY = """<section id="closed" hidden>
  <h1 class="d">Your account is not open yet</h1>
  <p class="lede">When the Network opens, you sign in here with your email to follow every request you have sent. <a href="account.html?preview">See a made-up example</a>.</p>
</section>
<section id="signin" hidden>
  <h1 class="d">Sign in</h1>
  <p class="lede">Use the email you gave us. We send a six-digit code to it: no password to remember.</p>
  <form class="card" id="ask" novalidate>
    <div class="field"><label for="email">Email</label>
    <input class="inp" id="email" type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" maxlength="254"></div>
    <p class="err" id="ask-err" role="alert" hidden></p>
    <div class="row" style="margin-top:1rem"><button class="btn" id="ask-go" type="submit">Email me a code</button><span id="google"></span></div>
  </form>
  <form class="card" id="code-form" hidden novalidate>
    <p>We sent a code to <b id="to"></b>. It works once, for 10 minutes.</p>
    <div class="field" style="margin-top:.8rem"><label for="code">Six-digit code</label>
    <input class="inp" id="code" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="6" pattern="[0-9]{6}"></div>
    <p class="err" id="code-err" role="alert" hidden></p>
    <div class="row" style="margin-top:1rem"><button class="btn" id="code-go" type="submit">Sign in</button><button class="btn quiet" id="again" type="button">Use another email</button></div>
  </form>
</section>
<section id="mine" hidden>
  <p class="tag" id="sample" hidden>Made-up example. Nothing here is a real account.</p>
  <h1 class="d" id="hi"></h1>
  <p class="lede"><span id="who"></span> <button class="btn quiet" id="out" type="button">Sign out</button></p>
  <ul id="list"></ul>
  <p class="lede" id="none" hidden>Nothing has been sent under this email yet.</p>
</section>"""

COMMON = r"""
var app=document.getElementById('app'),RELAY=(app.getAttribute('data-relay')||'').replace(/\/$/,''),
    GOOGLE=app.getAttribute('data-google')||'',PREVIEW=/[?&]preview\b/.test(location.search);
function $(i){return document.getElementById(i);}
function show(id){['loading','oops','closed','req','signin','mine'].forEach(function(x){var e=$(x);if(e){e.hidden=x!==id;}});}
function when(iso){var d=new Date(iso);return isNaN(d)?'':d.toLocaleString('en-US',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});}
function el(tag,cls,text){var e=document.createElement(tag);if(cls){e.className=cls;}if(text!=null){e.textContent=text;}return e;}
var KIND={join:'Joining the Network',growing:'Growing',run:'Run'};
var SAMPLE={id:'IBN-SAMPLE',kind:'growing',created:'2026-12-01T15:00:00Z',first:'Rosa',business:"Rosa's Cleaning",status:'open',stage:4,
  stages:['Request received','Quote sent','First month billed','Setting up','Your review','Live'],
  quote:{text:'As we agreed on the call.'},
  steps:[{label:'Missed-call text set up',done:true},{label:'Booking page',done:false}],
  proofs:[{step:'s2',v:1,label:'Booking page',status:'waiting',latest:true,file:''}],delivery:[],
  events:[{at:'2026-12-01T15:00:00Z',text:'Request received'},{at:'2026-12-02T10:00:00Z',text:'Quote sent'},
          {at:'2026-12-02T16:00:00Z',text:'First month billed'},{at:'2026-12-03T11:00:00Z',text:'Done: Missed-call text set up'},
          {at:'2026-12-04T09:00:00Z',text:'Version 1 of Booking page is ready for your review'}]};
"""

TRACK_SCRIPT = COMMON + r"""
var q=new URLSearchParams(location.search),ID=q.get('c')||'',T=q.get('t')||'';
function draw(v,sample){
  show('req');$('sample').hidden=!sample;
  $('hello').textContent=v.status==='declined'?'Thank you, '+v.first:(v.status==='live'?'You are live, ':'Hello, ')+(v.status==='declined'?'':v.first);
  $('what').textContent=(KIND[v.kind]||'Your request')+(v.business?' for '+v.business:'')+'. Request '+v.id+'.';
  var last=v.events[v.events.length-1]||{};
  $('now').textContent=v.status==='declined'?'Not accepted':v.stages[v.stage];
  $('now-when').textContent=last.at?'Last update '+when(last.at):'';
  var ol=$('stops');ol.textContent='';ol.style.setProperty('--n',v.stages.length);
  v.stages.forEach(function(s,i){var li=el('li',i<v.stage||(i===v.stage&&v.status!=='open')?'done':(i===v.stage?'cur':''),s);
    if(i===v.stage){li.setAttribute('aria-current','step');}ol.appendChild(li);});
  $('quote-box').hidden=!v.quote;if(v.quote){$('quote').textContent=v.quote.text;}
  $('steps-box').hidden=!v.steps.length;var ul=$('steps');ul.textContent='';
  v.steps.forEach(function(s){ul.appendChild(el('li','step'+(s.done?' ok':''),s.label));});
  var box=$('proofs');box.textContent='';var open=v.proofs.filter(function(p){return p.latest;});
  $('proofs-box').hidden=!open.length;
  open.forEach(function(p){
    var d=el('div','proof');d.appendChild(el('b',null,p.label+', version '+p.v));
    if(p.file){var a=el('a','btn quiet','Open it');a.href=/^\//.test(p.file)?RELAY+p.file:p.file;a.rel='noopener';d.appendChild(a);}
    if(p.status==='waiting'){
      var note=el('textarea','inp');note.rows=3;note.setAttribute('aria-label','What should change (needed only to ask for changes)');
      var row=el('div','row'),yes=el('button','btn','Approve'),no=el('button','btn quiet','Ask for changes');yes.type=no.type='button';
      yes.onclick=function(){decide(p,'approve','',[yes,no]);};no.onclick=function(){decide(p,'change',note.value.trim(),[yes,no]);};
      row.appendChild(yes);row.appendChild(no);d.appendChild(note);d.appendChild(row);
    }else{d.appendChild(el('p','hint',p.status==='approved'?'You approved this version.':'You asked for changes. A new version will follow.'));}
    box.appendChild(d);});
  var ev=$('events');ev.textContent='';
  v.events.slice().reverse().forEach(function(e){var li=el('li');li.appendChild(el('span','when',when(e.at)));li.appendChild(document.createTextNode(e.text));ev.appendChild(li);});
}
function decide(p,kind,note,buttons){
  var err=$('proof-err');err.hidden=true;
  if(kind==='change'&&!note){err.textContent='Write what should change, then press Ask for changes.';err.hidden=false;return;}
  if(PREVIEW){err.textContent='This is a made-up example: nothing was sent.';err.hidden=false;return;}
  buttons.forEach(function(b){b.disabled=true;});
  fetch(RELAY+'/api/decide/'+encodeURIComponent(ID),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:T,step:p.step,v:p.v,kind:kind,note:note})})
    .then(function(r){return r.json();}).then(function(b){if(b&&b.ok){draw(b.view,false);}else{throw new Error(b&&b.error);}})
    .catch(function(x){err.textContent=(x&&x.message)||'That did not go through. Try again.';err.hidden=false;buttons.forEach(function(b){b.disabled=false;});});
}
if(PREVIEW){draw(SAMPLE,true);}
else if(!RELAY){show('closed');}
else if(!/^IBN-[A-Z0-9]{6}$/.test(ID)||!T){show('oops');}
else{fetch(RELAY+'/api/track/'+encodeURIComponent(ID)+'?t='+encodeURIComponent(T),{cache:'no-store'})
  .then(function(r){return r.json();}).then(function(b){if(b&&b.ok){draw(b.view,false);}else{show('oops');}})
  .catch(function(){$('oops-why').textContent='We could not reach the Network just now. Try again in a minute.';show('oops');});}
"""

ACCOUNT_SCRIPT = COMMON + r"""
var KEY='ibn-session';
function sess(){try{return JSON.parse(localStorage.getItem(KEY)||'null');}catch(e){return null;}}
function setSess(s){try{if(s){localStorage.setItem(KEY,JSON.stringify(s));}else{localStorage.removeItem(KEY);}}catch(e){}}
function api(path,opt){opt=opt||{};var h={'Content-Type':'application/json'},s=sess();if(s){h.Authorization='Bearer '+s.token;}
  return fetch(RELAY+path,{method:opt.method||'GET',headers:h,body:opt.body?JSON.stringify(opt.body):undefined,cache:'no-store'})
    .then(function(r){return r.json().then(function(b){return {status:r.status,b:b||{}};});});}
function list(email,name,cases,sample){
  show('mine');$('sample').hidden=!sample;$('hi').textContent=name?'Hello, '+name.split(' ')[0]:'Your requests';
  $('who').textContent='Signed in as '+email+'.';
  var ul=$('list');ul.textContent='';$('none').hidden=!!cases.length;
  cases.forEach(function(c){var li=el('li','card');li.appendChild(el('h2','d',(KIND[c.kind]||'Request')+(c.business?' for '+c.business:'')));
    li.appendChild(el('p',null,c.status==='declined'?'Not accepted':c.stages[c.stage]));
    li.appendChild(el('p','hint',c.last+' ('+when(c.lastAt)+')'));
    if(c.review){li.appendChild(el('p',null,'Something is waiting for your review.'));}
    var a=el('a','btn','Open the tracker');a.href=sample?'track.html?preview':c.track;li.appendChild(a);ul.appendChild(li);});
}
function load(){api('/api/me').then(function(r){if(r.status===200&&r.b.ok){list(r.b.email,r.b.name,r.b.cases,false);}else{setSess(null);show('signin');}})
  .catch(function(){show('signin');$('ask-err').textContent='We could not reach the Network just now. Try again in a minute.';$('ask-err').hidden=false;});}
function busy(b,on,label){b.disabled=on;b.textContent=on?'Sending…':label;}
$('ask').addEventListener('submit',function(e){e.preventDefault();var addr=$('email').value.trim(),err=$('ask-err'),b=$('ask-go');err.hidden=true;
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(addr)){err.textContent='Enter an email address, such as name@example.com.';err.hidden=false;return;}
  busy(b,true);api('/auth/email/start',{method:'POST',body:{email:addr}}).then(function(r){busy(b,false,'Email me a code');
    if(r.b.ok){$('to').textContent=addr.toLowerCase();$('ask').hidden=true;$('code-form').hidden=false;$('code').focus();}
    else{err.textContent=r.b.error||'That did not go through. Try again.';err.hidden=false;}})
  .catch(function(){busy(b,false,'Email me a code');err.textContent='We could not reach the Network just now.';err.hidden=false;});});
$('code-form').addEventListener('submit',function(e){e.preventDefault();var code=$('code').value.replace(/\D/g,''),err=$('code-err'),b=$('code-go');err.hidden=true;
  if(code.length!==6){err.textContent='Enter the six digits from the email.';err.hidden=false;return;}
  busy(b,true);api('/auth/email/verify',{method:'POST',body:{email:$('to').textContent,code:code}}).then(function(r){busy(b,false,'Sign in');
    if(r.b.ok){setSess({token:r.b.token});load();}else{err.textContent=r.b.error||'That code did not work.';err.hidden=false;}});});
$('again').addEventListener('click',function(){$('code-form').hidden=true;$('ask').hidden=false;$('email').focus();});
$('out').addEventListener('click',function(){if(PREVIEW){location.href='account.html';return;}api('/auth/logout',{method:'POST'}).then(function(){},function(){});setSess(null);show('signin');});
function google(){if(!GOOGLE){return;}var s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=true;
  s.onload=function(){try{window.google.accounts.id.initialize({client_id:GOOGLE,callback:function(resp){
    api('/auth/google',{method:'POST',body:{credential:resp.credential}}).then(function(r){if(r.b.ok){setSess({token:r.b.token});load();}
      else{$('ask-err').textContent=r.b.error||'Google sign-in did not go through.';$('ask-err').hidden=false;}});}});
    window.google.accounts.id.renderButton($('google'),{theme:'outline',size:'large',text:'signin_with'});}catch(x){}};document.head.appendChild(s);}
if(PREVIEW){list('rosa@example.com','Rosa Bell',[{kind:'growing',business:"Rosa's Cleaning",stage:4,status:'open',stages:SAMPLE.stages,
  last:'Version 1 of Booking page is ready for your review',lastAt:'2026-12-04T09:00:00Z',review:true,track:''},
  {kind:'join',business:"Rosa's Cleaning",stage:2,status:'accepted',stages:['Request received','Being reviewed','Welcome to the Network'],
  last:'Welcome to the Network. A partner will be in touch about next steps.',lastAt:'2026-11-28T14:00:00Z',review:false,track:''}],true);}
else if(!RELAY){show('closed');}
else if(sess()){load();google();}
else{show('signin');google();}
"""


def render(fonts, page):
    shell = (pathlib_read("pages.html"))
    body, script, title = {"track": (TRACK_BODY, TRACK_SCRIPT, "Your request"), "account": (ACCOUNT_BODY, ACCOUNT_SCRIPT, "Your account")}[page]
    out = shell
    for key, value in (("{{TITLE}}", title), ("{{FONTS}}", fonts), ("{{RELAY_URL}}", html.escape(D.RELAY_URL, quote=True)),
                       ("{{GOOGLE_CLIENT_ID}}", html.escape(getattr(D, "GOOGLE_CLIENT_ID", ""), quote=True)), ("{{PAGE}}", page),
                       ("{{BODY}}", body), ("{{SCRIPT}}", script)):
        assert key in out, key
        out = out.replace(key, value)
    assert "{{" not in out
    return out


def pathlib_read(name):
    import pathlib
    return (pathlib.Path(__file__).resolve().parent / name).read_text(encoding="utf-8")
