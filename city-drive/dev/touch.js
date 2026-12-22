const {chromium}=require('playwright');(async()=>{const S='/tmp/claude-0/s/007589663084/scratchpad';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const[n,w,h]of[['q1',360,640],['q2',780,390]]){const c=await b.newContext({viewport:{width:w,height:h},hasTouch:true,isMobile:true,deviceScaleFactor:1});const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
await p.route('**/*',r=>{const u=r.request().url();if(u.includes('three.min.js'))return r.fulfill({path:S+'/t/package/build/three.min.js',contentType:'text/javascript'});return u.startsWith('file:')?r.continue():r.abort()});
await p.goto('file:///home/user/-/city-drive/index.html');await p.waitForFunction('window.__ready',null,{timeout:150000});
await p.evaluate(()=>{(0,eval)('window.__draw=draw;draw=()=>{}')}); // 描画を止めて操作だけ確認
await p.waitForTimeout(300);await p.tap('.town.L');await p.tap('#segt [data-k="1"]');await p.tap('#go');await p.waitForTimeout(300);
const cd=await c.newCDPSession(p);const bb=await p.locator('#wheel').boundingBox(),g=await p.locator('#gas').boundingBox(),k=await p.locator('#brk').boundingBox();
const cx=bb.x+bb.width/2,cy=bb.y+bb.height/2,R=bb.width*.4,P=(a)=>({x:cx+Math.sin(a)*R,y:cy-Math.cos(a)*R,id:1}),G={x:g.x+g.width/2,y:g.y+g.height/2,id:2};
await cd.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[P(0)]});await cd.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[P(0),G]});
for(let i=1;i<=8;i++){await cd.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[P(i*.08),G]});await p.waitForTimeout(60)}
await p.waitForTimeout(700);const st=()=>p.evaluate(()=>(0,eval)('({town:curTown,steer:+input.steer.toFixed(2),gas:input.gas,brake:input.brake,kmh:Math.round(me.v*3.6),h:+me.h.toFixed(2),time:timeIdx})'));
console.log(n,'both',await st());await cd.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await p.waitForTimeout(700);console.log(n,'released',await st());
await p.touchscreen.tap(k.x+k.width/2,k.y+k.height/2);await cd.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:k.x+30,y:k.y+30,id:3}]});await p.waitForTimeout(2500);console.log(n,'brake→reverse',await st());await cd.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
await p.tap('#bview');await p.tap('#btime');await p.tap('#bsnd');await p.tap('#bfix');await p.waitForTimeout(300);
console.log(n,await p.evaluate(()=>(0,eval)('[view,timeIdx,$("lsnd").textContent,document.documentElement.scrollWidth,innerWidth]')),er);
await p.evaluate(()=>{(0,eval)('draw=window.__draw;0')});
await p.evaluate(()=>{(0,eval)('window.requestAnimationFrame=()=>0;T.WebGLRenderer')});await p.waitForTimeout(100);
await c.close()}await b.close()})();
