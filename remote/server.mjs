// L-8 remote: serves the website and passes commands on to l8usb. No extra packages needed. Names in the code are German.
import http from 'node:http';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';
import {spawn} from 'node:child_process';import {randomInt,randomUUID,timingSafeEqual} from 'node:crypto';import {fileURLToPath} from 'node:url';
const HIER=path.dirname(fileURLToPath(import.meta.url)),PORT=+(process.env.L8_PORT||8088),NUR_MAC=process.env.L8_NUR_MAC==='1';
const CODEDATEI=process.env.L8_CODEDATEI||path.join(HIER,'zugangscode.txt');
let code='';try{code=fs.readFileSync(CODEDATEI,'utf8').trim();}catch{}
if(!/^\d{6}$/.test(code)){code=String(randomInt(0,1e6)).padStart(6,'0');fs.writeFileSync(CODEDATEI,code+'\n',{mode:0o600});}

// ---------- USB helper: one request after the other ----------
const HELFER=process.env.L8_HELFER?process.env.L8_HELFER.split(' '):[path.join(HIER,'l8usb')];
let kind=null,puffer='';const warte=[];
function helfer(){if(kind) return kind;const k=kind=spawn(HELFER[0],HELFER.slice(1),{stdio:['pipe','pipe','inherit']});puffer='';
  k.stdout.on('data',d=>{puffer+=d;let i;while((i=puffer.indexOf('\n'))>=0){const z=puffer.slice(0,i);puffer=puffer.slice(i+1);warte.shift()?.(z);}});
  const aus=()=>{if(kind===k){kind=null;while(warte.length) warte.shift()('e Hilfsprogramm beendet');}};k.on('exit',aus);k.on('error',aus);k.stdin.on('error',()=>{});return k;}
const frage=z=>new Promise((ok,nein)=>{const k=helfer();warte.push(a=>a[0]==='e'?nein(Error(a.slice(2))):ok(a.slice(2)));k.stdin.write(z+'\n');});
const lies=async(adr,n)=>{let h='';for(let o=0;o<n;o+=56) h+=await frage('r '+(adr+o).toString(16)+' '+Math.min(56,n-o));return Buffer.from(h,'hex');};

// ---------- State ----------
const BLOCK=0xC0416330,LEN=0x360;let stand={ok:false,grund:'Verbinde mit dem L-8 …'},text='';const zuhoerer=new Set();
async function hole(){const n0=byNr,b=await lies(BLOCK,LEN),z=await lies(0xC0419DBC,28),w=a=>b.readInt32LE(a-0x6330);
  const k=[];for(let i=0;i<10;i++){const a=0x6330+48*i;k.push({mute:w(a),sperre:w(a+4),high:w(a+8),mid:w(a+16),low:w(a+24),pan:w(a+32),efx:w(a+36),lc:w(a+40),f:[0,1,2,3].map(m=>w(0x6540+48*m+4*i))});}
  const mehr=fassung<3?{}:await holeMehr(w);
  byPruefe(b,k,mehr,n0);if(F9()) mehr.fein=feinIst(byG(leseX(zRoh,Array.from({length:216},(_,i)=>b.readInt32LE(4*i)))),mehr.eqf,mehr.q);if(fassung>=8){qSchutz(mehr);nbPruefe();}return{ok:true,fassung,rueck:1,...(F10()?{gl:glNr}:{}),quelle:[w(0x647C),w(0x64DC)],an:ansicht,by:{e:by.e.map(x=>x?1:0),k:by.k.map(x=>x?1:0)},...mehr,k,pm:z.readUInt32LE(0)&3,paare:z.readUInt32LE(24),efx:{mute:w(0x667C),f:[0,1,2,3].map(m=>w(0x6680+4*m))},master:{mute:w(0x6634),f:w(0x6630)}};}
// From test version 3 on: display page, lamps, effect, scenes in the L-8, processor load
let fassung=2,last=null,lastText=null,lastZeit=0;
const LAMPEN=0xC0436854; // lamp n is at C0436768+2n, here from 118 on
async function holeMehr(w){const l=await lies(LAMPEN,240),se=await lies(0xC0584224,2),sz=await lies(0xC04168A0,8),an=n=>l[2*(n-118)]?l[2*(n-118)+1]?2:1:0,t=w(0x6638);
  // Tracks 1-8 and master: 0 off, 1 PLAY (green), 2 REC (red)
  const spur=Array.from({length:9},(_,i)=>an(118+i)?2:an(127+i)?1:0),fn=Array.from({length:8},(_,i)=>an(228+i)||(i===5?an(236):i===6?an(237):0));
  if(Date.now()-lastZeit>1000){lastZeit=Date.now();await messe();}
  const eqf=fassung<7?{}:fassung<8?{eqf:await holeEqf()}:await holeZusatz();
  const kp=fassung<5?{}:await holeKomp(F9()?zRoh:null);
  return{...kp,...eqf,seite:se.readInt16LE(0),spur,fn,typ:t,regler:t>=0&&t<8?[w(0x663C+8*t),w(0x6640+8*t)]:[0,0],szene:sz.readInt32LE(0),belegt:sz.readUInt32LE(4),last:lastText};}
// From test version 5 on: compressors. Per channel on, threshold, ratio, makeup, speed in the steps of the commands, plus the gain reduction in dB
const OKT=20*Math.log10(2),VERH=[1.5,2,3,4,6,10,20,1000],KOEF=t=>1-Math.exp(-8/48000/(t/1000)),TEMPO=[2,10,30].map(KOEF);
const ATT=[.5,1,1.5,2,3,4,5,7,10,15,20,30,40,60,80,100].map(KOEF),REL=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000].map(KOEF);
const naechste=(l,x)=>l.reduce((b,y,i)=>Math.abs(y-x)<Math.abs(l[b]-x)?i:b,0);
async function holeKomp(z){if(F9()&&!z) z=await liesZ(128);const b=await lies(0xC04B1BA8,304),f=(c,i)=>b.readFloatLE(16+36*c+4*i);
  return{schutz:b.readUInt32LE(8)?1:0,komp:Array.from({length:8},(_,c)=>[b.readUInt32LE(16+36*c)?1:0,Math.round(-f(c,1)*OKT),naechste(VERH.map(v=>1-1/v),f(c,2)),Math.round(f(c,3)*OKT*2),...(fassung<6?[naechste(TEMPO,f(c,7)),0]:[naechste(ATT,f(c,7)),naechste(REL,f(c,8))]),Math.round(f(c,4)*OKT*2)/2].map((v,i)=>z&&i>0&&i<6?leseKb(z,c)[i]:v))};}
// From version 1.47 on: low cut, low, mid, high per channel as a step (0 default, else 20 Hz * 2^((n-1)/12)) and Q of mid (0 default, else 0.2 * 2^((n-1)/12))
const EQB=[[13,60],[13,61],[29,109],[81,117],[1,69]],eqOk=(q,v)=>Number.isInteger(v)&&(v===0||v>=EQB[q][0]&&v<=EQB[q][1]);
async function holeEqf(){const b=await liesZ(128);return Array.from({length:8},(_,c)=>EQB.map((_,q)=>{const v=b[16*c+8+q];return eqOk(q,v)?v:0;}));}
// From version 1.48 on: knee per channel (0 = default 6 dB, else dB + 1), three free EQ points [on, frequency, gain, Q], names and hiding in the scene block, MONITOR OUT A-C (read only)
const ZUSATZ=0xC0416694,QGR=[[0,1],[1,120],[0,60],[1,80]],QSTD=[0,69,30,29];let monT=null,nbRoh=null;
const leseEqf=b=>Array.from({length:8},(_,c)=>EQB.map((_,q)=>{const v=b[16*c+8+q];return eqOk(q,v)?v:0;})),leseKn=b=>Array.from({length:8},(_,c)=>{const v=b[16*c+6];return v>=1&&v<=13?v-1:6;});
const leseQ=b=>Array.from({length:8},(_,c)=>[0,1,2].map(p=>{const o=128+12*c+4*p;if(!b[o+1]) return[...QSTD];return QGR.map(([u,g],i)=>{const v=i?b[o+i]:b[o]&1;return v>=u&&v<=g?v:QSTD[i];});}));
// From version 1.49 on (level 9): fine values next to the steps, per channel h: low cut, low, mid, high, points 1-3 in Hz (0 = only the step counts), g: high, mid, low, points 1-3 in tenths of a dB (150 = 0 dB),
// k: ratio in tenths (201 = limit), makeup in tenths of a dB, attack in tenths of a ms, release in ms.
const F9=()=>fassung>=9,ZLEN=()=>F9()?512:352,PKAN=[0,1,2,3,4,5,6,8],HZSTD=[75,100,2500,10000],HZB=[...EQB.slice(0,4),[1,120],[1,120],[1,120]].map(b=>b.map(n=>Math.round(20*2**((n-1)/12))));
const VZ=[15,20,30,40,60,100,200,201],AZ=[5,10,15,20,30,40,50,70,100,150,200,300,400,600,800,1000],RZ=[30,40,60,80,110,145,180,220,300,440,600,800,1000,1300,1600,2000],KB=[[10,201],[0,120],[5,1000],[30,2000]];
const leseKb=(b,c)=>b[16*c]&128?[b[16*c]&1,...[50,7,24,15,15].map((g,i)=>Math.min(g,b[16*c+1+i]))]:[0,20,3,0,8,6];
const leseX=(b,w)=>Array.from({length:8},(_,c)=>{const f=352+20*c,k=leseKb(b,c),z=16*c,d=(o,s)=>{const r=b[o]-4*s;return 5*s+(s<60&&r>0&&r<5?r:0);},v=b[z+14],m=b[z+15];
  return{h:[0,1,2,3,4,5,6].map(i=>{const x=b.readUInt16LE(f+2*i);return x>=20&&x<20480?x:0;}),g:[...[2,4,6].map((e,i)=>d(f+14+i,w[12*PKAN[c]+e])),...[0,1,2].map(p=>{const o=128+12*c+4*p;return d(f+17+p,b[o+1]&&b[o+2]<61?b[o+2]:30);})],
    k:[v>=10&&v<=200?v:VZ[k[2]],Math.min(120,5*k[3]+(m<5?m:0)),Math.min(1000,AZ[k[4]]+b[z+7]),b.rel?.[c]||Math.min(2000,RZ[k[5]]+b[z+13]*(k[5]>11?2:1))]};});
const byG=l=>{l.forEach((x,c)=>{if(by.e[c]) x.g.splice(0,3,...(by.f[c]||by.e[c][0].slice(0,3).map(v=>5*v)));});return l;};
const feinIst=(x,eqf,q)=>x.map((l,c)=>({...l,h:l.h.map((v,i)=>{const s=i<4?eqf[c][i]:q[c][i-4][1];return v||(s?Math.round(20*2**((s-1)/12)):HZSTD[i]);})}));
const hoechste=(l,v)=>l.reduce((b,y,i)=>y<=v?i:b,0);
// Command from the website -> command on the wire [op, slot, extra, value]
function leitung([o,c,z,v]){if(o===22) return z<4&&v===HZSTD[z]?[18,c,z,0]:[22,c+8*z,v>>7,v&127];if(o===23) return[23,c+8*z,v>>7,v&127];if(o!==24) return[o,c,z,v];if(F10()) return[25,c+8*[0,1,2,4][z-2],v>>7,v&127];
  const s=z===2?v>200?7:naechste(VZ.slice(0,7),v):z===3?Math.floor(v/5):hoechste(z===4?AZ:RZ,v),f=z===2?v>200?0:v:z===3?v%5:z===4?v-AZ[s]:Math.round((v-RZ[s])/(s>11?2:1));return[24,c+8*z,s,f];}
// From version 1.50 on (level 10) the extra values are packed in the scene block, 48 bytes per channel, each value only once in its exact unit. Layout: feld.s in the firmware sources.
// The rest of this program works with the layout of 1.49. altForm translates when reading, neuForm the commands: field = 0 ratio, 1 makeup, 2 attack, 3 threshold, 4 release, 5 knee, 6 on,
// 7-10 low cut, low, mid, high, 11 Q of mid, 12/16/20 points 1-3 (Hz, on, gain, Q), 24 GAIN target
const F10=()=>fassung>=10,stHz=s=>s?Math.round(20*2**((s-1)/12)):0,hzSt=h=>h?Math.max(1,Math.min(120,Math.round(12*Math.log2(h/20))+1)):0;
function altForm(b){const z=Buffer.alloc(512);for(let c=0;c<8;c++){const q=48*c,o=16*c,f=352+20*c,u=i=>b.readUInt16LE(q+i),hz=i=>{const h=u(i)&32767;return h>=20&&h<20480?h:0;},a=u(2)&1023;
    if(a){const v=u(0)&255,m=Math.min(120,u(0)>>8&127),t=u(4)&2047,i=hoechste(AZ,a),j=hoechste(RZ,t);z.set([128|u(4)>>15,u(2)>>10,v>200?7:naechste(VZ.slice(0,7),v),Math.floor(m/5),i,j],o);z[o+7]=Math.max(0,a-AZ[i]);z[o+13]=Math.max(0,Math.round((t-RZ[j])/(j>11?2:1)));z[o+14]=v>200?0:v;z[o+15]=m%5;}
    z[o+6]=u(4)>>11&15;for(let i=0;i<4;i++){const h=hz(6+2*i);z[o+8+i]=hzSt(h);z.writeUInt16LE(h,f+2*i);}z[o+12]=b[q+17]&127;z.set(b.subarray(q+14,q+17),f+14);
    for(let p=0;p<3;p++){const x=u(18+4*p),y=u(20+4*p),h=hz(18+4*p)||1016,g=y?Math.min(300,y&511):150,s=Math.floor(g/5);z.set([x>>15,hzSt(h),s,y>>9||29],128+12*c+4*p);z.writeUInt16LE(h,f+8+2*p);z[f+17+p]=g%5?4*s+g%5:0;}
    z.set(b.subarray(q+32,q+48),224+o);}return z;}
const feld=(c,f,v)=>[24,c+8*f,v>>7,v&127];
function neuForm(op,p,z,w){const c=p&7,q=p>>3;switch(op){
  case 16:return feld(p,[6,3,0,1,2,4][z],[w,w,VZ[w],5*w,AZ[w],RZ[w]][z]);case 18:return feld(p,7+z,z<4?stHz(w):w);case 19:return feld(p,12+4*(z>>2)+[1,0,2,3][z&3],[w,stHz(w),5*w,w][z&3]);case 21:return feld(p,5,w+1);
  case 22:return feld(c,q<4?7+q:12+4*(q-4),z*128+w);case 23:return q<3?null:feld(c,14+4*(q-3),z*128+w);case 24:return feld(c,[0,0,0,1,2,4][q],q===2?z===7?201:w||VZ[z]:q===3?5*z+w:q===4?AZ[z]+w:RZ[z]+w*(z>11?2:1));case 25:return[24,p,z,w];}return null;}
const liesZ=async n=>{if(!F10()) return lies(ZUSATZ,n);const b=altForm(gRoh=await lies(ZUSATZ,384)).subarray(0,n);b.rel=Array.from({length:8},(_,c)=>gRoh.readUInt16LE(48*c+2)&1023?Math.max(30,Math.min(2000,gRoh.readUInt16LE(48*c+4)&2047)):0);return b;};let gRoh=null;
// From version 1.50 on the GAIN targets are also in the L-8, 6 half words: bits 0-11 tenths of a degree, bit 12 Hi-Z or -26 dB, bit 13 present. glNr counts how often a scene with other targets was loaded on the mixer.
let glNr=0;const nbTeil=b=>F10()?Buffer.concat([b.subarray(224,352),...[0,1,2,3,4,5].map(c=>gRoh.subarray(48*c+30,48*c+32))]):b.subarray(224,352);
let zRoh=null;async function holeZusatz(){const b=zRoh=await liesZ(ZLEN());nbRoh=nbTeil(b);let mon=null;
  if(monT) try{const m=await lies(0xC081AFB4,12);mon=[0,1,2].map(i=>127-monT.reduce((b,y,n)=>(d=>d<0||d===0&&y<.5)(Math.abs(y-m.readFloatLE(4*i))-Math.abs(monT[b]-m.readFloatLE(4*i)))?n:b,0));}catch{}
  return{eqf:leseEqf(b),kn:leseKn(b),q:leseQ(b),mon};}
async function messe(){const b=await lies(0xC04B19F0,32),u=o=>b.readUInt32LE(o),j={z:Date.now(),t:u(16),f:u(20),s:u(8),n:u(12)};const a=last;last=j;if(!a||j.z-a.z>8000){lastText=null;return;}
  const d=k=>(j[k]-a[k])>>>0;if(!d('t')) return;const p=x=>Math.max(0,Math.min(100,Math.round(1000*x)/10));lastText={ges:p(1-d('f')/d('t'))};
  if(fassung>=4&&d('n')) Object.assign(lastText,{ton:p(d('s')/d('t')),spitze:p(u(28)/(d('t')/d('n')))});}
const schreib=(r,t)=>{if(r.writableLength<65536) r.write(t);};
function sende(neu){const t=JSON.stringify(neu);stand=neu;if(t===text) return;text=t;for(const r of zuhoerer) schreib(r,t+'\n');}
const pause=ms=>new Promise(r=>setTimeout(r,ms));
let geprueft=false;
async function runde(){for(;;){if(!zuhoerer.size){geprueft=false;stand={ok:false,grund:'Verbinde mit dem L-8 …'};await pause(100);continue;}
  try{if(!geprueft){const a=(await frage('s 2048 0')).split(' ').map(Number);await pause(250);const e=(await frage('s 2048 0')).split(' ').map(Number);
        if(e[1]===a[1]) throw Error('Der L-8 führt gerade keine Befehle aus.');byRoh=null;
        const v=(await lies(0xC04B19CC,4)).readUInt32LE(0);fassung=v>=3&&v<=99?v:2;last=lastText=null;monT=null;if(fassung>=8) try{const t=await lies(0xC053D320,512);monT=Array.from({length:128},(_,i)=>t.readFloatLE(4*i));}catch{}geprueft=true;}
      sende(await hole());await pause(50);}
  catch(e){geprueft=false;sende({ok:false,grund:e.message==='weg'?'L-8 nicht gefunden. Ist er eingeschaltet und per USB am Mac?':/^e0/.test(e.message)?'Der L-8 antwortet nicht. Läuft eine passende Testversion darauf?':e.message});await pause(1000);}}}
runde();
// ---------- Levels: peak values that the L-8 stores every 64 ms for its own LEDs. Works with every test version. ----------
// 14 values after the fader (channels 1-6, 7 L/R, 8 L/R, EFX L/R, master L/R) in the mix selected on the mixer, then 10 values at the input after GAIN. 2^31 is full scale.
const PEGEL=0xC043C418,PAAR=[[0],[1],[2],[3],[4],[5],[6,7],[8,9],[10,11],[12,13]],STILL=-99;let pAlt='',pZeit=0,pText='';
const inDb=x=>x<1?STILL:Math.max(STILL,Math.min(0,Math.round(200*Math.log10(x/2147483648))/10));
async function pegelrunde(){for(;;){if(!zuhoerer.size||!stand.ok){pText='';await pause(150);continue;}const t0=Date.now();
  try{const b=await lies(PEGEL,96),h=b.toString('hex'),t=Date.now();if(h!==pAlt){pAlt=h;pZeit=t;}
    const fest=t-pZeit>600,w=i=>fest?0:b.readUInt32LE(4*i),m=l=>inDb(Math.max(...l.map(w))); // unchanged values mean that the L-8 is not measuring right now
    const z=JSON.stringify({p:[PAAR.map(m),PAAR.slice(0,8).map(l=>m(l.map(i=>i+14))),[10,11,12,13].map(i=>m([i]))]});if(z!==pText){pText=z;for(const r of zuhoerer) if(r.writableLength<2048) r.write(z+'\n');}}
  catch{await pause(300);}await pause(Math.max(8,45-(Date.now()-t0)));}}
pegelrunde();
setInterval(()=>{for(const r of zuhoerer) schreib(r,'\n');},5000).unref();

// ---------- Spectrum: l8ton listens to the USB audio of the L-8, only while someone has an EQ view open ----------
const TON=process.env.L8_TON?process.env.L8_TON.split(' '):[path.join(HIER,'l8ton')],horcher=new Map();let ton=null,tonMeld='',tonUhr=null;
function tonStart(){const k=ton=spawn(TON[0],TON.slice(1),{stdio:['pipe','pipe','inherit']});let p='',da=true;tonMeld='';
  k.stdout.on('data',d=>{p+=d;const z=p.split('\n');p=z.pop();for(const x of z){if(x[0]==='e'){tonMeld=x;for(const a of horcher.keys()) schreib(a,x+'\n');}else if(x[0]==='s'){tonMeld='';const n=+x[2];for(const [a,q] of horcher) if(q===n&&a.writableLength<8192) a.write(x+'\n');}}});
  const aus=e=>{if(!da) return;da=false;if(ton===k) ton=null;for(const a of [...horcher.keys()]){if(e?.code==='ENOENT') schreib(a,'e fehlt\n');a.end();}};k.on('exit',aus);k.on('error',aus);k.stdin.on('error',()=>{});}
function tonWahl(){clearTimeout(tonUhr);const l=[...new Set(horcher.values())];if(l.length&&!ton) tonStart();ton?.stdin.write('k '+l.join(' ')+'\n');if(!l.length) tonUhr=setTimeout(()=>{ton?.stdin.end();ton=null;},2000);}

// ---------- Commands: slots, extra, values per command as in the firmware ----------
const GRENZEN=[[12,1,2],[10,4,128],[1,1,128],[1,4,128],[10,1,61],[10,1,97],[10,3,61],[10,1,2],[0,0,0],[55,6,1],[6,1,128],[1,1,8],[2,8,128],[1,1,7],[0,0,0],[0,0,0],[8,6,51],[8,1,25],[8,5,121],[8,12,121],[0,0,0],[8,1,13],[8,7,20480],[8,6,301],[8,6,2001]];
// Compressor: on, threshold, ratio, makeup, then speed for test version 5, attack and release from 1.46 (build 6) on
const kmax=()=>fassung<6?[2,51,8,25,3,0]:[2,51,8,25,16,16];
const TASTEN=new Set([10,19,20,21,22,23,24,25,26,27,43,44,45,46,47,48,49,50,51,52,53,54]); // menu, REC/PLAY, function keys, mode
const ganz=(x,n)=>Number.isInteger(x)&&x>=0&&x<n;
const gueltig=c=>Array.isArray(c)&&c.length===4&&ganz(c[0],GRENZEN.length)&&GRENZEN[c[0]].every((n,i)=>ganz(c[i+1],n))&&(c[0]<8||fassung>=3)&&(c[0]<16||(c[0]>18?fassung>=8&&(c[0]!==19||c[3]>=QGR[c[2]&3][0]&&c[3]<=QGR[c[2]&3][1]):c[0]===18?fassung>=7&&eqOk(c[2],c[3]):fassung>=5&&(c[0]===17||c[3]<kmax()[c[2]])))&&(c[0]<22||F9()&&(c[0]===23||c[0]===22&&c[3]>=HZB[c[2]][0]&&c[3]<=HZB[c[2]][1]||c[0]===24&&c[2]>1&&c[3]>=KB[c[2]-2][0]&&c[3]<=KB[c[2]-2][1]))&&(c[0]!==9||(TASTEN.has(c[1])&&c[2]===5));
const stell=async(op,platz,zusatz,wert)=>{if(F10()) [op,platz,zusatz,wert]=neuForm(op,platz,zusatz,wert)||[op,platz,zusatz,wert];return stellRoh(op,platz,zusatz,wert);},stellRoh=async(op,platz,zusatz,wert)=>(await frage('s '+(op<<8|platz)+' '+(zusatz<<8|wert))).split(' ').map(Number);

// One knob for everything, steps 0 to 24: threshold 0 to -24 dB, makeup 0 to 12 dB, 4:1. Release gets shorter as you turn it up.
// Tuned for vocals: attack 5 ms, release 220 to 110 ms.
const knopfwerte=n=>[[1,n],[2,3],...(fassung<6?[[4,1]]:[[4,6],[5,n<9?7:n<17?5:4]]),[3,n],[0,1]];
async function knopf(k,n){const los=async(z,w)=>{for(let i=0;;i++) try{return await stell(16,k,z,w);}catch(e){if(i>20||e.message==='weg') throw e;await pause(5);}};
  if(!n) return los(0,0);for(const [z,w] of knopfwerte(n)) await los(z,w);}

// ---------- Bypass for comparing: EQ to 0 dB and low cut off, or compressor off. The real values are kept here and in bypass.json meanwhile. ----------
// by.e[c]: raw values of both slots (channels 7/8 are stereo) [high, mid, low, low cut]; by.k[c]: 1. Frequencies and Q stay, they cannot be heard at 0 dB.
const BYPASS=process.env.L8_BYPASS||path.join(HIER,'bypass.json'),PL=[0,1,2,3,4,5,6,8],EW=[2,4,6,10],ruhig=q=>q===3?0:30,plaetze=c=>c<6?[c]:[PL[c],PL[c]+1];
let by={e:Array(8).fill(null),k:Array(8).fill(null),q:Array(8).fill(null),f:Array(8).fill(null)},byNr=0,byLauf=null,byRoh=null,bySzene=null,byKette=Promise.resolve();
try{const j=JSON.parse(fs.readFileSync(BYPASS,'utf8'));if(Date.now()-j.zeit<432e5&&j.e.length===8&&j.k.length===8&&j.e.every((x,c)=>x===null||Array.isArray(x)&&x.length===plaetze(c).length&&x.every(p=>Array.isArray(p)&&p.length===4&&p.every((w,q)=>ganz(w,q===3?2:61))))) by={e:j.e,k:j.k.map(x=>x?1:null),q:j.e.map((x,c)=>{const q=j.q?.[c];return x&&Array.isArray(q)&&q.length===3&&q.every(v=>v===0||v===1)?q:null;}),f:j.e.map((x,c)=>{const f=j.f?.[c];return x&&Array.isArray(f)&&f.length===3&&f.every((v,q)=>ganz(v,301)&&Math.floor(v/5)===x[0][q])?f:null;})};}catch{}
const qAn=async(c,l)=>{for(let p=0;p<3;p++) if(l[p]!==null) await stur(19,c,4*p,l[p]);};
function bySichere(){byNr++;try{fs.writeFileSync(BYPASS+'.neu',JSON.stringify({zeit:Date.now(),...by}));fs.renameSync(BYPASS+'.neu',BYPASS);}catch(e){console.error(e.message);}}
const stur=(...b)=>sturMit(stell,b),sturRoh=(...b)=>sturMit(stellRoh,b),sturMit=async(f,b)=>{for(let n=0;;n++) try{return await f(...b);}catch(e){if(n>300||e.message==='weg') throw e;await pause(5);}};
// In steps of at most 2 dB so that nothing clicks when switching
async function eqFahre(c,ziel){const p=PL[c],b=await lies(BLOCK+48*p,48),ist=EW.map(w=>b.readInt32LE(4*w)),n=Math.max(1,...[0,1,2].map(q=>Math.ceil(Math.abs(ziel()[q]-ist[q])/4)));
  for(let i=1;i<=n;i++){const z=ziel();for(let q=0;q<3;q++){const w=i===n?z[q]:Math.round(ist[q]+(z[q]-ist[q])*i/n);await stur(6,p,q,w);}if(i<n) await pause(6);}
  if(ist[3]!==ziel()[3]) await stur(7,p,0,ziel()[3]);}
function bypass(art,c,an){return byKette=byKette.catch(()=>{}).then(async()=>{if(!!by[art][c]===!!an) return;byLauf=art+c;byNr++;try{
    if(art==='e'){if(an){const b=await lies(BLOCK,480);by.e[c]=plaetze(c).map(p=>EW.map(w=>b.readInt32LE(4*(12*p+w))));if(fassung>=8){const q=leseQ(await liesZ(352))[c].map(x=>x[0]);by.q[c]=q.some(Boolean)?q:null;}if(F9()) by.f[c]=leseX(await liesZ(512),Array.from({length:120},(_,i)=>b.readInt32LE(4*i)))[c].g.slice(0,3);bySichere();if(by.q[c]) await qAn(c,by.q[c].map(x=>x?0:null));await eqFahre(c,()=>[30,30,30,0]);}
      else{await eqFahre(c,()=>by.e[c][0]);if(F9()&&by.f[c]) for(let q=0;q<3;q++) if(by.f[c][q]%5) await stur(...leitung([23,c,q,by.f[c][q]]));if(by.q[c]&&fassung>=8) await qAn(c,by.q[c].map(x=>x?1:null));by.e[c]=by.q[c]=by.f[c]=null;bySichere();}}
    else if(an){if(!(await holeKomp()).komp[c][0]) return;by.k[c]=1;bySichere();await stur(16,c,0,0);}
    else{await stur(16,c,0,1);by.k[c]=null;bySichere();}
    for(let n=0;n<40;n++){const b=await lies(BLOCK,LEN),x=by.e[c]?[30,30,30,0]:null;if(art==='k'||!x||EW.every((w,q)=>b.readInt32LE(4*(12*PL[c]+w))===x[q])){byRoh=b;break;}await pause(20);}await pause(60);}finally{byLauf=null;byNr++;}});}
const byAlleAus=async()=>{for(let c=0;c<8;c++) for(const a of ['e','k']) if(by[a][c]) await bypass(a,c,0);await byKette;};
// After every read: put in the real values and notice whether something else happened on the mixer
function byPruefe(b,k,mehr,n0){const frei=!byLauf&&byNr===n0&&!laedt,da=by.e.some(Boolean)||by.k.some(Boolean);
  if(da&&frei){let fremd=0;const w=i=>b.readInt32LE(4*i);if(byRoh) for(let i=0;i<216;i++) if(b.readInt32LE(4*i)!==byRoh.readInt32LE(4*i)) fremd++;
    const abw=by.e.map((x,c)=>x?[0,1,2,3].filter(q=>w(12*PL[c]+EW[q])!==ruhig(q)):[]),szene=fremd>12||!byRoh&&abw.some(l=>l.length)||abw.some(l=>l.length>1)||abw.filter(l=>l.length).length>1||bySzene!==null&&mehr.szene!==undefined&&mehr.szene!==bySzene;
    let neu=false;if(szene||mehr.schutz) for(let c=0;c<8;c++){if(by.k[c]){by.k[c]=null;neu=true;}if(szene&&by.e[c]){by.e[c]=by.q[c]=by.f[c]=null;neu=true;}} // scene or project loaded on the mixer: its values count, write nothing back
    if(!szene) abw.forEach((l,c)=>{if(l.length){for(const q of l){by.e[c].forEach(p=>p[q]=w(12*PL[c]+EW[q]));if(by.f[c]&&q<3) by.f[c][q]=5*w(12*PL[c]+EW[q]);}bypass('e',c,0).catch(()=>{});}}); // knob turned on the mixer: its value counts, the bypass ends
    mehr.komp?.forEach((x,c)=>{if(by.k[c]&&x[0]){by.k[c]=null;neu=true;}});if(neu) bySichere();}
  if(frei){byRoh=Buffer.from(b);bySzene=mehr.szene??null;}
  by.e.forEach((x,c)=>{if(x) for(const [i,p] of plaetze(c).entries()) [k[p].high,k[p].mid,k[p].low,k[p].lc]=x[i];});mehr.komp?.forEach((x,c)=>{if(by.k[c]) x[0]=1;});mehr.q?.forEach((l,c)=>{if(by.q[c]) l.forEach((x,p)=>{if(by.q[c][p]) x[0]=1;});});}
// If the L-8 switched off because of load, the points are still marked as on in its memory: switch them off there too so that display and sound agree
let qLauf=false;function qSchutz(m){if(!m.schutz||qLauf||laedt||byLauf) return;const l=[];m.q.forEach((x,c)=>x.forEach((y,p)=>{if(y[0]){if(by.q[c]) by.q[c]=null;else l.push([c,p]);y[0]=0;}}));if(!l.length) return;qLauf=true;(async()=>{for(const [c,p] of l) await stur(19,c,4*p,0);})().catch(()=>{}).finally(()=>{qLauf=false;});}
// Changes during the bypass only touch the stored value. Switching the compressor on or off or turning COMP down ends it. true: done
async function byStell([op,p,z,w]){const c=PL.indexOf(op>=16?PL[p]:p&~(p>5?1:0));if(c<0) return false;
  if((op===6||op===7)&&by.e[c]){const q=op===7?3:z;by.e[c].forEach(x=>x[q]=w);if(by.f[c]&&q<3) by.f[c][q]=5*w;bySichere();return true;}
  if(op===23&&z<3&&by.e[c]){by.e[c].forEach(x=>x[z]=Math.floor(w/5));(by.f[c]??=by.e[c][0].slice(0,3).map(v=>5*v))[z]=w;bySichere();return true;}
  if(op===19&&!(z&3)&&by.e[c]){const q=by.q[c]||[0,0,0];q[z>>2]=w;by.q[c]=q.some(Boolean)?q:null;bySichere();return true;}
  if((op===16&&z===0||op===17&&w===0)&&by.k[c]){if(op===16&&w){await bypass('k',c,0);return true;}by.k[c]=null;bySichere();return false;}
  if(op===17&&by.k[c]){for(const [z,v] of knopfwerte(w)) if(z) await stur(16,p,z,v);return true;}return false;}
// ---------- View: names of channels 1-8 and which are hidden. Applies to all devices, nothing changes in the L-8. ----------
const ANSICHT=process.env.L8_ANSICHT||path.join(HIER,'ansicht.json'),kname=x=>typeof x==='string'?x.replace(/\s+/g,' ').trim().slice(0,14):'';
// g: GAIN targets, channels 1-6, entered by hand because the L-8 cannot read the knob: gs = [tenths of a degree from the left stop 0-3000, Hi-Z or -26 dB pressed]; g was the first format in half hours (0 = none, 1 = fully left)
const leerG=()=>Array.from({length:6},()=>[0,0]),gutG=g=>Array.isArray(g)&&g.length===6&&g.every(x=>Array.isArray(x)&&x.length===2&&ganz(x[0],22)&&ganz(x[1],2)),gutGs=g=>Array.isArray(g)&&g.length===6&&g.every(x=>Array.isArray(x)&&x.length===2&&ganz(x[0],3001)&&ganz(x[1],2)),holeGs=a=>(a.gs||a.g?.map(([w,p])=>[w?(w-1)*150:0,p])||leerG()).map(x=>[...x]);
const gutA=a=>!!a&&Array.isArray(a.n)&&a.n.length===8&&a.n.every(x=>x===kname(x))&&Array.isArray(a.v)&&a.v.length===8&&a.v.every(x=>x===0||x===1)&&a.v.includes(0)&&(a.f===undefined||Array.isArray(a.f)&&a.f.length===8&&a.f.every(x=>ganz(x,9)))&&(a.g===undefined||gutG(a.g))&&(a.gs===undefined||gutGs(a.gs));
let ansicht={n:Array(8).fill(''),v:Array(8).fill(0),f:Array(8).fill(0),gs:leerG()};try{const a=JSON.parse(fs.readFileSync(ANSICHT,'utf8'));if(gutA(a)) ansicht={n:a.n,v:a.v,f:a.f||ansicht.f,gs:holeGs(a)};}catch{}
function setzAnsicht(a){/* f: colour per channel, 0 none, 1-8. Older scenes have no colours, then they stay. */a={n:[...a.n],v:[...a.v],f:[...(a.f||ansicht.f)],gs:holeGs(a)};fs.writeFileSync(ANSICHT+'.neu',JSON.stringify(a));fs.renameSync(ANSICHT+'.neu',ANSICHT);ansicht=a;if(stand.ok) sende({...stand,an:a});}
// From version 1.48 on names (at most 15 bytes) and hiding are also stored in the L-8 and so in its own scenes. A change there counts here; if it is missing, the Mac fills it in.
let nbAlt=null,nbEigen=false,nbLauf=false;
function nbKanal(a,c){let n=a.n[c];while(Buffer.byteLength(n)>15) n=[...n].slice(0,-1).join('');const b=Buffer.alloc(16);/* 0x40: colour known, in bits 1-4 */b[0]=0xC0|a.f[c]<<1|a.v[c];b.write(n,1);return b;}
const nbSoll=a=>{const g=Buffer.alloc(12);a.gs.forEach(([w,p],i)=>g.writeUInt16LE(w|p<<12|8192,2*i));return Buffer.concat([...[0,1,2,3,4,5,6,7].map(c=>nbKanal(a,c)),...(F10()?[g]:[])]);};
function nbNimm(nb){let gain=false;{const a={...ansicht,n:[...ansicht.n],v:[...ansicht.v],f:[...ansicht.f]};let neu=false;for(let c=0;c<8;c++){const x=nb.subarray(16*c,16*c+16);if(!(x[0]&0x80)||x.equals(nbKanal(ansicht,c))) continue;a.n[c]=kname(x.subarray(1).toString('utf8').replace(/\0[^]*$/,'').replace(/[\u0000-\u001f\ufffd]/g,''));a.v[c]=x[0]&1;if(x[0]&0x40&&(x[0]>>1&15)<9) a.f[c]=x[0]>>1&15;neu=true;}
    if(nb.length>128){a.gs=holeGs(ansicht);a.gs.forEach((y,i)=>{const x=nb.readUInt16LE(128+2*i);if(!(x&8192)) return;const n=[Math.min(3000,x&4095),x>>12&1];if(n.join()!==y.join()){a.gs[i]=n;neu=gain=true;}});}
    if(!a.v.includes(0)) a.v=[...ansicht.v];if(neu&&gutA(a)) try{setzAnsicht(a);}catch(e){console.error(e.message);}}return gain;}
function nbPruefe(){if(nbLauf||laedt||!nbRoh) return;const nb=Buffer.from(nbRoh),h=nb.toString('hex');
  if(h!==nbAlt&&!nbEigen&&nbNimm(nb)&&nbAlt!==null) glNr++;
  nbAlt=h;nbEigen=false;const soll=nbSoll(ansicht);if(soll.equals(nb)) return;
  nbLauf=true;(async()=>{for(let i=0;i<128;i++) if(soll[i]!==nb[i]) await stur(20,i,soll[i]>>4,soll[i]&15);for(let i=128;i<soll.length;i+=2){const v=soll.readUInt16LE(i);if(v!==nb.readUInt16LE(i)) await sturRoh(...feld((i-128)/2,24,v));}nbAlt=soll.toString('hex');for(let n=0;n<40&&!nbTeil(await liesZ(512)).equals(soll);n++) await pause(20);nbRoh=null;})().catch(()=>{}).finally(()=>{nbLauf=false;});}
function aendereAnsicht(q){if(nbAlt===null) nbEigen=true;const a={n:[...ansicht.n],v:[...ansicht.v],f:[...ansicht.f],gs:holeGs(ansicht)};if(q.alle===1) a.v.fill(0);else{if(!ganz(q.i,8)) return false;if(typeof q.n==='string') a.n[q.i]=kname(q.n);if(q.v===0||q.v===1) a.v[q.i]=q.v;if(ganz(q.f,9)) a.f[q.i]=q.f;if(q.i<6&&ganz(q.gs,3001)) a.gs[q.i][0]=q.gs;if(q.i<6&&ganz(q.p,2)) a.gs[q.i][1]=q.p;}if(!gutA(a)) return false;setzAnsicht(a);return true;}
// ---------- Scenes on the Mac: 216 values each, as they are in the L-8 ----------
const SZENEN=process.env.L8_SZENEN||path.join(HIER,'szenen.json'),N=216;let vorher=null,laedt=false;
// k: compressor per channel in the steps of version 1.46 [on, threshold, ratio, makeup, attack, release]. Older scenes lack this, then the compressor stays as it is.
const KGR=[2,51,8,25,16,16],T5=[[3,3],[8,6],[11,8]];
const gutK=k=>Array.isArray(k)&&k.length===8&&k.every(c=>Array.isArray(c)&&c.length===6&&c.every((x,i)=>ganz(x,KGR[i])));
// e: EQ frequencies and Q per channel from version 1.47 on. If missing, everything stays as it is.
const gutE=e=>Array.isArray(e)&&e.length===8&&e.every(c=>Array.isArray(c)&&c.length===5&&c.every((v,q)=>eqOk(q,v)));
// q: free EQ points, kn: knee in dB, both from version 1.48 on. If missing, they stay as they are.
const gutQ=q=>Array.isArray(q)&&q.length===8&&q.every(c=>Array.isArray(c)&&c.length===3&&c.every(p=>Array.isArray(p)&&p.length===4&&p.every((v,i)=>Number.isInteger(v)&&v>=QGR[i][0]&&v<=QGR[i][1]))),gutKn=k=>Array.isArray(k)&&k.length===8&&k.every(v=>ganz(v,13));
// x: fine values from version 1.49 on. If missing, the steps count, i.e. exactly the values from before.
const gutX=x=>Array.isArray(x)&&x.length===8&&x.every(c=>c&&Array.isArray(c.h)&&c.h.length===7&&c.h.every(v=>v===0||v>=20&&ganz(v,20480))&&Array.isArray(c.g)&&c.g.length===6&&c.g.every(v=>ganz(v,301))&&Array.isArray(c.k)&&c.k.length===4&&c.k.every((v,i)=>v>=KB[i][0]&&ganz(v,KB[i][1]+1)));
const gut=s=>s&&typeof s.id==='string'&&typeof s.name==='string'&&Array.isArray(s.w)&&s.w.length===N&&s.w.every(x=>ganz(x,1024))&&(s.k===undefined||gutK(s.k))&&(s.e===undefined||gutE(s.e))&&(s.a===undefined||gutA(s.a))&&(s.q===undefined||gutQ(s.q))&&(s.kn===undefined||gutKn(s.kn))&&(s.x===undefined||gutX(s.x));
const kompstand=async()=>(await holeKomp()).komp.map((c,i)=>{const v=c.slice(0,6);if(by.k[i]) v[0]=1;if(fassung<6) v.splice(4,2,...T5[v[4]]);return v.map((x,i)=>Math.max(0,Math.min(KGR[i]-1,x)));});
const stand0=async()=>{await byKette.catch(()=>{});const w=await werte();by.e.forEach((x,c)=>{if(x) plaetze(c).forEach((p,i)=>EW.forEach((e,q)=>w[12*p+e]=x[i][q]));});return{w,a:{n:[...ansicht.n],v:[...ansicht.v],f:[...ansicht.f],gs:holeGs(ansicht)},...(fassung<5?{}:{k:await kompstand()}),...(fassung<7?{}:{e:await holeEqf()}),...(fassung<8?{}:await zusatzstand()),...(F9()?{x:byG(leseX(await liesZ(512),w))}:{})};};
const zusatzstand=async()=>{const b=await liesZ(352),q=leseQ(b);q.forEach((l,c)=>{if(by.q[c]) l.forEach((x,p)=>{if(by.q[c][p]) x[0]=1;});});return{q,kn:leseKn(b)};};
async function spielZusatz(q,kn,sende){const alt=await zusatzstand();for(let c=0;c<8;c++){if(kn&&kn[c]!==alt.kn[c]) await sende(21,c,kn[c]);if(q) for(let p=0;p<3;p++){const z=q[c][p],a=alt.q[c][p],S=(i,v)=>sende(19,c,(4*p+i)<<7|v);if(!z[0]&&a[0]) await S(0,0);for(const i of [1,2,3]) if(z[i]!==a[i]) await S(i,z[i]);if(z[0]&&!a[0]) await S(0,1);}}}
const feinZiel=({w,k,e,q,x})=>F10()?feinZiel0({w,k,e,q,x}).map((l,c)=>({...l,h:l.h.map((v,i)=>v||(i<4?e&&stHz(e[c][i]):q&&stHz(q[c][i-4][1])))})):feinZiel0({w,k,e,q,x}),feinZiel0=({w,k,e,q,x})=>x||Array.from({length:8},(_,c)=>({h:[0,1,2,3,4,5,6].map(i=>(i<4?e:q)?0:undefined),g:[...[2,4,6].map(i=>5*w[12*PKAN[c]+i]),...[0,1,2].map(p=>q?5*q[c][p][2]:undefined)],k:k?[VZ[k[c][2]],5*k[c][3],AZ[k[c][4]],RZ[k[c][5]]]:Array(4).fill(undefined)}));
const feinAb=(z,a)=>{const l=[];z.forEach((x,c)=>{for(const [t,o] of [['h',22],['g',23],['k',24]]) x[t].forEach((v,i)=>{if(v!==undefined&&v!==a[c][t][i]) l.push([o,c,o===24?i+2:i,v]);});});return l;};
async function spielFein(s,fertig){let w;const z=feinZiel(s),ist=async()=>leseX(await liesZ(512),w=await werte()),offen=async()=>feinAb(z,await ist()).filter(([o,c,i])=>o!==23||i>2||w[12*PKAN[c]+1]!==1);/* EQs locked on the mixer accept nothing */for(const b of await offen()){const [o,c,i,v]=b;await stur(...(o===22&&!v?i<4?[18,c,i,s.e[c][i]]:[19,c,4*(i-4)+1,s.q[c][i-4][1]]:o===22?[22,c+8*i,v>>7,v&127]:leitung(b)));}
  await fertig();return(await offen()).length;}
async function spielEq(ziel,sende){const alt=await holeEqf();for(let c=0;c<8;c++) for(let q=0;q<5;q++) if(ziel[c][q]!==alt[c][q]) await sende(18,c,q<<7|ziel[c][q]);}
// All values first, then switch on. The L-8 fades out softly by itself. Only changes are sent.
async function spielKomp(ziel,sende){const alt=await kompstand(),t5=a=>a<6?0:a<10?1:2;
  for(let c=0;c<8;c++){const z=ziel[c],a=alt[c];if(z.join()===a.join()) continue;if(!z[0]&&a[0]) await sende(16,c,0);
    for(let i=1;i<4;i++) if(z[i]!==a[i]) await sende(16,c,i<<7|z[i]);
    if(fassung<6){if(t5(z[4])!==t5(a[4])) await sende(16,c,4<<7|t5(z[4]));}else for(const i of [4,5]) if(z[i]!==a[i]) await sende(16,c,i<<7|z[i]);
    if(z[0]&&!a[0]) await sende(16,c,1);}}
let szenen=[];try{const l=JSON.parse(fs.readFileSync(SZENEN,'utf8'));if(!Array.isArray(l)||!l.every(gut)) throw Error('beschädigt');szenen=l;}
catch(e){if(e.code!=='ENOENT'){const b=SZENEN.replace(/\.json$/,'')+'-unlesbar-'+Date.now()+'.json';fs.renameSync(SZENEN,b);console.error('  The scene file could not be read and was moved to: '+b);}}
function sichere(l){fs.writeFileSync(SZENEN+'.neu',JSON.stringify(l));fs.renameSync(SZENEN+'.neu',SZENEN);szenen=l;}
const werte=async()=>{const b=await lies(BLOCK,4*N);return Array.from({length:N},(_,i)=>b.readUInt32LE(4*i));};
class Hinweis extends Error{}
async function spiel({w,k,e,a,q,kn,x}){if(laedt) throw new Hinweis('Es wird gerade schon eine Szene geladen.');laedt=true;try{
  if(fassung<4&&(w[83]===2||w[107]===3)) throw new Hinweis('In dieser Szene ist SOUND PAD als Eingang gewählt. Das kann erst Testversion 4 laden.');
  await byAlleAus();const alt=await stand0(),sende=async(op,p,v)=>{for(let n=0;;n++) try{return await stell(op,p,v>>7,v&127);}catch(e){if(n>300||e.message==='weg') throw e;await pause(5);}};
  for(let i=0;i<N;i++) await sende(14,i,w[i]);
  if(fassung>=5&&k) await spielKomp(k,sende);
  if(fassung>=7&&e) await spielEq(e,sende);
  if(fassung>=8&&(q||kn)) await spielZusatz(q,kn,sende);
  // After taking over a scene the L-8 can be busy for some tenths of a second. Until then it accepts 8 commands at most, so a refusal here only means: not finished yet.
  const da=async ziel=>{try{return((await stell(8,0,0,0))[1]-ziel|0)>=0;}catch(e){if(e.message==='weg') throw e;return false;}},fertig=async ziel=>{for(let n=0;!await da(ziel);n++){if(n>250) throw new Hinweis('Der L-8 hat die Szene nicht übernommen.');await pause(20);}};await fertig((await sende(15,0,0))[0]);const fab=F9()?await spielFein({w,k,e,q,x},async()=>fertig((await stur(8,0,0,0))[0])):0;
  const neu=await werte();const fx=F9()&&x;let ab=w.filter((v,i)=>v!==neu[i]&&!(fx&&i<120&&[2,4,6].includes(i%12))).length;vorher=alt;if(fassung>=5&&k) ab+=(await kompstand()).filter((c,i)=>c.slice(0,fx?2:4).join()!==k[i].slice(0,fx?2:4).join()).length;
  if(fassung>=7&&e) ab+=(await holeEqf()).filter((c,i)=>fx?c[4]!==e[i][4]:c.join()!==e[i].join()).length;
  if(fassung>=8&&(q||kn)){const n=await zusatzstand();if(q) ab+=n.q.flat().filter((x,i)=>x.some((v,j)=>v!==q.flat()[i][j]&&!(fx&&(j===1||j===2)))).length;if(kn) ab+=n.kn.filter((x,i)=>x!==kn[i]).length;}
  ab+=fab;if(ab>20) throw new Hinweis('Der L-8 hat die Szene nicht übernommen.');setzAnsicht(a||{n:ansicht.n,v:ansicht.v});return ab;}finally{laedt=false;}}
// Undo for scenes: state before and after. Only what nobody has changed since is taken back.
const schritte=new Map();function merkSchritt(vor,nach){const id=randomUUID();schritte.set(id,{vor,nach});if(schritte.size>300) schritte.delete(schritte.keys().next().value);return id;}
function mische(ist,von,zu,z){if(Array.isArray(ist)) return ist.map((x,i)=>mische(x,von?.[i],zu?.[i],z));if(ist&&typeof ist==='object') return Object.fromEntries(Object.entries(ist).map(([k,x])=>[k,mische(x,von?.[k],zu?.[k],z)]));
  if(von===zu||zu===undefined||ist===zu) return ist;if(ist!==von){z.fremd++;return ist;}z.neu++;return zu;}
const frei=()=>{if(laedt) throw new Hinweis('Es wird gerade schon eine Szene geladen.');};
async function mitSchritt(f){frei();const vor=await stand0(),ab=await f();return{ab,schritt:merkSchritt(vor,await stand0()),gs:ansicht.gs};}
// Scene 1-7 from the L-8: wait until the values stop changing
async function pultSzene(i){frei();laedt=true;let vor,gs=false;try{await byAlleAus();vor=await stand0();await stur(13,0,0,i);await pause(500);let a=await werte();for(let n=0;n<20;n++){await pause(100);const b=await werte();if(b.join()===a.join()) break;a=b;}
    // The scene brings its own names and GAIN targets: take them over right away so that the answer knows them
    if(F10()){const nb=nbTeil(await liesZ(512));gs=[0,1,2,3,4,5].some(i=>nb[129+2*i]&32);nbNimm(nb);nbAlt=nb.toString('hex');nbRoh=null;}}finally{laedt=false;}
  await pause(400);return{schritt:merkSchritt(vor,await stand0()),...(gs?{gs:ansicht.gs}:{})};}
async function spielSchritt(id,zu){const s=schritte.get(id);if(!s) throw new Hinweis('Dieser Schritt ist nicht mehr gespeichert.');frei();const ist=await stand0(),z={fremd:0,neu:0},m=mische(ist,zu?s.vor:s.nach,zu?s.nach:s.vor,z);if(!gutA(m.a)) m.a=ist.a;
  return{ab:z.neu?await spiel(m):0,...z,gs:ansicht.gs};}
const name=x=>typeof x==='string'&&x.trim()?x.trim().slice(0,40):null;
// Initialize: channels muted and at 0 dB in master and MIX A-C; EQ, compressor, effect send, pan, low cut, names, colours, hiding and GAIN targets back to the start. MASTER, effect and effect return stay.
async function anfang(){const w=await werte();for(let i=0;i<10;i++){const o=12*i;w[o]=1;w[o+2]=w[o+4]=w[o+6]=30;w[o+8]=48;w[o+9]=w[o+10]=0;for(let m=0;m<4;m++) w[132+12*m+i]=94;}
  const je=f=>Array.from({length:8},f);return{w,k:je(()=>[0,20,3,0,8,6]),e:je(()=>[0,0,0,0,0]),q:je(()=>[0,1,2].map(()=>[...QSTD])),kn:je(()=>6),a:{n:je(()=>''),v:je(()=>0),f:je(()=>0),gs:leerG()}};}
async function szene(q){const i=szenen.findIndex(s=>s.id===q.id),l=[...szenen];
  if(['laden','ersetzen','name','hoch','weg'].includes(q.tu)&&i<0) throw new Hinweis('Diese Szene gibt es nicht mehr.');
  if(q.tu==='merken'){if(l.length>=500) throw new Hinweis('Mehr als 500 Szenen passen nicht in die Liste.');l.push({id:randomUUID(),name:name(q.name)||'Szene '+(l.length+1),zeit:Date.now(),...await stand0()});sichere(l);}
  else if(q.tu==='laden') return mitSchritt(()=>spiel(szenen[i]));
  else if(q.tu==='init') return mitSchritt(async()=>spiel(await anfang()));
  else if(q.tu==='zurueck'){if(!vorher) throw new Hinweis('Es gibt noch keinen vorherigen Stand.');const v=vorher;return mitSchritt(()=>spiel(v));}
  else if(q.tu==='pult'&&ganz(q.i,7)) return pultSzene(q.i);
  else if(q.tu==='schritt'&&typeof q.id==='string') return spielSchritt(q.id,!!q.zu);
  else if(q.tu==='ersetzen'){l[i]={id:l[i].id,name:l[i].name,zeit:Date.now(),...await stand0()};sichere(l);}
  else if(q.tu==='name'){if(!name(q.name)) throw new Hinweis('Bitte einen Namen eingeben.');l[i]={...l[i],name:name(q.name)};sichere(l);}
  else if(q.tu==='hoch'){if(i){[l[i-1],l[i]]=[l[i],l[i-1]];sichere(l);}}
  else if(q.tu==='weg'){l.splice(i,1);sichere(l);}
  else if(q.tu!=='liste') throw new Hinweis('Unbekannter Befehl.');
  return{};}
let bild=null;const holeBild=()=>bild??=lies(0xC0435F00,768).finally(()=>{bild=null;});

// ---------- Access ----------
const fehl=new Map();const rein=a=>(a||'').replace(/^::ffff:/,'');
const lokal=q=>['127.0.0.1','::1'].includes(rein(q.socket.remoteAddress))&&/^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/.test(q.headers.host||'');
function darf(q){const ip=rein(q.socket.remoteAddress),f=fehl.get(ip);if(f&&f.n>=8){if(Date.now()-f.t<60000) return 429;fehl.delete(ip);}
  const c=Buffer.from(String(q.headers['x-l8-code']||''));if(c.length===6&&timingSafeEqual(c,Buffer.from(code))){fehl.delete(ip);return 200;}
  if(c.length){const g=fehl.get(ip)||{n:0};g.n++;g.t=Date.now();if(fehl.size>1000) fehl.clear();fehl.set(ip,g);}return 401;}
const adressen=()=>Object.values(os.networkInterfaces()).flat().filter(a=>a.family==='IPv4'&&!a.internal&&/^(10|192\.168|172\.(1[6-9]|2\d|3[01]))\./.test(a.address)).map(a=>'http://'+a.address+':'+PORT);
const KOPF={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'};
const seite=()=>fs.readFileSync(path.join(HIER,'mixer.html'));
const protokoll=[];
const srv=http.createServer((q,a)=>{const antwort=(s,t='',typ='text/plain; charset=utf-8')=>{a.writeHead(s,{...KOPF,'Content-Type':typ});a.end(t);};
  const u=q.url.split('?')[0];
  if(q.method==='GET'&&u==='/') {a.setHeader('Content-Security-Policy',"default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline';connect-src 'self';img-src data:");return antwort(200,seite(),'text/html; charset=utf-8');}
  if(q.method==='GET'&&u==='/hier') return lokal(q)?antwort(200,JSON.stringify({code,adressen:NUR_MAC?[]:adressen()}),'application/json'):antwort(404);
  const d=darf(q);if(d!==200) return antwort(d);
  if(q.method==='GET'&&u==='/stand'){a.writeHead(200,{...KOPF,'Content-Type':'application/x-ndjson','X-Accel-Buffering':'no'});q.socket.setNoDelay(true);a.write(JSON.stringify(stand)+'\n');text='';zuhoerer.add(a);a.on('close',()=>zuhoerer.delete(a));return;}
  if(q.method==='GET'&&/^\/spektrum\/[0-7]$/.test(u)){a.writeHead(200,{...KOPF,'Content-Type':'text/plain; charset=utf-8','X-Accel-Buffering':'no'});q.socket.setNoDelay(true);a.write('\n');if(tonMeld) a.write(tonMeld+'\n');horcher.set(a,+u[10]);a.on('close',()=>{horcher.delete(a);tonWahl();});tonWahl();return;}
  if(q.method==='GET'&&u==='/bild'){if(!stand.ok||fassung<3) return antwort(503);holeBild().then(b=>antwort(200,b,'application/octet-stream'),()=>antwort(503));return;}
  if(q.method==='POST'&&u==='/szene'){let t='';q.on('data',x=>{t+=x;if(t.length>1000) q.destroy();});q.on('end',async()=>{const gib=(s,o)=>antwort(s,JSON.stringify(o),'application/json');let c;try{c=JSON.parse(t);}catch{}
    if(!c||typeof c!=='object') return antwort(400);
    try{if(!['liste','name','hoch','weg'].includes(c.tu)&&(!stand.ok||fassung<3)) throw new Hinweis(stand.ok?'Dafür braucht der L-8 mindestens Testversion 3.':'Der L-8 ist nicht verbunden.');
      const e=await szene(c);gib(200,{...e,zurueck:!!vorher,liste:szenen.map(({id,name,zeit,k})=>({id,name,zeit,k:!!k}))});}
    catch(e){if(!(e instanceof Hinweis)) console.error(e.message);gib(409,{grund:e instanceof Hinweis?e.message:'Das hat nicht geklappt. Bitte noch einmal versuchen.'});}});return;}
  if(u==='/protokoll'&&q.method==='GET') return lokal(q)?antwort(200,JSON.stringify(protokoll),'application/json'):antwort(404);
  if(u==='/protokoll'&&q.method==='POST'){let t='';q.on('data',x=>{t+=x;if(t.length>4000) q.destroy();});q.on('end',()=>{try{protokoll.push({z:new Date().toLocaleTimeString('de-DE'),...JSON.parse(t)});if(protokoll.length>200) protokoll.shift();}catch{}antwort(204);});return;}
  if(q.method==='POST'&&u==='/bypass'){let t='';q.on('data',x=>{t+=x;if(t.length>100) q.destroy();});q.on('end',async()=>{let c;try{c=JSON.parse(t);}catch{}if(!c||!['e','k'].includes(c.art)||!ganz(c.i,8)||!ganz(c.an,2)||c.art==='k'&&fassung<5) return antwort(400);
    if(!stand.ok||laedt) return antwort(503);try{await bypass(c.art,c.i,c.an);antwort(204);}catch(e){antwort(503);}});return;}
  if(q.method==='POST'&&u==='/ansicht'){let t='';q.on('data',x=>{t+=x;if(t.length>400) q.destroy();});q.on('end',()=>{let c;try{c=JSON.parse(t);}catch{}try{antwort(c&&typeof c==='object'&&aendereAnsicht(c)?204:400);}catch(e){console.error(e.message);antwort(503);}});return;}
  if(q.method==='POST'&&u==='/stell'){let t='';q.on('data',x=>{t+=x;if(t.length>200) q.destroy();});q.on('end',async()=>{let c;try{c=JSON.parse(t);}catch{}
    if(!gueltig(c)) return antwort(400);if(!stand.ok) return antwort(503);
    try{if(!await byStell(c)) await(c[0]===17?knopf(c[1],c[3]):stell(...leitung(c)));antwort(204);}catch(e){antwort(503);}});return;}
  antwort(404);});
srv.on('error',e=>{console.error(e.code==='EADDRINUSE'?'The remote is already running (port '+PORT+' is in use).':e.message);process.exit(1);});
srv.listen(PORT,NUR_MAC?'127.0.0.1':'0.0.0.0',()=>{console.log('\n  L-8 remote is running.\n\n  On the Mac:     http://localhost:'+PORT);
  if(!NUR_MAC) for(const x of adressen()) console.log('  On the tablet:  '+x);console.log('  Access code:    '+code+'\n\n  Close this window to stop.\n');});
for(const s of ['SIGINT','SIGTERM','SIGHUP']) process.on(s,()=>{kind?.kill();ton?.kill();process.exit(0);});
