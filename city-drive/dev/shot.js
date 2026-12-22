const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const S='/tmp/claude-0/s/007589663084/scratchpad';
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const port=process.argv[2]==='p';const c=await b.newContext(port?{viewport:{width:390,height:780},hasTouch:true,isMobile:true,deviceScaleFactor:1}:{viewport:{width:1100,height:620}});
 const p=await c.newPage();const errs=[];p.on('console',m=>{if(['error','warning'].includes(m.type()))errs.push(m.text().slice(0,700))});p.on('pageerror',e=>errs.push('PE '+e.stack.slice(0,600)));
 await p.route('**/*',r=>{const u=r.request().url();if(u.includes('three.min.js'))return r.fulfill({path:S+'/t/package/build/three.min.js',contentType:'text/javascript'});if(u.startsWith('file:'))return r.continue();return r.abort()});
 const t0=Date.now();await p.goto('file:///home/user/-/city-drive/index.html');
 try{await p.waitForFunction('window.__ready',null,{timeout:45000})}catch(e){console.log('not ready')}
 console.log('load',Date.now()-t0);
 // requestAnimationFrame を止めて手動で進める
 const jobs=JSON.parse(process.argv[3]||'[]');
 await p.evaluate(()=>{window.requestAnimationFrame=()=>0;window.cam=(x,y,z,a,b,c)=>{window.__c=[x,y,z,a,b,c];};window.at=(x,z,h)=>teleport(x,z,h);
  (0,eval)('const _mc=moveCam;moveCam=dt=>{_mc(dt);if(window.__c){const c=window.__c;camera.position.set(c[0],c[1],c[2]);camera.lookAt(c[3],c[4],c[5]);camera.getWorldDirection(camF);camF.y=0;camF.normalize()}}');});
 for(const j of jobs){const r=await p.evaluate(j=>{let out=(0,eval)(j.js||'0');for(let i=0;i<(j.n||0);i++)tick(1/30);cullT=0;tick(.001);renderer.render(scene,camera);const s=JSON.stringify([out,renderer.info.render.calls,renderer.info.render.triangles]);window.__img=null;return s},j).catch(e=>'ERR '+e.message.slice(0,600));console.log(j.f,r);
  if(j.f){await p.evaluate(()=>{renderer.render(scene,camera)});await p.screenshot({path:`${S}/${j.f}.png`})}}
 console.log([...new Set(errs)].filter(e=>!/ERR_FAILED|GPU stall/.test(e)).slice(0,8).join('\n'));await b.close()})();
