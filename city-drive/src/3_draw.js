/* ---------- 3. 素材（画像ファイルは使わず、その場で描く） ---------- */
const canvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const JP='"Hiragino Kaku Gothic ProN","Noto Sans JP","Noto Sans CJK JP","IPAPGothic",sans-serif';
function tex(c,rep=true){const t=new T.CanvasTexture(c);if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=min(maxAniso,rep?8:4);return t}
/* 1階のお店（4×4枚）。店名はすべて架空 */
const SHOPS=[['麺屋こまどり','#b8281e','#fff3d0','#2a1712'],['喫茶 月しずく','#5a3a22','#ffe9b8','#3a2415'],['ほしぞらマート','#1f7a4d','#fff','#e9f4ee'],['くすり みつば堂','#d9a400','#3b1b00','#f4f4f0'],
 ['居酒屋 よいどれ舟','#7c1f1a','#ffd67a','#2b1510'],['書店 灯台書房','#24476b','#fff','#d9d2c2'],['花 つゆくさ','#6d8f3a','#fff','#e8efe0'],['カラオケ うた丸','#8c2a86','#fff','#231a38'],
 ['FENWICK & MOSS','#16382a','#f0dfae','#16382a'],['The Gilded Otter','#14233f','#f1cf73','#14233f'],['PEMBLE TEA ROOMS','#6d1f28','#f7e8cf','#6d1f28'],['Marlow Books','#23262a','#f2efe6','#23262a'],
 ['CAPSTONE DELI','#7a3422','#fff4e0','#8b8272'],['Potomoor Coffee','#2f4b44','#fff','#8b8272'],['LARKSPUR GALLERY','#33363c','#f0eadb','#8b8272'],['Fifth & Elm Grill','#4a2430','#f3dfb8','#8b8272']];

/* お店は「手前の枠と看板」と「店内」の2枚に分け、奥行きのある店内として描く */
function shopTex(){const S=2048,Q=512,F=canvas(S,S),I=canvas(S,S),g=F.getContext('2d'),e=I.getContext('2d');
  const eat=[0,1,4,7,9,10,12,13,15];
  SHOPS.forEach((s,i)=>{const x=i%4*Q,y=(i>>2)*Q,jp=i<8,ea=eat.includes(i);
    // 店内（奥の壁）
    e.save();e.translate(x,y);e.beginPath();e.rect(0,0,Q,Q);e.clip();const wall=pick(ea?['#c9a878','#d8bd92','#b98d66','#c9bda0']:['#d9d2c2','#c9c6bd','#b8a78a','#e6e2d8']);const q=e.createLinearGradient(0,0,0,Q);q.addColorStop(0,wall);q.addColorStop(1,'#8a6a4c');e.fillStyle=q;e.fillRect(0,0,Q,Q);
    if(ea){for(let k=0;k<4;k++){e.fillStyle=pick(['#e8d9b8','#7c2c22','#2f4a52','#d8b25a']);const X=26+k*122+rr(-8,8),w=rr(50,90),h=rr(40,80);e.fillStyle='#2a1a12';e.fillRect(X-4,116,w+8,h+8);e.fillStyle=pick(['#c9b48a','#6d8a86','#a8503a','#e6dcc4','#384a5c']);e.fillRect(X,120,w,h)}
      e.fillStyle='#7a5232';e.fillRect(0,300,Q,14);e.fillStyle='#9a6a42';e.fillRect(0,314,Q,120);for(let k=0;k<16;k++){e.fillStyle='rgba(0,0,0,.18)';e.fillRect(k*32,314,2,120)}
      for(let k=0;k<26;k++){e.fillStyle=pick(['#5a7a4a','#a8432e','#d9c79a','#3a4a5a','#8a5a2a','#c98d3a']);const w=rr(7,13),h=rr(22,46);e.fillRect(10+k*19,300-h,w,h)}
      for(let k=0;k<4;k++){const X=60+k*125+rr(-20,20),Y=rr(300,325);const c=pick(['#2d3646','#5b2e2a','#4b4a3a','#30303a','#6e5a48']);e.fillStyle='#8a5f45';e.beginPath();e.ellipse(X,Y,17,21,0,0,TAU);e.fill();e.fillStyle='#1c1512';e.beginPath();e.ellipse(X,Y-7,19,17,0,PI,0);e.fill();e.fillStyle=c;e.beginPath();e.ellipse(X,Y+66,40,50,0,PI,0);e.fill();e.fillRect(X-40,Y+64,80,70)}
      e.fillStyle='#3a2416';e.fillRect(0,430,Q,82)}
    else{for(let r=0;r<5;r++){const Y=130+r*76;e.fillStyle='#6d5238';e.fillRect(8,Y,Q-16,7);e.fillStyle='rgba(0,0,0,.28)';e.fillRect(8,Y+7,Q-16,14);let u=14;while(u<Q-30){const w=i===5||i===11?rr(6,13):rr(12,30),h=rr(26,58);e.fillStyle=pick(i===6?['#e4567a','#f3c64a','#f0a6c0','#7aa04c','#fff2f0','#b06ad0','#4f7a36']:['#c9573a','#e2bf62','#56806a','#efe6d6','#7f4a58','#4c7290','#b7c4c9','#d98d4a','#2f3a4a']);e.fillRect(u,Y-h,w,h);e.fillStyle='rgba(255,255,255,.25)';e.fillRect(u+2,Y-h+3,2,h-8);u+=w+rr(1,6)}}}
    e.restore();
    // 手前：看板・枠・扉（ガラスの所は透明）
    g.save();g.translate(x,y);g.beginPath();g.rect(0,0,Q,Q);g.clip();const f=s[3],n=jp?4:3,top=124,bot=ea&&!jp?410:jp?470:418,w=(Q-24)/n;
    const R=(c,a,b,ww,h)=>{g.fillStyle=c;g.fillRect(a,b,ww,h)},shade=(a,b,ww,h)=>{const z=g.createLinearGradient(0,b,0,b+h);z.addColorStop(0,'rgba(255,255,255,.16)');z.addColorStop(.12,'rgba(255,255,255,0)');z.addColorStop(1,'rgba(0,0,0,.28)');g.fillStyle=z;g.fillRect(a,b,ww,h)};
    R(f,0,0,Q,Q);shade(0,0,Q,Q);g.globalCompositeOperation='destination-out';for(let k=0;k<n;k++){const X=12+k*w+5,door=k===i%n;g.fillRect(X,top,w-10,(door?492:bot)-top);}g.globalCompositeOperation='source-over';
    for(let k=0;k<n;k++){const X=12+k*w+5,door=k===i%n,H=(door?492:bot)-top;g.strokeStyle='rgba(0,0,0,.55)';g.lineWidth=5;g.strokeRect(X-1,top,w-8,H);g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=1.5;g.strokeRect(X-4,top-3,w-2,H+6);if(door){R('#b9a26a',X+w-32,300,5,64);R(f,X,418,w-10,10)}else if(!jp)R(f,X,top+58,w-10,6)}
    if(!jp){for(let k=0;k<n;k++){const X=12+k*w+5;if(k===i%n)continue;g.strokeStyle='rgba(255,255,255,.14)';g.lineWidth=2;g.strokeRect(X+10,bot+22,w-30,58);g.strokeStyle='rgba(0,0,0,.35)';g.strokeRect(X+13,bot+25,w-36,52)}}
    R(s[1],0,12,Q,96);shade(0,12,Q,96);R('rgba(0,0,0,.4)',0,108,Q,8);R('rgba(255,255,255,.2)',0,10,Q,3);
    g.fillStyle=s[2];g.textAlign='center';g.textBaseline='middle';let z=jp?62:58;const ft=()=>g.font=`${jp?900:700} ${z}px ${jp?JP:'Georgia,"Times New Roman",serif'}`;ft();while(g.measureText(s[0]).width>Q-60){z-=2;ft()}g.fillText(s[0],Q/2,62);
    if(i===0||i===4)for(let k=0;k<6;k++){R(i?'#27406b':'#8f2119',44+k*72,122,69,66);shade(44+k*72,122,69,66);g.fillStyle='#f3ead8';g.font='900 38px '+JP;g.fillText((i?'おさけやきとり':'らあめん営業中')[k],78+k*72,156)}
    if(i===2){R('#e8842c',0,92,Q,8);R('#fff',0,100,Q,5)}
    if(i===6||i===10||i===1)for(let k=0;k<16;k++){g.fillStyle=k%2?'#efe9dc':s[1];g.beginPath();g.moveTo(k*32,112);g.lineTo(k*32+32,112);g.lineTo(k*32+32,158);g.arc(k*32+16,158,16,0,PI);g.fill()}
    g.restore()});
  const o=c=>{const t=tex(c,false);t.anisotropy=min(maxAniso,8);return t};return mat('shop',[o(F),o(I)])}

/* 看板・標識・文字のまとめ画像（2048×2048） */
const SG={};      // 名前 → uv
function signTex(){const S=2048,c=canvas(S,S),g=c.getContext('2d');g.fillStyle='#222';g.fillRect(0,0,S,S);g.textAlign='center';g.textBaseline='middle';
  const put=(id,x,y,w,h,fn)=>{SG[id]=[x/S+.0006,1-(y+h)/S+.0006,(x+w)/S-.0006,1-y/S-.0006];g.save();g.translate(x,y);g.beginPath();g.rect(0,0,w,h);g.clip();fn(w,h);g.restore()};
  const V=['ラーメン','カラオケ','居酒屋','純喫茶','焼き鳥','整体院','まんが館','洋食屋','占いの館','夜カフェ','写真館','雀荘ツモ','寿司処','英会話','歯科','古着市場'];
  const VC=[['#c8201c','#ffe45c'],['#6d1fa0','#fff'],['#f3e8d2','#b01e14'],['#3b2415','#ffd98a'],['#e8641e','#fff'],['#f4f7f7','#15744f'],['#1b57b8','#fff'],['#0f7a62','#fff'],['#2b1258','#ff9ce6'],['#101626','#7fe8ff'],['#f8f8f4','#22314a'],['#0d5b36','#fff'],['#17324f','#fff'],['#ffcf22','#1b2c55'],['#e9f6fb','#1279b0'],['#e43d6f','#fff']];
  V.forEach((s,i)=>put('v'+i,i*128,0,128,512,(w,h)=>{g.fillStyle=VC[i][0];g.fillRect(0,0,w,h);g.strokeStyle=VC[i][1];g.lineWidth=5;g.strokeRect(8,8,w-16,h-16);g.fillStyle=VC[i][1];const n=s.length,z=min(96,440/n);g.font=`900 ${z}px ${JP}`;for(let k=0;k<n;k++){g.save();g.translate(w/2,h/2+(k-(n-1)/2)*z*1.08);if(s[k]==='ー')g.rotate(PI/2);g.fillText(s[k],0,0);g.restore()}}));
  const Hs=[['金魚湯','#1e66a8','#fff'],['スナック 紫陽花','#7a3d97','#ffe3ff'],['定食 ふくろう亭','#efe4c8','#8a2015'],['BAR 深海','#071a33','#61d6ff'],['質 まねき屋','#f7c600','#b01212'],['ゲーム パレット座','#e23b78','#fff'],['お好み焼 鉄丸','#201712','#ff9b3d'],['ビデオ 銀河堂','#192b6b','#ffe45c'],
   ['貸ビル 空室あり','#fff','#c42a1a'],['空き地通り商店街','#12653f','#fff'],['ネイル ルリ色','#f7d3df','#7d2348'],['うなぎ 川風','#4a2d1a','#ffe0a0'],['時計 トキワ堂','#e9e6dd','#223'],['餃子 三日月','#d42b1f','#fff'],['自転車 くるくる','#0f8c96','#fff'],['レコード 針音','#111','#ff5e4d']];
  Hs.forEach((s,i)=>put('h'+i,i%4*512,512+(i>>2)*128,512,128,(w,h)=>{g.fillStyle=s[1];g.fillRect(0,0,w,h);g.strokeStyle=s[2];g.lineWidth=5;g.strokeRect(7,7,w-14,h-14);g.fillStyle=s[2];let f=82;do{f-=2;g.font=`900 ${f}px ${JP}`}while(g.measureText(s[0]).width>w-44);g.fillText(s[0],w/2,h/2+3)}));
  // 案内標識（橋の方向など）
  const guide=(id,x,bg,rows,bd='#fff',fg='#fff')=>put(id,x,1024,512,256,(w,h)=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.strokeStyle=bd;g.lineWidth=7;g.strokeRect(9,9,w-18,h-18);g.fillStyle=fg;rows.forEach(([t,f,y])=>{let z=f;g.font=`900 ${z}px ${JP}`;while(g.measureText(t).width>w-50){z-=2;g.font=`900 ${z}px ${JP}`}g.fillText(t,w/2,y)})});
  guide('gT','0'*1,'#0b4ea2',[['↑ 東京',84,92],['TOKYO ・ 左側通行',42,186]]);guide('gL',512,'#00603a',[['↑ LONDON',78,92],['KEEP LEFT 左側通行',42,186]],'#ffd23e');
  guide('gD',1024,'#1c6b3c',[['↑ WASHINGTON',66,92],['KEEP RIGHT 右側通行',42,186]]);guide('gC',1536,'#ffd23e',[['⇄ 通行側が変わります',44,86],['LANE SIDE CHANGES',44,176]],'#1b1500','#1b1500');
  // 屋上広告
  [['炭酸水 シュワット','#0e8fd0','#fff'],['時を旅する腕時計 KOYOMI','#101318','#e9c878'],['歯みがき ミントン','#fff','#10a08a'],['眠らない街ラジオ 88.0','#e3322b','#fff']].forEach((s,i)=>put('b'+i,i*512,1280,512,256,(w,h)=>{const q=g.createLinearGradient(0,0,w,h);q.addColorStop(0,s[1]);q.addColorStop(1,i===2?'#d9f5ef':'#000');g.fillStyle=s[1];g.fillRect(0,0,w,h);g.globalAlpha=.45;g.fillStyle=q;g.fillRect(0,0,w,h);g.globalAlpha=1;g.fillStyle=s[2];g.globalAlpha=.18;for(let k=0;k<14;k++){g.beginPath();g.arc(rnd()*w,rnd()*h,rr(8,46),0,TAU);g.fill()}g.globalAlpha=1;const p=s[0].split(' ');let f=94;for(const[y,t]of[[p[1]?88:128,p[0]],[180,p.slice(1).join(' ')]]){f=94;do{f-=2;g.font=`900 ${f}px ${JP}`}while(g.measureText(t).width>w-50);g.fillText(t,w/2,y)}}));
  // 丸・三角などの標識 128px
  const m=(id,i,fn)=>put(id,i%16*128,1536+(i>>4)*128,128,128,fn),R1=(s,f=52)=>(w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);g.beginPath();g.arc(64,64,54,0,TAU);g.fillStyle='#fff';g.fill();g.lineWidth=13;g.strokeStyle='#d01f1f';g.stroke();g.fillStyle='#143c96';g.font=`900 ${f}px ${JP}`;g.fillText(s,64,68)};
  // ロンドンの吊り看板（架空の店）
  [['THE OLD','KETTLE','#14233f','#e6c98a',0],['FOX AND','LANTERN','#5d1a22','#f0dcae',1],['THE GREY','HERON','#16382a','#e9d9a8',2],['CROWN AND','ANCHOR LN.','#1d1b1a','#d8b25a',3]].forEach((s,i)=>put('pub'+i,(8+i)*128,1536+128,128,128,(w,h)=>{g.fillStyle=s[2];g.fillRect(0,0,w,h);g.strokeStyle=s[3];g.lineWidth=3;g.strokeRect(5,5,w-10,h-10);g.lineWidth=1;g.strokeRect(10,10,w-20,h-20);g.fillStyle=s[3];g.save();g.translate(64,48);g.lineWidth=4;g.beginPath();if(s[4]===0){g.ellipse(0,6,20,15,0,0,TAU);g.fill();g.beginPath();g.arc(0,-6,12,PI,0);g.stroke();g.beginPath();g.moveTo(18,2);g.lineTo(32,-8);g.stroke()}else if(s[4]===1){g.fillRect(-11,-12,22,28);g.beginPath();g.moveTo(-15,-12);g.lineTo(0,-24);g.lineTo(15,-12);g.fill();g.fillStyle=s[2];g.fillRect(-5,-6,10,16)}else if(s[4]===2){g.ellipse(-2,4,17,9,-.4,0,TAU);g.fill();g.beginPath();g.moveTo(10,-2);g.quadraticCurveTo(22,-14,10,-24);g.lineTo(28,-20);g.stroke();g.beginPath();g.moveTo(-2,12);g.lineTo(-2,24);g.stroke()}else{g.moveTo(0,-22);g.lineTo(0,20);g.moveTo(-18,6);g.quadraticCurveTo(0,30,18,6);g.moveTo(-9,-14);g.lineTo(9,-14);g.stroke()}g.restore();g.fillStyle=s[3];g.font='700 17px Georgia,serif';g.fillText(s[0],64,89);g.fillText(s[1],64,108)}));
  m('s40',0,R1('40'));m('s30',1,R1('30'));m('s20',2,R1('20'));
  m('stop',3,(w,h)=>{g.fillStyle='#d01f1f';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font=`900 38px ${JP}`;g.fillText('止まれ',64,66)});
  m('STOP',4,(w,h)=>{g.fillStyle='#c4161c';g.fillRect(0,0,w,h);g.strokeStyle='#fff';g.lineWidth=6;g.strokeRect(6,6,116,116);g.fillStyle='#fff';g.font='900 40px Arial,sans-serif';g.fillText('STOP',64,67)});
  m('mph',5,(w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);g.strokeStyle='#111';g.lineWidth=4;g.strokeRect(6,6,116,116);g.fillStyle='#111';g.font='900 22px Arial,sans-serif';g.fillText('SPEED',64,28);g.fillText('LIMIT',64,50);g.font='900 50px Arial';g.fillText('25',64,92)});
  m('bus',6,(w,h)=>{g.fillStyle='#c8201c';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='900 30px Arial';g.fillText('BUS',64,46);g.fillText('STOP',64,84)});
  put('plate',1024,1792,256,128,(w,h)=>{g.fillStyle='#eef0ea';g.fillRect(0,0,w,h);g.strokeStyle='#9aa39b';g.lineWidth=3;g.strokeRect(5,5,w-10,h-10);g.fillStyle='#14603a';g.font=`700 30px ${JP}`;g.fillText('三都 326',w/2,28);g.font=`900 72px Arial,sans-serif`;g.fillText('12-26',w/2+14,84);g.font=`700 34px ${JP}`;g.fillText('み',34,86)});
  m('vend',7,(w,h)=>{g.fillStyle='#eef4f6';g.fillRect(0,0,w,h);g.fillStyle='#cfe6f2';g.fillRect(10,10,w-20,74);for(let r=0;r<3;r++)for(let j=0;j<7;j++){g.fillStyle=pick(['#d8321f','#2a7fc4','#3b9b4a','#f0b429','#7a4a2a','#fff']);g.fillRect(14+j*14.500,14+r*24,9,18)}g.fillStyle='#333';g.fillRect(24,98,80,18)});
  m('phone',8,(w,h)=>{g.fillStyle='#b3151b';g.fillRect(0,0,w,h);g.fillStyle='#f3e9d0';g.fillRect(14,6,100,16);g.fillStyle='#9fb4bf';for(let r=0;r<5;r++)for(let j=0;j<3;j++)g.fillRect(16+j*34,30+r*19,28,15)});
  // 時計の文字盤 256px
  put('clock',0,1792,256,256,(w)=>{g.fillStyle='#8a7440';g.fillRect(0,0,w,w);g.beginPath();g.arc(128,128,116,0,TAU);g.fillStyle='#fbf3dc';g.fill();g.lineWidth=9;g.strokeStyle='#1d2a3a';g.stroke();g.translate(128,128);g.fillStyle='#1d2a3a';for(let i=0;i<12;i++){g.save();g.rotate(i*PI/6);g.fillRect(-5,-104,10,26);g.restore()}g.save();g.rotate(-1.1);g.fillRect(-6,-66,12,80);g.restore();g.rotate(.65);g.fillRect(-4,-96,8,114)});
  put('dest',256,1792,512,128,(w,h)=>{g.fillStyle='#111';g.fillRect(0,0,w,h);g.fillStyle='#ffd23e';g.font='900 64px Arial,sans-serif';g.fillText('27 Otter Hill',w/2,h/2+4)});
  put('ad',256,1920,512,128,(w,h)=>{g.fillStyle='#f3e3c0';g.fillRect(0,0,w,h);g.fillStyle='#7a1f2a';g.font='italic 900 56px Georgia,serif';g.fillText('Pemble Tea, always.',w/2,h/2)});
  const t=tex(c,false);t.anisotropy=min(maxAniso,8);return mat('sign',[t])}

/* 路面の文字（透明つき） */
const RD={};
function roadTex(){const c=canvas(1024,512),g=c.getContext('2d');g.textAlign='center';g.textBaseline='middle';g.fillStyle='#fff';
  const put=(id,x,y,w,h,s,f,o)=>{RD[id]=[x/1024,1-(y+h)/512,(x+w)/1024,1-y/512];g.save();g.translate(x+w/2,y+h/2);g.font=`900 ${f}px ${o?'Arial,sans-serif':JP}`;const m=g.measureText(s).width;g.scale(min(1.6,(w-10)/m),h/f*.92);g.fillText(s,0,f*.05);g.restore()};
  put('tomare',0,0,256,256,'止まれ',80);put('n40',256,0,192,256,'40',110,1);put('n30',448,0,192,256,'30',110,1);put('look',640,0,384,128,'LOOK RIGHT',60,1);put('slow',640,128,384,128,'SLOW',80,1);
  put('STOP',0,256,320,256,'STOP',100,1);
  const arrow=(id,x,t)=>{RD[id]=[x/1024,0,(x+128)/1024,.5];g.save();g.translate(x+64,256);g.lineWidth=16;g.strokeStyle='#fff';g.beginPath();if(t===0){g.moveTo(0,250);g.lineTo(0,70);g.stroke();g.beginPath();g.moveTo(-34,90);g.lineTo(0,6);g.lineTo(34,90);g.fill()}else{g.moveTo(-14*t,250);g.lineTo(-14*t,120);g.quadraticCurveTo(-14*t,86,10*t,84);g.stroke();g.beginPath();g.moveTo(8*t,40);g.lineTo(60*t,84);g.lineTo(8*t,130);g.fill()}g.restore()};
  arrow('up',330,0);arrow('rt',470,1);arrow('lt',610,-1);
  const t=tex(c,false);t.anisotropy=maxAniso;return t}
const softTex=()=>{const c=canvas(64,64),g=c.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.3,'rgba(255,255,255,.5)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64);return new T.CanvasTexture(c)};

