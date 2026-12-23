// Small stand-in server for tests: behaves like the real one when connecting, but knows no mixer.
// node fake-server.mjs [port] [code]   Writes every request (without the code) to stdout.
import http from 'node:http';
const port=+(process.argv[2]||8099),code=process.argv[3]||'111111';let n=0;
const page=`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>L-8</title>
<style>body{background:#141517;color:#eceef0;font:18px sans-serif;padding:24px}button{font:inherit;padding:14px;margin:4px}</style></head><body><h1>Stand-in page</h1><p>Load NR</p><p id="s">…</p><p id="r"></p>
<button id="c">confirm</button><button id="w">leave</button><button id="i">ipc</button><button id="p">popup</button><p id="z">0</p><script>window.onerror=function(m,u,l,c){new Image().src='/say?ERROR '+encodeURIComponent(m+' '+l+':'+c)};new Image().src='/say?script '+encodeURIComponent(location.href.replace(/\\d{6}/,'…'))</script><script>
var m=/^#(\\d{6})$/.exec(location.hash),code=m?m[1]:'';if(m) history.replaceState(null,'',location.pathname);var z=0;setInterval(function(){document.getElementById('z').textContent=++z},1000);
function say(t){document.getElementById('r').textContent=t;fetch('/say?'+encodeURIComponent(t)).catch(function(){})}
(async function(){for(;;){try{var r=await fetch('/stand',{headers:{'X-L8-Code':code}});document.getElementById('s').textContent=r.status===200?'connected':'Status '+r.status;if(r.status===200){var l=r.body.getReader();while(!(await l.read()).done);}}catch(e){}document.getElementById('s').textContent='disconnected';await new Promise(function(f){setTimeout(f,1000)})}})();
document.getElementById('c').onclick=function(){say('confirm '+confirm('Question?'))};document.getElementById('w').onclick=function(){location.href='http://example.com/'};
document.getElementById('p').onclick=function(){say('popup '+window.open('http://example.com/'))};
async function check(){var t=[];var I=window.__TAURI_INTERNALS__;if(!I) return say('ipc missing');for(var b of ['lage','automatisch','verbinde','plugin:l8scanner|scannen','plugin:window|close','plugin:event|emit']){try{await I.invoke(b,{suchen:false,adresse:'127.0.0.1',code:'',event:'x'});t.push(b+' ALLOWED')}catch(e){t.push(b+' refused: '+String(e).slice(0,60))}}say(t.join(' | '))}document.getElementById('i').onclick=check;
if(PROBE) setTimeout(function(){check();setTimeout(function(){location.href='http://example.com/';setTimeout(function(){say('still here')},2500)},1500)},1000);
</script></body></html>`;
const time=()=>new Date().toISOString().slice(11,23);
http.createServer((q,a)=>{console.log(time(),q.method,decodeURIComponent(q.url),q.headers['x-l8-code']?'(with code)':'',(q.headers['user-agent']||'app check').replace(/.*(Chrome\/\d+|Safari|AppleWebKit).*/,'$1'));
  if(q.url==='/') {if(q.headers['user-agent']) n++;a.writeHead(200,{'Content-Type':'text/html; charset=utf-8','X-Frame-Options':'DENY','Cache-Control':'no-store'});return a.end(page.replace('NR',n).replace('PROBE',process.env.PROBE?'true':'false'));}
  if(q.url==='/stand'){if(q.headers['x-l8-code']!==code){a.writeHead(401);return a.end();}a.writeHead(200);const u=setInterval(()=>a.write('\n'),2000);a.write('\n');a.on('close',()=>clearInterval(u));return;}
  a.writeHead(q.url.startsWith('/say')?204:404);a.end();}).listen(port,'0.0.0.0',()=>console.log(time(),'ready on',port));
