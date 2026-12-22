const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const KS=t=>t<1.55?1:t<1.95?3:t<2.5?5:t<3.6?3:t<3.75?4:t<4.6?3:t<7.2?4:t<8.7?2:t<9.2?4:t<10.18?2:t<10.7?4:t<12.45?2:t<13.05?5:t<13.6?3:2;
const [,,mode,...a]=process.argv;(async()=>{
const sv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURI(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.woff2':'font/woff2'}[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)}).listen(0);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();
p.on('console',m=>m.type()=='error'&&console.log(m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${sv.address().port}/index.html`);await p.waitForFunction('window.ready',null,{timeout:60000});
const list=mode=='still'?a.map(x=>Math.round(x*60)):Array.from({length:900},(_,i)=>i).filter(i=>i%+a[1]==+a[0]);
const dir=mode=='still'?'still':'frames';fs.mkdirSync(dir,{recursive:true});const t=Date.now();
for(const n of list){if(mode!='still'&&fs.existsSync(`${dir}/${String(n).padStart(4,'0')}.jpg`))continue;const f=`${dir}/${String(n).padStart(4,'0')}.jpg`;const d=await p.evaluate(([n,k])=>renderFrame(n,60,k),[n,mode=='still'?3:KS(n/60)]);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))}
console.log('done',list.length,(Date.now()-t)/list.length,'ms/f',JSON.stringify(await p.evaluate('info')));await b.close();sv.close()})();
