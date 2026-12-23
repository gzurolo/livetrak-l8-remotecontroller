// Made-up spectrum for the EQ view, same line protocol as l8ton (see ../l8ton.m). Follows nothing real.
import readline from 'node:readline';let wanted=[];
// per channel: [centre as band 0-120 (20 Hz to 20 kHz), width, height in dB]
const SHAPE=[[[18,6,34],[60,18,10],[90,14,8]],[[40,7,26],[78,22,18]],[[20,10,34],[44,14,18]],[[42,16,24],[74,16,20]],[[46,9,22],[64,12,22],[88,12,18]],[[48,9,20],[68,12,20],[90,12,16]],[[45,22,22],[75,18,16]],[[22,14,22],[55,24,18],[92,18,14]]];
const noise=Array.from({length:8},()=>new Float64Array(121));
readline.createInterface({input:process.stdin}).on('line',l=>{wanted=l.slice(1).trim().split(' ').filter(Boolean).map(Number);}).on('close',()=>process.exit());
setInterval(()=>{const t=Date.now()/1000;for(const c of wanted) console.log('s '+c+' 48000 '+Array.from({length:121},(_,b)=>{const n=noise[c];n[b]+=(Math.random()*8-4-n[b])*.35;
  return Math.round(-64-b*.08+n[b]+SHAPE[c].reduce((s,[m,w,h],i)=>s+h*(.82+.18*Math.sin(t*(2.1+i)+c))*Math.exp(-(((b-m-2*Math.sin(t*(.7+i*.4)))/w)**2)),0));}).join(' '));},33);
