/* The hero scene: the Solutions dot field with a neighborhood standing in it.

   Same camera, same halftone dots, same ripple and the same glossy ball as the sister site's hero, in the
   Network's colors: black dots on blue that light up yellow where a wave crests. What is new here is that
   the dots connect. A few made-up businesses stand in the field, joined by dotted links, and the ball is
   a job passed from one to the next. Each time it lands, the receiver's count goes up and the line above
   the scene says what happened.

   Press a business (its label is a real button) and it sends a job to a neighbor; the job goes round and
   one comes back. Tap the bare dots and a new customer drops in and finds the nearest business.

   Needs three.js r128 on window.THREE. Without it, or without WebGL, this returns at once and the flat
   drawing in the markup stays. Under reduced motion it draws one still frame and answers a press at once. */
(function(){
  'use strict';
  var T=window.THREE;
  var fig=document.getElementById('net'),holder=document.getElementById('net-view'),stage=document.getElementById('net-stage');
  var dataEl=document.getElementById('net-data');
  if(!T||!T.InstancedMesh||!fig||!holder||!stage||!dataEl){return;}
  var data;
  try{data=JSON.parse(dataEl.textContent);}catch(x){return;}
  var copy=document.getElementById('hero-copy'),logEl=document.getElementById('net-log'),statusEl=document.getElementById('net-status');

  /* The sister site's camera, dots and wave, to the number. `rig` grows the camera with the height of the
     scene, so a taller scene shows more ground and not bigger dots. One thing differs: this scene is
     taller, so its dots start thinning out sooner with distance, and the far businesses stand in clear air. */
  var FOV=38,PITCH=24*Math.PI/180,CAM_Y=4.2,CAM_Z=9,G_NEAR=3.4,G_FADE=8,G_FAR=22,BASE_H=368,WAVE=5.2;
  var TAN=Math.tan(FOV*Math.PI/360),COS=Math.cos(PITCH),SIN=Math.sin(PITCH);
  var MAX_DOTS=9000,MAX_WIRE=1500,MAX_IMPACTS=10,MAX_SOFT=3,MAX_JOBS=3;
  var PAD=28,RAMP=96;              /* pixels the dots keep clear of the words, then pixels over which they grow back */
  var YG=219/255,YB=31/255;        /* the yellow, #FFDB1F, as red 1, green and blue */

  var canvas=document.createElement('canvas'),renderer;
  try{renderer=new T.WebGLRenderer({canvas:canvas,antialias:true,alpha:true});}catch(x){return;}
  canvas.setAttribute('aria-hidden','true');
  var scene=new T.Scene(),camera=new T.PerspectiveCamera(FOV,1,0.1,600);
  camera.rotation.x=-PITCH;
  scene.add(new T.AmbientLight(0xffffff,0.7));
  var sun=new T.DirectionalLight(0xffffff,0.95);
  sun.position.set(-5,9,7);
  scene.add(sun);

  var W=0,H=0,aspect=1,rig=1,camY=CAM_Y,camZ=CAM_Z,shift=0,aim=0,sig='';
  var clock=0,last=0,raf=0,live=false,seen=true,lost=false,pending=0;
  var mq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):null,calm=!!(mq&&mq.matches);

  function clamp(v,a,b){return v<a?a:v>b?b:v;}
  function smooth(v){v=v<0?0:v>1?1:v;return v*v*(3-2*v);}

  /* A point on the screen (pixels from the scene's top left) to the ground under it, and back. */
  function ground(px,py,s){
    var dx=(px/W*2-1)*TAN*aspect,dy=(1-py/H*2)*TAN,t=camY/(SIN-dy*COS);
    return {x:s+t*dx,z:camZ-t*(dy*SIN+COS)};
  }
  function onScreen(x,y,z,s){
    var ry=y-camY,rz=z-camZ,yc=ry*COS-rz*SIN,d=-(ry*SIN+rz*COS);
    return {x:((x-s)/(d*TAN*aspect)+1)*W/2,y:(1-yc/(d*TAN))*H/2,d:d};
  }
  function ppu(x,z){return H/(2*TAN*onScreen(x,0,z,0).d);}   /* pixels to one unit of ground, at this spot */

  /* ---------- The businesses and their links ---------- */
  var byId={};
  var nodes=data.members.map(function(m){
    var tag=stage.querySelector('[data-node="'+m.id+'"]');
    var n={id:m.id,name:m.name,u:m.u,v:m.v,sx:m.side[0],sy:m.side[1],x:0,z:0,r:1,pr:1,px:0,py:0,px0:0,py0:0,
           got:0,pop:0,tag:tag,badge:tag?tag.querySelector('.tag-n'):null,timer:0,put:''};
    byId[m.id]=n;
    return n;
  });
  data.members.forEach(function(m){
    byId[m.id].next=m.next.map(function(id){return byId[id];});
    byId[m.id].loop=m.loop.map(function(id){return byId[id];});
  });
  var links=data.links.map(function(l){return {a:byId[l[0]],b:byId[l[1]],heat:0,at:-1};});
  function linkOf(a,b){
    for(var i=0;i<links.length;i++){
      if((links[i].a===a&&links[i].b===b)||(links[i].a===b&&links[i].b===a)){return links[i];}
    }
    return null;
  }
  var Rnear=20,ppuNear=1;
  /* How big a business standing at this spot is drawn, in ground units. Far ones are drawn a little
     larger than perspective alone would make them, so they stay readable. */
  function sizeAt(x,z){var p=ppu(x,z);return Rnear*Math.pow(p/ppuNear,0.45)/p;}

  var ringGeo=new T.RingGeometry(0.7,1,56),coreGeo=new T.CircleGeometry(0.36,32);
  nodes.forEach(function(n){
    n.mat=new T.MeshBasicMaterial({color:0xffffff,depthTest:false,depthWrite:false});
    n.ring=new T.Mesh(ringGeo,n.mat);
    n.core=new T.Mesh(coreGeo,n.mat);
    n.ring.rotation.x=n.core.rotation.x=-PITCH;
    n.ring.renderOrder=n.core.renderOrder=2;
    scene.add(n.ring);
    scene.add(n.core);
  });

  function placeNodes(){
    var sl=stage.offsetLeft,st=stage.offsetTop,sw=stage.offsetWidth,sh=stage.offsetHeight,near=0;
    nodes.forEach(function(n){
      n.px0=sl+n.u*sw;n.py0=st+(1-n.v)*sh;
      var g=ground(n.px0,n.py0,0);
      n.x=g.x;n.z=g.z;n.p=ppu(n.x,n.z);
      if(n.p>near){near=n.p;}
    });
    Rnear=clamp(W*0.05,18,27);ppuNear=near;
    nodes.forEach(function(n){n.pr=Rnear*Math.pow(n.p/near,0.45);n.r=n.pr/n.p;});
  }

  /* Labels are real buttons in the page. Each is kept beside its business, on the side data.py gives it. */
  function placeTags(){
    var sl=stage.offsetLeft,st=stage.offsetTop;
    nodes.forEach(function(n){
      var s=onScreen(n.x,0,n.z,shift),k=n.pr*(n.sx&&n.sy?0.72:1)+5,put;
      n.px=s.x;n.py=s.y;
      if(!n.tag){return;}
      put='translate('+(s.x+n.sx*k-sl).toFixed(1)+'px,'+(s.y+n.sy*k-st).toFixed(1)+'px) translate('+((n.sx-1)*50)+'%,'+((n.sy-1)*50)+'%)';
      if(put!==n.put){n.put=put;n.tag.style.transform=put;}
    });
  }

  /* ---------- Dots: the field, and the dotted links ---------- */
  var dotGeo=new T.CircleGeometry(1,24);
  function dotMesh(max,order){
    var mesh=new T.InstancedMesh(dotGeo,new T.MeshBasicMaterial({color:0xffffff}),max);
    mesh.frustumCulled=false;
    mesh.renderOrder=order;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    mesh.setColorAt(0,new T.Color(0,0,0));
    mesh.instanceColor.setUsage(T.DynamicDrawUsage);
    mesh.count=0;
    scene.add(mesh);
    return mesh;
  }
  var field=dotMesh(MAX_DOTS,0),wires=dotMesh(MAX_WIRE,1);
  var fx=new Float32Array(MAX_DOTS),fz=new Float32Array(MAX_DOTS),fb=new Float32Array(MAX_DOTS),fm=new Float32Array(MAX_DOTS),nDots=0,gap=0.5;
  var wx=new Float32Array(MAX_WIRE),wz=new Float32Array(MAX_WIRE),wr=new Float32Array(MAX_WIRE),wt=new Float32Array(MAX_WIRE),wl=new Uint8Array(MAX_WIRE),nWire=0;

  function wordsBox(){
    if(!copy){return null;}
    var c=copy.getBoundingClientRect(),h=holder.getBoundingClientRect();
    if(c.bottom<=h.top||c.top>=h.bottom||c.right<=h.left||c.left>=h.right){return null;}
    /* Nothing is drawn above the words or to their left either: a strip of dots there would only be a fringe. */
    return {l:-1e6,t:-1e6,r:c.right-h.left,b:c.bottom-h.top};
  }
  function boxGap(x,y,b){
    var dx=x<b.l?b.l-x:x>b.r?x-b.r:0,dy=y<b.t?b.t-y:y>b.b?y-b.b:0;
    return Math.sqrt(dx*dx+dy*dy);
  }
  function lineGap(x,y,ax,ay,bx,by){
    var vx=bx-ax,vy=by-ay,t=clamp(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy||1),0,1),dx=x-ax-t*vx,dy=y-ay-t*vy;
    return Math.sqrt(dx*dx+dy*dy);
  }

  /* The sister site's rows of dots, running away from the camera. Each dot gets a share from 0 to 1:
     none under the words, around a business or along a link, growing back with distance from them. */
  function buildField(clear){
    var gN=G_NEAR*rig,gFade=G_FADE*rig,gF=G_FAR*rig,sp=0.5,g,j,k,K,total,n=0,x,z,s,rpx,fade,m,q,i,d,r0;
    for(;;){
      total=0;
      for(g=gN;g<=gF;g+=sp*0.866){total+=2*Math.ceil(((g*COS+camY*SIN)*TAN*aspect+sp)/sp)+2;}
      if(total<=MAX_DOTS){break;}
      sp*=1.15;
    }
    gap=sp;r0=sp*0.27;
    for(g=gN,j=0;g<=gF;g+=sp*0.866,j++){
      fade=g<gFade?1:Math.max(0,1-(g-gFade)/(gF-gFade));
      if(fade<0.02){continue;}
      z=camZ-g;
      K=Math.ceil(((g*COS+camY*SIN)*TAN*aspect+sp)/sp);
      for(k=-K;k<=K;k++){
        x=(k+(j%2?0.5:0))*sp;
        s=onScreen(x,0,z,0);
        rpx=r0*H/(2*TAN*s.d);
        m=clear?smooth((boxGap(s.x,s.y,clear)-PAD)/RAMP):1;
        for(i=0;i<nodes.length&&m>0;i++){
          q=nodes[i];
          d=Math.sqrt((s.x-q.px0)*(s.x-q.px0)+(s.y-q.py0)*(s.y-q.py0));
          m=Math.min(m,smooth((d-rpx-q.pr*1.3)/(q.pr*0.9)));
        }
        for(i=0;i<links.length&&m>0;i++){
          q=links[i];
          m=Math.min(m,smooth((lineGap(s.x,s.y,q.a.px0,q.a.py0,q.b.px0,q.b.py0)-rpx-3)/9));
        }
        if(m*fade<0.02){continue;}
        fx[n]=x;fz[n]=z;fb[n]=r0*fade*m;fm[n]=m;n++;
      }
    }
    nDots=n;field.count=n;
  }

  /* A link is a row of small white dots on the ground between two businesses. They are stepped out along
     the line as it looks on screen, so a link running away from the camera is dotted as evenly as one
     running across. */
  function buildWires(){
    var n=0;
    links.forEach(function(l,li){
      var a=l.a,b=l.b,vx=b.px0-a.px0,vy=b.py0-a.py0,len=Math.sqrt(vx*vx+vy*vy)||1;
      var run=Math.sqrt((b.x-a.x)*(b.x-a.x)+(b.z-a.z)*(b.z-a.z))||1;
      var s0=a.pr*1.5,s1=len-b.pr*1.5,stops=[],s,i,f,g;
      for(s=s0;s<=s1&&stops.length<200;){
        stops.push(s);
        g=ground(a.px0+vx*s/len,a.py0+vy*s/len,0);
        s+=Math.max(4,0.56*sizeAt(g.x,g.z)*ppu(g.x,g.z));
      }
      f=stops.length>1?(s1-s0)/(stops[stops.length-1]-s0):1;
      for(i=0;i<stops.length&&n<MAX_WIRE;i++){
        s=s0+(stops[i]-s0)*f;
        g=ground(a.px0+vx*s/len,a.py0+vy*s/len,0);
        wx[n]=g.x;wz[n]=g.z;wr[n]=0.15*sizeAt(g.x,g.z);
        wt[n]=Math.sqrt((g.x-a.x)*(g.x-a.x)+(g.z-a.z)*(g.z-a.z))/run;
        wl[n]=li;n++;
      }
    });
    nWire=n;wires.count=n;
  }

  /* ---------- Ripples: the sister site's wave, one per landing ---------- */
  var imp=[];   /* {x,z,t,amp,soft}: soft ones come from the pointer and never crowd out a landing */
  function impact(x,z,amp,soft){
    var i,softs=0;
    if(soft){
      for(i=0;i<imp.length;i++){if(imp[i].soft){softs++;}}
      for(i=0;i<imp.length&&softs>=MAX_SOFT;i++){if(imp[i].soft){imp.splice(i,1);softs--;i--;}}
    }
    if(imp.length>=MAX_IMPACTS){imp.shift();}
    imp.push({x:x,z:z,t:clock,amp:amp,soft:!!soft,e:0,a:0});
  }

  function drawField(){
    var arr=field.instanceMatrix.array,col=field.instanceColor.array,ni=imp.length,i,k,o=0,c=0,x,z,h,p,dx,dz,q,u,s,m,cap=gap*0.5;
    for(k=0;k<ni;k++){p=imp[k];p.a=clock-p.t;p.e=p.amp*Math.exp(-p.a/1.5);}
    for(i=0;i<nDots;i++,o+=16,c+=3){
      x=fx[i];z=fz[i];
      h=0.05*Math.sin(x*0.55+clock*0.9)*Math.sin(z*0.45-clock*0.7);
      for(k=0;k<ni;k++){
        p=imp[k];dx=x-p.x;dz=z-p.z;
        q=Math.sqrt(dx*dx+dz*dz)-WAVE*p.a;u=q/(0.9+0.2*p.a);
        if(u>3||u<-3){continue;}
        h+=p.e*Math.exp(-u*u)*Math.cos(q*2.1);
      }
      m=fm[i];
      s=fb[i]*Math.max(0.12,1+1.25*h);
      if(s>cap*m){s=cap*m;}
      arr[o]=s;arr[o+5]=s*COS;arr[o+6]=-s*SIN;arr[o+9]=s*SIN;arr[o+10]=s*COS;
      arr[o+12]=x;arr[o+13]=h*0.55*m*m;arr[o+14]=z;arr[o+15]=1;
      q=h>0.04?Math.min(1,(h-0.04)*3.4):0;   /* the idle swell stays black; a real wave lights up */
      col[c]=q;col[c+1]=q*YG;col[c+2]=q*YB;
    }
    field.instanceMatrix.needsUpdate=true;
    field.instanceColor.needsUpdate=true;
  }

  /* Link dots warm to yellow while a job is on the link, and swell under the ball as it passes. */
  function drawWires(){
    var arr=wires.instanceMatrix.array,col=wires.instanceColor.array,i,o=0,c=0,l,s,d;
    for(i=0;i<nWire;i++,o+=16,c+=3){
      l=links[wl[i]];s=wr[i];
      if(l.at>=0){d=(wt[i]-l.at)/0.11;s*=1+1.2*Math.exp(-d*d);}
      arr[o]=s;arr[o+5]=s*COS;arr[o+6]=-s*SIN;arr[o+9]=s*SIN;arr[o+10]=s*COS;
      arr[o+12]=wx[i];arr[o+13]=0;arr[o+14]=wz[i];arr[o+15]=1;
      col[c]=1;col[c+1]=1-(1-YG)*l.heat;col[c+2]=1-(1-YB)*l.heat;
    }
    wires.instanceMatrix.needsUpdate=true;
    wires.instanceColor.needsUpdate=true;
  }

  /* ---------- The ball: the sister site's, in yellow. Here it is a job. ---------- */
  var ballGeo=new T.SphereGeometry(1,40,28),ballMat=new T.MeshPhongMaterial({color:0xFFDB1F,specular:0xffffff,shininess:70});
  var shadeGeo=new T.CircleGeometry(1,28),shadeMat=new T.MeshBasicMaterial({color:0x000000,transparent:true,opacity:0.3,depthWrite:false});
  var balls=[];
  function newBall(x,z,y){
    var b={mesh:new T.Mesh(ballGeo,ballMat),shade:new T.Mesh(shadeGeo,shadeMat),x:x,z:z,y:y,mode:'rest',t:0,dur:1,
           at:null,to:null,ax:0,az:0,ay:0,arc:0,drop:0,link:null,dir:1,base:y,hop:0,bounce:9,sq:0,grow:1,fade:1,wait:0,next:null};
    b.mesh.renderOrder=4;
    b.shade.renderOrder=3;
    b.shade.rotation.x=-Math.PI/2;
    scene.add(b.shade);
    scene.add(b.mesh);
    balls.push(b);
    return b;
  }
  function removeBall(b){
    var i=balls.indexOf(b);
    if(i>=0){balls.splice(i,1);}
    if(b.link){b.link.at=-1;}
    scene.remove(b.mesh);
    scene.remove(b.shade);
  }
  function ballSize(b){return 0.66*sizeAt(b.x,b.z);}
  function land(b,base,hop){b.base=base;b.y=base;b.hop=hop;b.bounce=0;b.sq=1;b.mode='rest';}

  /* Lob the ball from where it is to a business. `then` runs as it lands. */
  function fly(b,to,then){
    var from=b.at,p=onScreen(b.x,0,b.z,0),dist=Math.sqrt((p.x-to.px0)*(p.x-to.px0)+(p.y-to.py0)*(p.y-to.py0));
    b.ax=b.x;b.az=b.z;b.ay=b.y;b.to=to;b.at=null;b.t=0;b.mode='fly';b.next=then;b.wait=0;
    b.dur=clamp(0.5+dist/520,0.65,1.15);
    b.arc=clamp(dist*0.3,28,110)/ppu((b.x+to.x)/2,(b.z+to.z)/2);
    b.link=from?linkOf(from,to):null;
    b.dir=b.link&&b.link.a===from?1:-1;
    if(b.link){b.link.heat=1;}
  }

  function moveBall(b,dt){
    var s,then;
    b.t+=dt;
    if(b.grow<1){b.grow=Math.min(1,b.grow+dt/0.16);}
    if(b.sq>0){b.sq=Math.max(0,b.sq-dt/0.22);}
    if(b.mode==='fly'){
      s=Math.min(1,b.t/b.dur);
      b.x=b.ax+(b.to.x-b.ax)*s;b.z=b.az+(b.to.z-b.az)*s;b.y=b.ay*(1-s)+b.arc*4*s*(1-s);
      if(b.link){b.link.heat=1;b.link.at=b.dir>0?s:1-s;}
      if(s>=1){
        if(b.link){b.link.at=-1;b.link=null;}
        b.at=b.to;b.x=b.to.x;b.z=b.to.z;
        land(b,0,0.55*b.to.r);
        then=b.next;b.next=null;
        if(then){then(b);}
      }
    }else if(b.mode==='fall'){
      s=Math.min(1,b.t/0.5);
      b.y=b.base+b.drop*(1-s*s);
      if(s>=1){
        impact(b.x,b.z,1);
        land(b,b.base,0.9*b.base);
        then=b.next;b.next=null;
        if(then){then(b);}
      }
    }else if(b.mode==='out'){
      b.fade=Math.max(0,1-b.t/0.28);
      if(b.fade<=0){then=b.next;b.next=null;removeBall(b);if(then){then(b);}}
    }else{
      if(b.bounce<0.4){b.bounce+=dt;s=Math.min(1,b.bounce/0.4);b.y=b.base+b.hop*Math.sin(Math.PI*s)*(1-s);}
      if(b.wait>0){
        b.wait-=dt;
        if(b.wait<=0){b.wait=0;then=b.next;b.next=null;if(then){then(b);}}
      }
    }
  }

  function placeBall(b){
    var r=ballSize(b)*b.grow*b.fade,q=b.sq,lift=clamp(b.y/(b.arc||b.drop||1),0,1),sr=r*(0.95-0.3*lift);
    b.mesh.visible=r>0.004;
    b.mesh.position.set(b.x,b.y,b.z);
    b.mesh.scale.set(r*(1+0.12*q),r*(1-0.22*q),r*(1+0.12*q));
    b.shade.visible=b.mesh.visible&&b.y>0.01;
    b.shade.position.set(b.x,0.02,b.z);
    b.shade.scale.set(sr,sr,1);
  }

  /* ---------- What the scene says and counts ---------- */
  var hold=0;
  function fill(line,from,to){return line.replace('{from}',from?from.name:'').replace('{to}',to?to.name:'');}
  /* own: part of a job the visitor set off, so it is always written and keeps the line for a moment.
     aloud: also told to screen readers. Jobs nobody asked for are written but never announced. */
  function write(text,own,aloud){
    if(!own&&clock<hold){return;}
    if(logEl){logEl.textContent=text;}
    if(own){hold=clock+2.6;}
    if(aloud&&statusEl){statusEl.textContent=text;}
  }
  function showCount(n){
    if(!n.badge){return;}
    n.badge.textContent=String(n.got);
    n.badge.hidden=false;
    if(n.got<1){n.badge.setAttribute('data-none','');}else{n.badge.removeAttribute('data-none');}
  }
  function flash(n){
    if(!n.tag){return;}
    n.tag.classList.add('is-hit');
    clearTimeout(n.timer);
    n.timer=setTimeout(function(){n.tag.classList.remove('is-hit');},420);
  }
  function arrive(n,amp){
    n.got++;n.pop=1;
    showCount(n);
    flash(n);
    impact(n.x,n.z,amp);
  }
  function nearest(px,py){
    var best=null,far=1e12;
    nodes.forEach(function(n){
      var d=(n.px0-px)*(n.px0-px)+(n.py0-py)*(n.py0-py);
      if(d<far){far=d;best=n;}
    });
    return best;
  }

  /* ---------- Jobs ---------- */
  var jobs=[],amb=null,stillOn=null;

  /* One job is always going round on its own, so the scene is never at rest. */
  function wander(b){
    var here=b.at,open,to;
    if(amb.first){to=byId[data.story[1]];amb.first=false;}
    else{
      open=here.next.filter(function(n){return n!==amb.prev;});
      if(!open.length){open=here.next;}
      to=open[Math.floor(Math.random()*open.length)];
    }
    amb.prev=here;
    fly(b,to,function(){
      arrive(to,0.7);
      write(fill(data.say.sent,here,to),false,false);
      b.wait=1.5+Math.random()*0.9;b.next=wander;
    });
  }
  function leave(b,job,after){
    b.wait=after;
    b.next=function(){
      b.mode='out';b.t=0;
      b.next=function(){var i=jobs.indexOf(job);if(i>=0){jobs.splice(i,1);}};
    };
  }

  /* A still picture of a job that has just landed on a business: used under reduced motion. */
  function showStill(n){
    stillOn=n;
    imp.length=0;
    impact(n.x,n.z,0.9);
    imp[0].t=clock-0.75;
    var b=amb.ball;
    b.at=n;b.x=n.x;b.z=n.z;b.y=0;b.base=0;b.mode='rest';b.bounce=9;b.sq=0;b.wait=0;b.next=null;
  }

  /* The visitor presses a business: it sends a job to a neighbor, the job goes round, and one comes back. */
  function press(n){
    var path=n.loop.concat([n]),k=0,b,job,i;
    if(!live){return;}
    if(calm){
      path.forEach(function(q){q.got++;showCount(q);});
      links.forEach(function(l){l.heat=0;});
      for(i=0;i<path.length;i++){linkOf(i?path[i-1]:n,path[i]).heat=1;}
      showStill(n);
      flash(n);
      write(fill(data.say.back,n,null),true,true);
      draw();
      return;
    }
    if(jobs.length>=MAX_JOBS){return;}
    b=newBall(n.x,n.z,0);
    b.at=n;b.grow=0;
    job={ball:b};
    jobs.push(job);
    n.pop=Math.max(n.pop,0.6);
    flash(n);
    (function pass(){
      var from=b.at,to=path[k];
      fly(b,to,function(){
        arrive(to,0.9);
        if(k===path.length-1){
          write(fill(data.say.back,n,null),true,true);
          leave(b,job,0.5);
        }else{
          write(fill(data.say.sent,from,to),true,k===0);
          k++;b.wait=0.4;b.next=pass;
        }
      });
    })();
  }

  /* The visitor taps the bare dots: a new customer drops in and goes to the nearest business. */
  function customer(px,py){
    var g=ground(px,py,shift),p=onScreen(g.x,0,g.z,0),to=nearest(p.x,p.y),b,job;
    if(!live||!to){return;}
    if(calm){
      to.got++;showCount(to);
      links.forEach(function(l){l.heat=0;});
      showStill(to);
      flash(to);
      write(fill(data.say.found,null,to),true,true);
      draw();
      return;
    }
    if(jobs.length>=MAX_JOBS){return;}
    b=newBall(g.x,g.z,0);
    b.base=ballSize(b);b.drop=7*rig;b.y=b.base+b.drop;b.grow=0;b.mode='fall';b.t=0;
    job={ball:b};
    jobs.push(job);
    b.next=function(){
      b.wait=0.45;
      b.next=function(){
        fly(b,to,function(){
          arrive(to,0.9);
          write(fill(data.say.found,null,to),true,true);
          leave(b,job,0.5);
        });
      };
    };
  }

  /* ---------- One frame ---------- */
  function step(dt){
    var want=aim*0.14*rig;
    clock+=dt;
    while(imp.length&&clock-imp[0].t>6){imp.shift();}
    if(Math.abs(want-shift)>0.0004){
      shift+=(want-shift)*Math.min(1,dt*5);
      camera.position.x=shift;
      placeTags();
    }
    links.forEach(function(l){if(l.at<0&&l.heat>0){l.heat=Math.max(0,l.heat-dt/1.6);}});
    nodes.forEach(function(n){if(n.pop>0){n.pop=Math.max(0,n.pop-dt/0.7);}});
    balls.slice().forEach(function(b){moveBall(b,dt);});
  }
  function draw(){
    drawField();
    drawWires();
    nodes.forEach(function(n){
      var e=n.pop,s=n.r*(1+0.3*e*e);
      n.ring.position.set(n.x,0,n.z);
      n.core.position.set(n.x,0,n.z);
      n.ring.scale.set(s,s,1);
      n.core.scale.set(n.r,n.r,1);
      n.mat.color.setRGB(1,1-(1-YG)*e,1-(1-YB)*e);
    });
    balls.forEach(placeBall);
    renderer.render(scene,camera);
  }
  function tick(ts){
    raf=requestAnimationFrame(tick);
    var dt=last?Math.min(0.05,(ts-last)/1000):0.016;
    last=ts;
    step(dt);
    draw();
  }
  function run(){
    var should=live&&!calm&&!lost&&seen&&!document.hidden;
    if(should&&!raf){last=0;raf=requestAnimationFrame(tick);}
    else if(!should&&raf){cancelAnimationFrame(raf);raf=0;}
  }

  /* ---------- Fitting the scene to its box ---------- */
  function layout(){
    var w=holder.clientWidth,h=holder.clientHeight,clear,now;
    if(!w||!h){return false;}
    clear=wordsBox();
    now=[w,h,stage.offsetLeft,stage.offsetTop,stage.offsetWidth,stage.offsetHeight,
         clear?Math.round(clear.r)+' '+Math.round(clear.b):''].join(' ');
    if(now===sig){return true;}
    sig=now;
    W=w;H=h;aspect=W/H;rig=clamp(H/BASE_H,1,2.4);camY=CAM_Y*rig;camZ=CAM_Z*rig;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
    renderer.setSize(W,H,false);
    camera.aspect=aspect;
    camera.position.set(shift,camY,camZ);
    camera.updateProjectionMatrix();
    placeNodes();
    buildWires();
    buildField(clear);
    placeTags();
    balls.forEach(function(b){if(b.at){b.x=b.at.x;b.z=b.at.z;}});
    if(calm&&stillOn){showStill(stillOn);}
    return true;
  }
  function begin(){
    var a=byId[data.story[0]],b=byId[data.story[1]],ball=newBall(a.x,a.z,0);
    ball.at=a;
    amb={ball:ball,prev:null,first:true};
    if(calm){
      /* One still frame: the first job, already delivered. */
      amb.first=false;amb.prev=a;
      b.got=1;showCount(b);
      linkOf(a,b).heat=1;
      clock=10;
      showStill(b);
    }else{
      ball.wait=0.9;ball.next=wander;
    }
    holder.insertBefore(canvas,holder.firstChild);
    live=true;
    fig.classList.add('is-live');
    nodes.forEach(function(n){
      if(n.tag){n.tag.disabled=false;}
      showCount(n);
    });
  }
  function fit(){
    if(!layout()){return;}
    if(!live){begin();}
    if(!raf){draw();}
    run();
  }
  function fitSoon(){
    if(!pending){pending=requestAnimationFrame(function(){pending=0;fit();});}
  }

  /* ---------- Listening ---------- */
  nodes.forEach(function(n){
    if(n.tag){n.tag.addEventListener('click',function(){press(n);});}
  });
  canvas.addEventListener('click',function(e){
    var r=canvas.getBoundingClientRect(),px=e.clientX-r.left,py=e.clientY-r.top,hit=null,best=1e9;
    nodes.forEach(function(n){
      var d=Math.sqrt((n.px-px)*(n.px-px)+(n.py-py)*(n.py-py));
      if(d<=Math.max(n.pr*1.4,20)&&d<best){best=d;hit=n;}
    });
    if(hit){press(hit);}else{customer(px,py);}
  });
  /* A mouse moving over the scene shifts the view a little, so near things slide past far ones, and
     leaves a small ripple where it crosses the dots. The whole box listens, labels included, so the view
     does not jump when the pointer slides from the dots onto a label. */
  var rippled=0;
  holder.addEventListener('pointermove',function(e){
    var r,px,py,g,now;
    if(calm||!live||e.pointerType!=='mouse'){return;}
    r=holder.getBoundingClientRect();px=e.clientX-r.left;py=e.clientY-r.top;
    aim=clamp(px/W*2-1,-1,1);
    now=Date.now();
    if(e.target===canvas&&now-rippled>240){rippled=now;g=ground(px,py,shift);impact(g.x,g.z,0.2,true);}
  });
  holder.addEventListener('pointerleave',function(){aim=0;});
  canvas.addEventListener('webglcontextlost',function(e){e.preventDefault();lost=true;run();});
  canvas.addEventListener('webglcontextrestored',function(){lost=false;run();if(!raf&&live){draw();}});

  if(window.ResizeObserver){
    var watch=new ResizeObserver(fitSoon);
    watch.observe(holder);
    if(copy){watch.observe(copy);}
  }else{
    window.addEventListener('resize',fitSoon);
  }
  if(window.IntersectionObserver){
    new IntersectionObserver(function(seenNow){seen=seenNow[seenNow.length-1].isIntersecting;run();}).observe(holder);
  }
  document.addEventListener('visibilitychange',run);
  if(document.fonts&&document.fonts.ready){document.fonts.ready.then(fitSoon);}

  /* If the visitor turns reduced motion on or off while the page is open, follow them. */
  function calmChanged(){
    calm=mq.matches;
    if(!live){return;}
    jobs.slice().forEach(function(job){removeBall(job.ball);});
    jobs.length=0;
    links.forEach(function(l){l.at=-1;});
    var b=amb.ball,n=b.at||b.to||byId[data.story[1]];
    if(calm){showStill(n);}
    else{stillOn=null;b.at=n;b.x=n.x;b.z=n.z;b.y=0;b.base=0;b.mode='rest';b.bounce=9;b.wait=1;b.next=wander;}
    run();
    if(!raf){draw();}
  }
  if(mq){
    if(mq.addEventListener){mq.addEventListener('change',calmChanged);}
    else if(mq.addListener){mq.addListener(calmChanged);}
  }

  /* For the page checks: what the scene reports about itself, and a way to draw one frame on request. */
  window.__ibnNet={
    state:function(){
      var got={},at={};
      nodes.forEach(function(n){got[n.id]=n.got;at[n.id]={x:n.px,y:n.py,r:n.pr};});
      return {live:live,running:raf!==0,calm:calm,clock:clock,dots:nDots,balls:balls.length,jobs:jobs.length,got:got,at:at};
    },
    frame:function(){draw();return canvas;}
  };

  fit();
})();
