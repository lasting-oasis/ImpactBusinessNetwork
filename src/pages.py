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
  <div id="net" hidden>
    <h2 class="d net-h">Your place in the network</h2>
    <form class="card" id="prof" novalidate>
      <h2 class="d">Your directory profile</h2>
      <p class="hint" id="prof-state"></p>
      <div class="grid2">
        <div class="field"><label for="p-name">Your name</label><input class="inp" id="p-name" maxlength="80" autocomplete="name"></div>
        <div class="field"><label for="p-biz">Business name</label><input class="inp" id="p-biz" maxlength="120" autocomplete="organization"></div>
        <div class="field"><label for="p-trade">Trade</label><input class="inp" id="p-trade" maxlength="60"></div>
        <div class="field"><label for="p-area">Town or area you serve</label><input class="inp" id="p-area" maxlength="80"></div>
        <div class="field"><label for="p-phone">Phone <span class="hint">(optional)</span></label><input class="inp" id="p-phone" type="tel" maxlength="40" autocomplete="tel"></div>
        <div class="field"><label for="p-site">Website <span class="hint">(optional, https://)</span></label><input class="inp" id="p-site" type="url" maxlength="200"></div>
      </div>
      <div class="field" style="margin-top:.8rem"><label for="p-about">What you do, in a sentence or two</label><textarea class="inp" id="p-about" rows="3" maxlength="500"></textarea></div>
      <div class="checks">
        <label><input type="checkbox" id="p-se"> Show my email in the directory</label>
        <label><input type="checkbox" id="p-sp"> Show my phone number in the directory</label>
        <label><input type="checkbox" id="p-listed"> List my business in the public directory</label>
        <label><input type="checkbox" id="p-ok"> I agree that these details are shown publicly in the directory. I can take them down here at any time.</label>
      </div>
      <p class="err" id="prof-err" role="alert" hidden></p>
      <div class="row" style="margin-top:1rem"><button class="btn" id="prof-go" type="submit">Save my profile</button><a class="btn quiet" href="directory.html">See the directory</a></div>
    </form>
    <div class="card" id="got-box">
      <h2 class="d">Sent to you</h2>
      <p class="hint" id="got-none">Nothing yet. Customers and members reach you from your directory listing.</p>
      <ul class="list" id="got"></ul>
      <p class="err" id="got-err" role="alert" hidden></p>
    </div>
    <div class="card" id="share-box" hidden>
      <h2 class="d">Your link and your code</h2>
      <p>Share your link anywhere: a text, your social pages, a flyer. A customer who opens it lands on your listing, and anything they send you through it is marked as from your link.</p>
      <div class="row share"><input class="inp" id="my-link" readonly aria-label="Your personal link"><button class="btn" id="copy-link" type="button">Copy link</button></div>
      <p style="margin-top:1rem">Your code is <b class="code d" id="my-code"></b>. Put it on cards, flyers and your truck. When a customer tells you the code, log them here so it counts.</p>
      <form id="code-log" class="grid2" novalidate style="margin-top:.8rem">
        <div class="field"><label for="c-name">Customer's name</label><input class="inp" id="c-name" maxlength="80"></div>
        <div class="field"><label for="c-contact">Their email or phone <span class="hint">(optional)</span></label><input class="inp" id="c-contact" maxlength="254"></div>
        <div class="field" style="grid-column:1/-1"><label for="c-job">The job <span class="hint">(optional)</span></label><input class="inp" id="c-job" maxlength="1000"></div>
        <p class="err" id="c-err" role="alert" hidden style="grid-column:1/-1"></p>
        <div class="row" style="grid-column:1/-1"><button class="btn" id="c-go" type="submit">Log a customer who gave my code</button><span class="hint" id="c-done" role="status"></span></div>
      </form>
    </div>
    <div class="card" id="sent-box" hidden>
      <h2 class="d">Sent by you</h2>
      <ul class="list" id="sent"></ul>
    </div>
    <div class="card" id="stmt-box">
      <h2 class="d">Your statement</h2>
      <div class="row"><label for="month">Month</label><input class="inp month" id="month" type="month"></div>
      <ul class="tally" id="tally"></ul>
      <p class="hint" id="by-source"></p>
      <p class="hint">A confirmed lead is a customer the network sent you who you confirmed got in touch: from the directory, from your link, or one you logged who gave your code. Nothing is counted in money. Every line below is one record, by its number.</p>
      <ul class="list" id="lines"></ul>
    </div>
  </div>
</section>"""

DIRECTORY_BODY = """<section>
  <h1 class="d">Member directory</h1>
  <p class="lede">Businesses in the Impact Business Network. Every listing was asked for by its owner and checked by a partner. <a href="account.html">List your business</a>.</p>
  <div class="field search"><label for="q">Search by trade, town or name</label><input class="inp" id="q" type="search" autocomplete="off"></div>
  <form class="row codefind" id="codefind" novalidate><div class="field"><label for="code">Have a member's code?</label><input class="inp" id="code" maxlength="12" autocapitalize="characters" autocomplete="off"></div><button class="btn quiet" type="submit">Find them</button></form>
  <p class="lede" id="d-msg" role="status"></p>
  <ul class="dir" id="dir"></ul>
</section>"""

COMMON = r"""
var app=document.getElementById('app'),RELAY=(app.getAttribute('data-relay')||'').replace(/\/$/,''),
    GOOGLE=app.getAttribute('data-google')||'',PREVIEW=/[?&]preview\b/.test(location.search);
function $(i){return document.getElementById(i);}
function show(id){['loading','oops','closed','req','signin','mine'].forEach(function(x){var e=$(x);if(e){e.hidden=x!==id;}});}
function when(iso){var d=new Date(iso);return isNaN(d)?'':d.toLocaleString('en-US',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});}
var L10N={};function TL(s){if(!s||!L10N.exact){return s;}if(L10N.exact[s]){return L10N.exact[s];}for(var i=0;i<L10N.patterns.length;i++){var p=L10N.patterns[i],m=new RegExp(p[0]).exec(s);if(m){return p[1].replace(/\{(\d)\}/g,function(_,n){return m[+n];});}}return s;}
function el(tag,cls,text){var e=document.createElement(tag);if(cls){e.className=cls;}if(text!=null){e.textContent=text;}return e;}
var KIND={join:'Joining the Network',growing:'Growing',run:'Run'};
var KEY='ibn-session';
function sess(){try{return JSON.parse(localStorage.getItem(KEY)||'null');}catch(e){return null;}}
function setSess(s){try{if(s){localStorage.setItem(KEY,JSON.stringify(s));}else{localStorage.removeItem(KEY);}}catch(e){}}
function api(path,opt){opt=opt||{};var h={'Content-Type':'application/json'},s=sess();if(s){h.Authorization='Bearer '+s.token;}
  return fetch(RELAY+path,{method:opt.method||'GET',headers:h,body:opt.body?JSON.stringify(opt.body):undefined,cache:'no-store'})
    .then(function(r){return r.json().then(function(b){return {status:r.status,b:b||{}};});});}
function day(iso){var d=new Date(iso);return isNaN(d)?'':d.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});}
var STATUS={waiting:'Waiting for your answer',confirmed:'Confirmed',declined:'Not a lead'};
var SOURCE={directory:'from the directory',link:'from your link',code:'gave your code'};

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
  $('now').textContent=v.status==='declined'?'Not accepted':TL(v.stages[v.stage]);
  $('now-when').textContent=last.at?'Last update '+when(last.at):'';
  var ol=$('stops');ol.textContent='';ol.style.setProperty('--n',v.stages.length);
  v.stages.forEach(function(s,i){var li=el('li',i<v.stage||(i===v.stage&&v.status!=='open')?'done':(i===v.stage?'cur':''),TL(s));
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
  v.events.slice().reverse().forEach(function(e){var li=el('li');li.appendChild(el('span','when',when(e.at)));li.appendChild(document.createTextNode(TL(e.text)));ev.appendChild(li);});
}
function decide(p,kind,note,buttons){
  var err=$('proof-err');err.hidden=true;
  if(kind==='change'&&!note){err.textContent='Write what should change, then press Ask for changes.';err.hidden=false;return;}
  if(PREVIEW){err.textContent='This is a made-up example: nothing was sent.';err.hidden=false;return;}
  buttons.forEach(function(b){b.disabled=true;});
  fetch(RELAY+'/api/decide/'+encodeURIComponent(ID),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:T,step:p.step,v:p.v,kind:kind,note:note})})
    .then(function(r){return r.json();}).then(function(b){if(b&&b.ok){draw(b.view,false);}else{throw new Error(b&&b.error);}})
    .catch(function(x){err.textContent=TL(x&&x.message)||'That did not go through. Try again.';err.hidden=false;buttons.forEach(function(b){b.disabled=false;});});
}
if(PREVIEW){draw(SAMPLE,true);}
else if(!RELAY){show('closed');}
else if(!/^IBN-[A-Z0-9]{6}$/.test(ID)||!T){show('oops');}
else{fetch(RELAY+'/api/track/'+encodeURIComponent(ID)+'?t='+encodeURIComponent(T),{cache:'no-store'})
  .then(function(r){return r.json();}).then(function(b){if(b&&b.ok){draw(b.view,false);}else{show('oops');}})
  .catch(function(){$('oops-why').textContent='We could not reach the Network just now. Try again in a minute.';show('oops');});}
"""

ACCOUNT_SCRIPT = COMMON + r"""
function list(email,name,cases,sample){
  show('mine');$('sample').hidden=!sample;$('hi').textContent=name?'Hello, '+name.split(' ')[0]:'Your requests';
  $('who').textContent='Signed in as '+email+'.';
  var ul=$('list');ul.textContent='';$('none').hidden=!!cases.length;
  cases.forEach(function(c){var li=el('li','card');li.appendChild(el('h2','d',(KIND[c.kind]||'Request')+(c.business?' for '+c.business:'')));
    li.appendChild(el('p',null,c.status==='declined'?'Not accepted':TL(c.stages[c.stage])));
    li.appendChild(el('p','hint',TL(c.last)+' ('+when(c.lastAt)+')'));
    if(c.review){li.appendChild(el('p',null,'Something is waiting for your review.'));}
    var a=el('a','btn','Open the tracker');a.href=sample?'track.html?preview':c.track;li.appendChild(a);ul.appendChild(li);});
}
function load(){api('/api/me').then(function(r){if(r.status===200&&r.b.ok){list(r.b.email,r.b.name,r.b.cases,false);loadNet();}else{setSess(null);show('signin');}})
  .catch(function(){show('signin');$('ask-err').textContent='We could not reach the Network just now. Try again in a minute.';$('ask-err').hidden=false;});}
function busy(b,on,label){b.disabled=on;b.textContent=on?'Sending…':label;}
$('ask').addEventListener('submit',function(e){e.preventDefault();var addr=$('email').value.trim(),err=$('ask-err'),b=$('ask-go');err.hidden=true;
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(addr)){err.textContent='Enter an email address, such as name@example.com.';err.hidden=false;return;}
  busy(b,true);api('/auth/email/start',{method:'POST',body:{email:addr}}).then(function(r){busy(b,false,'Email me a code');
    if(r.b.ok){$('to').textContent=addr.toLowerCase();$('ask').hidden=true;$('code-form').hidden=false;$('code').focus();}
    else{err.textContent=TL(r.b.error)||'That did not go through. Try again.';err.hidden=false;}})
  .catch(function(){busy(b,false,'Email me a code');err.textContent='We could not reach the Network just now.';err.hidden=false;});});
$('code-form').addEventListener('submit',function(e){e.preventDefault();var code=$('code').value.replace(/\D/g,''),err=$('code-err'),b=$('code-go');err.hidden=true;
  if(code.length!==6){err.textContent='Enter the six digits from the email.';err.hidden=false;return;}
  busy(b,true);api('/auth/email/verify',{method:'POST',body:{email:$('to').textContent,code:code}}).then(function(r){busy(b,false,'Sign in');
    if(r.b.ok){setSess({token:r.b.token});load();}else{err.textContent=TL(r.b.error)||'That code did not work.';err.hidden=false;}});});

function fillProfile(m){
  var f={'p-name':'name','p-biz':'business','p-trade':'trade','p-area':'area','p-phone':'phone','p-site':'site','p-about':'about'};
  Object.keys(f).forEach(function(k){$(k).value=(m&&m[f[k]])||'';});
  $('p-se').checked=!!(m&&m.showEmail);$('p-sp').checked=!!(m&&m.showPhone);$('p-listed').checked=!!(m&&m.listed);$('p-ok').checked=!!(m&&m.listed);
  $('prof-state').textContent=!m?'You have no profile yet. Fill this in to join the directory.':
    (m.status==='hidden'?'A partner has taken your listing down. Ask us if you think that is a mistake.':
    (m.status==='pending'?(m.live?'Your changes are waiting for a partner to check them. Your earlier listing still shows.':'Waiting for a partner to check it.'):
    (m.listed?'Listed in the directory.':'Saved. Not listed in the directory.')))+(m?' Member number '+m.id+'.':'');
}
function drawNet(b){
  $('net').hidden=false;fillProfile(b.member);
  var m=b.member;$('share-box').hidden=!m;
  if(m){$('my-link').value=new URL(m.link,location.href).href;$('my-code').textContent=m.code;
    $('my-link').title=m.status==='approved'&&m.listed?'':'Your link works once a partner has approved your listing.';}
  var got=$('got');got.textContent='';$('got-none').hidden=!!b.received.length;
  b.received.forEach(function(r){var li=el('li');
    li.appendChild(el('b',null,(r.kind==='teamup'?'Team-up from ':'Customer: ')+r.from));
    li.appendChild(el('span','when',day(r.at)+' · '+r.id+' · '+(r.kind==='customer'&&SOURCE[r.source]?SOURCE[r.source]+' · ':'')+STATUS[r.status]));
    li.appendChild(el('p',null,r.job||''));if(r.contact){li.appendChild(el('p',null,'Reach them: '+r.contact));}
    if(r.status==='waiting'){var row=el('div','row'),y=el('button','btn',r.kind==='teamup'?'We talked':'They got in touch'),n=el('button','btn quiet','Not a lead');
      y.type=n.type='button';y.onclick=function(){answer(r.id,'confirmed');};n.onclick=function(){answer(r.id,'declined');};row.appendChild(y);row.appendChild(n);li.appendChild(row);}
    got.appendChild(li);});
  var sent=$('sent');sent.textContent='';$('sent-box').hidden=!b.sent.length;
  b.sent.forEach(function(r){var li=el('li');li.appendChild(el('b',null,(r.kind==='teamup'?'Team-up with ':'Referral to ')+r.to));
    li.appendChild(el('span','when',day(r.at)+' · '+r.id+' · '+STATUS[r.status]));sent.appendChild(li);});
  var st=b.statement;$('stmt-box').hidden=!st;if(!st){return;}
  $('month').value=st.month;var t=$('tally');t.textContent='';
  [['leads','Confirmed leads'],['waiting','Waiting for your answer'],['declined','Not leads'],['teamups','Team-up offers'],['sent','Sent by you']].forEach(function(x){
    var li=el('li');li.appendChild(el('b','d',String(st.counts[x[0]])));li.appendChild(el('span',null,x[1]));t.appendChild(li);});
  var src=st.counts.sources||{};$('by-source').textContent='Confirmed leads by how they came: '+(src.directory||0)+' from the directory, '+(src.link||0)+' from your link, '+(src.code||0)+' gave your code.';
  var ul=$('lines');ul.textContent='';
  if(!st.lines.length){ul.appendChild(el('li','hint','Nothing was sent to you this month.'));}
  st.lines.forEach(function(x){var li=el('li');li.appendChild(el('b',null,x.id+' · '+(x.kind==='teamup'?'Team-up':'Customer')+' from '+x.from));
    li.appendChild(el('span','when',(x.source==='code'?'Logged ':'Sent ')+day(x.at)+(x.answered&&x.source!=='code'?' · answered '+day(x.answered):'')+(SOURCE[x.source]?' · '+SOURCE[x.source]:'')+' · '+STATUS[x.status]));ul.appendChild(li);});
}
function loadNet(month){api('/api/network'+(month?'?month='+encodeURIComponent(month):'')).then(function(r){if(r.b.ok){drawNet(r.b);}}).catch(function(){});}
function answer(id,a){if(PREVIEW){$('got-err').textContent='This is a made-up example: nothing was sent.';$('got-err').hidden=false;return;}
  api('/api/referral/'+encodeURIComponent(id),{method:'POST',body:{answer:a}}).then(function(r){if(r.b.ok){loadNet($('month').value);}
    else{$('got-err').textContent=TL(r.b.error)||'That did not go through.';$('got-err').hidden=false;}});}
$('copy-link').addEventListener('click',function(){var i=$('my-link');i.select();
  (navigator.clipboard?navigator.clipboard.writeText(i.value):Promise.reject()).then(function(){$('copy-link').textContent='Copied';},function(){document.execCommand('copy');$('copy-link').textContent='Copied';});});
$('code-log').addEventListener('submit',function(e){e.preventDefault();var err=$('c-err'),b=$('c-go');err.hidden=true;$('c-done').textContent='';
  var body={name:$('c-name').value.trim(),contact:$('c-contact').value.trim(),job:$('c-job').value.trim()};
  if(!body.name){err.textContent="Add the customer's name.";err.hidden=false;return;}
  if(PREVIEW){err.textContent='This is a made-up example: nothing was saved.';err.hidden=false;return;}
  b.disabled=true;api('/api/code',{method:'POST',body:body}).then(function(r){b.disabled=false;
    if(r.b.ok){['c-name','c-contact','c-job'].forEach(function(k){$(k).value='';});$('c-done').textContent='Logged as '+r.b.id+'.';loadNet($('month').value);}
    else{err.textContent=TL(r.b.error)||'That did not save.';err.hidden=false;}}).catch(function(){b.disabled=false;err.textContent='We could not reach the Network just now.';err.hidden=false;});});
$('month').addEventListener('change',function(){if(!PREVIEW){loadNet(this.value);}});
$('p-listed').addEventListener('change',function(){if(!this.checked){$('p-ok').checked=false;}});
$('prof').addEventListener('submit',function(e){e.preventDefault();var err=$('prof-err'),b=$('prof-go');err.hidden=true;
  var body={name:$('p-name').value.trim(),business:$('p-biz').value.trim(),trade:$('p-trade').value.trim(),area:$('p-area').value.trim(),
    phone:$('p-phone').value.trim(),site:$('p-site').value.trim(),about:$('p-about').value.trim(),showEmail:$('p-se').checked,
    showPhone:$('p-sp').checked,listed:$('p-listed').checked,consent:$('p-ok').checked};
  if(!body.name||!body.business){err.textContent='Add your name and your business name.';err.hidden=false;return;}
  if(body.listed&&!body.consent){err.textContent='Tick the box to agree to your details being shown in the directory.';err.hidden=false;return;}
  if(PREVIEW){err.textContent='This is a made-up example: nothing was saved.';err.hidden=false;return;}
  busy(b,true);api('/api/profile',{method:'POST',body:body}).then(function(r){busy(b,false,'Save my profile');
    if(r.b.ok){fillProfile(r.b.member);loadNet($('month').value);}else{err.textContent=TL(r.b.error)||'That did not save. Try again.';err.hidden=false;}})
  .catch(function(){busy(b,false,'Save my profile');err.textContent='We could not reach the Network just now.';err.hidden=false;});});
$('again').addEventListener('click',function(){$('code-form').hidden=true;$('ask').hidden=false;$('email').focus();});
$('out').addEventListener('click',function(){if(PREVIEW){location.href='account.html';return;}api('/auth/logout',{method:'POST'}).then(function(){},function(){});setSess(null);show('signin');});
function google(){if(!GOOGLE){return;}var s=document.createElement('script');s.src='https://accounts.google.com/gsi/client';s.async=true;
  s.onload=function(){try{window.google.accounts.id.initialize({client_id:GOOGLE,callback:function(resp){
    api('/auth/google',{method:'POST',body:{credential:resp.credential}}).then(function(r){if(r.b.ok){setSess({token:r.b.token});load();}
      else{$('ask-err').textContent=TL(r.b.error)||'Google sign-in did not go through.';$('ask-err').hidden=false;}});}});
    window.google.accounts.id.renderButton($('google'),{theme:'outline',size:'large',text:'signin_with'});}catch(x){}};document.head.appendChild(s);}
if(PREVIEW){list('rosa@example.com','Rosa Bell',[{kind:'growing',business:"Rosa's Cleaning",stage:4,status:'open',stages:SAMPLE.stages,
  last:'Version 1 of Booking page is ready for your review',lastAt:'2026-12-04T09:00:00Z',review:true,track:''},
  {kind:'join',business:"Rosa's Cleaning",stage:2,status:'accepted',stages:['Request received','Being reviewed','Welcome to the Network'],
  last:'Welcome to the Network. A partner will be in touch about next steps.',lastAt:'2026-11-28T14:00:00Z',review:false,track:''}],true);
  drawNet({member:{id:'M-SAMPLE',name:'Rosa Bell',business:"Rosa's Cleaning",trade:'Cleaning',area:'Example Town',about:'Homes and small offices.',
    phone:'555-555-0101',site:'',showEmail:true,showPhone:false,listed:true,status:'approved',live:true,code:'IBNSAMPLE',link:'directory.html?m=M-SAMPLE'},
    received:[{id:'R-SAMPLE',kind:'customer',at:'2026-12-03T15:00:00Z',from:'Pat Example',contact:'pat@example.com',job:'Move-out clean',status:'waiting',answered:''}],
    sent:[],statement:{month:'2026-12',counts:{leads:1,waiting:1,declined:0,teamups:0,sent:0,sources:{directory:1,link:0,code:0}},
    lines:[{id:'R-SAMPLE',at:'2026-12-03T15:00:00Z',kind:'customer',from:'Pat Example',status:'waiting',answered:''},
           {id:'R-SAMPL2',at:'2026-12-01T10:00:00Z',kind:'customer',from:'Sam Example',status:'confirmed',answered:'2026-12-02T09:00:00Z'}]}});}
else if(!RELAY){show('closed');}
else if(sess()){load();google();}
else{show('signin');google();}
"""

DIRECTORY_SCRIPT = COMMON + r"""
var ALL=[],ME=null,ONLY='',SRC='directory',PAR=new URLSearchParams(location.search);
if(/^M-[A-Z0-9]{6}$/.test(PAR.get('m')||'')){ONLY=PAR.get('m');SRC='link';}
function referForm(m,kind){
  var f=el('form','refer');f.noValidate=true;
  var teamup=kind==='teamup';
  f.appendChild(el('p','hint',teamup?'Suggest a job or idea to work on together. They see your business name and email.':
    'Tell '+m.business+' about a job. We pass your name and contact to them only, so they can get in touch.'));
  var fields=teamup?[['job','What you have in mind','textarea']]:[['name','Your name','input'],['contact','Your email or phone','input'],['job','What you need done','textarea']];
  var got={};fields.forEach(function(x){var d=el('div','field'),l=el('label',null,x[1]),i=el(x[2],'inp');i.id='r-'+x[0]+'-'+m.id;l.htmlFor=i.id;i.maxLength=x[0]==='job'?1000:254;
    if(x[2]==='textarea'){i.rows=3;}d.appendChild(l);d.appendChild(i);f.appendChild(d);got[x[0]]=i;});
  var ok=el('input');ok.type='checkbox';ok.id='r-ok-'+m.id;var lab=el('label','tick');lab.htmlFor=ok.id;lab.appendChild(ok);
  lab.appendChild(document.createTextNode(teamup?' I agree that the Network passes my business name and email to them.':' I agree that the Network passes my name and contact to this business.'));f.appendChild(lab);
  var hp=el('input');hp.type='text';hp.tabIndex=-1;hp.autocomplete='off';hp.className='hp';hp.setAttribute('aria-hidden','true');f.appendChild(hp);
  var err=el('p','err');err.setAttribute('role','alert');err.hidden=true;f.appendChild(err);
  var go=el('button','btn',teamup?'Send':'Send to '+m.business);go.type='submit';f.appendChild(go);
  f.addEventListener('submit',function(e){e.preventDefault();err.hidden=true;
    var body={to:m.id,kind:kind,consent:ok.checked,website:hp.value,job:got.job.value.trim(),source:SRC};
    if(!teamup){body.name=got.name.value.trim();body.contact=got.contact.value.trim();
      if(!body.name||!body.contact){err.textContent='Add your name and an email or phone number.';err.hidden=false;return;}}
    if(!body.consent){err.textContent='Tick the box so we can pass your details on.';err.hidden=false;return;}
    go.disabled=true;go.textContent='Sending…';
    api('/refer',{method:'POST',body:body}).then(function(r){if(!r.b.ok){throw new Error(r.b.error);}
      f.textContent='';f.appendChild(el('p',null,'Sent ('+r.b.id+'). '+m.business+' has your details and will get in touch.'));})
    .catch(function(x){err.textContent=TL(x&&x.message)||'That did not go through. Try again.';err.hidden=false;go.disabled=false;go.textContent='Send';});});
  return f;
}
function cardFor(m){
  var li=el('li','card');li.appendChild(el('h2','d',m.business));
  li.appendChild(el('p','meta',[m.trade,m.area].filter(Boolean).join(', ')));
  if(m.about){li.appendChild(el('p',null,m.about));}
  var c=el('p','contact');
  if(m.email){var a=el('a',null,m.email);a.href='mailto:'+m.email;c.appendChild(a);}
  if(m.phone){if(c.childNodes.length){c.appendChild(document.createTextNode('  ·  '));}var t=el('a',null,m.phone);t.href='tel:'+m.phone.replace(/[^\d+]/g,'');c.appendChild(t);}
  if(/^https:\/\//.test(m.site||'')){if(c.childNodes.length){c.appendChild(document.createTextNode('  ·  '));}var w=el('a',null,'Website');w.href=m.site;w.rel='noopener nofollow';c.appendChild(w);}
  if(c.childNodes.length){li.appendChild(c);}
  var row=el('div','row'),slot=el('div');
  var b1=el('button','btn','Send them a job');b1.type='button';b1.onclick=function(){slot.textContent='';slot.appendChild(referForm(m,'customer'));};row.appendChild(b1);
  if(ME&&ME.live&&ME.id!==m.id){var b2=el('button','btn quiet','Suggest working together');b2.type='button';
    b2.onclick=function(){slot.textContent='';slot.appendChild(referForm(m,'teamup'));};row.appendChild(b2);}
  li.appendChild(row);li.appendChild(slot);return li;
}
function draw(){var q=$('q').value.trim().toLowerCase(),ul=$('dir');ul.textContent='';
  if(ONLY){var one=ALL.filter(function(m){return m.id===ONLY;});
    if(one.length){$('d-msg').textContent='';var c=cardFor(one[0]);ul.appendChild(c);c.querySelector('.btn').click();
      var all=el('a',null,'See every business in the directory');all.href='directory.html';$('d-msg').appendChild(all);return;}
    ONLY='';SRC='directory';}
  var hits=ALL.filter(function(m){return !q||[m.business,m.trade,m.area,m.about].join(' ').toLowerCase().indexOf(q)>=0;});
  $('d-msg').textContent=!ALL.length?'No businesses are listed yet. Be the first: sign in on your account page and fill in your profile.':
    (hits.length?hits.length+' of '+ALL.length+' businesses':'Nothing matches that. Try another word.');
  hits.forEach(function(m){ul.appendChild(cardFor(m));});}
$('q').addEventListener('input',function(){ONLY='';SRC='directory';draw();});
$('codefind').addEventListener('submit',function(e){e.preventDefault();var c=$('code').value.replace(/[^A-Za-z0-9]/g,'').toUpperCase();
  if(!c){return;}if(PREVIEW){$('d-msg').textContent='This is a made-up example.';return;}
  api('/api/code/'+encodeURIComponent(c)).then(function(r){if(!r.b.ok){$('d-msg').textContent=TL(r.b.error)||'No member has that code.';return;}
    ONLY=r.b.member.id;SRC='directory';draw();$('d-msg').insertBefore(document.createTextNode('Code '+c+' belongs to '+r.b.member.business+'. '),$('d-msg').firstChild);});});
if(PREVIEW){ALL=[{id:'M-SAMPLE',business:"Rosa's Cleaning",trade:'Cleaning',area:'Example Town',about:'Homes and small offices.',email:'rosa@example.com'},
  {id:'M-SAMPL2',business:"Dre's Heat and Air",trade:'Heating and air',area:'Example Town',about:'Repairs and tune-ups.',phone:'555-555-0102'}];
  $('d-msg').textContent='';draw();$('d-msg').textContent='Made-up example. These businesses are not real.';}
else if(!RELAY){$('d-msg').textContent='The directory opens with the Network.';}
else{(sess()?api('/api/profile').then(function(r){ME=r.b&&r.b.member;},function(){}):Promise.resolve()).then(function(){
  return api('/api/directory');}).then(function(r){if(!r.b.ok){throw new Error(r.b.error);}ALL=r.b.members;draw();})
  .catch(function(x){$('d-msg').textContent=TL(x&&x.message)||'We could not reach the Network just now. Try again in a minute.';});}
"""

PRIVACY_BODY = """<section class="prose">
  <h1 class="d">Privacy</h1>
  <p class="lede">What Impact Business Network collects through this website, why, where it is kept and who sees it. Last updated December 5, 2026.</p>

  <h2 class="d">What we collect, and only when you send it</h2>
  <ul class="list">
    <li><b>Joining the network:</b> your name, business, trade, town or zip code, phone and/or email, and the boxes you tick.</li>
    <li><b>Requests for Growing or Run:</b> your name, business, email, phone if you give it, and what you write. You tick a box to agree we keep these details to answer you.</li>
    <li><b>Questions and call requests:</b> your name if you give it, your email and/or phone, your question and good times to call.</li>
    <li><b>Signing in:</b> your email address. With email sign-in we send a six-digit code to it. With Google sign-in, Google tells us your email address and name, and nothing else.</li>
    <li><b>Member profiles:</b> what you type on your account page. It is shown in the public directory only if you tick both the listing box and the agreement box, and only after a partner checks it.</li>
    <li><b>Referrals and team-ups:</b> the name, contact details and job a sender types, after they tick a box agreeing that we pass them to that one business.</li>
  </ul>
  <p>The site has no advertising, no analytics and no tracking cookies.</p>

  <h2 class="d">Why we use it</h2>
  <p>Only to answer what you sent: to confirm your membership, to quote and follow your request, to answer your question, to let you sign in, to show the directory listing you asked for, and to pass a referral to the business it was sent to. We do not sell your details or use them for advertising.</p>

  <h2 class="d">Who sees it</h2>
  <ul class="list">
    <li><b>The Network's partners and associates,</b> who answer requests. They see joins, requests, questions and new profiles in the Network's private workspace on Discord. A referral's contact details go to the business it was sent to, not to Discord.</li>
    <li><b>Anyone,</b> for a directory listing you chose to make public, and only the contact details you chose to show.</li>
    <li><b>The companies that run the services the site uses:</b> Cloudflare (the website connection and where records are kept), Google (the email that sends sign-in codes, and Google sign-in if you use it), GitHub (which hosts the pages) and Discord (the private workspace). The homepage also loads a drawing library from Cloudflare's code library, which sees your browser's request like any website.</li>
  </ul>

  <h2 class="d">How long it is kept</h2>
  <ul class="list">
    <li>A sign-in code works once, for 10 minutes, and is stored only in scrambled form.</li>
    <li>Signing in keeps you signed in on that browser for up to 30 days, or until you sign out.</li>
    <li>To stop the forms being misused, the site counts requests from each connection for one hour, then the count is deleted.</li>
    <li>Requests, questions, profiles and referrals are kept while the Network needs them to serve you, or until you ask us to delete them.</li>
  </ul>

  <h2 class="d">Your choices</h2>
  <ul class="list">
    <li>Take your directory listing down at any time on your account page: it disappears straight away.</li>
    <li>Ask us what we hold about you, to correct it, or to delete it, by emailing the address below.</li>
    <li>Ask us to stop contacting you, in any words, and we will.</li>
  </ul>

  <h2 class="d">Contact</h2>
  <p>Email <a href="mailto:{{CONTACT_EMAIL}}">{{CONTACT_EMAIL}}</a>.</p>
  <p class="hint">This page describes how the site works today. It is not legal advice, and it will be updated if anything changes.</p>
</section>"""

PRIVACY_SCRIPT = ""


def render(fonts, page):
    shell = (pathlib_read("pages.html"))
    body, script, title = {"track": (TRACK_BODY, TRACK_SCRIPT, "Your request"), "account": (ACCOUNT_BODY, ACCOUNT_SCRIPT, "Your account"),
                           "directory": (DIRECTORY_BODY, DIRECTORY_SCRIPT, "Member directory"),
                           "privacy": (PRIVACY_BODY.replace("{{CONTACT_EMAIL}}", html.escape(D.CONTACT["email"])), PRIVACY_SCRIPT, "Privacy")}[page]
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
