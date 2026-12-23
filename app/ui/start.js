'use strict';
// Start page of the app: connects to the remembered Mac, otherwise QR code or manual entry.
// Uses no recent language features on purpose, so that even an old WebView can at least show the hint.
const ruf=(b,a={})=>window.__TAURI_INTERNALS__.invoke(b,a);
const $=i=>document.getElementById(i);
const TEXTE={
de:{suchtK:'Verbinde mit dem Mac …',suchtT:'{0}',
  wegK:'Der Mac ist nicht erreichbar',wegT:'Läuft die L-8 Fernsteuerung auf dem Mac, und sind beide im selben WLAN? Ich versuche es weiter und suche auch unter einer neuen Adresse.',
  hierK:'Die L-8 Fernsteuerung läuft noch nicht',hierT:'Starte auf diesem Mac „Start L-8 Remote.command“ im Ordner „remote“. Die Seite öffnet sich dann von selbst.',
  neuK:'Mit dem Mac verbinden',neuT:'Öffne am Mac in der Fernsteuerung „Tablet verbinden“. Scanne den QR-Code oder gib Adresse und Code ein.',
  freiT:'Zuletzt verbunden mit {0}.',macT:'Gib die Adresse des Macs ein, auf dem die Fernsteuerung läuft.',
  wieder:'Mit {0} verbinden',wiederHier:'Mit diesem Mac verbinden',scan:'QR-Code scannen',auf:'Adresse von Hand eingeben',la:'Adresse des Macs',lc:'Code (6 Ziffern)',
  hilfe:'Beides steht am Mac unter „Tablet verbinden“. Ein gemerkter Code gilt weiter, wenn das Feld leer bleibt.',los:'Verbinden',pruefK:'Prüfe die Adresse …',
  adresse:'Diese Adresse geht nicht. Erlaubt sind Adressen im eigenen Netz, zum Beispiel 192.168.1.20 oder mein-mac.local.','code-form':'Der Code hat sechs Ziffern.',
  code:'Der Code stimmt nicht. Der aktuelle Code steht am Mac unter „Tablet verbinden“.',gesperrt:'Zu viele falsche Codes. Bitte eine Minute warten.',
  'keine-antwort':'Unter dieser Adresse antwortet niemand. Läuft die Fernsteuerung, und sind beide im selben WLAN?',fremd:'Unter dieser Adresse läuft etwas anderes, nicht die L-8 Fernsteuerung.',speichern:'Die Adresse ließ sich nicht speichern.',
  qr:'Das ist nicht der QR-Code der L-8 Fernsteuerung.',kamera:'Ohne Kamera geht es auch: Gib Adresse und Code von Hand ein.',scanfehler:'Das Scannen hat nicht geklappt. Gib Adresse und Code von Hand ein.',fehlerK:'Das hat nicht geklappt',
  altK:'Die Web-Anzeige dieses Geräts ist zu alt',altT:'Bitte aktualisiere „Android System WebView“ (je nach Hersteller heißt sie anders), sonst funktioniert die Mischpultseite nicht. Gefunden: Version {0}, nötig: 103.',trotz:'Trotzdem versuchen',fuss:'App {0}'},
en:{suchtK:'Connecting to the Mac…',suchtT:'{0}',
  wegK:'The Mac can’t be reached',wegT:'Is the L-8 remote running on the Mac, and are both on the same Wi-Fi? I’ll keep trying and also look for it at a new address.',
  hierK:'The L-8 remote isn’t running yet',hierT:'On this Mac, start “Start L-8 Remote.command” in the “remote” folder. The page will then open by itself.',
  neuK:'Connect to the Mac',neuT:'On the Mac, open “Connect tablet” in the remote. Scan the QR code or enter the address and code.',
  freiT:'Last connected to {0}.',macT:'Enter the address of the Mac that runs the remote.',
  wieder:'Connect to {0}',wiederHier:'Connect to this Mac',scan:'Scan QR code',auf:'Enter address by hand',la:'Address of the Mac',lc:'Code (6 digits)',
  hilfe:'Both are shown on the Mac under “Connect tablet”. If you leave the code empty, the saved one is used.',los:'Connect',pruefK:'Checking the address…',
  adresse:'This address can’t be used. Only addresses in your own network work, for example 192.168.1.20 or my-mac.local.','code-form':'The code has six digits.',
  code:'The code is wrong. The current code is shown on the Mac under “Connect tablet”.',gesperrt:'Too many wrong codes. Please wait a minute.',
  'keine-antwort':'Nothing answers at this address. Is the remote running, and are both on the same Wi-Fi?',fremd:'Something else is running at this address, not the L-8 remote.',speichern:'The address could not be saved.',
  qr:'This is not the QR code of the L-8 remote.',kamera:'You can also connect without the camera: enter the address and code by hand.',scanfehler:'Scanning didn’t work. Enter the address and code by hand.',fehlerK:'That didn’t work',
  altK:'This device’s web view is too old',altT:'Please update “Android System WebView” (the name depends on the maker), otherwise the mixer page won’t work. Found: version {0}, needed: 103.',trotz:'Try anyway',fuss:'App {0}'}};
let T,lage,lauf=0;
const t=(k,x='')=>T[k].replace('{0}',x);
const zeige=(k,x,{dreht=false,fehler=false}={})=>{$('kopf').textContent=k;$('text').textContent=x;$('dreht').hidden=!dreht;$('lage').classList.toggle('fehler',fehler);};
const warte=ms=>new Promise(r=>setTimeout(r,ms));
const formAuf=()=>{$('form').hidden=false;$('auf').hidden=true;};
const fehler=e=>{zeige(T.fehlerK,T[e]||T['keine-antwort'],{fehler:true});if(e!=='gesperrt') formAuf();knoepfe();};
const knoepfe=()=>{$('wieder').hidden=!lage.adresse;};

// Open the remembered Mac. Every third attempt also looks for it at a new address. Stops as soon as someone types.
async function automatisch(){const ich=++lauf;$('wieder').hidden=true;zeige(T.suchtK,lage.hier?'':t('suchtT',lage.adresse),{dreht:true});
  for(let n=0;ich===lauf;n++){try{await ruf('automatisch',{suchen:n%3===0});return;}catch(e){if(ich!==lauf) return;
      if(e!=='keine-antwort'&&e!=='fremd'){lauf++;return fehler(e);}
      zeige(lage.hier?T.hierK:T.wegK,lage.hier?T.hierT:T.wegT,{dreht:true});}
    await warte(3000);}}
async function verbinde(adresse,code){lauf++;const ich=lauf;zeige(T.pruefK,'',{dreht:true});for(const b of document.querySelectorAll('button')) b.disabled=true;
  try{await ruf('verbinde',{adresse,code});}catch(e){if(ich===lauf) fehler(e);}finally{for(const b of document.querySelectorAll('button')) b.disabled=false;}}
async function scannen(){lauf++;let r;try{r=await ruf('plugin:l8scanner|scannen');}catch(_){zeige(T.neuK,T.scanfehler);formAuf();knoepfe();return;}
  if(r.grund==='kamera'){zeige(T.neuK,T.kamera);formAuf();knoepfe();return;}
  if(!r.text){zeige(T.neuK,T.neuT);knoepfe();return;}
  if(!/^http:\/\/[^/#?@]+\/#\d{6}$/.test(r.text)) return fehler('qr');
  verbinde(r.text,'');}

const setzeSprache=x=>{const s=(x||navigator.language||'en').toLowerCase().startsWith('de')?'de':'en';T=TEXTE[s];document.documentElement.lang=s;};
const ansicht=(/Android/.test(navigator.userAgent)&&/Chrome\/([\d.]+)/.exec(navigator.userAgent)||[])[1];
const fuss=v=>{$('version').textContent=[v&&t('fuss',v),ansicht&&'WebView '+ansicht].filter(Boolean).join(' · ');};
function beginne(){
  if(lage.adresse&&!location.search.includes('frei')) return automatisch();
  if(lage.mac) formAuf();
  zeige(T.neuK,lage.mac?T.macT:lage.adresse?t('freiT',lage.adresse):T.neuT);knoepfe();}
(async()=>{setzeSprache();fuss();
  // mixer.html needs AbortSignal.timeout, available from Chrome 103 on. Everything else there is older.
  const alt=!!ansicht&&typeof AbortSignal.timeout!=='function';
  if(alt) zeige(T.altK,t('altT',ansicht),{fehler:true});
  lage=await ruf('lage');setzeSprache(lage.sprache);fuss(lage.version);
  for(const i of ['scan','auf','la','lc','hilfe','los','trotz']) $(i).textContent=T[i];$('wieder').textContent=lage.hier?T.wiederHier:t('wieder',lage.adresse||'');
  const bereit=()=>{$('trotz').hidden=true;$('scan').hidden=lage.mac;$('auf').hidden=false;beginne();};
  $('auf').onclick=()=>{formAuf();if(lage.adresse&&!lage.hier) $('adresse').value=lage.adresse;$('adresse').focus();};$('scan').onclick=scannen;$('wieder').onclick=automatisch;$('trotz').onclick=bereit;
  // Whoever is typing should not be interrupted by the automatic connection.
  $('form').addEventListener('input',()=>{if($('dreht').hidden) return;lauf++;zeige(T.neuK,lage.mac?T.macT:T.neuT);knoepfe();});
  $('form').onsubmit=e=>{e.preventDefault();if(document.activeElement) document.activeElement.blur();verbinde($('adresse').value,$('code').value);};
  if(alt) $('trotz').hidden=false;else bereit();})();
