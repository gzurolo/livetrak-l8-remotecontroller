// A made-up L-8 for trying the website without a mixer. Speaks the same line protocol as l8usb (see ../l8usb.c).
// All values, names and levels in here are invented. Nothing is read from a real mixer.
import readline from 'node:readline';
const VERSION=9,BASE=0xC0400000,mem=Buffer.alloc(0x400000),at=a=>a-BASE;
const set=(a,v)=>mem.writeInt32LE(v,at(a)),get=a=>mem.readInt32LE(at(a)),setF=(a,x)=>mem.writeFloatLE(x,at(a)),getF=a=>mem.readFloatLE(at(a));
const SCENE=0xC0416330,EXTRA=0xC0416694,COMP=0xC04B1BA8,CSTATE=COMP+16,LAMPS=0xC0436768,TABLE=0xC053D320,LEVELS=0xC043C418,TYPE=0xC0416638,NUMBER=0xC04168A0,LCD=0xC0435F00;
const OCT=20*Math.log10(2),coef=ms=>1-Math.exp(-8/48000/(ms/1000));
const RATIO=[1.5,2,3,4,6,10,20,1000],ATTACK=[.5,1,1.5,2,3,4,5,7,10,15,20,30,40,60,80,100],RELEASE=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000];
const PAIRS=[[0],[1],[2],[3],[4],[5],[6,7],[8,9]],channelOf=slot=>slot<6?slot:slot<8?6:7;

// ---------- Start values: a small made-up band ----------
// name, faders (master, A, B, C), pan, low, mid, high, effect send, low cut
const BAND=[['Kick',[100,90,70,64],48,36,26,33,0,0],['Snare',[92,80,70,60],52,30,33,34,12,1],['Bass',[96,94,84,70],48,34,30,28,0,0],['Guitar',[86,70,96,60],24,28,33,32,14,1],
  ['Lead Vox',[104,100,100,104],48,27,33,35,28,1],['Choir',[88,80,84,94],70,26,31,35,30,1],['Keys',[84,74,70,80],48,30,28,32,16,0],['Tracks',[78,60,60,50],48,30,30,30,0,0]];
const COLOUR=[1,1,2,4,6,6,5,0]; // 0 = no colour
BAND.forEach(([name,f,pan,low,mid,high,send,lc],c)=>{for(const s of PAIRS[c]){const k=SCENE+48*s;set(k+8,high);set(k+16,mid);set(k+24,low);set(k+32,pan);set(k+36,send);set(k+40,lc);f.forEach((v,m)=>set(0xC0416540+48*m+4*s,v));}
  const b=Buffer.alloc(16);b[0]=0xC0|COLOUR[c]<<1;b.write(name.slice(0,15),1);b.copy(mem,at(EXTRA+224+16*c));});
set(0xC0416630,96);[88,70,76,84].forEach((v,m)=>set(0xC0416680+4*m,v));set(TYPE,3);for(let i=0;i<8;i++){set(0xC041663C+8*i,50);set(0xC0416640+8*i,40);}
set(NUMBER,7);set(NUMBER+4,0b0000111);set(0xC04B19CC,VERSION);
for(let i=0;i<128;i++) setF(TABLE+4*i,1-i/127); // any falling curve will do, the server only looks values up in it
const MONITOR=[96,84,70];
// Compressor: steps and fine values are in the scene block, the calculated numbers in the state
const FINE={2:14,3:15,4:7,5:13},xb=(c,i)=>mem[at(EXTRA+16*c+i)];
const setComp=(c,q,v,fine=0)=>{const o=at(EXTRA+16*c),k=CSTATE+36*c;if(!(mem[o]&128)) mem.set([128,20,3,0,8,6],o);if(q===0) mem[o]=128|v;else{mem[o+q]=v;if(FINE[q]) mem[o+FINE[q]]=fine;}
  set(k,mem[o]&1);setF(k+4,-mem[o+1]/OCT);setF(k+8,xb(c,14)>=10?1-10/xb(c,14):1-1/RATIO[mem[o+2]]);setF(k+12,(mem[o+3]*.5+xb(c,15)/10)/OCT);setF(k+28,coef(ATTACK[mem[o+4]]+xb(c,7)/10));setF(k+32,coef(RELEASE[mem[o+5]]+xb(c,13)*(mem[o+5]>11?2:1)));};
// Fine EQ values from version 1.49 on: frequency in Hz (low cut, low, mid, high, point 1-3), gain as 4*step+tenths (high, mid, low, point 1-3)
const fineHz=(c,i,v)=>mem.writeUInt16LE(v,at(EXTRA+352+20*c+2*i)),fineDb=(c,i,v)=>{mem[at(EXTRA+366+20*c+i)]=v;},point=(c,i)=>{const o=at(EXTRA+128+12*c+4*i);if(!mem[o+1]) mem.set([0,69,30,29],o);return o;};
const setHz=(p,hz)=>{const c=p&7,i=p>>3,step=Math.max(1,Math.min(120,1+Math.round(12*Math.log2(hz/20))));if(hz<20) return;fineHz(c,i,hz);if(i<4) mem[at(EXTRA+16*c+8+i)]=step;else mem[point(c,i-4)+1]=step;};
const setDb=(p,t)=>{const c=p&7,i=p>>3,step=t/5|0;if(t>300) return;fineDb(c,i,t%5?4*step+t%5:0);if(i<3) PAIRS[c].forEach(q=>set(SCENE+48*q+8+8*i,step));else mem[point(c,i-3)+2]=step;};
for(let c=0;c<8;c++) [0,20,3,0,8,6].forEach((v,q)=>setComp(c,q,v));
[[0,[1,14,3,6,8,5]],[2,[1,18,3,8,9,7]],[4,[1,20,3,10,6,5]]].forEach(([c,l])=>l.forEach((v,q)=>setComp(c,q,v)));
// three free EQ points per channel: on, frequency 1-120, gain 0-60 (30 = 0 dB), Q 1-80
mem.set([1,43,23,40, 1,86,37,30, 0,69,30,29],at(EXTRA+128+12*4));

// ---------- Display: 96 x 64 dots, the word SIMULATOR in our own letters ----------
const FONT={S:'0111110000011100000111110',I:'1111100100001000010011111',M:'1000111011101011000110001',U:'1000110001100011000101110',L:'1000010000100001000011111',A:'0111010001111111000110001',T:'1111100100001000010000100',O:'0111010001100011000101110',R:'1111010001111101001010001'};
const dot=(x,y)=>{mem[at(LCD)+96*(y>>3)+x]|=1<<(y&7);};
[...'SIMULATOR'].forEach((z,n)=>[...FONT[z]].forEach((b,i)=>{if(+b) for(let q=0;q<2;q++) dot(8+9*n+i%5,26+2*(i/5|0)+q);}));
for(let x=2;x<94;x++){dot(x,18);dot(x,44);}

// ---------- Buttons and lamps ----------
const track=[2,2,2,2,2,2,0,0,0];let page=1,rec=0;
const lamp=(n,on)=>{mem[at(LAMPS)+2*n]=on?16:0;mem[at(LAMPS)+2*n+1]=0;};
function lamps(){mem.writeInt16LE(page,at(0xC0584224));track.forEach((z,i)=>{lamp(118+i,z===2);lamp(127+i,z===1);});for(let i=228;i<238;i++) lamp(i,false);
  if(page===3) lamp(228+get(TYPE),true);if(page===1){lamp(237,rec);lamp(236,rec===2);}if(page===4&&get(NUMBER)<7) lamp(228+get(NUMBER),true);}
lamps();

// ---------- Levels ----------
const BEAT=60/112,PEAK=[-7,-9,-12,-15,-9,-17,-16,-20],hit=(t,every,shift,decay)=>Math.exp(-(((t/BEAT-shift)%every+every)%every)*BEAT/decay);
const phrase=(t,a,b)=>Math.max(0,Math.min(1,1.5*Math.sin(t*a)+.7*Math.sin(t*b+1)+.6))*.8+.2;
const loudness=[t=>hit(t,2,0,.10)+.6*hit(t,4,2.5,.10),t=>hit(t,2,1,.09),t=>.45+.55*hit(t,1,0,.3),t=>.35+.5*hit(t,.5,0,.16),t=>phrase(t,.9,3.7)*(.75+.25*Math.sin(t*11)),t=>phrase(t,.45,2.1)*(.7+.3*Math.sin(t*9)),t=>.45+.3*Math.sin(t*1.3)+.1*hit(t,1,0,.3),t=>.5+.25*hit(t,1,0,.2)];
const db=x=>x>0?20*Math.log10(x):-120,word=x=>Math.min(2147483648,Math.round(2147483648*10**(x/20))),fader=w=>w?(w-94)*(w>54?.25:.75)-(w>54?0:20):-120;
const reduction=Array(8).fill(0);
function levels(){const t=Date.now()/1000;let master=0,effect=0;for(let c=0;c<8;c++){const x=PEAK[c]+Math.max(-90,db(Math.min(1.05,loudness[c](t)+.0003))),k=CSTATE+36*c;
    const over=x/OCT-getF(k+4),want=get(k)?Math.max(0,over*getF(k+8)):0;reduction[c]+=(want-reduction[c])*(want>reduction[c]?.7:.2);setF(k+16,reduction[c]);
    const y=x+(get(k)?(getF(k+12)-reduction[c])*OCT:0);
    PAIRS[c].forEach((s,side)=>{const wobble=side?.6*Math.sin(t*5):0,out=get(SCENE+48*s)?-120:y+wobble+fader(get(0xC0416540+4*s));mem.writeUInt32LE(word(x+wobble),at(LEVELS+56+4*s));mem.writeUInt32LE(word(out),at(LEVELS+4*s));if(!side){master+=10**(out/10);effect+=10**((out+get(SCENE+48*s+36)-50)/10);}});}
  const e=get(0xC041667C)?-120:10*Math.log10(effect+1e-12)+fader(get(0xC0416680)),m=get(0xC0416634)?-120:10*Math.log10(master+10**(e/10))+fader(get(0xC0416630));
  [e,e-.7,m,m-.5].forEach((x,i)=>mem.writeUInt32LE(word(Math.max(-120,x)),at(LEVELS+40+4*i)));}

// ---------- Processor load: made-up counters ----------
const start=Date.now();let last=0,free=0,busy=0,blocks=0;
function load(){const now=((Date.now()-start)*300000),d=now-last;last=now;let on=0;for(let c=0;c<8;c++) on+=get(CSTATE+36*c)?1:0;const q=.4+.004*on;free+=d*(.8-q);busy+=d*q;blocks+=d/400000;
  [[0xC04B1A00,now],[0xC04B1A04,free],[0xC04B19F8,busy],[0xC04B19FC,blocks],[0xC04B1A0C,400000*(q+.05)]].forEach(([a,v])=>mem.writeUInt32LE(Math.round(v)%4294967296,at(a)));}

// ---------- Protocol ----------
let count=0,scene=null;
const run={0:(p,x,v)=>set(p===10?0xC041667C:p===11?0xC0416634:SCENE+48*p,v),1:(p,x,v)=>set(0xC0416540+48*x+4*p,v),2:(p,x,v)=>set(0xC0416630,v),3:(p,x,v)=>set(0xC0416680+4*x,v),4:(p,x,v)=>set(SCENE+48*p+36,v),5:(p,x,v)=>set(SCENE+48*p+32,v),6:(p,x,v)=>{set(SCENE+48*p+8+8*x,v);fineDb(channelOf(p),x,0);},7:(p,x,v)=>set(SCENE+48*p+40,v),
  9:p=>{if(p>=51) page=[2,3,4,1][p-51];else if(p>=19&&p<28) track[p-19]=(track[p-19]+1)%3;else if(p>=43&&p<51){if(page===3) set(TYPE,p-43);if(page===1&&p===49) rec=1;if(page===1&&p===48) rec=2;if(page===1&&p===47) rec=0;}},
  11:(p,x,v)=>set(TYPE,v),12:(p,x,v)=>{if(x*128+v<=100) set(0xC041663C+8*get(TYPE)+4*p,x*128+v);},13:(p,x,v)=>{if(get(NUMBER+4)>>v&1) set(NUMBER,v);},
  14:(p,x,v)=>{if(p===0) scene=[];if(scene?.length===p) scene.push(x*128+v);else scene=null;},15:()=>{if(scene?.length===216) scene.forEach((w,i)=>set(SCENE+4*i,w));scene=null;},16:(p,x,v)=>setComp(p,x,v),18:(p,x,v)=>{mem[at(EXTRA+16*p+8+x)]=v;if(x<4) fineHz(p,x,0);},
  19:(p,x,v)=>{mem[point(p,x>>2)+(x&3)]=v;if((x&3)===1) fineHz(p,4+(x>>2),0);if((x&3)===2) fineDb(p,3+(x>>2),0);},20:(p,x,v)=>{mem[at(EXTRA+224+p)]=x<<4|v;},21:(p,x,v)=>{mem[at(EXTRA+16*p+6)]=v+1;},
  22:(p,x,v)=>setHz(p,x*128+v),23:(p,x,v)=>setDb(p,x*128+v),24:(p,x,v)=>setComp(p&7,p>>3,x,v)};
readline.createInterface({input:process.stdin}).on('line',line=>{const [cmd,a,b]=line.split(' ');
  if(cmd==='r'){const adr=parseInt(a,16),n=+b;if(adr===0xC081AFB4){const q=Buffer.alloc(12);MONITOR.forEach((w,i)=>q.writeFloatLE(getF(TABLE+4*(127-w)),4*i));return console.log('d '+q.toString('hex'));}
    if(adr===LEVELS) levels();if(adr===0xC04B19F0) load();return console.log('d '+mem.subarray(at(adr),at(adr)+n).toString('hex'));}
  const op=a>>8,p=a&255,x=b>>8,v=b&255;count++;const pair=(op<=1&&p<10||op===4)&&p>=6;for(const s of pair?[p,p+1]:[p]) run[op]?.(s,x,v);lamps();console.log('k '+count+' '+count);});
