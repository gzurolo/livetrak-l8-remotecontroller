from t1 import *
UI={'encoderlampen','faderlampen','szene','anzeige','lclampe','mutelampen'}
eng=lambda s:[l for l in s.log if l[0] not in UI]
def mem(s,m):
    r={}
    for a in s.writes:
        if (0xc0416300<=a<0xc0419db0 or 0x11800000<=a<0x11840000) and s.w[a]!=m.get(a,0): r[a]=s.w[a]
    return r
n=bad=0; res={}
def check(name,z,mm,c,m):
    global n,bad
    n+=1; mi=mine(m,c); a,b=(mem(z,m),eng(z)),(mem(mi,m),eng(mi)); ok=a==b
    res.setdefault(name,[0,0])[0 if ok else 1]+=1
    if not ok:
        bad+=1
        if res[name][1]<3: print('DIFFERENT',name,{hex(k):v for k,v in a[0].items()},b and a[1],'| ours',{hex(k):v for k,v in b[0].items()},b[1])
r=random.Random(1)
for seed in range(60):
  for mask in (0x3c0,0,0xc0,0x300):
    m,w=state(mask,seed); mix=r.randrange(4); w(0xc0419dbc,mix)
    first=[t for t in range(10) if not(mask>>t&1 and t&1)]
    v=r.randrange(128)
    pair=lambda t: mask>>t&1
    t=r.choice(first)
    # fader: for pairs Zoom calls both slots (c04810c8)
    z=Sim(m,BASE); z.call(0xc0480dc0,{'a4':t,'b4':v})
    if pair(t): z.call(0xc0480dc0,{'a4':t+1,'b4':v})
    check('Fader',z,m,[cmd(1,t,mix,v)],m)
    z=Sim(m,BASE); z.call(0xc0480dc0,{'a4':11,'b4':v}); check('Master',z,m,[cmd(2,0,0,v)],m)
    z=Sim(m,BASE); z.call(0xc0480dc0,{'a4':10,'b4':v}); check('Effekt-Return',z,m,[cmd(3,0,mix,v)],m)
    e=r.randrange(61); z=Sim(m,BASE); z.call(0xc04bed50,{'a4':t,'b4':e})
    if pair(t): z.call(0xc04bed50,{'a4':t+1,'b4':e})
    check('Effekt-Send',z,m,[cmd(4,t,0,e)],m)
    w(0xc0419dc0,t)
    d=r.choice((-9,-3,-1,1,2,8)); z=Sim(m,BASE); z.call(0xc04bef0c,{'a4':d&0xff}); check('Panorama',z,m,[cmd(5,t,0,z.ld(SLOT+48*t+32,4))],m)
    for band in range(3):
        z=Sim(m,BASE); z.call(0xc04caf38,{'a4':band,'b4':d&0xff}); check('EQ',z,m,[cmd(6,t,band,z.ld(SLOT+48*t+8+8*band,4))],m)
    z=Sim(m,BASE); z.call(0xc04befe0,{'a4':0}); check('Low Cut',z,m,[cmd(7,t,0,z.ld(SLOT+48*t+40,4))],m)
    for tr in first+[10,11]:
        a={10:0xc041667c,11:0xc0416634}.get(tr,SLOT+48*tr); z=Sim(m,BASE); old=z.ld(a,4)
        z.call(0xc04803f0,{'a4':tr}); 
        if tr<10 and pair(tr):
            b=a+48; 
            if z.ld(b,4)==old: z.call(0xc04803f0,{'a4':tr+1})
        check('Mute',z,m,[cmd(0,tr,0,1-old)],m)
print(n,'comparisons, different',bad,res)
